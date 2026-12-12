from pydantic import BaseModel, ConfigDict

from ._base import ToolResult


class UserData(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str
    created: int | None = None
    karma: int | None = None
    about: str | None = None
    submitted: list[int] | None = None


class UserResult(ToolResult):
    data: UserData | None = None
