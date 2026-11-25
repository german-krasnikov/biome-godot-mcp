"""TDD tests for P2.5 verify tools — Python layer. No live Godot."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


# =============================================================================
# verify_after_change
# =============================================================================

class TestVerifyAfterChange:
    async def test_sends_verify_after_change_cmd(self):
        from godot_mcp.tools import verify as m
        bridge = _make_bridge({"ok": True, "data": "script_errors: no errors\ncompiling: false"})
        m.register(bridge)
        await m.verify_after_change()
        assert bridge.send.call_args[0][0] == "verify_after_change"

    async def test_returns_data(self):
        from godot_mcp.tools import verify as m
        bridge = _make_bridge({"ok": True, "data": "script_errors: no errors\ncompiling: false"})
        m.register(bridge)
        result = await m.verify_after_change()
        assert "script_errors" in result


# =============================================================================
# validate_references
# =============================================================================

class TestValidateReferences:
    async def test_sends_validate_references_cmd(self):
        from godot_mcp.tools import verify as m
        bridge = _make_bridge({"ok": True, "data": "no broken references"})
        m.register(bridge)
        await m.validate_references()
        assert bridge.send.call_args[0][0] == "validate_references"

    async def test_returns_data(self):
        from godot_mcp.tools import verify as m
        bridge = _make_bridge({"ok": True, "data": "no broken references"})
        m.register(bridge)
        result = await m.validate_references()
        assert "no broken references" in result

    async def test_returns_broken_refs(self):
        from godot_mcp.tools import verify as m
        bridge = _make_bridge({"ok": True, "data": "broken: res://scene.tscn → res://missing.gd"})
        m.register(bridge)
        result = await m.validate_references()
        assert "broken" in result
