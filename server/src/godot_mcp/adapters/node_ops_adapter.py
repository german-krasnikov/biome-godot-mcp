"""GodotNodeOpsAdapter — INodeOps backed by GodotBridge."""
from __future__ import annotations

from typing import Any

try:
    from biome_editor.interfaces import INodeOps
except ImportError:
    from abc import ABC as INodeOps


class GodotNodeOpsAdapter(INodeOps):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def rename(self, path: str, new_name: str) -> dict:
        return await self._bridge.send("rename_node", {"path": path, "new_name": new_name})

    async def reparent(self, path: str, new_parent: str) -> dict:
        return await self._bridge.send("reparent_node", {"path": path, "new_parent": new_parent})

    async def duplicate(self, path: str, new_name: str | None = None) -> dict:
        args: dict = {"path": path}
        if new_name:
            args["new_name"] = new_name
        return await self._bridge.send("duplicate_node", args)

    async def describe(self, path: str) -> dict:
        return await self._bridge.send("describe_node", {"path": path})

    async def call_method(self, path: str, method: str, args: list[Any] | None = None) -> dict:
        cmd_args: dict = {"path": path, "method": method}
        if args:
            cmd_args["args"] = ",".join(str(a) for a in args)
        return await self._bridge.send("call_method", cmd_args)
