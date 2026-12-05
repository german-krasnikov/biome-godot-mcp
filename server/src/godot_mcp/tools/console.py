"""Console logs and typed watermark parsing."""
import math
import time

_bridge = None
_mark_epoch: int = 0


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def get_console(count: int = 50) -> str:
    """Get the last N console log entries from Godot."""
    result = await _bridge.send("get_console", {"count": count})
    return result.get("data", "")


async def console_mark(label: str = "") -> str:
    """Create a console watermark. Returns mark_id. Pure Python — no TCP call."""
    global _mark_epoch
    _mark_epoch += 1
    ts = f"mark:{time.time()}:e{_mark_epoch}"
    return f"{ts}:{label}" if label else ts


def mark_timestamp(mark_id: str) -> float:
    try:
        part = mark_id.split(":")[1] if mark_id.startswith("mark:") else mark_id
        timestamp = float(part)
    except (AttributeError, IndexError, TypeError, ValueError) as error:
        raise ValueError("invalid mark_id") from error
    if not math.isfinite(timestamp):
        raise ValueError("invalid mark_id")
    return timestamp


async def get_console_since(mark_id: str, count: int = 500) -> str:
    """Get console entries after the watermark created by mark_console."""
    try:
        since = mark_timestamp(mark_id)
    except ValueError:
        return "err: invalid mark_id"
    result = await _bridge.send("get_console_since", {"since": since, "count": count})
    return result.get("data", "")


async def console_clear() -> str:
    """Clear the in-memory console log buffer."""
    result = await _bridge.send("console_clear", {})
    return result.get("data", "")


async def game_logs(count: int = 50) -> str:
    """Get in-game log entries from the Play Mode log buffer."""
    result = await _bridge.send("game_logs", {"count": count})
    return result.get("data", "")
