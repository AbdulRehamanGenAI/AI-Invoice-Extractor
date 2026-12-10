import os
from typing import TypedDict

from dotenv import load_dotenv

from psycopg_pool import ConnectionPool

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.types import interrupt, Command


# --------------------------------------------------
# 1. Load environment variables
# --------------------------------------------------

load_dotenv(override=True)

DATABASE_URL = os.getenv("LANGGRAPH_DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("LANGGRAPH_DATABASE_URL is missing")


# --------------------------------------------------
# 2. Create PostgreSQL connection pool
# --------------------------------------------------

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


# --------------------------------------------------
# 3. Define LangGraph State
# --------------------------------------------------

class InvoiceApprovalState(TypedDict):

    invoice_id: int

    vendor_name: str

    invoice_amount: float

    invoice_status: str

    approval_decision: str

    final_status: str


# --------------------------------------------------
# 4. Validate invoice
# --------------------------------------------------

def validate_invoice(state: InvoiceApprovalState):

    print("\nValidating invoice...")

    invoice_id = state["invoice_id"]

    invoice_amount = state["invoice_amount"]

    invoice_status = state["invoice_status"]

    if invoice_amount <= 0:

        raise ValueError("Invoice amount must be greater than zero")

    if invoice_status.upper() != "UNPAID":

        raise ValueError("Only unpaid invoices can be approved")

    print(f"Invoice ID: {invoice_id}")

    print(f"Invoice Amount: {invoice_amount}")

    print("Invoice validation successful")

    return {}


# --------------------------------------------------
# 5. Request human approval
# --------------------------------------------------

def request_human_approval(state: InvoiceApprovalState):

    print("\nWaiting for finance manager approval...")

    approval_response = interrupt({

        "message": "Human approval required",

        "invoice_id": state["invoice_id"],

        "vendor_name": state["vendor_name"],

        "invoice_amount": state["invoice_amount"],

        "current_status": state["invoice_status"],

        "approval_required": True

    })

    return {

        "approval_decision": approval_response["decision"]

    }


# --------------------------------------------------
# 6. Process approval decision
# --------------------------------------------------

def process_approval(state: InvoiceApprovalState):

    decision = state["approval_decision"]

    if decision == "approved":

        print("\nInvoice approved by finance manager")

        return {

            "final_status": "APPROVED"

        }

    elif decision == "rejected":

        print("\nInvoice rejected by finance manager")

        return {

            "final_status": "REJECTED"

        }

    else:

        raise ValueError("Invalid approval decision")


# --------------------------------------------------
# 7. Build LangGraph
# --------------------------------------------------

builder = StateGraph(InvoiceApprovalState)


builder.add_node(
    "validate_invoice",
    validate_invoice
)

builder.add_node(
    "request_human_approval",
    request_human_approval
)

builder.add_node(
    "process_approval",
    process_approval
)


# Workflow connections

builder.add_edge(
    START,
    "validate_invoice"
)

builder.add_edge(
    "validate_invoice",
    "request_human_approval"
)

builder.add_edge(
    "request_human_approval",
    "process_approval"
)

builder.add_edge(
    "process_approval",
    END
)


# --------------------------------------------------
# 8. Configure PostgreSQL Checkpointer
# --------------------------------------------------

checkpointer = PostgresSaver(connection_pool)

checkpointer.setup()


# Compile graph

approval_graph = builder.compile(
    checkpointer=checkpointer
)


# --------------------------------------------------
# 9. Start invoice approval workflow
# --------------------------------------------------

def start_invoice_approval(

    invoice_id: int,

    vendor_name: str,

    invoice_amount: float,

    invoice_status: str,

    thread_id: str

):

    config = {

        "configurable": {

            "thread_id": thread_id

        }

    }

    result = approval_graph.invoke(

        {

            "invoice_id": invoice_id,

            "vendor_name": vendor_name,

            "invoice_amount": invoice_amount,

            "invoice_status": invoice_status,

            "approval_decision": "PENDING",

            "final_status": "PENDING"

        },

        config=config

    )

    return result


# --------------------------------------------------
# 10. Resume workflow after human decision
# --------------------------------------------------

def submit_approval_decision(

    thread_id: str,

    decision: str

):

    decision = decision.lower()

    if decision not in ["approved", "rejected"]:

        raise ValueError(
            "Decision must be approved or rejected"
        )

    config = {

        "configurable": {

            "thread_id": thread_id

        }

    }

    # Check whether workflow is waiting for approval

    current_state = approval_graph.get_state(config)

    if not current_state.tasks:

        raise ValueError("No pending approval workflow found")

    if not current_state.tasks[0].interrupts:

        raise ValueError("Workflow is not waiting for approval")

    # Resume workflow

    result = approval_graph.invoke(

        Command(

            resume={

                "decision": decision

            }

        ),

        config=config

    )

    return result


# --------------------------------------------------
# 11. Inspect workflow state
# --------------------------------------------------

def get_approval_state(thread_id: str):

    config = {

        "configurable": {

            "thread_id": thread_id

        }

    }

    state = approval_graph.get_state(config)

    return {

        "thread_id": thread_id,

        "current_state": state.values,

        "next_node": state.next,

        "pending_interrupts": [

            interrupt_value.value

            for task in state.tasks

            for interrupt_value in task.interrupts

        ]

    }