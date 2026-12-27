from mcp.server.mcpserver import MCPServer

from app.services.oracle_invoice_service import (
    get_invoice_by_id,
    get_invoices_by_status,
    get_vendor_by_id,
    get_invoice_payment,
    get_vendor_outstanding_summary,
    fetch_vendor_invoices
)

from app.core.logger import logger


mcp = MCPServer("AI-Invoice-Extractor")


# 1. Get Invoice
@mcp.tool()
def get_invoice(invoice_id: int) -> dict:
    """Retrieve invoice details using invoice ID."""

    invoice = get_invoice_by_id(invoice_id)

    return {
        "success": bool(invoice),
        "data": invoice
    }


# 2. Get Unpaid Invoices
@mcp.tool()
def get_unpaid_invoices() -> dict:
    """Retrieve all unpaid invoices."""

    invoices = get_invoices_by_status("UNPAID")

    return {
        "success": True,
        "data": invoices
    }


# 3. Get Vendor Details
@mcp.tool()
def get_vendor_details(vendor_id: int) -> dict:
    """Retrieve vendor details using vendor ID."""

    vendor = get_vendor_by_id(vendor_id)

    return {
        "success": bool(vendor),
        "data": vendor
    }


# 4. Get Invoice Payment Details
@mcp.tool()
def get_invoice_payment_details(invoice_id: int) -> dict:
    """Retrieve payment details for an invoice."""

    payment = get_invoice_payment(invoice_id)

    return {
        "success": True,
        "data": payment
    }


# 5. Get Vendor Outstanding
@mcp.tool()
def get_vendor_outstanding(vendor_id: int) -> dict:
    """Retrieve vendor outstanding balance."""

    summary = get_vendor_outstanding_summary(vendor_id)

    return {
        "success": True,
        "data": summary
    }


# 6. Get Vendor Invoices
@mcp.tool()
def get_vendor_invoices(vendor_id: int) -> dict:
    """Retrieve all invoices belonging to a vendor."""

    invoices = fetch_vendor_invoices(vendor_id)

    return {
        "success": True,
        "data": invoices
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")