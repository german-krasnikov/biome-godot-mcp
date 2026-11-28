"""GodotCompileAdapter — ICompileSystem backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import ICompileSystem
except ImportError:
    from abc import ABC as ICompileSystem


class GodotCompileAdapter(ICompileSystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge
        self._compiling = False

    async def get_errors(self) -> list[dict]:
        result = await self._bridge.send("get_script_errors", {"path": ""})
        return [result]

    @property
    def is_compiling(self) -> bool:
        return self._compiling

    async def sync(self, timeout: float = 60.0) -> None:
        self._compiling = True
        try:
            await self._bridge.send("build_csharp", {})
        finally:
            self._compiling = False
