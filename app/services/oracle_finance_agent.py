import os

from dotenv import load_dotenv

from langchain.chat_models import init_chat_model

from langchain_core.messages import SystemMessage, HumanMessage

from langgraph.graph import StateGraph, START, MessagesState

from langgraph.prebuilt import ToolNode, tools_condition

from langgraph.checkpoint.postgres import PostgresSaver
from app.core.logger import logger
from langgraph.types import RetryPolicy
from typing import Annotated
import operator
from psycopg_pool import ConnectionPool
import json
from app.services.oracle_mcp_client import get_oracle_mcp_tools
# --------------------------------------------------
# 1. Custom Oracle Finance State
# --------------------------------------------------

class OracleFinanceState(MessagesState, total=False):

    last_tool_name: str

    last_error: str

    execution_results: Annotated[list, operator.add]


# --------------------------------------------------
# 2. Load Environment Variables
# --------------------------------------------------

load_dotenv(override=True)

gemini_api_key = os.getenv("GEMINI_API_KEY")

model_name = os.getenv("GEMINI_MODEL")

if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY is missing")

if not model_name:
    raise ValueError("GEMINI_MODEL is missing")

os.environ["GOOGLE_API_KEY"] = gemini_api_key

print("LANGGRAPH MODEL:", model_name)


# --------------------------------------------------
# 3. Initialize Gemini Model
# --------------------------------------------------

model = init_chat_model(
    f"google_genai:{model_name}"
)


# --------------------------------------------------
# 4. Import Oracle Finance Tools
# --------------------------------------------------

from app.services.oracle_langchain_tools import (
    get_invoice,
    get_unpaid_invoices,
    get_vendor_details,
    get_invoice_payment_details,
    get_vendor_invoices,
    get_vendor_outstanding
)


# --------------------------------------------------
# 5. Register Tools
# --------------------------------------------------

# Load Oracle Finance tools through MCP
tools = get_oracle_mcp_tools()

# Bind MCP tools to Gemini
model_with_tools = model.bind_tools(tools)

# LangGraph tool execution node
tool_node = ToolNode(
    tools,
    handle_tool_errors=False
)


# --------------------------------------------------
# 6. System Prompt
# --------------------------------------------------

SYSTEM_PROMPT = """
You are an Oracle Finance AI Assistant.

You retrieve financial information from Oracle Database.

Available tools:

1. get_invoice
2. get_unpaid_invoices
3. get_vendor_details
4. get_invoice_payment_details
5. get_vendor_invoices
6. get_vendor_outstanding

Instructions:

- Use Oracle tools to retrieve financial information.
- Never invent invoice or vendor information.
- Use previous conversation messages to understand follow-up questions.
- Understand references such as "this vendor",
  "its invoices" and "that invoice" using conversation history.
- Ask for clarification if the required ID is unavailable.
- Present financial information clearly.
- Do not claim a database operation succeeded unless the tool confirms it.
"""


# --------------------------------------------------
# 7. Agent Node
# --------------------------------------------------

def call_model(state: OracleFinanceState):

    print("\n--- AGENT NODE ---")

    messages = [
        SystemMessage(content=SYSTEM_PROMPT)
    ] + state["messages"]

    response = model_with_tools.invoke(messages)

    tool_calls = getattr(response, "tool_calls", [])

    tool_names = [
        tool_call["name"]
        for tool_call in tool_calls
    ]

    print("Requested Tools:", tool_names)

    return {
        "messages": [response],

        "last_tool_name": ", ".join(tool_names),

        "last_error": ""
    }


# --------------------------------------------------
# 8. Tool Node
# --------------------------------------------------

tool_node = ToolNode(
    tools,
    handle_tool_errors=False
)


# --------------------------------------------------
# 9. Build LangGraph
# --------------------------------------------------

builder = StateGraph(OracleFinanceState)


# Register Nodes

builder.add_node(
    "agent",
    call_model,
    retry_policy=RetryPolicy(
        max_attempts=3
    )
)


builder.add_node(
    "tools",
    tool_node,
    retry_policy=RetryPolicy(
        max_attempts=3
    )
)


# --------------------------------------------------
# 10. Normal Edge
# --------------------------------------------------

builder.add_edge(
    START,
    "agent"
)


# --------------------------------------------------
# 11. Conditional Edge
# --------------------------------------------------

builder.add_conditional_edges(
    "agent",
    tools_condition
)


# --------------------------------------------------
# 12. Loop
# --------------------------------------------------

builder.add_edge(
    "tools",
    "agent"
)


# --------------------------------------------------
# 13. PostgreSQL Checkpointer
# --------------------------------------------------

DATABASE_URL = os.getenv("LANGGRAPH_DATABASE_URL")

if not DATABASE_URL:

    raise ValueError(
        "LANGGRAPH_DATABASE_URL is missing"
    )


