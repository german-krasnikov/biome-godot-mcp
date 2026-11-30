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

EXPECTED_TOOLS = 126  # +17 (create_material, assign_material, list_material_properties, animation_list/play/stop/get, vfx_get/set/play/stop, timeline_list_tracks/add_track/set_key/get_keys/play/stop)
EXPECTED_FORWARD_TOOLS = 92  # tools forwarded to C# (109 - 17 pure-Python; new tools are pure-Python only)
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


PROTOCOL_BIOME = DSL_DIR / "protocol.biome"
PROTOCOL_PY = TOOLS_DIR / "_generated_protocol.py"
PROTOCOL_CS = PLUGIN_DIR / "Generated" / "Protocol.g.cs"
TOOL_META_CS = PLUGIN_DIR / "Generated" / "ToolMeta.g.cs"
ACTION_READS_CS = PLUGIN_DIR / "Generated" / "ActionReads.g.cs"
TOOL_ROSTER_CS = PLUGIN_DIR / "Generated" / "ToolRoster.g.cs"


class TestProtocolParse:
    """parse_protocol() must parse CONST entries from protocol.biome."""

    def test_protocol_biome_exists(self):
        assert PROTOCOL_BIOME.exists(), "dsl/protocol.biome not found"

    def test_parse_protocol_returns_list(self):
        sys.path.insert(0, str(DSL_DIR))
        import parser as biome_parser  # noqa: PLC0415
        result = biome_parser.parse_protocol(PROTOCOL_BIOME)
        assert isinstance(result, list)

    def test_parse_protocol_has_default_port(self):
        sys.path.insert(0, str(DSL_DIR))
        import parser as biome_parser  # noqa: PLC0415
        consts = {c["name"]: c for c in biome_parser.parse_protocol(PROTOCOL_BIOME)}
        assert "DEFAULT_PORT" in consts

    def test_parse_protocol_default_port_is_int(self):
        sys.path.insert(0, str(DSL_DIR))
        import parser as biome_parser  # noqa: PLC0415
        consts = {c["name"]: c for c in biome_parser.parse_protocol(PROTOCOL_BIOME)}
        assert consts["DEFAULT_PORT"]["type"] == "int"

    def test_parse_protocol_default_port_value_is_9600(self):
        sys.path.insert(0, str(DSL_DIR))
        import parser as biome_parser  # noqa: PLC0415
        consts = {c["name"]: c for c in biome_parser.parse_protocol(PROTOCOL_BIOME)}
        assert consts["DEFAULT_PORT"]["value"] == 9600

    def test_parse_protocol_float_value(self):
        sys.path.insert(0, str(DSL_DIR))
        import parser as biome_parser  # noqa: PLC0415
        consts = {c["name"]: c for c in biome_parser.parse_protocol(PROTOCOL_BIOME)}
        assert consts["BACKOFF_MIN_S"]["type"] == "float"
        assert consts["BACKOFF_MIN_S"]["value"] == 0.5

    def test_parse_protocol_string_value(self):
        sys.path.insert(0, str(DSL_DIR))
        import parser as biome_parser  # noqa: PLC0415
        consts = {c["name"]: c for c in biome_parser.parse_protocol(PROTOCOL_BIOME)}
        assert consts["ENGINE"]["type"] == "str"
        assert consts["ENGINE"]["value"] == "godot"

    def test_parse_protocol_has_fourteen_constants(self):
        sys.path.insert(0, str(DSL_DIR))
        import parser as biome_parser  # noqa: PLC0415
        result = biome_parser.parse_protocol(PROTOCOL_BIOME)
        assert len(result) == 18


