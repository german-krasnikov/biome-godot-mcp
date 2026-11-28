"""GodotSceneAdapter — ISceneGraph backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import ISceneGraph
except ImportError:
    from abc import ABC as ISceneGraph


class GodotSceneAdapter(ISceneGraph):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def get_tree(self, depth: int = -1) -> dict:
        return await self._bridge.send("get_scene_tree", {"depth": depth})

    async def find_nodes(self, pattern: str) -> list[dict]:
        return [await self._bridge.send("find_nodes", {"pattern": pattern})]

    async def create_node(self, node_type: str, name: str, parent_path: str) -> dict:
        return await self._bridge.send("create_node", {"type": node_type, "parent": parent_path, "name": name})

    async def delete_node(self, path: str) -> dict:
        return await self._bridge.send("delete_node", {"path": path})

    async def instance_scene(self, path: str, parent_path: str) -> dict:
        return await self._bridge.send("instance_scene", {"scene_path": path, "parent": parent_path})

    async def open_scene(self, path: str) -> dict:
        return await self._bridge.send("open_scene", {"path": path})

    async def save_scene(self, path: str | None = None) -> dict:
        return await self._bridge.send("save_scene", {})
