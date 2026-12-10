from langgraph.graph import StateGraph, START, MessagesState
from langgraph.checkpoint.memory import InMemorySaver

from langchain_core.messages import HumanMessage, AIMessage


# STEP 1: Define Assistant Node

def assistant_node(state: MessagesState):

    messages = state["messages"]

    print("\nPrevious Conversation:")

    for message in messages:
        print(message.content)

    return {
        "messages": [
            AIMessage(
                content="I received your message successfully."
            )
        ]
    }


# STEP 2: Create StateGraph

builder = StateGraph(MessagesState)


# STEP 3: Register Node

builder.add_node(
    "assistant",
    assistant_node
)


# STEP 4: Define Edges

builder.add_edge(
    START,
    "assistant"
)


# STEP 5: Create Checkpointer

memory = InMemorySaver()


# STEP 6: Compile Graph with Checkpointer

graph = builder.compile(
    checkpointer=memory
)


# STEP 7: Define Conversation ID

config = {
    "configurable": {
        "thread_id": "finance-session-001"
    }
}


# STEP 8: First Conversation

print("\n========== FIRST REQUEST ==========")

result1 = graph.invoke(
    {
        "messages": [
            HumanMessage(
                content="Show vendor 101 details"
            )
        ]
    },
    config=config
)


# STEP 9: Second Conversation

print("\n========== SECOND REQUEST ==========")

result2 = graph.invoke(
    {
        "messages": [
            HumanMessage(
                content="Show all invoices for this vendor"
            )
        ]
    },
    config=config
)


# STEP 10: Inspect Saved State

print("\n========== SAVED STATE ==========")

saved_state = graph.get_state(config)

for message in saved_state.values["messages"]:
    print(message.content)