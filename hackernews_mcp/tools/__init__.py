"""MewCP Hacker News tool registration."""

from fastmcp import FastMCP

from .items_tools import register_items_tools
from .search_tools import register_search_tools
from .stories_tools import register_stories_tools
from .users_tools import register_users_tools


def register_tools(mcp: FastMCP) -> None:
    register_items_tools(mcp)
    register_users_tools(mcp)
    register_stories_tools(mcp)
    register_search_tools(mcp)
