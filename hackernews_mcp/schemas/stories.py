from pydantic import BaseModel, ConfigDict

from ._base import ToolResult


class TopStoriesData(BaseModel):
    model_config = ConfigDict(extra="allow")

    ids: list[int]


class TopStoriesResult(ToolResult):
    data: TopStoriesData | None = None


class NewStoriesData(BaseModel):
    model_config = ConfigDict(extra="allow")

    ids: list[int]


class NewStoriesResult(ToolResult):
    data: NewStoriesData | None = None


class BestStoriesData(BaseModel):
    model_config = ConfigDict(extra="allow")

    ids: list[int]


class BestStoriesResult(ToolResult):
    data: BestStoriesData | None = None


class AskStoriesData(BaseModel):
    model_config = ConfigDict(extra="allow")

    ids: list[int]


class AskStoriesResult(ToolResult):
    data: AskStoriesData | None = None


class ShowStoriesData(BaseModel):
    model_config = ConfigDict(extra="allow")

    ids: list[int]


class ShowStoriesResult(ToolResult):
    data: ShowStoriesData | None = None


class JobStoriesData(BaseModel):
    model_config = ConfigDict(extra="allow")

    ids: list[int]


class JobStoriesResult(ToolResult):
    data: JobStoriesData | None = None
