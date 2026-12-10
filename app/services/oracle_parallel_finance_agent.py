from typing import TypedDict, Annotated
import operator

from langgraph.graph import StateGraph, START, END
from langgraph.types import RetryPolicy

from app.services.oracle_langchain_tools import (
    get_vendor_details,
    get_vendor_invoices,
    get_vendor_outstanding
)


# --------------------------------------------------
# 1. Define Parallel Finance State
# --------------------------------------------------

class ParallelFinanceState(TypedDict):

    vendor_id: int
    vendor_details: dict
    vendor_invoices: dict
    outstanding_amount: dict

    execution_results: Annotated[list, operator.add]

    final_response: str


# --------------------------------------------------
# 2. Vendor Details Node
# --------------------------------------------------

def fetch_vendor_details(state: ParallelFinanceState):

    print("\n--- VENDOR DETAILS NODE ---")

    result = get_vendor_details.invoke({
        "vendor_id": state["vendor_id"]
    })

    return {
        "vendor_details": result,
        "execution_results": [
            {
                "tool": "get_vendor_details",
                "status": "completed"
            }
        ]
    }


# --------------------------------------------------
# 3. Vendor Invoices Node
# --------------------------------------------------

def fetch_vendor_invoices(state: ParallelFinanceState):

    print("\n--- VENDOR INVOICES NODE ---")

    result = get_vendor_invoices.invoke({
        "vendor_id": state["vendor_id"]
    })

    return {
        "vendor_invoices": result,
        "execution_results": [
            {
                "tool": "get_vendor_invoices",
                "status": "completed"
            }
        ]
    }


# --------------------------------------------------
# 4. Outstanding Amount Node
# --------------------------------------------------

def fetch_outstanding_amount(state: ParallelFinanceState):

    print("\n--- OUTSTANDING AMOUNT NODE ---")

    result = get_vendor_outstanding.invoke({
        "vendor_id": state["vendor_id"]
    })

    return {
        "outstanding_amount": result,
        "execution_results": [
            {
                "tool": "get_vendor_outstanding",
                "status": "completed"
            }
        ]
    }


# --------------------------------------------------
# 5. Combine Results Node
# --------------------------------------------------
# def combine_results(state: ParallelFinanceState):

#     print("\n--- COMBINE RESULTS NODE ---")

#     vendor = state["vendor_details"]
#     invoices = state["vendor_invoices"]
#     outstanding = state["outstanding_amount"]

#     response = {
#         "vendor_details": vendor,
#         "vendor_invoices": invoices,
#         "outstanding_amount": outstanding
#     }

#     return {
#         "final_response": str(response)
#     }

import json

def combine_results(state):
    response = {
        "vendor_details": state["vendor_details"],
        "vendor_invoices": state["vendor_invoices"],
        "outstanding_amount": state["outstanding_amount"]
    }

    return {
        "final_response": json.dumps(response, indent=4)
    }
# --------------------------------------------------
# 6. Build StateGraph
# --------------------------------------------------

builder = StateGraph(ParallelFinanceState)


# --------------------------------------------------
# 7. Register Nodes
# --------------------------------------------------

builder.add_node(
    "vendor_details",
    fetch_vendor_details,
    retry_policy=RetryPolicy(max_attempts=3)
)

builder.add_node(
    "vendor_invoices",
    fetch_vendor_invoices,
    retry_policy=RetryPolicy(max_attempts=3)
)

builder.add_node(
    "outstanding_amount",
    fetch_outstanding_amount,
    retry_policy=RetryPolicy(max_attempts=3)
)

builder.add_node(
    "combine_results",
    combine_results
)


# --------------------------------------------------
# 8. Fan-Out
# --------------------------------------------------

builder.add_edge(START, "vendor_details")
builder.add_edge(START, "vendor_invoices")
builder.add_edge(START, "outstanding_amount")


# --------------------------------------------------
# 9. Fan-In
# --------------------------------------------------

builder.add_edge(
    [
        "vendor_details",
        "vendor_invoices",
        "outstanding_amount"
    ],
    "combine_results"
)


# --------------------------------------------------
# 10. Final Edge
# --------------------------------------------------

builder.add_edge("combine_results", END)


# --------------------------------------------------
# 11. Compile Graph
# --------------------------------------------------

parallel_agent = builder.compile()


# --------------------------------------------------
# 12. Main Execution Function
# --------------------------------------------------

def get_vendor_finance_overview(vendor_id: int):

    initial_state = {
        "vendor_id": vendor_id,
        "vendor_details": {},
        "vendor_invoices": {},
        "outstanding_amount": {},
        "execution_results": [],
        "final_response": ""
    }

    result = parallel_agent.invoke(initial_state)

    return result