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
PYTHON = sys.executable

EXPECTED_TOOLS = 55  # updated after adding 11 P1 batch-2 tools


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
