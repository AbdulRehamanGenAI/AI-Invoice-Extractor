from mcp.server.mcpserver import MCPServer

from app.services.oracle_invoice_service import get_invoice_by_id


# Initialize MCP Server
mcp = MCPServer("AI-Invoice-Extractor")


# Create an MCP Tool
@mcp.tool()
def get_invoice(invoice_id: int) -> dict:
    """
    Retrieve invoice details from Oracle Database
    using the invoice ID.
    """

    try:
        invoice = get_invoice_by_id(invoice_id)

        if not invoice:
            return {
                "success": False,
                "message": "Invoice not found"
            }

        return {
            "success": True,
            "invoice": invoice
        }

    except Exception:
        return {
            "success": False,
            "message": "Unable to retrieve invoice details"
        }


# Start MCP Server
if __name__ == "__main__":
    mcp.run(transport="stdio")