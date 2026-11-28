"""GodotFilesystemAdapter — IFilesystem backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import IFilesystem
except ImportError:
    from abc import ABC as IFilesystem


class GodotFilesystemAdapter(IFilesystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def read_file(self, path: str) -> str:
        result = await self._bridge.send("read_file", {"path": path})
        return result.get("data", "")

    async def write_file(self, path: str, content: str) -> dict:
        return await self._bridge.send("write_script", {"path": path, "content": content})

    async def list_dir(self, path: str) -> list[dict]:
        result = await self._bridge.send("list_dir", {"path": path})
        return [result]

    async def search_files(self, pattern: str, in_path: str | None = None) -> list[str]:
        args: dict = {"pattern": pattern}
        if in_path:
            args["path"] = in_path
        result = await self._bridge.send("search_files", args)
        data = result.get("data", "")
        return data.split("\n") if data else []
