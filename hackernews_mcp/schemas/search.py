from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ._base import ToolResult


class Hit(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True, serialize_by_alias=True)

    objectID: str = Field(description="The item id, as a string. Pass to get_item or get_item_thread.")
    author: str
    created_at: str
    created_at_i: int
    updated_at: str
    title: str | None = None
    url: str | None = None
    points: int | None = None
    num_comments: int | None = None
    story_text: str | None = None
    comment_text: str | None = None
    story_id: int | None = None
    story_title: str | None = None
    story_url: str | None = None
    parent_id: int | None = None
    children: list[int] | None = None
    job_text: str | None = None
    parts: list[int] | None = None
    tags: list[str] = Field(alias="_tags", description="Tags on the hit, e.g. `story`, `comment`, `author_pg`, `story_8863`.")
    highlight_result: dict[str, Any] | None = Field(default=None, alias="_highlightResult")


class _SearchPageData(BaseModel):
    model_config = ConfigDict(extra="allow")

    hits: list[Hit]
    page: int = Field(description="Current page number (starts at 0). Pass `page + 1` for the next page.")
    nbHits: int = Field(description="Total number of matching results. Can exceed the 1000 reachable by paging.")
    nbPages: int = Field(description="Total pages, capped so at most 1000 results are reachable. Stop paging at `nbPages - 1`.")
    hitsPerPage: int
    processingTimeMS: int
    query: str
    params: str
    exhaustiveNbHits: bool | None = None
    exhaustiveTypo: bool | None = None
    exhaustive: dict[str, Any] | None = None
    processingTimingsMS: dict[str, Any] | None = None
    serverTimeMS: int | None = None


class SearchData(_SearchPageData):
    pass


class SearchResult(ToolResult):
    data: SearchData | None = None


class SearchByDateData(_SearchPageData):
    pass


class SearchByDateResult(ToolResult):
    data: SearchByDateData | None = None


class ThreadNode(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: int
    created_at: str
    created_at_i: int
    author: str | None = None
    title: str | None = None
    url: str | None = None
    text: str | None = None
    points: int | None = None
    parent_id: int | None = None
    story_id: int | None = None
    type: str = Field(description="Item type: `story`, `comment`, `poll`, `pollopt` or `job`.")
    options: list[int] = Field(default_factory=list, description="Ids of a poll's options; empty for everything else.")
    children: list["ThreadNode"] = Field(default_factory=list, description="Child comments, each with the same fields and its own `children`.")


ThreadNode.model_rebuild()


class ItemThreadData(ThreadNode):
    pass


class ItemThreadResult(ToolResult):
    data: ItemThreadData | None = None
