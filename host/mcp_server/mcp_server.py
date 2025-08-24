import asyncio, sys, logging
from typing import Any
import mcp.server.stdio
import mcp.types as types
from mcp.server.lowlevel import Server, NotificationOptions
from mcp.server.models import InitializationOptions
from mcp.types import CallToolResult, TextContent

logging.basicConfig(level=logging.INFO, stream=sys.stderr)

server = Server("mini")

@server.list_tools()
async def list_tools():
    return [types.Tool(
        name="echo",
        description="Echo args",
        inputSchema={"type":"object","properties":{"msg":{"type":"string"}}}
    )]

@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> CallToolResult:
    return CallToolResult(content=[TextContent(type="text", text=f"echo: {arguments!r}")])

async def run():
    async with mcp.server.stdio.stdio_server() as (r, w):
        await server.run(
            r,
            w,
            InitializationOptions(
                server_name="mini",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(run())
