"""GodotAssetAdapter — IAssetManager backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import IAssetManager
except ImportError:
    from abc import ABC as IAssetManager


class GodotAssetAdapter(IAssetManager):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def list_assets(self, path: str, filter_pattern: str | None = None) -> list[dict]:
        args: dict = {"path": path}
        if filter_pattern:
            args["filter"] = filter_pattern
        result = await self._bridge.send("list_assets", args)
        return result if isinstance(result, list) else [result]

    async def get_asset_info(self, path: str) -> dict:
        return await self._bridge.send("get_asset_info", {"path": path})
