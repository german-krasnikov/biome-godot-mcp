"""GodotConsoleAdapter — IConsoleLog backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import IConsoleLog
except ImportError:
    from abc import ABC as IConsoleLog


class GodotConsoleAdapter(IConsoleLog):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def get_logs(self, count: int = 50, level: str = "all") -> list[dict]:
        result = await self._bridge.send("get_console", {"count": count})
        return [result]

    async def mark(self) -> str:
        import time
        return f"mark:{time.time()}"

    async def get_since(self, mark_id: str) -> list[dict]:
        try:
            part = mark_id.split(":")[1] if mark_id.startswith("mark:") else mark_id
            since = float(part)
        except (IndexError, ValueError):
            return [{"err": "invalid mark_id"}]
        result = await self._bridge.send("get_console_since", {"since": since, "count": 500})
        return [result]
