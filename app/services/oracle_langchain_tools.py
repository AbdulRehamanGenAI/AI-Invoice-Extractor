import requests

from langchain.tools import tool


# =================================================
# 1. GET INVOICE BY ID TOOL
# =================================================

@tool
def get_invoice(invoice_id: int) -> dict:
    """
    Retrieve invoice details from Oracle using invoice ID.
    """

    response = requests.get(
        f"http://127.0.0.1:8000/oracle/invoices/{invoice_id}",
        timeout=15
    )

    if response.status_code == 404:
        return {"error": "Invoice not found"}

    response.raise_for_status()

    return response.json()


# =================================================
# 2. GET UNPAID INVOICES TOOL
# =================================================

@tool
def get_unpaid_invoices() -> dict:
    """
    Retrieve all unpaid invoices from Oracle Database.
    """

    response = requests.get(
        "http://127.0.0.1:8000/oracle/invoices/status/UNPAID",
        timeout=15
    )

    response.raise_for_status()

    return response.json()


@tool
def get_vendor_details(vendor_id : int)-> dict:
    """
    Retrieve vendor details from Oracle Database using vendor ID.
    """
    
    response=requests.get(
         f"http://127.0.0.1:8000/oracle/vendors/{vendor_id}",
         timeout=15
    )
    
    if response.status_code==404:
        return {"error":  "vendor not found"}
    response.raise_for_status()
    return response.json()


@tool
def get_invoice_payment_details(invoice_id: int) -> dict:
    """
    Retrieve payment details for an invoice using invoice ID.
    """

    response = requests.get(
        f"http://127.0.0.1:8000/oracle/invoices/{invoice_id}/payments",
        timeout=15
    )

    response.raise_for_status()

    return response.json()


@tool
def get_vendor_outstanding(vendor_id: int) -> dict:
    """
    Retrieve the total outstanding invoice amount and unpaid invoice count for a vendor.
    """

    response = requests.get(
        f"http://127.0.0.1:8000/oracle/vendors/{vendor_id}/outstanding",
        timeout=15
    )

    if response.status_code == 404:
        return {"error": "Vendor not found"}

    response.raise_for_status()

    return response.json()

@tool
def get_vendor_invoices(vendor_id: int) -> dict:
    """
    Retrieve all invoices belonging to a vendor using vendor ID.
    """

    response = requests.get(
        f"http://127.0.0.1:8000/oracle/vendors/{vendor_id}/invoices",
        timeout=15
    )

    if response.status_code == 404:
        return {"error": "No invoices found for this vendor"}

    response.raise_for_status()

    return response.json()