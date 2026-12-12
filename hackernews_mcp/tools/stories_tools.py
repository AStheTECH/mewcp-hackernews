"""Stories group: list_top_stories, list_new_stories, list_best_stories, list_ask_stories, list_show_stories, list_job_stories."""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations

from .. import service
from ..logging_utils import ToolLogger
from ..schemas.stories import (
    AskStoriesData,
    AskStoriesResult,
    BestStoriesData,
    BestStoriesResult,
    JobStoriesData,
    JobStoriesResult,
    NewStoriesData,
    NewStoriesResult,
    ShowStoriesData,
    ShowStoriesResult,
    TopStoriesData,
    TopStoriesResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("hackernews-mcp.tools.stories")

_READ_ONLY = ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True)


def _fetch_ids(endpoint, tlog, result_class, data_class):
    try:
        data, status, retry_after = service.api_request("GET", endpoint)
        if 200 <= status < 300:
            if not isinstance(data, list):
                return _err(
                    result_class, tlog, "UPSTREAM_ERROR",
                    "Upstream response was not a list of ids", 502,
                )
            tlog.success()
            return result_class(success=True, statusCode=status, data=data_class(ids=data))
        return _upstream_err(result_class, tlog, status, data, retry_after)
    except Exception as exc:
        return _handle_request_exc(result_class, tlog, exc)


def register_stories_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="list_top_stories",
        description=(
            "Returns up to 500 top story ids in the order the Hacker News front page ranks them; "
            "the list also contains jobs. Returns ids only in one response with no pagination, "
            "so fetch each with get_item for details."
        ),
        annotations=_READ_ONLY,
    )
    def list_top_stories() -> TopStoriesResult:
        tlog = ToolLogger(logger, "list_top_stories")
        return _fetch_ids("/topstories.json", tlog, TopStoriesResult, TopStoriesData)

    @mcp.tool(
        name="list_new_stories",
        description=(
            "Returns up to 500 of the newest story ids. "
            "Returns ids only in one response with no pagination, so fetch each with get_item for details."
        ),
        annotations=_READ_ONLY,
    )
    def list_new_stories() -> NewStoriesResult:
        tlog = ToolLogger(logger, "list_new_stories")
        return _fetch_ids("/newstories.json", tlog, NewStoriesResult, NewStoriesData)

    @mcp.tool(
        name="list_best_stories",
        description=(
            "Returns the ids of the best stories; the provider states no maximum count. "
            "Returns ids only in one response with no pagination, so fetch each with get_item for details."
        ),
        annotations=_READ_ONLY,
    )
    def list_best_stories() -> BestStoriesResult:
        tlog = ToolLogger(logger, "list_best_stories")
        return _fetch_ids("/beststories.json", tlog, BestStoriesResult, BestStoriesData)

    @mcp.tool(
        name="list_ask_stories",
        description=(
            "Returns up to 200 of the latest Ask HN story ids; the list can be shorter. "
            "Returns ids only in one response with no pagination, so fetch each with get_item for details."
        ),
        annotations=_READ_ONLY,
    )
    def list_ask_stories() -> AskStoriesResult:
        tlog = ToolLogger(logger, "list_ask_stories")
        return _fetch_ids("/askstories.json", tlog, AskStoriesResult, AskStoriesData)

    @mcp.tool(
        name="list_show_stories",
        description=(
            "Returns up to 200 of the latest Show HN story ids; the list can be shorter. "
            "Returns ids only in one response with no pagination, so fetch each with get_item for details."
        ),
        annotations=_READ_ONLY,
    )
    def list_show_stories() -> ShowStoriesResult:
        tlog = ToolLogger(logger, "list_show_stories")
        return _fetch_ids("/showstories.json", tlog, ShowStoriesResult, ShowStoriesData)

    @mcp.tool(
        name="list_job_stories",
        description=(
            "Returns up to 200 of the latest job story ids; the list can be shorter. "
            "Returns ids only in one response with no pagination, so fetch each with get_item for details."
        ),
        annotations=_READ_ONLY,
    )
    def list_job_stories() -> JobStoriesResult:
        tlog = ToolLogger(logger, "list_job_stories")
        return _fetch_ids("/jobstories.json", tlog, JobStoriesResult, JobStoriesData)
