"""Godot Playtest DSL tool — run declarative test scripts against the editor scene."""
from pathlib import Path

_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def run_playtest(
    script: str = None,
    path: str = None,
    timeout: float = 30,
    abort_on_fail: bool = True,  # semantic-True: fail-fast is the expected agent behavior
) -> str:
    """Run a Playtest DSL script against the current Godot scene."""
    if script is None and path is None:
        return "error: provide script or path"
    if path is not None and not path.endswith(".playtest"):
        return "error: path must end with .playtest"
    text = script if script is not None else Path(path).read_text(encoding="utf-8")
    args = {"script": text, "timeout": timeout, "abort_on_fail": abort_on_fail}
    result = await _bridge.send("run_playtest", args)
    return result.get("data", "")
