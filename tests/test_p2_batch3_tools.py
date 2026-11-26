"""TDD tests for P2 batch-3 tools: animation_player, particle_system, environment,
rescan_filesystem, scene_diff, fingerprint.
"""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _bridge(response=None):
    b = MagicMock()
    b.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return b


# ── animation_player ──────────────────────────────────────────────────────────

class TestAnimationPlayer:
    async def test_sends_animation_player_cmd(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": "idle\nrun"})
        m.register(b)
        await m.animation_player("/root/Player/AnimationPlayer")
        assert b.send.call_args[0][0] == "animation_player"

    async def test_default_action_is_get(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": "idle"})
        m.register(b)
        await m.animation_player("/root/Node/Anim")
        assert b.send.call_args[0][1]["action"] == "get"

    async def test_forwards_path(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.animation_player("/root/Enemy/Anim")
        assert b.send.call_args[0][1]["path"] == "/root/Enemy/Anim"

    async def test_forwards_play_action_and_clip(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": "playing: run"})
        m.register(b)
        await m.animation_player("/root/Node/Anim", action="play", clip="run")
        args = b.send.call_args[0][1]
        assert args["action"] == "play"
        assert args["clip"] == "run"

    async def test_forwards_seek_time(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": "seeked to 1.5s"})
        m.register(b)
        await m.animation_player("/root/Node/Anim", action="seek", time=1.5)
        assert b.send.call_args[0][1]["time"] == 1.5

    async def test_returns_data(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": "idle\nrun\nattack"})
        m.register(b)
        result = await m.animation_player("/root/Node/Anim")
        assert "idle" in result


# ── particle_system ───────────────────────────────────────────────────────────

class TestParticleSystem:
    async def test_sends_particle_system_cmd(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": "emitting: True"})
        m.register(b)
        await m.particle_system("/root/Particles")
        assert b.send.call_args[0][0] == "particle_system"

    async def test_default_action_is_get(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.particle_system("/root/Particles")
        assert b.send.call_args[0][1]["action"] == "get"

    async def test_forwards_path(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.particle_system("/root/Fire")
        assert b.send.call_args[0][1]["path"] == "/root/Fire"

    async def test_forwards_set_action_param_value(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": "amount = 200"})
        m.register(b)
        await m.particle_system("/root/Particles", action="set", param="amount", value="200")
        args = b.send.call_args[0][1]
        assert args["action"] == "set"
        assert args["param"] == "amount"
        assert args["value"] == "200"

    async def test_returns_data(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": "emitting: True\namount: 100"})
        m.register(b)
        result = await m.particle_system("/root/Particles")
        assert "emitting" in result


# ── environment ───────────────────────────────────────────────────────────────

class TestEnvironment:
    async def test_sends_environment_cmd(self):
        from godot_mcp.tools import environment as m
        b = _bridge({"ok": True, "data": "fog_enabled: False"})
        m.register(b)
        await m.environment("/root/WorldEnvironment")
        assert b.send.call_args[0][0] == "environment"

    async def test_default_action_is_get(self):
        from godot_mcp.tools import environment as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.environment("/root/WorldEnvironment")
        assert b.send.call_args[0][1]["action"] == "get"

    async def test_forwards_path(self):
        from godot_mcp.tools import environment as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.environment("/root/Camera3D")
        assert b.send.call_args[0][1]["path"] == "/root/Camera3D"

    async def test_forwards_set_action(self):
        from godot_mcp.tools import environment as m
        b = _bridge({"ok": True, "data": "fog_enabled = True"})
        m.register(b)
        await m.environment("/root/WorldEnvironment", action="set", param="fog_enabled", value="True")
        args = b.send.call_args[0][1]
        assert args["action"] == "set"
        assert args["param"] == "fog_enabled"
        assert args["value"] == "True"

    async def test_returns_data(self):
        from godot_mcp.tools import environment as m
        b = _bridge({"ok": True, "data": "fog_enabled: False\ntonemap_mode: 0"})
        m.register(b)
        result = await m.environment("/root/WorldEnvironment")
        assert "fog_enabled" in result


# ── rescan_filesystem ─────────────────────────────────────────────────────────

class TestRescanFilesystem:
    async def test_sends_rescan_filesystem_cmd(self):
        from godot_mcp.tools import assets as m
        b = _bridge({"ok": True, "data": "filesystem scan triggered"})
        m.register(b)
        await m.rescan_filesystem()
        assert b.send.call_args[0][0] == "rescan_filesystem"

    async def test_sends_empty_args(self):
        from godot_mcp.tools import assets as m
        b = _bridge({"ok": True, "data": "filesystem scan triggered"})
        m.register(b)
        await m.rescan_filesystem()
        assert b.send.call_args[0][1] == {}

    async def test_returns_data(self):
        from godot_mcp.tools import assets as m
        b = _bridge({"ok": True, "data": "filesystem scan triggered"})
        m.register(b)
        result = await m.rescan_filesystem()
        assert "scan" in result


# ── scene_diff ────────────────────────────────────────────────────────────────

class TestSceneDiff:
    async def test_no_changes_returns_no_changes(self):
        from godot_mcp.tools import diff_tools as m
        result = await m.scene_diff("line1\nline2", "line1\nline2")
        assert result == "(no changes)"

    async def test_detects_added_line(self):
        from godot_mcp.tools import diff_tools as m
        result = await m.scene_diff("line1", "line1\nline2")
        assert "+line2" in result

    async def test_detects_removed_line(self):
        from godot_mcp.tools import diff_tools as m
        result = await m.scene_diff("line1\nline2", "line1")
        assert "-line2" in result

    async def test_diff_has_before_after_labels(self):
        from godot_mcp.tools import diff_tools as m
        result = await m.scene_diff("a", "b")
        assert "before" in result
        assert "after" in result

    async def test_no_bridge_needed(self):
        from godot_mcp.tools import diff_tools as m
        # register does nothing — should not raise
        m.register(None)
        result = await m.scene_diff("x", "y")
        assert result != ""


# ── fingerprint ───────────────────────────────────────────────────────────────

class TestFingerprint:
    async def test_sends_fingerprint_cmd(self):
        from godot_mcp.tools import fingerprint as m
        b = _bridge({"ok": True, "data": "abc123"})
        m.register(b)
        await m.fingerprint()
        assert b.send.call_args[0][0] == "fingerprint"

    async def test_default_depth_is_5(self):
        from godot_mcp.tools import fingerprint as m
        b = _bridge({"ok": True, "data": "abc123"})
        m.register(b)
        await m.fingerprint()
        assert b.send.call_args[0][1]["depth"] == 5

    async def test_custom_depth_forwarded(self):
        from godot_mcp.tools import fingerprint as m
        b = _bridge({"ok": True, "data": "def456"})
        m.register(b)
        await m.fingerprint(depth=3)
        assert b.send.call_args[0][1]["depth"] == 3

    async def test_returns_data(self):
        from godot_mcp.tools import fingerprint as m
        b = _bridge({"ok": True, "data": "a1b2c3d4e5f6"})
        m.register(b)
        result = await m.fingerprint()
        assert result == "a1b2c3d4e5f6"


# ── DSL registration ──────────────────────────────────────────────────────────

class TestDslRegistration:
    """Verify all 6 new batch-3 tools exist in the generated catalog."""

    def test_new_tools_in_catalog(self):
        import importlib.util
        path = (
            Path(__file__).parent.parent
            / "server" / "src" / "godot_mcp" / "tools" / "_generated_catalog.py"
        )
        spec = importlib.util.spec_from_file_location("_cat", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        new_tools = {
            "animation_player", "particle_system", "environment",
            "rescan_filesystem", "scene_diff", "fingerprint",
        }
        for name in new_tools:
            assert name in mod.TOOL_CATALOG, f"{name} missing from TOOL_CATALOG"

    def test_scene_diff_has_no_forward(self):
        """scene_diff is pure Python — must not appear in C# router."""
        path = (
            Path(__file__).parent.parent
            / "godot-plugin" / "addons" / "biome_mcp" / "Generated" / "CommandRouter.g.cs"
        )
        text = path.read_text()
        assert '"scene_diff"' not in text

    def test_forward_tools_in_router(self):
        """animation_player, particle_system, environment, rescan_filesystem, fingerprint must be in router."""
        path = (
            Path(__file__).parent.parent
            / "godot-plugin" / "addons" / "biome_mcp" / "Generated" / "CommandRouter.g.cs"
        )
        text = path.read_text()
        for name in ("animation_player", "particle_system", "environment", "rescan_filesystem", "fingerprint"):
            assert f'"{name}"' in text, f"{name} missing from C# router"
