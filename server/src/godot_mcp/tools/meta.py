"""Meta tools: effort slider (set_effort, get_effort)."""
from ._generated_effort_levels import ALWAYS_VISIBLE as _ALWAYS_VISIBLE
from ._generated_effort_levels import EFFORT_LEVELS  # noqa: F401

_current_effort: int = 5


def get_current_effort() -> int:
    return _current_effort


def is_tool_visible(tool_name: str) -> bool:
    if tool_name in _ALWAYS_VISIBLE:
        return True
    allowed = EFFORT_LEVELS.get(_current_effort)
    if allowed is None:
        return True
    return tool_name in allowed


async def set_effort(level: int) -> str:
    """Set effort level 1-5. Lower = fewer tools visible."""
    global _current_effort
    _current_effort = max(1, min(5, level))
    allowed = EFFORT_LEVELS.get(_current_effort)
    count = len(allowed) if allowed else "all"
    return f"ok effort={_current_effort} tools={count}"


async def get_effort() -> str:
    """Get the current effort level."""
    allowed = EFFORT_LEVELS.get(_current_effort)
    count = len(allowed) if allowed else "all"
    return f"effort={_current_effort} tools={count}"