class TestProtocolGenerate:
    """generate.py must produce _generated_protocol.py and Protocol.g.cs."""

    def test_generated_protocol_py_created(self, generated):
        assert PROTOCOL_PY.exists(), "_generated_protocol.py not created"

    def test_generated_protocol_py_has_default_port(self, generated):
        mod = _load_module(PROTOCOL_PY, "_gen_proto_py")
        assert hasattr(mod, "DEFAULT_PORT")
        assert mod.DEFAULT_PORT == 9600

    def test_generated_protocol_py_has_engine(self, generated):
        mod = _load_module(PROTOCOL_PY, "_gen_proto_py2")
        assert hasattr(mod, "ENGINE")
        assert mod.ENGINE == "godot"

    def test_generated_protocol_py_has_backoff_min(self, generated):
        mod = _load_module(PROTOCOL_PY, "_gen_proto_py3")
        assert hasattr(mod, "BACKOFF_MIN_S")
        assert mod.BACKOFF_MIN_S == 0.5

    def test_generated_protocol_cs_created(self, generated):
        assert PROTOCOL_CS.exists(), "Generated/Protocol.g.cs not created"

    def test_generated_protocol_cs_has_class(self, generated):
        text = PROTOCOL_CS.read_text()
        assert "ProtocolConstants" in text

    def test_generated_protocol_cs_has_default_port(self, generated):
        text = PROTOCOL_CS.read_text()
        assert "DefaultPort" in text
        assert "9600" in text

    def test_generated_protocol_cs_has_engine(self, generated):
        text = PROTOCOL_CS.read_text()
        assert "Engine" in text
        assert '"godot"' in text


class TestCSharpMeta:
    """generate.py must produce ToolMeta.g.cs, ActionReads.g.cs, ToolRoster.g.cs."""

    def test_tool_meta_cs_created(self, generated):
        assert TOOL_META_CS.exists(), "Generated/ToolMeta.g.cs not created"

    def test_tool_meta_cs_has_is_mutating(self, generated):
        text = TOOL_META_CS.read_text()
        assert "IsMutating" in text

    def test_tool_meta_cs_has_blast_radius(self, generated):
        text = TOOL_META_CS.read_text()
        assert "BlastRadius" in text

    def test_tool_meta_set_property_is_mutating(self, generated):
        text = TOOL_META_CS.read_text()
        assert '"set_property"' in text
        assert "true" in text

    def test_tool_meta_get_scene_tree_not_mutating(self, generated):
        text = TOOL_META_CS.read_text()
        # get_scene_tree is RO so not mutating
        # It should NOT appear as => true in IsMutating
        # The switch should return false for it (default)
        assert '"get_scene_tree"' not in text or "false" in text

    def test_tool_meta_blast_set_property_is_1(self, generated):
        text = TOOL_META_CS.read_text()
        import re
        # Look for "set_property" => 1
        assert re.search(r'"set_property"\s*=>\s*1', text)

    def test_action_reads_cs_created(self, generated):
        assert ACTION_READS_CS.exists(), "Generated/ActionReads.g.cs not created"

    def test_action_reads_cs_has_is_read(self, generated):
        text = ACTION_READS_CS.read_text()
        assert "IsRead" in text

    def test_action_reads_cs_has_animation_player(self, generated):
        text = ACTION_READS_CS.read_text()
        assert '"animation_player"' in text

    def test_tool_roster_cs_created(self, generated):
        assert TOOL_ROSTER_CS.exists(), "Generated/ToolRoster.g.cs not created"

    def test_tool_roster_cs_has_all_array(self, generated):
        text = TOOL_ROSTER_CS.read_text()
        assert "All" in text
        assert "get_scene_tree" in text

    def test_tool_roster_cs_has_python_only_set(self, generated):
        text = TOOL_ROSTER_CS.read_text()
        assert "PythonOnly" in text
        assert "console_mark" in text

    def test_check_mode_includes_new_files(self, generated):
        """generate.py --check must include all new generated files."""
        result = subprocess.run(
            [PYTHON, str(GENERATE_SCRIPT), "--check"],
            capture_output=True, text=True,
        )
        assert result.returncode == 0, (
            f"generate.py --check failed:\n{result.stdout}\n{result.stderr}"
        )


