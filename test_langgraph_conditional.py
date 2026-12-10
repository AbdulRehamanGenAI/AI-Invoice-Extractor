from typing import TypedDict

from langgraph.graph import StateGraph, START, END


# 1. Define State
class InvoiceState(TypedDict):

    invoice_id: int

    invoice_status: str

    result: str


# 2. Get Invoice Node
def get_invoice(state: InvoiceState):

    print("\nFetching invoice from Oracle...")

    return {
        "invoice_id": state["invoice_id"],
        "invoice_status": state["invoice_status"]
    }


# 3. Check Invoice Status Node
def check_invoice_status(state: InvoiceState):

    print("\nChecking invoice status...")

    print("Invoice Status:", state["invoice_status"])

    return {}


# 4. Approved Node
def approved_node(state: InvoiceState):

    print("\nInvoice is already approved.")

    return {
        "result": "Generate approved invoice report."
    }


# 5. Unpaid Node
def unpaid_node(state: InvoiceState):

    print("\nInvoice is unpaid.")

    return {
        "result": "Invoice requires payment processing."
    }


# 6. Rejected Node
def rejected_node(state: InvoiceState):

    print("\nInvoice has been rejected.")

    return {
        "result": "Generate invoice rejection report."
    }


# 7. Unknown Node
def unknown_node(state: InvoiceState):

    print("\nUnknown invoice status.")

    return {
        "result": "Please verify invoice status."
    }


# 8. Routing Function
def route_invoice(state: InvoiceState):

    status = state["invoice_status"].upper()

    if status == "APPROVED":

        return "approved"

    elif status == "UNPAID":

        return "unpaid"

    elif status == "REJECTED":

        return "rejected"

    else:

        return "unknown"


# 9. Build Graph
builder = StateGraph(InvoiceState)


builder.add_node("get_invoice", get_invoice)

builder.add_node("check_invoice_status", check_invoice_status)

builder.add_node("approved", approved_node)

builder.add_node("unpaid", unpaid_node)

builder.add_node("rejected", rejected_node)

builder.add_node("unknown", unknown_node)


# 10. Normal Edges
builder.add_edge(START, "get_invoice")

builder.add_edge("get_invoice", "check_invoice_status")


# 11. Conditional Edges
builder.add_conditional_edges(

    "check_invoice_status",

    route_invoice,

    {
        "approved": "approved",

        "unpaid": "unpaid",

        "rejected": "rejected",

        "unknown": "unknown"
    }

)


# 12. Connect Final Nodes
builder.add_edge("approved", END)

builder.add_edge("unpaid", END)

builder.add_edge("rejected", END)

builder.add_edge("unknown", END)


# 13. Compile Graph
graph = builder.compile()


# 14. Test Workflow
test_cases = [

    (1001, "APPROVED"),

    (1002, "UNPAID"),

    (1003, "REJECTED"),

    (1004, "CANCELLED")

]


for invoice_id, status in test_cases:

    print("\n===================================")

    print("Invoice ID:", invoice_id)

    result = graph.invoke({

        "invoice_id": invoice_id,

        "invoice_status": status,

        "result": ""

    })

    print("\nFINAL RESULT:")

    print(result["result"])