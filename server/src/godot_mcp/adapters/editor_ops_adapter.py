"""GodotEditorOpsAdapter — IEditorOps backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import IEditorOps
except ImportError:
    from abc import ABC as IEditorOps


class GodotEditorOpsAdapter(IEditorOps):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def undo(self) -> dict:
        return await self._bridge.send("undo_last", {})

    async def get_selection(self) -> list[str]:
        result = await self._bridge.send("get_selection", {})
        data = result.get("data", "")
        return data.split("\n") if data else []

    async def select_node(self, path: str) -> dict:
        return await self._bridge.send("select_node", {"path": path})

    async def describe_class(self, class_name: str) -> dict:
        return await self._bridge.send("describe_class", {"class_name": class_name})
