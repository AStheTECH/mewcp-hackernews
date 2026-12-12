"""Items group: get_item, get_max_item_id, get_updates."""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..logging_utils import ToolLogger
from ..schemas.items import (
    ItemData,
    ItemResult,
    MaxItemIdData,
    MaxItemIdResult,
    UpdatesData,
    UpdatesResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("hackernews-mcp.tools.items")


def register_items_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="get_item",
        description=(
            "Returns one Hacker News item by id (story, comment, job, Ask HN, poll or pollopt). "
            "Fields vary by item type, and deleted or dead items keep only a few of them. "
            "`kids` are comment ids to fetch with get_item, and `by` is a username for get_user. "
            "An unknown id returns a 404 error. "
            "To get a story's whole comment tree in one call, use get_item_thread instead."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_item(
        id: int = Field(description="The item's unique id, as in `/v0/item/<id>.json`. Must be a non-negative integer."),
    ) -> ItemResult:
        tlog = ToolLogger(logger, "get_item")

        if id < 0:
            return _err(ItemResult, tlog, "VALIDATION_ERROR", "id must be a non-negative integer", 400)

        try:
            data, status, retry_after = service.api_request("GET", f"/item/{id}.json")
            if not 200 <= status < 300:
                return _upstream_err(ItemResult, tlog, status, data, retry_after)
            if data is None:
                return _err(ItemResult, tlog, "VALIDATION_ERROR", f"No item with id {id}", 404)
            if not isinstance(data, dict):
                return _err(ItemResult, tlog, "UPSTREAM_ERROR", "Unexpected response shape", 502)
            tlog.success()
            return ItemResult(success=True, statusCode=status, data=ItemData(**data))
        except Exception as exc:
            return _handle_request_exc(ItemResult, tlog, exc)

    @mcp.tool(
        name="get_max_item_id",
        description=(
            "Returns the current largest Hacker News item id as `max_id`. "
            "Walk backward from it with get_item to discover items."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_max_item_id() -> MaxItemIdResult:
        tlog = ToolLogger(logger, "get_max_item_id")

        try:
            data, status, retry_after = service.api_request("GET", "/maxitem.json")
            if not 200 <= status < 300:
                return _upstream_err(MaxItemIdResult, tlog, status, data, retry_after)
            if not isinstance(data, int) or isinstance(data, bool):
                return _err(MaxItemIdResult, tlog, "UPSTREAM_ERROR", "Unexpected response shape", 502)
            tlog.success()
            return MaxItemIdResult(success=True, statusCode=status, data=MaxItemIdData(max_id=data))
        except Exception as exc:
            return _handle_request_exc(MaxItemIdResult, tlog, exc)

    @mcp.tool(
        name="get_updates",
        description=(
            "Returns the ids of recently changed items (`items`, for get_item) "
            "and the usernames of recently changed profiles (`profiles`, for get_user)."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_updates() -> UpdatesResult:
        tlog = ToolLogger(logger, "get_updates")

        try:
            data, status, retry_after = service.api_request("GET", "/updates.json")
            if not 200 <= status < 300:
                return _upstream_err(UpdatesResult, tlog, status, data, retry_after)
            if not isinstance(data, dict):
                return _err(UpdatesResult, tlog, "UPSTREAM_ERROR", "Unexpected response shape", 502)
            tlog.success()
            return UpdatesResult(
                success=True,
                statusCode=status,
                data=UpdatesData(
                    items=data.get("items") or [],
                    profiles=data.get("profiles") or [],
                ),
            )
        except Exception as exc:
            return _handle_request_exc(UpdatesResult, tlog, exc)
