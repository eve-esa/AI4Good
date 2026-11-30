"""
My Server — MCP Server
======================
Brief description of what this server does.

Tools:
    my_tool — description of the tool

Usage:
    python server.py                              # stdio transport
    python server.py --transport http --port 8000  # HTTP transport

Requirements:
    pip install "mcp[cli]>=1.2.0" httpx python-dotenv
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

_SERVER_DIR = Path(__file__).resolve().parent
load_dotenv(_SERVER_DIR / ".env", override=False)

mcp = FastMCP("My Server", host="0.0.0.0", port=8000, stateless_http=True)


@mcp.tool()
async def my_tool(query: str, limit: int = 10) -> str:
    """Short description of what this tool does.

    Args:
        query: What to search for.
        limit: Maximum number of results to return.

    Returns:
        JSON string with the results.
    """
    results = {"query": query, "results": []}
    return json.dumps(results)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="My Server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "http"],
        default="http",
    )
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    if args.transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http")
