"""GodotMaterialAdapter — IMaterialSystem backed by GodotBridge."""
from __future__ import annotations

from typing import Any

try:
    from biome_editor.interfaces import IMaterialSystem, MaterialPropertyInfo
except ImportError:
    from abc import ABC as IMaterialSystem
    from dataclasses import dataclass

    @dataclass(frozen=True)
    class MaterialPropertyInfo:
        name: str
        type: str
        value: Any = None


class GodotMaterialAdapter(IMaterialSystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def create_material(self, path: str, shader: str | None = None) -> dict:
        args: dict = {"path": path}
        if shader:
            args["shader"] = shader
        return await self._bridge.send("create_material", args)

    async def get_material(self, path: str | None = None, object_path: str | None = None, slot: int = 0) -> dict:
        return await self._bridge.send("get_material", {"path": path or object_path or ""})

    async def set_material_property(self, path: str, prop: str, value: Any) -> dict:
        return await self._bridge.send("set_material_property", {"path": path, "property": prop, "value": str(value)})

    async def assign_material(self, object_path: str, material_path: str, slot: int = 0) -> dict:
        return await self._bridge.send("assign_material", {"path": object_path, "material": material_path, "slot": slot})

    async def list_material_properties(self, path: str) -> list[MaterialPropertyInfo]:
        result = await self._bridge.send("list_material_properties", {"path": path})
        return [MaterialPropertyInfo(name="raw", type="dict", value=result)]
