"""MewCP Hacker News tool registration."""

from fastmcp import FastMCP

from .items import register_items_tools
from .search import register_search_tools
from .stories import register_stories_tools
from .users import register_users_tools


def register_tools(mcp: FastMCP) -> None:
    register_items_tools(mcp)
    register_users_tools(mcp)
    register_stories_tools(mcp)
    register_search_tools(mcp)
