"""GodotViewportAdapter — IViewportCapture backed by GodotBridge."""
from __future__ import annotations

import base64

try:
    from biome_editor.interfaces import IViewportCapture
except ImportError:
    from abc import ABC as IViewportCapture


class GodotViewportAdapter(IViewportCapture):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def screenshot(self, camera: str = "scene") -> bytes:
        result = await self._bridge.send("screenshot", {})
        b64 = result.get("data", "")
        return base64.b64decode(b64) if b64 else b""

    async def screenshot_game(self, camera: str | None = None) -> bytes:
        result = await self._bridge.send("screenshot_game", {})
        b64 = result.get("data", "")
        return base64.b64decode(b64) if b64 else b""
