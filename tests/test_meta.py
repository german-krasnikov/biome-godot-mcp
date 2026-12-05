"""TDD tests for P5.1 effort slider (meta.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


class TestEffortLevels:
    def test_effort_levels_has_5_levels(self):
        from godot_mcp.tools.meta import EFFORT_LEVELS
        assert len(EFFORT_LEVELS) == 5

    def test_level_5_is_none_all_tools(self):
        from godot_mcp.tools.meta import EFFORT_LEVELS
        assert EFFORT_LEVELS[5] is None

    def test_level_1_has_5_tools(self):
        from godot_mcp.tools.meta import EFFORT_LEVELS
        assert len(EFFORT_LEVELS[1]) == 5

    def test_level_1_contains_essentials(self):
        from godot_mcp.tools.meta import EFFORT_LEVELS
        essentials = {"get_scene_tree", "set_node_property", "godot_screenshot", "get_console_logs", "execute_batch"}
        assert essentials.issubset(set(EFFORT_LEVELS[1]))

    def test_higher_levels_include_lower(self):
        from godot_mcp.tools.meta import EFFORT_LEVELS
        set1 = set(EFFORT_LEVELS[1])
        set2 = set(EFFORT_LEVELS[2])
        assert set1.issubset(set2)

    def test_level_3_includes_signals(self):
        from godot_mcp.tools.meta import EFFORT_LEVELS
        assert "list_signals" in EFFORT_LEVELS[3]
        assert "get_connections" in EFFORT_LEVELS[3]

    def test_level_4_includes_testing(self):
        from godot_mcp.tools.meta import EFFORT_LEVELS
        assert "run_tests" in EFFORT_LEVELS[4]
        assert "get_material" in EFFORT_LEVELS[4]


class TestIsToolVisible:
    def setup_method(self):
        import godot_mcp.tools.meta as m
        m._current_effort = 5

    def test_all_visible_at_level_5(self):
        from godot_mcp.tools.meta import is_tool_visible
        assert is_tool_visible("get_scene_tree")
        assert is_tool_visible("run_tests")
        assert is_tool_visible("any_tool")

    def test_meta_tools_always_visible(self):
        import godot_mcp.tools.meta as m
        m._current_effort = 1
        assert m.is_tool_visible("set_effort")
        assert m.is_tool_visible("get_effort")
        assert m.is_tool_visible("godot_help")

    def test_level_1_hides_advanced_tools(self):
        import godot_mcp.tools.meta as m
        m._current_effort = 1
        assert m.is_tool_visible("get_scene_tree")
        assert not m.is_tool_visible("run_tests")
        assert not m.is_tool_visible("list_signals")

    def test_level_2_shows_playtest(self):
        import godot_mcp.tools.meta as m
        m._current_effort = 2
        assert m.is_tool_visible("run_playtest")
        assert not m.is_tool_visible("list_signals")


class TestSetEffort:
    def setup_method(self):
        import godot_mcp.tools.meta as m
        m._current_effort = 5

    async def test_returns_ok_string(self):
        from godot_mcp.tools import meta
        result = await meta.set_effort(3)
        assert "effort=3" in result

    async def test_returns_tool_count(self):
        from godot_mcp.tools import meta
        result = await meta.set_effort(1)
        assert "tools=5" in result

    async def test_stores_effort_level(self):
        import godot_mcp.tools.meta as m
        await m.set_effort(2)
        assert m._current_effort == 2

    async def test_clamps_below_1(self):
        import godot_mcp.tools.meta as m
        await m.set_effort(0)
        assert m._current_effort == 1

    async def test_clamps_above_5(self):
        import godot_mcp.tools.meta as m
        await m.set_effort(99)
        assert m._current_effort == 5

    async def test_returns_clamped_value_min(self):
        from godot_mcp.tools import meta
        result = await meta.set_effort(0)
        assert "effort=1" in result

    async def test_returns_clamped_value_max(self):
        from godot_mcp.tools import meta
        result = await meta.set_effort(10)
        assert "effort=5" in result


class TestGetEffort:
    def setup_method(self):
        import godot_mcp.tools.meta as m
        m._current_effort = 5

    async def test_returns_current_level(self):
        import godot_mcp.tools.meta as m
        m._current_effort = 3
        result = await m.get_effort()
        assert "effort=3" in result

    async def test_default_is_5(self):
        from godot_mcp.tools import meta
        result = await meta.get_effort()
        assert "effort=5" in result

    async def test_returns_tool_count_all(self):
        from godot_mcp.tools import meta
        result = await meta.get_effort()
        assert "tools=all" in result
