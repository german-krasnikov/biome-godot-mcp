"""TDD tests for P2.7 DSL codegen pipeline (dsl/generate.py, dsl/check.py)."""
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
DSL_DIR = ROOT / "dsl"
BIOME_FILE = DSL_DIR / "godot-tools.biome"
GENERATE_SCRIPT = DSL_DIR / "generate.py"
CHECK_SCRIPT = DSL_DIR / "check.py"
TOOLS_DIR = ROOT / "server" / "src" / "godot_mcp" / "tools"
PLUGIN_DIR = ROOT / "godot-plugin" / "addons" / "biome_mcp"
PYTHON = sys.executable

EXPECTED_TOOLS = 109  # +1 sync_godot
EXPECTED_FORWARD_TOOLS = 92  # tools forwarded to C# (109 - 17 pure-Python)
PURE_PYTHON_TOOLS = {"console_mark", "set_effort", "get_effort", "godot_help", "build_csharp"}


def _load_module(path: Path, name: str):
    """Load a Python file as a module without importing the package."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def parsed_tools():
    """Parse godot-tools.biome once for the whole module."""
    sys.path.insert(0, str(DSL_DIR))
    import parser as biome_parser  # noqa: PLC0415
    tools = biome_parser.parse_biome(BIOME_FILE)
    return tools


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    """Run generate.py once for the module; return returncode + stderr."""
    result = subprocess.run(
        [PYTHON, str(GENERATE_SCRIPT)],
        capture_output=True, text=True,
    )
    return result


class TestBiomeParse:
    def test_biome_file_exists(self):
        assert BIOME_FILE.exists(), "dsl/godot-tools.biome not found"

    def test_parse_returns_list(self, parsed_tools):
        assert isinstance(parsed_tools, list)

    def test_parse_tool_count(self, parsed_tools):
        assert len(parsed_tools) == EXPECTED_TOOLS, (
            f"Expected {EXPECTED_TOOLS} tools, got {len(parsed_tools)}: "
            f"{[t['name'] for t in parsed_tools]}"
        )

    def test_every_tool_has_name(self, parsed_tools):
        for t in parsed_tools:
            assert t.get("name"), f"Tool missing name: {t}"

    def test_every_tool_has_summary(self, parsed_tools):
        for t in parsed_tools:
            assert t.get("summary"), f"Tool {t['name']} missing summary"

    def test_every_tool_has_category(self, parsed_tools):
        for t in parsed_tools:
            assert t.get("category"), f"Tool {t['name']} missing category"

    def test_every_tool_has_effect(self, parsed_tools):
        for t in parsed_tools:
            assert t.get("effect") in ("RO", "RW"), (
                f"Tool {t['name']} has invalid effect: {t.get('effect')}"
            )

    def test_tool_has_args_list(self, parsed_tools):
        for t in parsed_tools:
            assert isinstance(t.get("args", []), list), f"Tool {t['name']} args not a list"

    def test_known_tool_get_scene_tree_present(self, parsed_tools):
        names = {t["name"] for t in parsed_tools}
        assert "get_scene_tree" in names

    def test_known_tool_godot_help_present(self, parsed_tools):
        names = {t["name"] for t in parsed_tools}
        assert "godot_help" in names

    def test_get_scene_tree_has_depth_arg(self, parsed_tools):
        gst = next(t for t in parsed_tools if t["name"] == "get_scene_tree")
        arg_names = [a["name"] for a in gst["args"]]
        assert "depth" in arg_names

    def test_get_scene_tree_depth_default_is_3(self, parsed_tools):
        gst = next(t for t in parsed_tools if t["name"] == "get_scene_tree")
        depth = next(a for a in gst["args"] if a["name"] == "depth")
        assert depth["default"] == 3

    def test_level_annotation_present(self, parsed_tools):
        valid_levels = {1, 2, 3, 4, 5, "ALWAYS"}
        for t in parsed_tools:
            assert "level" in t, f"Tool {t['name']} missing level"
            assert t["level"] in valid_levels, (
                f"Tool {t['name']} has invalid level {t['level']!r}"
            )


class TestGenerate:
    def test_generate_exits_zero(self, generated):
        assert generated.returncode == 0, (
            f"generate.py failed:\n{generated.stderr}"
        )

    def test_catalog_file_created(self, generated):
        assert (TOOLS_DIR / "_generated_catalog.py").exists()

    def test_help_file_created(self, generated):
        assert (TOOLS_DIR / "_generated_help.py").exists()

    def test_effort_levels_file_created(self, generated):
        assert (TOOLS_DIR / "_generated_effort_levels.py").exists()

    def test_catalog_has_tool_catalog_dict(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_catalog.py", "_gen_cat")
        assert hasattr(mod, "TOOL_CATALOG")
        assert isinstance(mod.TOOL_CATALOG, dict)

    def test_catalog_has_expected_count(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_catalog.py", "_gen_cat2")
        assert len(mod.TOOL_CATALOG) == EXPECTED_TOOLS

    def test_catalog_entry_has_required_keys(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_catalog.py", "_gen_cat3")
        entry = mod.TOOL_CATALOG["get_scene_tree"]
        for key in ("name", "category", "effect", "summary", "args"):
            assert key in entry, f"TOOL_CATALOG entry missing '{key}'"

    def test_help_file_has_tool_docs(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_help.py", "_gen_help")
        assert hasattr(mod, "TOOL_DOCS")
        assert isinstance(mod.TOOL_DOCS, dict)

    def test_help_tool_docs_has_expected_count(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_help.py", "_gen_help2")
        assert len(mod.TOOL_DOCS) == EXPECTED_TOOLS

    def test_help_entry_has_summary(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_help.py", "_gen_help3")
        for name, doc in mod.TOOL_DOCS.items():
            assert "summary" in doc, f"TOOL_DOCS[{name}] missing summary"

    def test_help_entry_has_args(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_help.py", "_gen_help4")
        for name, doc in mod.TOOL_DOCS.items():
            assert "args" in doc, f"TOOL_DOCS[{name}] missing args"

    def test_help_entry_has_example(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_help.py", "_gen_help5")
        for name, doc in mod.TOOL_DOCS.items():
            assert "example" in doc, f"TOOL_DOCS[{name}] missing example"

    def test_effort_levels_has_effort_levels_dict(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_effort_levels.py", "_gen_eff")
        assert hasattr(mod, "EFFORT_LEVELS")
        assert isinstance(mod.EFFORT_LEVELS, dict)

    def test_effort_levels_has_5_levels(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_effort_levels.py", "_gen_eff2")
        assert len(mod.EFFORT_LEVELS) == 5

    def test_effort_level_5_is_none(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_effort_levels.py", "_gen_eff3")
        assert mod.EFFORT_LEVELS[5] is None

    def test_effort_level_1_has_5_tools(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_effort_levels.py", "_gen_eff4")
        assert len(mod.EFFORT_LEVELS[1]) == 5

    def test_effort_level_1_contains_essentials(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_effort_levels.py", "_gen_eff5")
        essentials = {"get_scene_tree", "set_property", "godot_screenshot",
                      "get_console", "godot_batch"}
        assert essentials.issubset(set(mod.EFFORT_LEVELS[1]))


class TestParity:
    def test_check_exits_zero(self):
        result = subprocess.run(
            [PYTHON, str(CHECK_SCRIPT)],
            capture_output=True, text=True,
        )
        assert result.returncode == 0, (
            f"check.py reported mismatches:\n{result.stdout}\n{result.stderr}"
        )

    def test_check_reports_zero_mismatches(self):
        result = subprocess.run(
            [PYTHON, str(CHECK_SCRIPT)],
            capture_output=True, text=True,
        )
        assert "mismatches=0" in result.stdout, (
            f"Expected 'mismatches=0' in output:\n{result.stdout}"
        )


class TestRoundTrip:
    def test_catalog_tool_names_match_biome(self, parsed_tools, generated):
        biome_names = {t["name"] for t in parsed_tools}
        mod = _load_module(TOOLS_DIR / "_generated_catalog.py", "_gen_rt")
        catalog_names = set(mod.TOOL_CATALOG.keys())
        assert biome_names == catalog_names

    def test_help_tool_names_match_biome(self, parsed_tools, generated):
        biome_names = {t["name"] for t in parsed_tools}
        mod = _load_module(TOOLS_DIR / "_generated_help.py", "_gen_rt2")
        help_names = set(mod.TOOL_DOCS.keys())
        assert biome_names == help_names


class TestCodegenKeywords:
    """Parser must handle FORWARD / HANDLER / MODULE / FUNC / CMD / ARG AS."""

    def test_all_tools_have_module(self, parsed_tools):
        for t in parsed_tools:
            assert t.get("module"), f"Tool {t['name']} missing MODULE"

    def test_forward_tools_count(self, parsed_tools):
        forward = [t for t in parsed_tools if t.get("forward")]
        assert len(forward) == EXPECTED_FORWARD_TOOLS, (
            f"Expected {EXPECTED_FORWARD_TOOLS} FORWARD tools, got {len(forward)}"
        )

    def test_pure_python_tools_have_no_forward(self, parsed_tools):
        for t in parsed_tools:
            if t["name"] in PURE_PYTHON_TOOLS:
                assert not t.get("forward"), f"{t['name']} should not have FORWARD"

    def test_forward_tools_have_handler(self, parsed_tools):
        for t in parsed_tools:
            if t.get("forward"):
                assert t.get("handler"), f"FORWARD tool {t['name']} missing HANDLER"

    def test_known_forward_tool_has_handler(self, parsed_tools):
        gst = next(t for t in parsed_tools if t["name"] == "get_scene_tree")
        assert gst.get("forward") is True
        assert gst.get("handler") == "GetSceneTreeCommand"

    def test_known_module_mapping(self, parsed_tools):
        gst = next(t for t in parsed_tools if t["name"] == "get_scene_tree")
        assert gst.get("module") == "scene"

    def test_func_override_for_godot_screenshot(self, parsed_tools):
        ss = next(t for t in parsed_tools if t["name"] == "godot_screenshot")
        assert ss.get("func") == "screenshot"

    def test_cmd_override_for_godot_screenshot(self, parsed_tools):
        ss = next(t for t in parsed_tools if t["name"] == "godot_screenshot")
        assert ss.get("cmd") == "screenshot"

    def test_cmd_override_for_godot_batch(self, parsed_tools):
        b = next(t for t in parsed_tools if t["name"] == "godot_batch")
        assert b.get("cmd") == "batch"

    def test_arg_internal_name_for_create_node(self, parsed_tools):
        cn = next(t for t in parsed_tools if t["name"] == "create_node")
        node_type_arg = next(a for a in cn["args"] if a["name"] == "node_type")
        assert node_type_arg.get("internal_name") == "type"


class TestGenerateServer:
    """generate.py must produce _generated_server.py with register_all()."""

    def test_generated_server_file_created(self, generated):
        assert (TOOLS_DIR / "_generated_server.py").exists(), (
            "_generated_server.py not found after generate.py"
        )

    def test_generated_server_has_register_all(self, generated):
        text = (TOOLS_DIR / "_generated_server.py").read_text()
        assert "def register_all(" in text

    def test_generated_server_tool_count(self, generated):
        text = (TOOLS_DIR / "_generated_server.py").read_text()
        count = text.count("@mcp.tool()")
        assert count == EXPECTED_TOOLS, (
            f"Expected {EXPECTED_TOOLS} @mcp.tool() in _generated_server.py, got {count}"
        )

    def test_generated_server_has_known_tool(self, generated):
        text = (TOOLS_DIR / "_generated_server.py").read_text()
        assert "async def get_scene_tree(" in text

    def test_generated_server_has_pure_python_tool(self, generated):
        text = (TOOLS_DIR / "_generated_server.py").read_text()
        assert "async def set_effort(" in text


class TestGenerateRouter:
    """generate.py must produce CommandRouter.g.cs with DispatchGenerated()."""

    def test_generated_router_file_created(self, generated):
        assert (PLUGIN_DIR / "Generated" / "CommandRouter.g.cs").exists(), (
            "Generated/CommandRouter.g.cs not found after generate.py"
        )

    def test_generated_router_has_dispatch_generated(self, generated):
        text = (PLUGIN_DIR / "Generated" / "CommandRouter.g.cs").read_text()
        assert "DispatchGenerated" in text

    def test_generated_router_has_expected_cmd_count(self, generated):
        text = (PLUGIN_DIR / "Generated" / "CommandRouter.g.cs").read_text()
        # Each cmd is a case in the switch: "cmd_name" =>
        import re
        cases = re.findall(r'"(\w+)"\s*=>', text)
        assert len(cases) == EXPECTED_FORWARD_TOOLS, (
            f"Expected {EXPECTED_FORWARD_TOOLS} cmd cases in router, got {len(cases)}"
        )

    def test_generated_router_has_known_cmd(self, generated):
        text = (PLUGIN_DIR / "Generated" / "CommandRouter.g.cs").read_text()
        assert '"get_scene_tree"' in text

    def test_generated_router_uses_screenshot_cmd(self, generated):
        """godot_screenshot should use cmd 'screenshot' (CMD override)."""
        text = (PLUGIN_DIR / "Generated" / "CommandRouter.g.cs").read_text()
        assert '"screenshot"' in text
        assert '"godot_screenshot"' not in text


class TestCheckMode:
    """generate.py --check exits 0 when generated files are up-to-date."""

    def test_check_mode_exits_zero_after_generate(self, generated):
        result = subprocess.run(
            [PYTHON, str(GENERATE_SCRIPT), "--check"],
            capture_output=True, text=True,
        )
        assert result.returncode == 0, (
            f"generate.py --check failed:\n{result.stdout}\n{result.stderr}"
        )

    def test_check_mode_reports_ok(self, generated):
        result = subprocess.run(
            [PYTHON, str(GENERATE_SCRIPT), "--check"],
            capture_output=True, text=True,
        )
        assert "ok" in result.stdout.lower() or "up-to-date" in result.stdout.lower(), (
            f"Expected ok/up-to-date in output:\n{result.stdout}"
        )


class TestExtendedKeywords:
    """Parser must handle TAG / BLAST / EXPECT / READ / ACTION keywords."""

    def test_every_tool_has_tags_field(self, parsed_tools):
        for t in parsed_tools:
            assert "tags" in t, f"Tool {t['name']} missing tags field"
            assert isinstance(t["tags"], list)

    def test_every_tool_has_blast_field(self, parsed_tools):
        for t in parsed_tools:
            assert "blast" in t, f"Tool {t['name']} missing blast field"

    def test_every_tool_has_expect_field(self, parsed_tools):
        for t in parsed_tools:
            assert "expect" in t, f"Tool {t['name']} missing expect field"

    def test_every_tool_has_reads_field(self, parsed_tools):
        for t in parsed_tools:
            assert "reads" in t, f"Tool {t['name']} missing reads field"
            assert isinstance(t["reads"], list)

    def test_every_tool_has_actions_field(self, parsed_tools):
        for t in parsed_tools:
            assert "actions" in t, f"Tool {t['name']} missing actions field"
            assert isinstance(t["actions"], list)

    def test_set_property_has_blast_1(self, parsed_tools):
        sp = next(t for t in parsed_tools if t["name"] == "set_property")
        assert sp["blast"] == 1

    def test_set_property_has_tag_undo(self, parsed_tools):
        sp = next(t for t in parsed_tools if t["name"] == "set_property")
        assert "undo" in sp["tags"]

    def test_set_property_has_expect_ok(self, parsed_tools):
        sp = next(t for t in parsed_tools if t["name"] == "set_property")
        assert sp["expect"] == "ok"

    def test_delete_node_has_blast_4(self, parsed_tools):
        dn = next(t for t in parsed_tools if t["name"] == "delete_node")
        assert dn["blast"] == 4

    def test_export_project_has_blast_5(self, parsed_tools):
        ep = next(t for t in parsed_tools if t["name"] == "export_project")
        assert ep["blast"] == 5

    def test_animation_player_has_actions(self, parsed_tools):
        ap = next(t for t in parsed_tools if t["name"] == "animation_player")
        assert "play" in ap["actions"]
        assert "get" in ap["actions"]

    def test_animation_player_has_read_get(self, parsed_tools):
        ap = next(t for t in parsed_tools if t["name"] == "animation_player")
        assert "get" in ap["reads"]

    def test_ro_tools_have_no_blast(self, parsed_tools):
        for t in parsed_tools:
            if t["effect"] == "RO":
                assert t["blast"] is None, f"RO tool {t['name']} should have no BLAST"


class TestSafetyGenerate:
    """generate.py must produce _generated_reads/blast/tags/expect.py files."""

    def test_generated_reads_file_created(self, generated):
        assert (TOOLS_DIR / "_generated_reads.py").exists()

    def test_generated_blast_file_created(self, generated):
        assert (TOOLS_DIR / "_generated_blast.py").exists()

    def test_generated_tags_file_created(self, generated):
        assert (TOOLS_DIR / "_generated_tags.py").exists()

    def test_generated_expect_file_created(self, generated):
        assert (TOOLS_DIR / "_generated_expect.py").exists()

    def test_reads_has_action_reads_dict(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_reads.py", "_gen_reads")
        assert hasattr(mod, "ACTION_READS")
        assert isinstance(mod.ACTION_READS, dict)

    def test_blast_has_blast_radius_dict(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_blast.py", "_gen_blast")
        assert hasattr(mod, "BLAST_RADIUS")
        assert isinstance(mod.BLAST_RADIUS, dict)

    def test_tags_has_tool_tags_dict(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_tags.py", "_gen_tags")
        assert hasattr(mod, "TOOL_TAGS")
        assert isinstance(mod.TOOL_TAGS, dict)

    def test_expect_has_expect_rules_dict(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_expect.py", "_gen_expect")
        assert hasattr(mod, "EXPECT_RULES")
        assert isinstance(mod.EXPECT_RULES, dict)

    def test_blast_set_property_is_1(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_blast.py", "_gen_blast2")
        assert mod.BLAST_RADIUS["set_property"] == 1

    def test_blast_delete_node_is_4(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_blast.py", "_gen_blast3")
        assert mod.BLAST_RADIUS["delete_node"] == 4

    def test_tags_set_property_has_undo(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_tags.py", "_gen_tags2")
        assert "undo" in mod.TOOL_TAGS["set_property"]

    def test_expect_set_property_is_ok(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_expect.py", "_gen_expect2")
        assert mod.EXPECT_RULES["set_property"] == "ok"

    def test_reads_animation_player_has_get(self, generated):
        mod = _load_module(TOOLS_DIR / "_generated_reads.py", "_gen_reads2")
        assert "get" in mod.ACTION_READS["animation_player"]

    def test_blast_only_has_rw_tools(self, generated):
        """BLAST_RADIUS must only contain RW tools."""
        sys.path.insert(0, str(DSL_DIR))
        import parser as biome_parser  # noqa: PLC0415
        tools = biome_parser.parse_biome(BIOME_FILE)
        ro_names = {t["name"] for t in tools if t["effect"] == "RO"}
        mod = _load_module(TOOLS_DIR / "_generated_blast.py", "_gen_blast4")
        for name in mod.BLAST_RADIUS:
            assert name not in ro_names, f"RO tool {name} in BLAST_RADIUS"


class TestConsistency:
    """Invariant checks across parse + codegen."""

    def test_blast_only_on_rw_tools(self, parsed_tools):
        for t in parsed_tools:
            if t["blast"] is not None:
                assert t["effect"] == "RW", (
                    f"RO tool {t['name']} has BLAST {t['blast']}"
                )

    def test_read_actions_subset_of_actions(self, parsed_tools):
        for t in parsed_tools:
            for r in t["reads"]:
                assert r in t["actions"], (
                    f"Tool {t['name']}: READ {r!r} not in ACTION list {t['actions']}"
                )

    def test_multi_action_tools_have_reads(self, parsed_tools):
        for t in parsed_tools:
            if len(t["actions"]) > 1:
                assert len(t["reads"]) > 0, (
                    f"Multi-action tool {t['name']} has no READ"
                )

    def test_undo_tagged_tools_are_rw(self, parsed_tools):
        for t in parsed_tools:
            if "undo" in t["tags"]:
                assert t["effect"] == "RW", (
                    f"RO tool {t['name']} has undo tag"
                )
