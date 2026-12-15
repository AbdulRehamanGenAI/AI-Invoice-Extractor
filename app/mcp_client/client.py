import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    # Configure MCP server
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_server.server"]
    )

    # Connect to MCP server
    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            # Initialize connection
            await session.initialize()

            print("\nMCP Server Connected Successfully")

            # Discover available tools
            tools = await session.list_tools()

            print("\nAvailable MCP Tools:")

            for tool in tools.tools:
                print(f"Tool: {tool.name}")
                print(f"Description: {tool.description}")

            # Execute Oracle invoice tool
            result = await session.call_tool(
                "get_invoice",
                arguments={
                    "invoice_id": 1001
                }
            )

            print("\nInvoice Details:")

            for content in result.content:
                if hasattr(content, "text"):
                    print(content.text)


if __name__ == "__main__":
    asyncio.run(main())