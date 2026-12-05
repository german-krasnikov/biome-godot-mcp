"""GodotVerifyAdapter — IVerifySystem backed by GodotBridge."""
from __future__ import annotations

from biome_editor.interfaces import IVerifySystem
from biome_editor.interfaces.verify import reference_report, verification_report


class GodotVerifyAdapter(IVerifySystem):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    async def validate_references(self) -> dict:
        result = await self._bridge.send("validate_references", {})
        if not result.get("ok"):
            return result
        return reference_report(result["data"])

    async def scan_scene(self) -> dict:
        return await self._bridge.send("scan_scene", {})

    async def verify_after_change(self) -> dict:
        result = await self._bridge.send("verify_after_change", {})
        if not result.get("ok"):
            return result
        return verification_report(result["data"])
