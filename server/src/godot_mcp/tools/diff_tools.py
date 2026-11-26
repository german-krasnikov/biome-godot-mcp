"""Pure-Python scene diff tool — text-based diff of two scene snapshots."""
import difflib


def register(bridge) -> None:
    pass  # no bridge needed — pure Python


async def scene_diff(before: str, after: str) -> str:
    """Compute a unified diff between two scene tree text snapshots."""
    before_lines = before.splitlines(keepends=True)
    after_lines = after.splitlines(keepends=True)
    diff = difflib.unified_diff(before_lines, after_lines, fromfile="before", tofile="after")
    result = "".join(diff)
    return result if result else "(no changes)"
