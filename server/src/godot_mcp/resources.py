"""MCP Resources: read-only data exposed to Claude."""
from collections import deque
from datetime import datetime

_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


class AuditLog:
    """Ring buffer tracking recent MCP tool calls."""

    def __init__(self, max_size: int = 200) -> None:
        self._buf: deque = deque(maxlen=max_size)

    def record(self, name: str, args_summary: str, status: str) -> None:
        ts = datetime.now().strftime("%H:%M:%S")
        self._buf.append(f"{ts} {name} {args_summary} → {status}")

    def count(self) -> int:
        return len(self._buf)

    def dump(self) -> str:
        return "\n".join(self._buf) if self._buf else "(empty)"


_audit_log = AuditLog()


async def scene_tree_resource() -> str:
    """Current scene tree as text (depth 5)."""
    if _bridge is None:
        return "error: bridge not registered"
    result = await _bridge.send("get_scene_tree", {"depth": 5})
    return result.get("data", "")


async def project_info_resource() -> str:
    """Project path and editor mode."""
    if _bridge is None:
        return "error: bridge not registered"
    result = await _bridge.send("get_project_path", {})
    return result.get("data", "")


async def audit_log_resource() -> str:
    """Last 200 MCP tool calls."""
    return _audit_log.dump()
