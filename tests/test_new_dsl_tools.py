"""TDD tests for the 17 new DSL tools — materials, animation, VFX, timeline.

All tests use a mock bridge (no live Godot).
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


# =============================================================================
# create_material
# =============================================================================

class TestCreateMaterial:
    async def test_sends_cmd(self):
        from godot_mcp.tools import materials as m
        b = _bridge({"ok": True, "data": "created: res://mat.tres"})
        m.register(b)
        await m.create_material(path="res://mat.tres")
        assert b.send.call_args[0][0] == "create_material"

    async def test_forwards_path(self):
        from godot_mcp.tools import materials as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.create_material(path="res://mat.tres")
        assert b.send.call_args[0][1]["path"] == "res://mat.tres"

    async def test_forwards_shader(self):
        from godot_mcp.tools import materials as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.create_material(path="res://mat.tres", shader="ORMMaterial3D")
        assert b.send.call_args[0][1]["shader"] == "ORMMaterial3D"

    async def test_default_shader(self):
        from godot_mcp.tools import materials as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.create_material(path="res://mat.tres")
        assert b.send.call_args[0][1]["shader"] == "StandardMaterial3D"


# =============================================================================
# assign_material
# =============================================================================

class TestAssignMaterial:
    async def test_sends_cmd(self):
        from godot_mcp.tools import materials as m
        b = _bridge({"ok": True, "data": "slot 0: res://mat.tres"})
        m.register(b)
        await m.assign_material(path="/root/Mesh", material="res://mat.tres")
        assert b.send.call_args[0][0] == "assign_material"

    async def test_forwards_all_args(self):
        from godot_mcp.tools import materials as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.assign_material(path="/root/Mesh", material="res://mat.tres", slot=1)
        a = b.send.call_args[0][1]
        assert a["path"] == "/root/Mesh"
        assert a["material"] == "res://mat.tres"
        assert a["slot"] == 1

    async def test_default_slot_zero(self):
        from godot_mcp.tools import materials as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.assign_material(path="/root/Mesh", material="res://mat.tres")
        assert b.send.call_args[0][1]["slot"] == 0


# =============================================================================
# list_material_properties
# =============================================================================

class TestListMaterialProperties:
    async def test_sends_cmd(self):
        from godot_mcp.tools import materials as m
        b = _bridge({"ok": True, "data": "albedo_color: Color"})
        m.register(b)
        await m.list_material_properties(path="res://mat.tres")
        assert b.send.call_args[0][0] == "list_material_properties"

    async def test_forwards_path(self):
        from godot_mcp.tools import materials as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.list_material_properties(path="res://mat.tres")
        assert b.send.call_args[0][1]["path"] == "res://mat.tres"

    async def test_returns_data(self):
        from godot_mcp.tools import materials as m
        b = _bridge({"ok": True, "data": "albedo_color: Color\nmetallic: Float"})
        m.register(b)
        result = await m.list_material_properties(path="res://mat.tres")
        assert "albedo_color" in result


# =============================================================================
# list_animations
# =============================================================================

class TestListAnimations:
    async def test_sends_cmd(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": "idle\nrun"})
        m.register(b)
        await m.list_animations(path="/root/AnimPlayer")
        assert b.send.call_args[0][0] == "list_animations"

    async def test_forwards_path(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.list_animations(path="/root/AnimPlayer")
        assert b.send.call_args[0][1]["path"] == "/root/AnimPlayer"


# =============================================================================
# play_animation
# =============================================================================

class TestPlayAnimation:
    async def test_sends_cmd(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": "playing: idle"})
        m.register(b)
        await m.play_animation(path="/root/AnimPlayer", name="idle")
        assert b.send.call_args[0][0] == "play_animation"

    async def test_forwards_all_args(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.play_animation(path="/root/AnimPlayer", name="run", speed=2.0)
        a = b.send.call_args[0][1]
        assert a["path"] == "/root/AnimPlayer"
        assert a["name"] == "run"
        assert a["speed"] == 2.0

    async def test_default_speed_one(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.play_animation(path="/root/AnimPlayer", name="idle")
        assert b.send.call_args[0][1]["speed"] == 1.0


# =============================================================================
# stop_animation
# =============================================================================

class TestStopAnimation:
    async def test_sends_cmd(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": "stopped"})
        m.register(b)
        await m.stop_animation(path="/root/AnimPlayer")
        assert b.send.call_args[0][0] == "stop_animation"

    async def test_forwards_path(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.stop_animation(path="/root/AnimPlayer")
        assert b.send.call_args[0][1]["path"] == "/root/AnimPlayer"


# =============================================================================
# get_animation
# =============================================================================

class TestGetAnimation:
    async def test_sends_cmd(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": "length: 2.0\nloop: 0\ntracks: 3"})
        m.register(b)
        await m.get_animation(path="/root/AnimPlayer", name="idle")
        assert b.send.call_args[0][0] == "get_animation"

    async def test_forwards_path_and_name(self):
        from godot_mcp.tools import animation as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.get_animation(path="/root/AnimPlayer", name="run")
        a = b.send.call_args[0][1]
        assert a["path"] == "/root/AnimPlayer"
        assert a["name"] == "run"


# =============================================================================
# get_vfx
# =============================================================================

class TestGetVfx:
    async def test_sends_cmd(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": "emitting: True"})
        m.register(b)
        await m.get_vfx(path="/root/Particles")
        assert b.send.call_args[0][0] == "get_vfx"

    async def test_forwards_path(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.get_vfx(path="/root/Particles")
        assert b.send.call_args[0][1]["path"] == "/root/Particles"


# =============================================================================
# set_vfx
# =============================================================================

class TestSetVfx:
    async def test_sends_cmd(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": "amount = 100"})
        m.register(b)
        await m.set_vfx(path="/root/Particles", prop="amount", value="100")
        assert b.send.call_args[0][0] == "set_vfx"

    async def test_forwards_all_args(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.set_vfx(path="/root/Particles", prop="lifetime", value="3.0")
        a = b.send.call_args[0][1]
        assert a["path"] == "/root/Particles"
        assert a["prop"] == "lifetime"
        assert a["value"] == "3.0"


# =============================================================================
# play_vfx
# =============================================================================

class TestPlayVfx:
    async def test_sends_cmd(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": "restarted"})
        m.register(b)
        await m.play_vfx(path="/root/Particles")
        assert b.send.call_args[0][0] == "play_vfx"

    async def test_forwards_path(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.play_vfx(path="/root/Particles")
        assert b.send.call_args[0][1]["path"] == "/root/Particles"


# =============================================================================
# stop_vfx
# =============================================================================

class TestStopVfx:
    async def test_sends_cmd(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": "stopped"})
        m.register(b)
        await m.stop_vfx(path="/root/Particles")
        assert b.send.call_args[0][0] == "stop_vfx"

    async def test_forwards_path(self):
        from godot_mcp.tools import particles as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.stop_vfx(path="/root/Particles")
        assert b.send.call_args[0][1]["path"] == "/root/Particles"


# =============================================================================
# Timeline tools
# =============================================================================

class TestListTimelineTracks:
    async def test_sends_cmd(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": "track 0: type=Value"})
        m.register(b)
        await m.list_timeline_tracks(path="/root/AnimPlayer", animation="idle")
        assert b.send.call_args[0][0] == "list_timeline_tracks"

    async def test_forwards_all_args(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.list_timeline_tracks(path="/root/AnimPlayer", animation="run")
        a = b.send.call_args[0][1]
        assert a["path"] == "/root/AnimPlayer"
        assert a["animation"] == "run"


class TestAddTimelineTrack:
    async def test_sends_cmd(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": "track: 0"})
        m.register(b)
        await m.add_timeline_track(
            path="/root/AnimPlayer", animation="idle",
            type="value", target=".:position"
        )
        assert b.send.call_args[0][0] == "add_timeline_track"

    async def test_forwards_all_args(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.add_timeline_track(
            path="/root/AnimPlayer", animation="idle",
            type="bezier", target="Mesh:position"
        )
        a = b.send.call_args[0][1]
        assert a["type"] == "bezier"
        assert a["target"] == "Mesh:position"


class TestSetTimelineKey:
    async def test_sends_cmd(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": "key set at t=1.0"})
        m.register(b)
        await m.set_timeline_key(
            path="/root/AnimPlayer", animation="idle",
            track=0, time=1.0, value="1,2,3"
        )
        assert b.send.call_args[0][0] == "set_timeline_key"

    async def test_forwards_all_args(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.set_timeline_key(
            path="/root/AnimPlayer", animation="run",
            track=1, time=0.5, value="0,1,0"
        )
        a = b.send.call_args[0][1]
        assert a["track"] == 1
        assert a["time"] == 0.5
        assert a["value"] == "0,1,0"


class TestGetTimelineKeys:
    async def test_sends_cmd(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": "t=0.0: 1,2,3"})
        m.register(b)
        await m.get_timeline_keys(path="/root/AnimPlayer", animation="idle", track=0)
        assert b.send.call_args[0][0] == "get_timeline_keys"

    async def test_forwards_all_args(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.get_timeline_keys(path="/root/AnimPlayer", animation="run", track=2)
        a = b.send.call_args[0][1]
        assert a["animation"] == "run"
        assert a["track"] == 2


class TestPlayTimeline:
    async def test_sends_cmd(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": "playing: idle from t=0.0"})
        m.register(b)
        await m.play_timeline(path="/root/AnimPlayer", animation="idle")
        assert b.send.call_args[0][0] == "play_timeline"

    async def test_forwards_from_time(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.play_timeline(path="/root/AnimPlayer", animation="run", from_time=1.5)
        assert b.send.call_args[0][1]["from_time"] == 1.5

    async def test_default_from_time_zero(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.play_timeline(path="/root/AnimPlayer", animation="idle")
        assert b.send.call_args[0][1]["from_time"] == 0.0


class TestStopTimeline:
    async def test_sends_cmd(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": "stopped"})
        m.register(b)
        await m.stop_timeline(path="/root/AnimPlayer")
        assert b.send.call_args[0][0] == "stop_timeline"

    async def test_forwards_path(self):
        from godot_mcp.tools import timeline as m
        b = _bridge({"ok": True, "data": ""})
        m.register(b)
        await m.stop_timeline(path="/root/AnimPlayer")
        assert b.send.call_args[0][1]["path"] == "/root/AnimPlayer"