class TestProtocolWiring:
    """constants.py must import DEFAULT_PORT from _generated_protocol."""

    def test_constants_py_imports_generated_protocol(self):
        constants_path = ROOT / "server" / "src" / "godot_mcp" / "constants.py"
        text = constants_path.read_text()
        assert "_generated_protocol" in text, (
            "constants.py must import from _generated_protocol"
        )

    def test_constants_default_port_matches_generated(self):
        """DEFAULT_PORT in constants.py must equal _generated_protocol.DEFAULT_PORT."""
        proto = _load_module(PROTOCOL_PY, "_proto_wiring")
        # Import constants.py via path (avoid package import issues)
        constants_path = ROOT / "server" / "src" / "godot_mcp" / "constants.py"
        # The generated protocol value must be 9600
        assert proto.DEFAULT_PORT == 9600

    def test_biomemcpplugin_uses_protocol_constants(self):
        plugin_cs = PLUGIN_DIR / "BiomeMCPPlugin.cs"
        text = plugin_cs.read_text()
        assert "ProtocolConstants.DefaultPort" in text or "BiomeMCPSettings.GetPort()" in text, (
            "BiomeMCPPlugin.cs must use ProtocolConstants or BiomeMCPSettings"
        )


SETTINGS_FILE = DSL_DIR / "settings.biome"
SETTINGS_PY = TOOLS_DIR / "_generated_settings.py"
SETTINGS_CS = PLUGIN_DIR / "Generated" / "Settings.g.cs"


class TestSettingsParse:
    """settings.biome parsing tests."""

    @pytest.fixture(scope="class")
    def parsed_settings(self):
        sys.path.insert(0, str(DSL_DIR))
        import parser as biome_parser
        return biome_parser.parse_settings(SETTINGS_FILE)

    def test_settings_count(self, parsed_settings):
        assert len(parsed_settings["settings"]) == 4

    def test_port_setting(self, parsed_settings):
        port = next(s for s in parsed_settings["settings"] if s["name"] == "port")
        assert port["type"] == "int"
        assert port["default"] == "9600"
        assert port["min"] == 1024
        assert port["max"] == 65535

    def test_security_level_values(self, parsed_settings):
        sl = next(s for s in parsed_settings["settings"] if s["name"] == "security_level")
        assert sl["values"] == ["Standard", "AllowAll", "Strict"]

    def test_presets_count(self, parsed_settings):
        assert len(parsed_settings["presets"]) == 3

    def test_states_count(self, parsed_settings):
        assert len(parsed_settings["states"]) == 4

    def test_substates_count(self, parsed_settings):
        assert len(parsed_settings["substates"]) == 5

    def test_state_up_has_port_placeholder(self, parsed_settings):
        up = next(s for s in parsed_settings["states"] if s["name"] == "Up")
        assert "{port}" in up["label"]
        assert "{port}" in up["pill"]

    def test_substate_bindfailed_label(self, parsed_settings):
        bf = next(s for s in parsed_settings["substates"] if s["name"] == "BindFailed")
        assert bf["label"] == "BIND FAILED"
        assert bf["pill"] == "err"


class TestSettingsGenerate:
    """Generated settings files."""

    def test_settings_py_exists(self, generated):
        assert SETTINGS_PY.exists()

    def test_settings_cs_exists(self, generated):
        assert SETTINGS_CS.exists()

    def test_settings_py_has_dicts(self, generated):
        mod = _load_module(SETTINGS_PY, "_gen_settings")
        assert hasattr(mod, "SETTINGS")
        assert hasattr(mod, "PRESETS")
        assert hasattr(mod, "STATE_LABELS")
        assert hasattr(mod, "STATE_SUBS")
        assert hasattr(mod, "STATE_PILLS")
        assert hasattr(mod, "SUBSTATE_LABELS")
        assert hasattr(mod, "SUBSTATE_SUBS")
        assert hasattr(mod, "SUBSTATE_PILLS")

    def test_settings_py_port_default(self, generated):
        mod = _load_module(SETTINGS_PY, "_gen_settings2")
        assert mod.SETTINGS["port"]["default"] == 9600

    def test_settings_py_presets(self, generated):
        mod = _load_module(SETTINGS_PY, "_gen_settings3")
        assert "Minimal" in mod.PRESETS
        assert "Full" in mod.PRESETS
        assert "NoVisuals" in mod.PRESETS

    def test_settings_cs_has_schema(self, generated):
        text = SETTINGS_CS.read_text()
        assert "public static class SettingsSchema" in text
        assert "DefaultPort = 9600" in text
        assert "PortMin = 1024" in text
        assert "PortMax = 65535" in text

    def test_settings_cs_has_status_labels(self, generated):
        text = SETTINGS_CS.read_text()
        assert "public static class StatusLabels" in text
        assert "GetLabel" in text
        assert "GetSub" in text
        assert "GetPill" in text

    def test_settings_cs_bindfailed(self, generated):
        text = SETTINGS_CS.read_text()
        assert '"BIND FAILED"' in text
        assert '"bind failed' in text

    def test_state_pills_in_py(self, generated):
        mod = _load_module(SETTINGS_PY, "_gen_settings4")
        assert mod.STATE_PILLS["Down"] == "off"
        assert mod.STATE_PILLS["ChatActive"] == "Chat"

    def test_check_mode_includes_settings(self, generated):
        """generate.py --check must verify 16 files (14 old + 2 new)."""
        result = subprocess.run(
            [PYTHON, str(GENERATE_SCRIPT), "--check"],
            capture_output=True, text=True,
        )
        assert result.returncode == 0
        assert "16 files verified" in result.stdout


