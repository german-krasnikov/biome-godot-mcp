"""GodotSignalAdapter — ISignalSystem backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import ISignalSystem
except ImportError:
    from abc import ABC as ISignalSystem


class GodotSignalAdapter(ISignalSystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def list_signals(self, node_path: str) -> list[dict]:
        result = await self._bridge.send("list_signals", {"path": node_path})
        return [result]

    async def connect_signal(self, source: str, signal: str, target: str, method: str) -> dict:
        return await self._bridge.send("wire_signal", {
            "path": source, "signal": signal,
            "target_path": target, "target_method": method,
        })

    async def disconnect_signal(self, source: str, signal: str, target: str, method: str) -> dict:
        return await self._bridge.send("disconnect_signal", {
            "path": source, "signal_name": signal,
            "target_path": target, "target_method": method,
        })

    async def get_connections(self, node_path: str, signal: str) -> list[dict]:
        result = await self._bridge.send("get_signal_connections", {"path": node_path, "signal": signal})
        return [result]
