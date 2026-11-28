"""GodotTimelineAdapter — ITimelineSystem backed by GodotBridge."""
from __future__ import annotations

from typing import Any

try:
    from biome_editor.interfaces import ITimelineSystem
except ImportError:
    from abc import ABC as ITimelineSystem


class GodotTimelineAdapter(ITimelineSystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def list_tracks(self, object_path: str) -> list[dict]:
        result = await self._bridge.send("list_timeline_tracks", {"path": object_path, "animation": ""})
        return [result]

    async def add_track(self, object_path: str, track_type: str, target: str) -> dict:
        return await self._bridge.send("add_timeline_track", {
            "path": object_path, "animation": "", "type": track_type, "target": target,
        })

    async def set_keyframe(self, object_path: str, track: str, time: float, value: Any) -> dict:
        return await self._bridge.send("set_timeline_key", {
            "path": object_path, "animation": "", "track": int(track), "time": time, "value": str(value),
        })

    async def get_keyframes(self, object_path: str, track: str) -> list[dict]:
        result = await self._bridge.send("get_timeline_keys", {
            "path": object_path, "animation": "", "track": int(track),
        })
        return [result]

    async def remove_track(self, object_path: str, track: str) -> dict:
        raise NotImplementedError("Godot timeline remove_track not yet implemented in plugin")

    async def play_timeline(self, object_path: str, from_time: float = 0.0) -> dict:
        return await self._bridge.send("play_timeline", {
            "path": object_path, "animation": "", "from_time": from_time,
        })

    async def stop_timeline(self, object_path: str) -> dict:
        return await self._bridge.send("stop_timeline", {"path": object_path})
