"""GodotVFXAdapter — IVFXSystem backed by GodotBridge."""
from __future__ import annotations

from typing import Any

try:
    from biome_editor.interfaces import IVFXSystem
except ImportError:
    from abc import ABC as IVFXSystem


class GodotVFXAdapter(IVFXSystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def get_particle_system(self, object_path: str) -> dict:
        return await self._bridge.send("get_vfx", {"path": object_path})

    async def set_particle_property(self, object_path: str, prop: str, value: Any) -> dict:
        return await self._bridge.send("set_vfx", {"path": object_path, "prop": prop, "value": str(value)})

    async def play_particles(self, object_path: str) -> dict:
        return await self._bridge.send("play_vfx", {"path": object_path})

    async def stop_particles(self, object_path: str) -> dict:
        return await self._bridge.send("stop_vfx", {"path": object_path})
