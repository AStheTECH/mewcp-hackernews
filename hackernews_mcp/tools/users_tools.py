"""Users group: get_user"""

import logging
from urllib.parse import quote

from fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import Field

from .. import service
from ..config import CONNECT_TIMEOUT, READ_TIMEOUT
from ..logging_utils import ToolLogger
from ..schemas.users import UserData, UserResult
from ._helpers import _err, _handle_request_exc, _upstream_err

logger = logging.getLogger("hackernews-mcp.tools.users")


def register_users_tools(mcp: FastMCP) -> None:

    @mcp.tool(
        name="get_user",
        description=(
            "Returns a public Hacker News user profile by case-sensitive username: id, created time (Unix), "
            "karma, about text (HTML) and submitted item ids, which can be a long list and are fetched with "
            "get_item. Only users with public activity (comments or story submissions) are available, and "
            "about and submitted may be absent."
        ),
        annotations=ToolAnnotations(readOnlyHint=True, destructiveHint=False, openWorldHint=True),
    )
    def get_user(
        id: str = Field(description="The user's unique username. Case-sensitive: `jl` finds the profile, `JL` does not."),
    ) -> UserResult:
        tlog = ToolLogger(logger, "get_user")

        if not id or not id.strip():
            return _err(UserResult, tlog, "VALIDATION_ERROR", "id must be a non-empty username", 400)

        try:
            data, status, retry_after = service.api_request(
                "GET", f"/user/{quote(id, safe='')}.json",
                timeout=(CONNECT_TIMEOUT, READ_TIMEOUT),
            )
            if 200 <= status < 300:
                if data is None:
                    return _err(
                        UserResult, tlog, "VALIDATION_ERROR",
                        f"User '{id}' not found. Usernames are case-sensitive, and only users with public activity are available.",
                        404,
                    )
                tlog.success()
                return UserResult(success=True, statusCode=status, data=UserData(**data))
            return _upstream_err(UserResult, tlog, status, data, retry_after)
        except Exception as exc:
            return _handle_request_exc(UserResult, tlog, exc)
