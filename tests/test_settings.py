"""TDD tests for get_project_setting and set_project_setting tools."""
import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


class TestGetProjectSetting:
    async def test_sends_get_project_setting_cmd(self):
        from godot_mcp.tools import settings as m
        bridge = _make_bridge({"ok": True, "data": "1920x1080"})
        m.register(bridge)
        await m.get_project_setting(key="display/window/size/viewport_width")
        assert bridge.send.call_args[0][0] == "get_project_setting"

    async def test_forwards_key(self):
        from godot_mcp.tools import settings as m
        bridge = _make_bridge({"ok": True, "data": "1920"})
        m.register(bridge)
        await m.get_project_setting(key="display/window/size/viewport_width")
        assert bridge.send.call_args[0][1]["key"] == "display/window/size/viewport_width"

    async def test_returns_setting_value(self):
        from godot_mcp.tools import settings as m
        bridge = _make_bridge({"ok": True, "data": "1920"})
        m.register(bridge)
        result = await m.get_project_setting(key="display/window/size/viewport_width")
        assert result == "1920"


class TestSetProjectSetting:
    async def test_sends_set_project_setting_cmd(self):
        from godot_mcp.tools import settings as m
        bridge = _make_bridge({"ok": True, "data": "set: display/window/size/viewport_width = 1280"})
        m.register(bridge)
        await m.set_project_setting(key="display/window/size/viewport_width", value="1280")
        assert bridge.send.call_args[0][0] == "set_project_setting"

    async def test_forwards_key_and_value(self):
        from godot_mcp.tools import settings as m
        bridge = _make_bridge({"ok": True, "data": "set"})
        m.register(bridge)
        await m.set_project_setting(key="display/window/size/viewport_width", value="1280")
        a = bridge.send.call_args[0][1]
        assert a["key"] == "display/window/size/viewport_width"
        assert a["value"] == "1280"

    async def test_returns_confirmation(self):
        from godot_mcp.tools import settings as m
        bridge = _make_bridge({"ok": True, "data": "set: display/window/size/viewport_width = 1280"})
        m.register(bridge)
        result = await m.set_project_setting(key="display/window/size/viewport_width", value="1280")
        assert "set" in result
