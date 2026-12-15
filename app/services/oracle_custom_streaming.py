from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.config import get_stream_writer

from app.services.oracle_langchain_tools import (
    get_vendor_details,
    get_vendor_invoices,
    get_vendor_outstanding
)


# --------------------------------
# 1. Define Graph State
# --------------------------------

class FinanceStreamingState(TypedDict, total=False):

    vendor_id: int

    vendor_details: dict
    vendor_invoices: list
    outstanding_summary: dict

    final_response: dict


# --------------------------------
# 2. Vendor Details Node
# --------------------------------

def fetch_vendor_details_node(state: FinanceStreamingState):

    writer = get_stream_writer()

    writer({
        "status": "processing",
        "message": "Fetching vendor details..."
    })

    vendor_details = get_vendor_details.invoke({
        "vendor_id": state["vendor_id"]
    })

    writer({
        "status": "completed",
        "message": "Vendor details retrieved successfully."
    })

    return {
        "vendor_details": vendor_details
    }


# --------------------------------
# 3. Vendor Invoices Node
# --------------------------------

def fetch_vendor_invoices_node(state: FinanceStreamingState):

    writer = get_stream_writer()

    writer({
        "status": "processing",
        "message": "Fetching vendor invoices..."
    })

    invoices = get_vendor_invoices.invoke({
        "vendor_id": state["vendor_id"]
    })

    writer({
        "status": "completed",
        "message": f"Retrieved {len(invoices)} invoices."
    })

    return {
        "vendor_invoices": invoices
    }


# --------------------------------
# 4. Outstanding Amount Node
# --------------------------------

def fetch_outstanding_node(state: FinanceStreamingState):

    writer = get_stream_writer()

    writer({
        "status": "processing",
        "message": "Calculating outstanding amount..."
    })

    outstanding = get_vendor_outstanding.invoke({
        "vendor_id": state["vendor_id"]
    })

    writer({
        "status": "completed",
        "message": "Outstanding amount calculated successfully."
    })

    return {
        "outstanding_summary": outstanding
    }


# --------------------------------
# 5. Combine Results
# --------------------------------

def combine_results_node(state: FinanceStreamingState):

    writer = get_stream_writer()

    writer({
        "status": "processing",
        "message": "Preparing final finance summary..."
    })

    final_response = {
        "vendor_details": state["vendor_details"],
        "vendor_invoices": state["vendor_invoices"],
        "outstanding_summary": state["outstanding_summary"]
    }

    writer({
        "status": "completed",
        "message": "Finance analysis completed successfully."
    })

    return {
        "final_response": final_response
    }


# --------------------------------
# 6. Build Graph
# --------------------------------

builder = StateGraph(FinanceStreamingState)

builder.add_node(
    "fetch_vendor_details",
    fetch_vendor_details_node
)

builder.add_node(
    "fetch_vendor_invoices",
    fetch_vendor_invoices_node
)

builder.add_node(
    "fetch_outstanding",
    fetch_outstanding_node
)

builder.add_node(
    "combine_results",
    combine_results_node
)


builder.add_edge(START, "fetch_vendor_details")

builder.add_edge(
    "fetch_vendor_details",
    "fetch_vendor_invoices"
)

builder.add_edge(
    "fetch_vendor_invoices",
    "fetch_outstanding"
)

builder.add_edge(
    "fetch_outstanding",
    "combine_results"
)

builder.add_edge("combine_results", END)


# --------------------------------
# 7. Compile Graph
# --------------------------------

custom_streaming_graph = builder.compile()


# --------------------------------
# 8. Execute Custom Streaming
# --------------------------------

import json

def stream_vendor_finance_summary(vendor_id: int):

    initial_state = {
        "vendor_id": vendor_id
    }

    for event in custom_streaming_graph.stream(
        initial_state,
        stream_mode="custom"
    ):

        yield f"data: {json.dumps(event)}\n\n"

    yield "data: {\"status\": \"finished\"}\n\n"