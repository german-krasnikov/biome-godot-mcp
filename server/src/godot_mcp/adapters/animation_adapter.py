"""GodotAnimationAdapter — IAnimationSystem backed by GodotBridge."""
from __future__ import annotations

from typing import Any

try:
    from biome_editor.interfaces import IAnimationSystem
except ImportError:
    from abc import ABC as IAnimationSystem


class GodotAnimationAdapter(IAnimationSystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def list_animations(self, object_path: str) -> list[str]:
        result = await self._bridge.send("list_animations", {"path": object_path})
        data = result.get("data", "")
        return data.split("\n") if data else []

    async def get_animation(self, object_path: str, name: str) -> dict:
        return await self._bridge.send("get_animation", {"path": object_path, "name": name})

    async def play_animation(self, object_path: str, name: str, speed: float = 1.0) -> dict:
        return await self._bridge.send("play_animation", {"path": object_path, "name": name, "speed": speed})

    async def stop_animation(self, object_path: str) -> dict:
        return await self._bridge.send("stop_animation", {"path": object_path})

    async def set_animation_property(self, object_path: str, name: str, prop: str, value: Any) -> dict:
        return await self._bridge.send("animation_player", {
            "path": object_path, "action": "set", "clip": name, "prop": prop, "value": str(value),
        })
