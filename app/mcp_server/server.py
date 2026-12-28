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

# MCP Resource 1: Oracle Invoice Schema
@mcp.resource("oracle://schema/invoices")
def invoice_schema() -> str:
    """Provide Oracle invoice table structure."""

    return """
    Table: SYSTEM.AP_INVOICES_ALL

    Columns:
    - INVOICE_ID
    - INVOICE_NUM
    - VENDOR_ID
    - INVOICE_AMOUNT
    - INVOICE_STATUS
    - INVOICE_DATE
    """


# MCP Resource 2: Oracle Vendor Schema
@mcp.resource("oracle://schema/vendors")
def vendor_schema() -> str:
    """Provide Oracle vendor table structure."""

    return """
    Table: SYSTEM.AP_SUPPLIERS

    Columns:
    - VENDOR_ID
    - VENDOR_NAME
    - EMAIL
    """

# MCP Prompt 1: Invoice Analysis
@mcp.prompt()
def invoice_analysis(invoice_id: int) -> str:
    """Generate instructions for analyzing an invoice."""

    return f"""
    Analyze Oracle invoice ID: {invoice_id}.

    Please:
    1. Retrieve the invoice details.
    2. Identify the vendor.
    3. Check the invoice amount and status.
    4. Check payment information.
    5. Explain the invoice's financial position.

    Use the available Oracle Finance MCP tools.
    Do not assume an invoice is paid based only on APPROVED status.
    """


# MCP Prompt 2: Vendor Financial Summary
@mcp.prompt()
def vendor_financial_summary(vendor_id: int) -> str:
    """Generate instructions for analyzing vendor financial information."""

    return f"""
    Generate a financial summary for vendor ID: {vendor_id}.

    Please:
    1. Retrieve vendor information.
    2. Retrieve all vendor invoices.
    3. Calculate the total unpaid invoice amount.
    4. Identify the number of unpaid invoices.
    5. Retrieve outstanding balance information.
    6. Present a clear financial summary.

    Use the available Oracle Finance MCP tools.
    Base your answer on retrieved database information.
    """

if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8001
    )