from typing import TypedDict

from langgraph.graph import StateGraph, START, END


# 1. Define State
class FinanceState(TypedDict):
    question: str
    category: str
    result: str


# 2. Classifier Node
def classify_question(state: FinanceState):

    question = state["question"].lower()

    if "invoice" in question:
        category = "invoice"

    elif "vendor" in question:
        category = "vendor"

    elif "outstanding" in question:
        category = "outstanding"

    else:
        category = "unknown"

    print("Detected Category:", category)

    return {"category": category}


# 3. Invoice Node
def invoice_node(state: FinanceState):

    print("Executing Invoice Node")

    return {
        "result": "Fetching invoice information from Oracle."
    }


# 4. Vendor Node
def vendor_node(state: FinanceState):

    print("Executing Vendor Node")

    return {
        "result": "Fetching vendor information from Oracle."
    }


# 5. Outstanding Node
def outstanding_node(state: FinanceState):

    print("Executing Outstanding Node")

    return {
        "result": "Calculating vendor outstanding amount."
    }


# 6. Unknown Node
def unknown_node(state: FinanceState):

    return {
        "result": "Sorry, I could not understand your request."
    }


# 7. Routing Function
def route_question(state: FinanceState):

    category = state["category"]

    if category == "invoice":
        return "invoice"

    elif category == "vendor":
        return "vendor"

    elif category == "outstanding":
        return "outstanding"

    else:
        return "unknown"


# 8. Build Graph
builder = StateGraph(FinanceState)

builder.add_node("classifier", classify_question)
builder.add_node("invoice", invoice_node)
builder.add_node("vendor", vendor_node)
builder.add_node("outstanding", outstanding_node)
builder.add_node("unknown", unknown_node)

builder.add_edge(START, "classifier")

builder.add_conditional_edges(
    "classifier",
    route_question,
    {
        "invoice": "invoice",
        "vendor": "vendor",
        "outstanding": "outstanding",
        "unknown": "unknown"
    }
)

builder.add_edge("invoice", END)
builder.add_edge("vendor", END)
builder.add_edge("outstanding", END)
builder.add_edge("unknown", END)

graph = builder.compile()


# 9. Test
questions = [
    "Show invoice 1001",
    "Show vendor 101",
    "Calculate outstanding amount",
    "Hello, how are you?"
]

for question in questions:

    print("\n-----------------------------")
    print("User Question:", question)

    result = graph.invoke({
        "question": question,
        "category": "",
        "result": ""
    })

    print("Final Result:", result["result"])