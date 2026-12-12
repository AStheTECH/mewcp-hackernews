"""Upstream API client for MewCP Hacker News MCP Server."""

import logging
from typing import Any

import requests

from .config import CONNECT_TIMEOUT, HN_API_BASE, HN_SEARCH_API_BASE, READ_TIMEOUT

logger = logging.getLogger("hackernews-mcp.service")

_BASES = {"default": HN_API_BASE, "search": HN_SEARCH_API_BASE}


def api_request(
    method: str,
    endpoint: str,
    body: dict[str, Any] | None = None,
    params: dict[str, Any] | None = None,
    timeout: tuple[int, int] | None = None,
    base: str = "default",
) -> tuple[Any, int, int | None]:
    if base not in _BASES:
        raise ValueError(f"Unknown API base: {base}")
    if timeout is None:
        timeout = (CONNECT_TIMEOUT, READ_TIMEOUT)
    url = f"{_BASES[base]}{endpoint}"
    resp = requests.request(method=method, url=url, json=body, params=params, timeout=timeout)
    try:
        data = resp.json()  # Firebase returns JSON null (None) for unknown ids
    except Exception:
        data = {"error": resp.text or "Empty response body"}
    return data, resp.status_code, None
