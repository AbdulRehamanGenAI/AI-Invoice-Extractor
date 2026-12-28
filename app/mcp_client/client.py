import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def main():

    url = "http://127.0.0.1:8001/mcp"

    async with streamable_http_client(url) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("\nConnected to MCP Server using Streamable HTTP")

            # Discover MCP Prompts
            prompts = await session.list_prompts()

            print("\nAvailable MCP Prompts:")

            for prompt in prompts.prompts:
                print(prompt.name, "-", prompt.description)

            # Get Invoice Analysis Prompt
            result = await session.get_prompt(
                "invoice_analysis",
                arguments={"invoice_id": "1001"}
            )

            print("\nInvoice Analysis Prompt:")

            for message in result.messages:
                print(message.content.text)

            # Get Vendor Financial Summary Prompt
            result = await session.get_prompt(
                "vendor_financial_summary",
                arguments={"vendor_id": "101"}
            )

            print("\nVendor Financial Summary Prompt:")

            for message in result.messages:
                print(message.content.text)

            # Discover MCP Resources
            resources = await session.list_resources()

            print("\nAvailable MCP Resources:")

            for resource in resources.resources:
                print(resource.name, resource.uri)

            # Read Invoice Schema
            result = await session.read_resource(
                "oracle://schema/invoices"
            )

            print("\nInvoice Schema:")

            for content in result.contents:
                print(content.text)

            # Read Vendor Schema
            result = await session.read_resource(
                "oracle://schema/vendors"
            )

            print("\nVendor Schema:")

            for content in result.contents:
                print(content.text)

            # Discover MCP Tools
            tools = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in tools.tools:
                print(tool.name)

            # Test all six MCP Tools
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


if __name__ == "__main__":
    asyncio.run(main())