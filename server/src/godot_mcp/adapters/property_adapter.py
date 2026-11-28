"""GodotPropertyAdapter — IPropertySystem backed by GodotBridge."""
from __future__ import annotations

from typing import Any

try:
    from biome_editor.interfaces import IPropertySystem
except ImportError:
    from abc import ABC as IPropertySystem


class GodotPropertyAdapter(IPropertySystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def get_properties(self, node_path: str) -> dict:
        return await self._bridge.send("get_node_properties", {"path": node_path})

    async def set_property(self, node_path: str, prop: str, value: Any) -> dict:
        return await self._bridge.send("set_property", {"path": node_path, "prop": prop, "value": str(value)})
