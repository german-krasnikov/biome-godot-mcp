"""GodotBatchAdapter — IBatchSystem backed by GodotBridge."""
from __future__ import annotations

from biome_editor.interfaces import IBatchSystem

from ..tools.batch import batch_payload


class GodotBatchAdapter(IBatchSystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def execute_batch(self, commands: list[dict]) -> dict:
        return await self._bridge.send("batch", batch_payload(commands))
