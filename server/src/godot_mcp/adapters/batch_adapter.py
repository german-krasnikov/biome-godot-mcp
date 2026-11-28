"""GodotBatchAdapter — IBatchSystem backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import IBatchSystem
except ImportError:
    from abc import ABC as IBatchSystem


class GodotBatchAdapter(IBatchSystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def execute_batch(self, commands: list[dict]) -> dict:
        return await self._bridge.send("godot_batch", {"commands": commands})
