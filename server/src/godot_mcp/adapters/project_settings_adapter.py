"""GodotProjectSettingsAdapter — IProjectSettings backed by GodotBridge."""
from __future__ import annotations

from typing import Any

try:
    from biome_editor.interfaces import IProjectSettings
except ImportError:
    from abc import ABC as IProjectSettings


class GodotProjectSettingsAdapter(IProjectSettings):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def get_setting(self, key: str, default: Any = None) -> Any:
        result = await self._bridge.send("get_project_setting", {"key": key})
        data = result.get("data", "")
        return data if data else default

    async def set_setting(self, key: str, value: Any) -> dict:
        return await self._bridge.send("set_project_setting", {"key": key, "value": str(value)})
