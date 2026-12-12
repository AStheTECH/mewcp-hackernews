"""Search group: search, search_by_date, get_item_thread."""

import logging

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.search import (
    ItemThreadData,
    ItemThreadResult,
    SearchByDateData,
    SearchByDateResult,
    SearchData,
    SearchResult,
)
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("hackernews-mcp.tools.search")

_QUERY_DESC = (
    "Full-text query. Omit or leave empty to match everything. Advanced syntax is on: a quoted phrase "
    "such as `\"new york\"` narrows to exact phrase matches, and `-word` excludes a word."
)
_TAGS_DESC = (
    "Filter on a specific tag. Available tags: `story`, `comment`, `poll`, `pollopt`, `job`, `show_hn`, "
    "`ask_hn`, `front_page`, `author_<USERNAME>` (e.g. `author_pg`), `story_<ID>` (e.g. `story_8863`; "
    "matches that story and all its comments). Write `author_pg`, not `author_:pg` (the latter returns 0 hits). "
    "Tags are ANDed by default and can be ORed inside parentheses: `author_pg,(story,poll)` means "
    "`author=pg AND (type=story OR type=poll)`. An unknown tag returns zero hits, not an error."
)
_NUMERIC_DESC = (
    "Filter on a numerical condition using `<`, `<=`, `=`, `>` or `>=`. Available numerical fields: "
    "`created_at_i`, `points`, `num_comments`. Several conditions are comma-separated and ANDed, e.g. "
    "`created_at_i>X,created_at_i<Y` (X, Y in Unix seconds). Invalid syntax returns HTTP 400."
)
_PAGE_DESC = (
    "Page number, starting at 0. Negative values are rejected. A page past the last returns no hits. "
    "Only the first 1000 results of a query can be paged through."
)
_HPP_DESC = (
    "Number of results per page. Defaults to 20 when omitted. Values above 1000 are clamped to 1000. "
    "0 returns no hits; negative values are rejected."
)
_RESTRICT_DESC = (
    "Restrict which attribute is searched, e.g. `url` to match URLs only. "
    "An attribute that is not searchable returns HTTP 400."
)


def _search_params(query, tags, numeric_filters, page, hits_per_page, restrict_searchable_attributes):
    raw = {
        "query": query,
        "tags": tags,
        "numericFilters": numeric_filters,
        "page": page,
        "hitsPerPage": hits_per_page,
        "restrictSearchableAttributes": restrict_searchable_attributes,
    }
    return {k: v for k, v in raw.items() if v is not None}


def register_search_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="search_items",
        description=(
            "Searches Hacker News stories and comments by full text, sorted by relevance, then points, then number of comments. "
            "Returns hits plus pagination info (`page`, `nbPages`, `nbHits`); page through with `page` until `nbPages` is reached. "
            "Hits mix stories and comments and the fields present depend on the hit type; use tags=story or tags=comment to get one kind. "
            "Only the first 1000 results of a query are reachable, so narrow with `numeric_filters` on `created_at_i` windows to go further. "
            "A hit's `objectID` is the item id for get_item or get_item_thread. For newest-first results use search_by_date."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def search_items(
        query: str | None = Field(default=None, description=_QUERY_DESC),
        tags: str | None = Field(default=None, description=_TAGS_DESC),
        numeric_filters: str | None = Field(default=None, description=_NUMERIC_DESC),
        page: int | None = Field(default=None, description=_PAGE_DESC),
        hits_per_page: int | None = Field(default=None, description=_HPP_DESC),
        restrict_searchable_attributes: str | None = Field(default=None, description=_RESTRICT_DESC),
    ) -> SearchResult:
        tlog = ToolLogger(logger, "search_items")

        if page is not None and page < 0:
            return _err(SearchResult, tlog, "VALIDATION_ERROR", "page must be 0 or greater", 400)
        if hits_per_page is not None and hits_per_page < 0:
            return _err(SearchResult, tlog, "VALIDATION_ERROR", "hits_per_page must be 0 or greater", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/search",
                params=_search_params(query, tags, numeric_filters, page, hits_per_page, restrict_searchable_attributes),
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
                base="search",
            )
            if 200 <= status < 300:
                result = SearchResult(success=True, statusCode=status, data=SearchData(**data))
                tlog.success()
                return result
            return _upstream_err(SearchResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(SearchResult, tlog, exc)

    @mcp.tool(
        name="search_by_date",
        description=(
            "Searches Hacker News stories and comments by full text, sorted by date with the most recent first. "
            "Returns hits plus pagination info (`page`, `nbPages`, `nbHits`); page through with `page` until `nbPages` is reached. "
            "Hits mix stories and comments and the fields present depend on the hit type; use tags=story or tags=comment to get one kind. "
            "Only the first 1000 results of a query are reachable, so narrow with `numeric_filters` on `created_at_i` windows to go further. "
            "A hit's `objectID` is the item id for get_item or get_item_thread. For relevance ranking use search_items."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def search_by_date(
        query: str | None = Field(default=None, description=_QUERY_DESC),
        tags: str | None = Field(default=None, description=_TAGS_DESC),
        numeric_filters: str | None = Field(default=None, description=_NUMERIC_DESC),
        page: int | None = Field(default=None, description=_PAGE_DESC),
        hits_per_page: int | None = Field(default=None, description=_HPP_DESC),
        restrict_searchable_attributes: str | None = Field(default=None, description=_RESTRICT_DESC),
    ) -> SearchByDateResult:
        tlog = ToolLogger(logger, "search_by_date")

        if page is not None and page < 0:
            return _err(SearchByDateResult, tlog, "VALIDATION_ERROR", "page must be 0 or greater", 400)
        if hits_per_page is not None and hits_per_page < 0:
            return _err(SearchByDateResult, tlog, "VALIDATION_ERROR", "hits_per_page must be 0 or greater", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", "/search_by_date",
                params=_search_params(query, tags, numeric_filters, page, hits_per_page, restrict_searchable_attributes),
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
                base="search",
            )
            if 200 <= status < 300:
                result = SearchByDateResult(success=True, statusCode=status, data=SearchByDateData(**data))
                tlog.success()
                return result
            return _upstream_err(SearchByDateResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(SearchByDateResult, tlog, exc)

    @mcp.tool(
        name="get_item_thread",
        description=(
            "Returns one Hacker News item with its entire nested comment tree in a single call, instead of one get_item call per comment. "
            "The tree for a popular story can be very large. Returns 404 for an unknown or deleted id; "
            "ids from search hits (`objectID`) can be passed here."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_item_thread(
        id: int = Field(description="The item id (story, comment, poll, pollopt or job). Must be a non-negative integer."),
    ) -> ItemThreadResult:
        tlog = ToolLogger(logger, "get_item_thread")

        if isinstance(id, bool) or not isinstance(id, int) or id < 0:
            return _err(ItemThreadResult, tlog, "VALIDATION_ERROR", "id must be a non-negative integer", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", f"/items/{id}",
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
                base="search",
            )
            if 200 <= status < 300:
                result = ItemThreadResult(success=True, statusCode=status, data=ItemThreadData(**data))
                tlog.success()
                return result
            return _upstream_err(ItemThreadResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(ItemThreadResult, tlog, exc)
