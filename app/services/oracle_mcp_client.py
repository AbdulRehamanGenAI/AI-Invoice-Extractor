import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from langchain_core.tools import tool


MCP_SERVER_URL = "http://127.0.0.1:8001/mcp"


async def call_mcp_tool(tool_name: str, arguments: dict):

    async with streamable_http_client(MCP_SERVER_URL) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments=arguments
            )

            if result.is_error:
                raise RuntimeError(
                    f"MCP tool failed: {tool_name}"
                )

            return "\n".join(
                content.text
                for content in result.content
                if hasattr(content, "text")
            )


@tool
def mcp_get_invoice(invoice_id: int) -> str:
    """Retrieve invoice details using invoice ID."""

    return asyncio.run(
        call_mcp_tool("get_invoice", {"invoice_id": invoice_id})
    )


@tool
def mcp_get_unpaid_invoices() -> str:
    """Retrieve all unpaid invoices."""

    return asyncio.run(
        call_mcp_tool("get_unpaid_invoices", {})
    )


@tool
def mcp_get_vendor_details(vendor_id: int) -> str:
    """Retrieve vendor details using vendor ID."""

    return asyncio.run(
        call_mcp_tool("get_vendor_details", {"vendor_id": vendor_id})
    )


@tool
def mcp_get_invoice_payment_details(invoice_id: int) -> str:
    """Retrieve payment details for an invoice."""

    return asyncio.run(
        call_mcp_tool(
            "get_invoice_payment_details",
            {"invoice_id": invoice_id}
        )
    )


@tool
def mcp_get_vendor_outstanding(vendor_id: int) -> str:
    """Retrieve vendor outstanding balance."""

    return asyncio.run(
        call_mcp_tool(
            "get_vendor_outstanding",
            {"vendor_id": vendor_id}
        )
    )


@tool
def mcp_get_vendor_invoices(vendor_id: int) -> str:
    """Retrieve all invoices belonging to a vendor."""

    return asyncio.run(
        call_mcp_tool("get_vendor_invoices", {"vendor_id": vendor_id})
    )


def get_oracle_mcp_tools():

    return [
        mcp_get_invoice,
        mcp_get_unpaid_invoices,
        mcp_get_vendor_details,
        mcp_get_invoice_payment_details,
        mcp_get_vendor_outstanding,
        mcp_get_vendor_invoices
    ]