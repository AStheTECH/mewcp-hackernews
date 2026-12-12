from pydantic import BaseModel, ConfigDict, Field

from ._base import ToolResult


class ItemData(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: int
    deleted: bool | None = None
    type: str | None = Field(default=None, description='One of "job", "story", "comment", "poll" or "pollopt".')
    by: str | None = Field(default=None, description="Username of the item's author.")
    time: int | None = Field(default=None, description="Creation date, in Unix time.")
    text: str | None = Field(default=None, description="The comment, story or poll text. HTML.")
    dead: bool | None = None
    parent: int | None = Field(default=None, description="The comment's parent: another comment or the relevant story.")
    poll: int | None = Field(default=None, description="The pollopt's associated poll.")
    kids: list[int] | None = Field(default=None, description="Ids of the item's comments, in ranked display order.")
    url: str | None = None
    score: int | None = Field(default=None, description="The story's score, or the votes for a pollopt.")
    title: str | None = Field(default=None, description="Title of the story, poll or job. HTML.")
    parts: list[int] | None = Field(default=None, description="Related pollopt ids, in display order.")
    descendants: int | None = Field(default=None, description="Total comment count, on stories and polls.")


class ItemResult(ToolResult):
    data: ItemData | None = None


class MaxItemIdData(BaseModel):
    model_config = ConfigDict(extra="allow")

    max_id: int


class MaxItemIdResult(ToolResult):
    data: MaxItemIdData | None = None


class UpdatesData(BaseModel):
    model_config = ConfigDict(extra="allow")

    items: list[int]
    profiles: list[str]


class UpdatesResult(ToolResult):
    data: UpdatesData | None = None
