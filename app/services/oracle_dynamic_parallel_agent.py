from typing import TypedDict, Annotated
import operator
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from langgraph.types import Send, RetryPolicy
from app.services.oracle_langchain_tools import get_vendor_invoices

# -------------------------------------------------
# 1. Define Graph State
# -------------------------------------------------
class FinanceState(TypedDict):

    vendor_id: int
    invoices: list

    # Collect successful and failed invoice results
    invoice_results: Annotated[list, operator.add]

    # Collect processing errors
    processing_errors: Annotated[list, operator.add]

    final_summary: dict

# -------------------------------------------------
# 2. Define Individual Invoice State
# -------------------------------------------------
class InvoiceTaskState(TypedDict):
    invoice: dict

# -------------------------------------------------
# 3. Fetch Vendor Invoices
# -------------------------------------------------
def fetch_invoices(state: FinanceState):

    print("\n--- FETCH INVOICES NODE ---")

    response = get_vendor_invoices.invoke({
        "vendor_id": state["vendor_id"]
    })

    # Handle list or dictionary response
    if isinstance(response, list):
        invoices = response

    elif isinstance(response, dict):
        invoices = response.get("invoices", [])

    else:
        raise TypeError(
            f"Unexpected response type: {type(response).__name__}"
        )

    print(f"Total invoices found: {len(invoices)}")

    return {
        "invoices": invoices
    }
# -------------------------------------------------
# 4. Dynamic Fan-Out using Send
# -------------------------------------------------
def dispatch_invoices(state: FinanceState):
    print("\n--- DYNAMIC FAN-OUT ---")
    return [
        Send(
            "process_invoice",
            {
                "invoice": invoice
            }
        )
        for invoice in state["invoices"]
    ]
    
    
# TEMPORARY RETRY TESTING MECHANISM

# retry_attempts = {}

# def simulate_temporary_failure(invoice_id: int):
#
#     retry_attempts[invoice_id] = retry_attempts.get(invoice_id, 0) + 1
#
#     attempt = retry_attempts[invoice_id]
#
#     print(f"Invoice {invoice_id} - Attempt {attempt}")
#
#     # Simulate failure on the first two attempts
#     if attempt <= 2:
#         raise ConnectionError("Temporary database connection failure")
#
#     print(f"Invoice {invoice_id} - Processing successful")
# -------------------------------------------------
# 5. Process Individual Invoice
# -------------------------------------------------
def process_invoice(state: InvoiceTaskState):

    invoice = state["invoice"]

    invoice_id = invoice["invoice_id"]
    invoice_num = invoice.get("invoice_num", "UNKNOWN")

    print(f"\nProcessing invoice: {invoice_num}")

    try:

        # Simulate a temporary database failure
       # simulate_temporary_failure(invoice_id)

        amount = float(invoice["invoice_amount"])

        if amount <= 0:
            raise ValueError("Invoice amount must be greater than zero")

        status = invoice["invoice_status"].upper()

        if status == "UNPAID":
            validation_status = "PENDING_PAYMENT"
        else:
            validation_status = "VALID"

        result = {
            "invoice_id": invoice_id,
            "invoice_num": invoice_num,
            "amount": amount,
            "original_status": status,
            "validation_status": validation_status
        }

        return {
            "invoice_results": [result],
            "processing_errors": []
        }

    except (ValueError, KeyError) as error:

        print(f"Invoice validation failed: {invoice_num}")
        print(f"Error: {error}")

        error_result = {
            "invoice_id": invoice_id,
            "invoice_num": invoice_num,
            "validation_status": "ERROR",
            "error_message": str(error)
        }

        return {
            "invoice_results": [error_result],
            "processing_errors": [
                {
                    "invoice_num": invoice_num,
                    "error_message": str(error)
                }
            ]
        }
# -------------------------------------------------
# 6. Aggregate Results
# -------------------------------------------------
def aggregate_results(state: FinanceState):

    print("\n--- AGGREGATE RESULTS NODE ---")

    results = state["invoice_results"]

    errors = state["processing_errors"]

    total_invoices = len(results)

    valid_invoices = sum(
        1 for item in results
        if item["validation_status"] == "VALID"
    )

    pending_invoices = sum(
        1 for item in results
        if item["validation_status"] == "PENDING_PAYMENT"
    )

    invalid_invoices = sum(
        1 for item in results
        if item["validation_status"] == "INVALID"
    )

    failed_invoices = sum(
        1 for item in results
        if item["validation_status"] == "ERROR"
    )

    summary = {

        "vendor_id": state["vendor_id"],

        "total_invoices": total_invoices,

        "valid_invoices": valid_invoices,

        "pending_invoices": pending_invoices,

        "invalid_invoices": invalid_invoices,

        "failed_invoices": failed_invoices,

        "invoice_results": results,

        "processing_errors": errors
    }

    return {
        "final_summary": summary
    }
# -------------------------------------------------
# 7. Build LangGraph
# -------------------------------------------------
builder = StateGraph(FinanceState)
builder.add_node("fetch_invoices", fetch_invoices)

builder.add_node(
    "process_invoice",
    process_invoice,
    retry_policy=RetryPolicy(
        max_attempts=3,
        retry_on=(ConnectionError, TimeoutError),
        initial_interval=1.0,
        backoff_factor=2.0
    )
)
builder.add_node("aggregate_results", aggregate_results)
builder.add_edge(START, "fetch_invoices")
builder.add_conditional_edges(
    "fetch_invoices",
    dispatch_invoices,
    ["process_invoice"]
)
builder.add_edge(
    "process_invoice",
    "aggregate_results"
)
builder.add_edge("aggregate_results", END)
parallel_graph = builder.compile()

# -------------------------------------------------
# 8. Main Function
# -------------------------------------------------
def process_vendor_invoices_parallel(vendor_id: int):

    initial_state = {

        "vendor_id": vendor_id,

        "invoices": [],

        "invoice_results": [],

        "processing_errors": [],

        "final_summary": {}
    }

    result = parallel_graph.invoke(initial_state)

    return result["final_summary"]