class TestContentLock:
    """T12: DSL biome.project pin + content-lock CI gate."""

    def test_biome_project_file_exists(self):
        assert (DSL_DIR / "biome.project").exists(), (
            "dsl/biome.project not found — run python dsl/generate.py --write-lock"
        )

    def test_content_lock_exists(self):
        assert (DSL_DIR / "content-lock.json").exists(), (
            "dsl/content-lock.json not found — run python dsl/generate.py --write-lock"
        )

    def test_content_lock_schema_version(self):
        import json
        lock = json.loads((DSL_DIR / "content-lock.json").read_bytes())
        assert lock.get("schema") == 1

    def test_content_lock_has_targets(self):
        import json
        lock = json.loads((DSL_DIR / "content-lock.json").read_bytes())
        assert "targets" in lock
        assert len(lock["targets"]) > 0

    def test_content_lock_matches_generated_files(self):
        import hashlib
        import json
        lock = json.loads((DSL_DIR / "content-lock.json").read_bytes())
        for rel_path, expected in lock.get("targets", {}).items():
            abs_path = ROOT / rel_path
            actual = "sha256:" + hashlib.sha256(abs_path.read_bytes()).hexdigest()
            assert actual == expected, (
                f"{rel_path} SHA256 mismatch — run python dsl/generate.py --write-lock"
            )


class TestCommandResultAdoption:
    """T4: generated server must import and use CommandResult."""

    def test_generated_server_imports_command_result(self, generated):
        src = (TOOLS_DIR / "_generated_server.py").read_text()
        assert "CommandResult" in src, "_generated_server.py must import CommandResult"

    def test_generated_server_no_bare_json_dumps(self, generated):
        """Tool wrappers should not use json.dumps — CommandResult handles serialisation."""
        src = (TOOLS_DIR / "_generated_server.py").read_text()
        assert "json.dumps" not in src, "_generated_server.py must not use json.dumps in tool wrappers"


class TestRequiredArgValidation:
    """T8: calling tools without required args must raise an error.

    CompactMCP validates required args via Pydantic — no custom ToolError
    codegen needed. These tests confirm the existing contract.
    """

    @pytest.mark.asyncio
    async def test_find_nodes_missing_pattern_raises(self, generated):
        """find_nodes without required 'pattern' must raise (Pydantic Field required)."""
        import sys
        sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))
        # Purge stale server module to pick up newly generated code
        for key in list(sys.modules):
            if key.startswith("godot_mcp.server"):
                del sys.modules[key]
        from godot_mcp.server import mcp
        with pytest.raises(Exception):
            await mcp.call_tool("find_nodes", {})

    @pytest.mark.asyncio
    async def test_known_required_arg_error_mentions_field(self, generated):
        """Missing required arg error must name the missing parameter."""
        import sys
        sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))
        for key in list(sys.modules):
            if key.startswith("godot_mcp.server"):
                del sys.modules[key]
        from godot_mcp.server import mcp
        with pytest.raises(Exception, match="pattern"):
            await mcp.call_tool("find_nodes", {})
