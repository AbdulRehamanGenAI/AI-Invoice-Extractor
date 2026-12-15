from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from app.services.oracle_invoice_service import get_invoice_by_id, get_vendor_by_id

class InvoiceValidationState(TypedDict):

    invoice_id: int

    invoice_details: dict

    validation_status: str

    validation_message: str
    
    
class VendorVerificationState(TypedDict):

    vendor_id: int

    vendor_details: dict

    vendor_status: str

    vendor_message: str
    
    
class FinanceParentState(TypedDict):

    invoice_id: int

    vendor_id: int

    invoice_details: dict

    validation_status: str

    validation_message: str

    vendor_details: dict

    vendor_status: str

    vendor_message: str

    final_response: dict
    
    
def fetch_invoice_node(state: InvoiceValidationState):

    print("\n--- FETCH INVOICE NODE ---")

    invoice_id = state["invoice_id"]

    invoice = get_invoice_by_id(invoice_id)

    if not invoice:
        raise ValueError("Invoice not found")

    print("Invoice fetched successfully")

    return {
        "invoice_details": invoice
    }
    
    
def validate_invoice_node(state: InvoiceValidationState):

    print("\n--- VALIDATE INVOICE NODE ---")

    invoice = state["invoice_details"]

    amount = float(invoice["invoice_amount"])

    status = invoice["invoice_status"].upper()

    if amount <= 0:

        return {
            "validation_status": "INVALID",
            "validation_message": "Invoice amount must be greater than zero"
        }

    if status not in ["APPROVED", "UNPAID", "PAID"]:

        return {
            "validation_status": "INVALID",
            "validation_message": "Unsupported invoice status"
        }

    return {
        "validation_status": "VALID",
        "validation_message": "Invoice validation completed successfully"
    }
    
invoice_builder = StateGraph(InvoiceValidationState)

invoice_builder.add_node(
    "fetch_invoice",
    fetch_invoice_node
)

invoice_builder.add_node(
    "validate_invoice",
    validate_invoice_node
)

invoice_builder.add_edge(
    START,
    "fetch_invoice"
)

invoice_builder.add_edge(
    "fetch_invoice",
    "validate_invoice"
)

invoice_builder.add_edge(
    "validate_invoice",
    END
)

invoice_validation_graph = invoice_builder.compile()

def fetch_vendor_node(state: VendorVerificationState):

    print("\n--- FETCH VENDOR NODE ---")

    vendor_id = state["vendor_id"]

    vendor = get_vendor_by_id(vendor_id)

    if not vendor:
        raise ValueError("Vendor not found")

    return {
        "vendor_details": vendor
    }
    
def validate_vendor_node(state: VendorVerificationState):

    print("\n--- VALIDATE VENDOR NODE ---")

    vendor = state["vendor_details"]

    vendor_name = vendor.get("vendor_name")

    if not vendor_name:

        return {
            "vendor_status": "INVALID",
            "vendor_message": "Vendor name is missing"
        }

    return {
        "vendor_status": "VALID",
        "vendor_message": "Vendor verification completed successfully"
    }
    
vendor_builder = StateGraph(VendorVerificationState)

vendor_builder.add_node(
    "fetch_vendor",
    fetch_vendor_node
)

vendor_builder.add_node(
    "validate_vendor",
    validate_vendor_node
)

vendor_builder.add_edge(
    START,
    "fetch_vendor"
)

vendor_builder.add_edge(
    "fetch_vendor",
    "validate_vendor"
)

vendor_builder.add_edge(
    "validate_vendor",
    END
)

vendor_verification_graph = vendor_builder.compile()


def combine_finance_results(state: FinanceParentState):

    print("\n--- COMBINE FINANCE RESULTS ---")

    response = {

        "invoice_id": state["invoice_id"],

        "vendor_id": state["vendor_id"],

        "invoice_number": state["invoice_details"]["invoice_num"],

        "invoice_amount": state["invoice_details"]["invoice_amount"],

        "invoice_status": state["invoice_details"]["invoice_status"],

        "invoice_validation": state["validation_status"],

        "vendor_name": state["vendor_details"]["vendor_name"],

        "vendor_validation": state["vendor_status"]

    }

    return {
        "final_response": response
    }
    
parent_builder = StateGraph(FinanceParentState)

# Add child graphs as parent nodes

parent_builder.add_node(
    "invoice_validation",
    invoice_validation_graph
)

parent_builder.add_node(
    "vendor_verification",
    vendor_verification_graph
)

# Add final result node

parent_builder.add_node(
    "combine_results",
    combine_finance_results
)

# Define execution flow

parent_builder.add_edge(
    START,
    "invoice_validation"
)

parent_builder.add_edge(
    "invoice_validation",
    "vendor_verification"
)

parent_builder.add_edge(
    "vendor_verification",
    "combine_results"
)

parent_builder.add_edge(
    "combine_results",
    END
)

# Compile parent graph

finance_parent_graph = parent_builder.compile()


def validate_invoice_with_subgraphs(invoice_id: int, vendor_id: int):

    initial_state = {

        "invoice_id": invoice_id,

        "vendor_id": vendor_id,

        "invoice_details": {},

        "validation_status": "",

        "validation_message": "",

        "vendor_details": {},

        "vendor_status": "",

        "vendor_message": "",

        "final_response": {}

    }

    result = finance_parent_graph.invoke(initial_state)

    return result["final_response"]


def stream_invoice_validation(invoice_id: int, vendor_id: int):

    initial_state = {
        "invoice_id": invoice_id,
        "vendor_id": vendor_id,
        "invoice_details": {},
        "validation_status": "",
        "validation_message": "",
        "vendor_details": {},
        "vendor_status": "",
        "vendor_message": "",
        "final_response": {}
    }

    print("\n========== STREAMING STARTED ==========\n")

    for namespace, updates in finance_parent_graph.stream(
        initial_state,
        stream_mode="updates",
        subgraphs=True
    ):

        print("Node execution update:")
        print("Namespace:", namespace)
        print("Updates:", updates)
        print("--------------------------------------")

    print("\n========== STREAMING COMPLETED ==========\n")
    
    
def stream_invoice_validation_values(invoice_id: int, vendor_id: int):

    initial_state = {
        "invoice_id": invoice_id,
        "vendor_id": vendor_id,
        "invoice_details": {},
        "validation_status": "",
        "validation_message": "",
        "vendor_details": {},
        "vendor_status": "",
        "vendor_message": "",
        "final_response": {}
    }

    print("\n========== VALUES STREAMING STARTED ==========\n")

    for state in finance_parent_graph.stream(
        initial_state,
        stream_mode="values"
    ):

        print("\nCOMPLETE GRAPH STATE:")
        print(state)

        print("--------------------------------------")

    print("\n========== VALUES STREAMING COMPLETED ==========\n")