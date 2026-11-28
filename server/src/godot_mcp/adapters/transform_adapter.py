"""GodotTransformAdapter — ITransformSystem backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import ITransformSystem
except ImportError:
    from abc import ABC as ITransformSystem


class GodotTransformAdapter(ITransformSystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def set_transform(
        self,
        path: str,
        position: list[float] | None = None,
        rotation: list[float] | None = None,
        scale: list[float] | None = None,
    ) -> dict:
        args: dict = {"path": path}
        if position:
            args["position"] = ",".join(str(v) for v in position)
        if rotation:
            args["rotation"] = ",".join(str(v) for v in rotation)
        if scale:
            args["scale"] = ",".join(str(v) for v in scale)
        return await self._bridge.send("move_node_transform", args)

    async def get_spatial_context(self, path: str) -> dict:
        return await self._bridge.send("get_spatial_context", {"path": path})
