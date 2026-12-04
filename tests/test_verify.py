"""TDD tests for P2.5 verify tools — Python layer. No live Godot."""
import json
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest
from biome_editor.reference_examples import check_reference_example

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
    @pytest.mark.parametrize("as_json", [False, True])
    async def test_returns_reference_counts(self, as_json):
        from godot_mcp.tools import verify as m

        report = {"missing_refs": 0, "errors": 0, "details": []}
        bridge = _make_bridge({"ok": True, "data": json.dumps(report) if as_json else report})
        m.register(bridge)
        result = await m.validate_references()
        bridge.send.assert_awaited_once_with("validate_references", {})
        check_reference_example("live_target", result)
        assert json.loads(result) == report

    async def test_returns_broken_refs(self):
        from godot_mcp.tools import verify as m

        report = {
            "missing_refs": 1,
            "errors": 1,
            "details": ["broken: res://scene.tscn -> res://missing.gd"],
        }
        m.register(_make_bridge({"ok": True, "data": report}))
        result = await m.validate_references()
        check_reference_example("deleted_target", result)
        assert json.loads(result) == report

    async def test_preserves_bridge_error(self):
        from godot_mcp.tools import verify as m

        failure = {"ok": False, "err": "editor disconnected"}
        m.register(_make_bridge(failure))
        assert await m.validate_references() == failure
