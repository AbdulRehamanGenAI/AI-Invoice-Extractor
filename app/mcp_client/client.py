import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_server.server"]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Discover tools
            tools = await session.list_tools()
            test_cases = [
            ("get_invoice", {"invoice_id": 1001}),
            ("get_unpaid_invoices", {}),
            ("get_vendor_details", {"vendor_id": 101}),
            ("get_invoice_payment_details", {"invoice_id": 1003}),
            ("get_vendor_outstanding", {"vendor_id": 101}),
            ("get_vendor_invoices", {"vendor_id": 101})
        ]

            for tool_name, arguments in test_cases:

                print(f"\n{'=' * 50}")
                print(f"Testing: {tool_name}")
                print("=" * 50)

                result = await session.call_tool(
                    tool_name,
                    arguments=arguments
                )

                print("Is Error:", result.is_error)

                for content in result.content:
                    if hasattr(content, "text"):
                        print(content.text)
                print("\nAvailable MCP Tools:")

            for tool in tools.tools:
                print(tool.name)

            # Test invoice tool
            result = await session.call_tool(
                "get_invoice",
                arguments={"invoice_id": 1001}
            )

            print("\nInvoice Details:")

            for content in result.content:
                if hasattr(content, "text"):
                    print(content.text)


if __name__ == "__main__":
    asyncio.run(main())