import os
import json

from typing import TypedDict, List, Optional

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate

from langgraph.graph import StateGraph, START, END
from concurrent.futures import ThreadPoolExecutor, as_completed
from app.services.oracle_mcp_client import get_oracle_mcp_tools


# Load environment variables
load_dotenv(override=True)


# Initialize Gemini
llm = init_chat_model(
    model=os.getenv("GEMINI_MODEL"),
    model_provider="google_genai",
    api_key=os.getenv("GEMINI_API_KEY")
)


# Define individual task structure
class PlanTask(BaseModel):

    task_id: int = Field(
        description="Unique task number"
    )

    description: str = Field(
        description="Description of the task"
    )

    tool_name: Optional[str] = Field(
        default=None,
        description="MCP tool required for this task, if applicable"
    )

    depends_on: List[int] = Field(
        default_factory=list,
        description="Task IDs that must complete before this task"
    )


# Define complete execution plan
class ExecutionPlan(BaseModel):

    tasks: List[PlanTask] = Field(
        description="Ordered list of tasks required to complete the request"
    )


# Available Oracle Finance MCP tools
AVAILABLE_TOOLS = [
    "get_invoice",
    "get_unpaid_invoices",
    "get_vendor_details",
    "get_invoice_payment_details",
    "get_vendor_outstanding",
    "get_vendor_invoices"
]

MCP_TOOL_MAPPING = {
    "get_invoice": "mcp_get_invoice",
    "get_unpaid_invoices": "mcp_get_unpaid_invoices",
    "get_vendor_details": "mcp_get_vendor_details",
    "get_invoice_payment_details": "mcp_get_invoice_payment_details",
    "get_vendor_outstanding": "mcp_get_vendor_outstanding",
    "get_vendor_invoices": "mcp_get_vendor_invoices"
}

# Define LangGraph state
class PlannerState(TypedDict):

    question: str

    plan: dict


# Create structured output parser
structured_llm = llm.with_structured_output(ExecutionPlan)


# Planning Node
def planning_node(state: PlannerState):

    question = state["question"]

    prompt = f"""
    You are an expert Oracle EBS Finance AI Agent.

    Your responsibility is to break complex finance requests
    into smaller, logical and executable tasks.

    User Request:
    {question}

    Available Oracle Finance MCP Tools:

    {AVAILABLE_TOOLS}

    Instructions:

    1. Understand the user's request.
    2. Divide it into smaller tasks.
    3. Identify the appropriate MCP tool for database operations.
    4. Do not invent MCP tool names.
    5. Use tool_name = null for tasks that do not require database access.
    6. Identify task dependencies using task IDs.
    7. Keep tasks in a logical execution order.
    8. Include analysis and final response tasks where necessary.
    9. Do not execute any MCP tools.
    10. Do not invent financial information.

    Generate a structured execution plan.
    """

    response = structured_llm.invoke(prompt)

    plan = response.model_dump()

    return {
        "plan": plan
    }


# Build LangGraph workflow
builder = StateGraph(PlannerState)

builder.add_node(
    "planning",
    planning_node
)

builder.add_edge(
    START,
    "planning"
)

builder.add_edge(
    "planning",
    END
)


# Compile graph
planner = builder.compile()


# Public function
def create_finance_plan(question: str):

    result = planner.invoke({
        "question": question,
        "plan": {}
    })

    return result["plan"]


def execute_task(task, tools, question):

    tool_name = task["tool_name"]

    if not tool_name:
        return {
            "task_id": task["task_id"],
            "result": "No MCP tool required"
        }

    if tool_name not in MCP_TOOL_MAPPING:
        raise ValueError(f"Unsupported MCP tool: {tool_name}")

    wrapper_name = MCP_TOOL_MAPPING[tool_name]

    tool = tools.get(wrapper_name)

    if tool is None:
        raise ValueError(f"MCP tool not found: {wrapper_name}")

    # Extract vendor ID from the user question
    import re

    match = re.search(r"vendor\s+(\d+)", question, re.IGNORECASE)

    vendor_id = int(match.group(1)) if match else None

    arguments = {}

    if tool_name in ["get_vendor_details", "get_vendor_invoices",
                     "get_vendor_outstanding"]:

        if vendor_id is None:
            raise ValueError("Vendor ID is required")

        arguments = {"vendor_id": vendor_id}

    result = tool.invoke(arguments)

    return {
        "task_id": task["task_id"],
        "tool_name": tool_name,
        "result": result
    }
    
    
def execute_plan(plan, question):

    # Get existing Oracle Finance MCP tools
    available_tools = get_oracle_mcp_tools()

    tools = {
        tool.name: tool
        for tool in available_tools
    }

    tasks = plan["tasks"]

    completed_tasks = {}

    pending_tasks = tasks.copy()

    while pending_tasks:

        ready_tasks = []

        for task in pending_tasks:

            dependencies = task["depends_on"]

            if all(dep in completed_tasks for dep in dependencies):

                ready_tasks.append(task)

        if not ready_tasks:
            raise ValueError(
                "Invalid task dependencies or circular dependency detected"
            )

        # Execute independent tasks in parallel
        with ThreadPoolExecutor(max_workers=3) as executor:

            futures = {
                executor.submit(
                    execute_task,
                    task,
                    tools,
                    question
                ): task
                for task in ready_tasks
            }

            for future in as_completed(futures):

                task = futures[future]

                result = future.result()

                completed_tasks[task["task_id"]] = result

        # Remove completed tasks
        ready_ids = {
            task["task_id"]
            for task in ready_tasks
        }

        pending_tasks = [
            task for task in pending_tasks
            if task["task_id"] not in ready_ids
        ]

    return completed_tasks