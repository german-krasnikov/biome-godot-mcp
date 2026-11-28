"""GodotPlayModeAdapter — IPlayMode backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import IPlayMode
except ImportError:
    from abc import ABC as IPlayMode


class GodotPlayModeAdapter(IPlayMode):

    def __init__(self, bridge) -> None:
        self._bridge = bridge
        self._playing = False

    async def enter(self) -> dict:
        result = await self._bridge.send("play_scene", {"scene_path": ""})
        self._playing = True
        return result

    async def exit(self) -> dict:
        result = await self._bridge.send("stop_scene", {})
        self._playing = False
        return result

    @property
    def is_playing(self) -> bool:
        return self._playing

    async def get_state(self) -> str:
        result = await self._bridge.send("get_play_state", {})
        return result.get("data", "stopped")
