from typing import TypedDict

from langgraph.graph import StateGraph, START, END


# 1. Define State
class FinanceState(TypedDict):

    vendor_id: int

    vendor_details: str

    vendor_invoices: str

    outstanding_amount: str

    final_result: str


# 2. Vendor Details Node
def get_vendor_details(state: FinanceState):

    print("Fetching vendor details...")

    # Simulating database operation

    return {
        "vendor_details": "Vendor: ABC Technologies"
    }


# 3. Vendor Invoices Node
def get_vendor_invoices(state: FinanceState):

    print("Fetching vendor invoices...")

    # Simulating database operation

    return {
        "vendor_invoices": "INV-1001: 25000, INV-1004: 35000"
    }


# 4. Outstanding Amount Node
def get_outstanding_amount(state: FinanceState):

    print("Calculating outstanding amount...")

    # Simulating database operation

    return {
        "outstanding_amount": "Outstanding: 35000"
    }


# 5. Combine Results
def combine_results(state: FinanceState):

    print("\nCombining all results...")

    result = f"""
    Vendor Details:
    {state['vendor_details']}

    Vendor Invoices:
    {state['vendor_invoices']}

    Outstanding Amount:
    {state['outstanding_amount']}
    """

    return {
        "final_result": result
    }


# 6. Build Graph
builder = StateGraph(FinanceState)


builder.add_node("vendor_details", get_vendor_details)

builder.add_node("vendor_invoices", get_vendor_invoices)

builder.add_node("outstanding_amount", get_outstanding_amount)

builder.add_node("combine_results", combine_results)


# 7. Fan-Out: Execute three nodes in parallel
builder.add_edge(START, "vendor_details")

builder.add_edge(START, "vendor_invoices")

builder.add_edge(START, "outstanding_amount")


# 8. Fan-In: Wait for all three nodes
builder.add_edge("vendor_details", "combine_results")

builder.add_edge("vendor_invoices", "combine_results")

builder.add_edge("outstanding_amount", "combine_results")


builder.add_edge("combine_results", END)


# 9. Compile Graph
graph = builder.compile()


# 10. Execute Graph
result = graph.invoke({

    "vendor_id": 101,

    "vendor_details": "",

    "vendor_invoices": "",

    "outstanding_amount": "",

    "final_result": ""

})


# 11. Display Result
print("\n========== FINAL RESULT ==========")

print(result["final_result"])