connection_pool = ConnectionPool(
    conninfo=DATABASE_URL,
    min_size=1,
    max_size=5,
    kwargs={
        "autocommit": True,
        "prepare_threshold": 0
    }
)

connection_pool.open()


checkpointer = PostgresSaver(connection_pool)

checkpointer.setup()


# --------------------------------------------------
# 14. Compile Graph
# --------------------------------------------------

agent = builder.compile(
    checkpointer=checkpointer
)


# --------------------------------------------------
# 15. Main Agent Function
# --------------------------------------------------

def ask_oracle_finance_agent(
    question: str,
    thread_id: str
):

    config = {

        "configurable": {
            "thread_id": thread_id
        },

        "recursion_limit": 15

    }

    result = agent.invoke(

        {
            "messages": [
                HumanMessage(content=question)
            ]
        },

        config=config

    )

    final_message = result["messages"][-1]

    content = final_message.content

    # Extract text from Gemini response

    if isinstance(content, list):

        text_parts = []

        for item in content:

            if isinstance(item, dict) and item.get("type") == "text":

                text_parts.append(item["text"])

            elif isinstance(item, str):

                text_parts.append(item)

        return "\n".join(text_parts)

    return content

def stream_oracle_finance_agent(question: str, thread_id: str):
    """
    Stream Oracle Finance Agent responses and display diagnostic information.
    """

    config = {
        "configurable": {
            "thread_id": thread_id
        },
        "recursion_limit": 15
    }

    initial_state = {
        "messages": [
            HumanMessage(content=question)
        ]
    }

    print("\n========== GEMINI STREAM STARTED ==========\n")
    print(f"Question: {question}")
    print(f"Thread ID: {thread_id}")

    try:
        for message_chunk, metadata in agent.stream(
            initial_state,
            config=config,
            stream_mode="messages"
        ):

            # Identify which LangGraph node generated this chunk
            node_name = metadata.get("langgraph_node", "Unknown")

            print(f"\nNode: {node_name}")
            print(f"Message type: {type(message_chunk).__name__}")

            # Display text content from Gemini
            content = message_chunk.content

            if isinstance(content, str):
                if content:
                    print("Streamed text:", content, end="", flush=True)

            elif isinstance(content, list):
                for block in content:
                    if isinstance(block, str):
                        print(block, end="", flush=True)

                    elif isinstance(block, dict):
                        text_content = block.get("text")

                        if isinstance(text_content, str) and text_content:
                            print(text_content, end="", flush=True)

            # Display tool calls requested by Gemini
            tool_calls = getattr(message_chunk, "tool_calls", None)

            if tool_calls:
                print("\nRequested Tools:")

                for tool_call in tool_calls:
                    print(
                        f"Tool: {tool_call.get('name')}, "
                        f"Arguments: {tool_call.get('args')}"
                    )

            # Display streamed tool-call chunks, if available
            tool_call_chunks = getattr(
                message_chunk,
                "tool_call_chunks",
                None
            )

            if tool_call_chunks:
                print("\nTool Call Chunks:", tool_call_chunks)

    except Exception as e:
        print("\n========== STREAMING ERROR ==========")
        print(f"Error: {str(e)}")
        raise

    print("\n\n========== GEMINI STREAM COMPLETED ==========\n")
    
    
def stream_oracle_finance_agent_sse(
    question: str,
    thread_id: str
):
    """
    Stream Gemini's actual response through SSE.
    """

    config = {
        "configurable": {
            "thread_id": thread_id
        },
        "recursion_limit": 15
    }

    initial_state = {
        "messages": [
            HumanMessage(content=question)
        ]
    }

    try:

        for message_chunk, metadata in agent.stream(
            initial_state,
            config=config,
            stream_mode="messages"
        ):

            # Identify the executing LangGraph node
            node_name = metadata.get("langgraph_node")

            # Process only messages generated by the agent node
            if node_name != "agent":
                continue

            content = message_chunk.content

            text_content = ""

            # Case 1: Content is a string
            if isinstance(content, str):

                text_content = content

            # Case 2: Content is a list of blocks
            elif isinstance(content, list):

                for block in content:

                    if isinstance(block, str):

                        text_content += block

                    elif isinstance(block, dict):

                        block_text = block.get("text")

                        if isinstance(block_text, str):

                            text_content += block_text

            # Send actual Gemini text to frontend
            if text_content:

                event = {
                    "type": "token",
                    "content": text_content
                }

                yield f"data: {json.dumps(event)}\n\n"

        # Notify frontend that streaming is completed
        yield (
            f"data: {json.dumps({'type': 'done'})}\n\n"
        )

    except Exception as e:

        error_event = {
            "type": "error",
            "message": "Unable to generate the finance response."
        }

        yield f"data: {json.dumps(error_event)}\n\n"