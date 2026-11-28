"""GodotTestingAdapter — ITestingSystem backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import ITestingSystem
except ImportError:
    from abc import ABC as ITestingSystem


class GodotTestingAdapter(ITestingSystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def run_tests(self, filter: str = "", mode: str = "editor") -> dict:
        return await self._bridge.send("run_tests", {"filter": filter, "mode": mode})

    async def get_test_run(self, run_id: str) -> dict:
        return await self._bridge.send("get_test_run", {"run_id": run_id})
