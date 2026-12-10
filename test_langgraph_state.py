from langgraph.graph import StateGraph, START, END, MessagesState
from langchain_core.messages import HumanMessage, AIMessage


# Step 1: Define a node
def assistant_node(state: MessagesState):
    print("Current State:")
    for message in state["messages"]:
        print(message)
    return {
        "messages": [
            AIMessage(content="Hello! I am your Oracle Finance AI Assistant.")
        ]
    }

# Step 2: Create StateGraph
builder = StateGraph(MessagesState)

# Step 3: Register node
builder.add_node(
    "assistant",
    assistant_node
)


# Step 4: Define edges
builder.add_edge(
    START,
    "assistant"
)
builder.add_edge(
    "assistant",
    END
)

# Step 5: Compile graph
graph = builder.compile()

# Step 6: Execute graph
result = graph.invoke(
    {
        "messages": [
            HumanMessage(content="Hello, show me vendor 101 details")
        ]
    }
)

# Step 7: Print final state
print("\nFinal State:")
for message in result["messages"]:
    print(message)