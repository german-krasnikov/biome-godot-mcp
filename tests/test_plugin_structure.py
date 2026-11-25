"""TDD tests for P1.2 Godot C# Editor Plugin structure.

Checks:
1. All expected .cs files exist
2. plugin.cfg parses and has required fields
3. Wire.cs has no Unity/Godot references (pure System.Net)
4. No `using UnityEngine` or `using UnityEditor` anywhere
5. PingCommand returns pong
6. PortFileManager uses ~/.godot-biome-mcp/ports/
7. ConnectionHandler uses CallDeferred for Godot API
"""
import configparser
from pathlib import Path

import pytest

PLUGIN_ROOT = Path(__file__).parent.parent / "godot-plugin" / "addons" / "biome_mcp"
COMMANDS_DIR = PLUGIN_ROOT / "Commands"


EXPECTED_FILES = [
    PLUGIN_ROOT / "plugin.cfg",
    PLUGIN_ROOT / "BiomeMCPPlugin.cs",
    PLUGIN_ROOT / "ConnectionHandler.cs",
    PLUGIN_ROOT / "CommandRouter.cs",
    PLUGIN_ROOT / "Wire.cs",
    PLUGIN_ROOT / "JsonHelper.cs",
    PLUGIN_ROOT / "PortFileManager.cs",
    COMMANDS_DIR / "ICommand.cs",
    COMMANDS_DIR / "PingCommand.cs",
    COMMANDS_DIR / "EditorCommand.cs",
    COMMANDS_DIR / "GetSceneTreeCommand.cs",
]


class TestFileExistence:
    @pytest.mark.parametrize("path", EXPECTED_FILES, ids=lambda p: p.name)
    def test_file_exists(self, path):
        assert path.exists(), f"Missing: {path}"


class TestPluginCfg:
    def test_parses_as_ini(self):
        cfg = configparser.ConfigParser()
        cfg.read(str(PLUGIN_ROOT / "plugin.cfg"))
        assert "plugin" in cfg

    def test_has_name(self):
        cfg = configparser.ConfigParser()
        cfg.read(str(PLUGIN_ROOT / "plugin.cfg"))
        assert cfg["plugin"]["name"].strip('"') == "Biome MCP"

    def test_has_script(self):
        cfg = configparser.ConfigParser()
        cfg.read(str(PLUGIN_ROOT / "plugin.cfg"))
        assert cfg["plugin"]["script"].strip('"') == "BiomeMCPPlugin.cs"

    def test_has_version(self):
        cfg = configparser.ConfigParser()
        cfg.read(str(PLUGIN_ROOT / "plugin.cfg"))
        assert "version" in cfg["plugin"]


class TestWireCs:
    def _read(self) -> str:
        return (PLUGIN_ROOT / "Wire.cs").read_text(encoding="utf-8")

    def test_no_using_unity_engine(self):
        assert "using UnityEngine" not in self._read()

    def test_no_using_unity_editor(self):
        assert "using UnityEditor" not in self._read()

    def test_no_using_godot(self):
        """Wire.cs must be pure System.Net — no Godot dependency."""
        assert "using Godot" not in self._read()

    def test_has_read_exact_async(self):
        assert "ReadExactAsync" in self._read()

    def test_has_send_async(self):
        assert "SendAsync" in self._read()

    def test_uses_binary_primitives(self):
        assert "BinaryPrimitives" in self._read()


class TestNoUnityReferences:
    def _all_cs_files(self):
        return list(PLUGIN_ROOT.rglob("*.cs"))

    def test_no_unity_engine_anywhere(self):
        for f in self._all_cs_files():
            content = f.read_text(encoding="utf-8")
            assert "using UnityEngine" not in content, f"UnityEngine in {f.name}"

    def test_no_unity_editor_anywhere(self):
        for f in self._all_cs_files():
            content = f.read_text(encoding="utf-8")
            assert "using UnityEditor" not in content, f"UnityEditor in {f.name}"

    def test_no_unity_namespace_anywhere(self):
        for f in self._all_cs_files():
            content = f.read_text(encoding="utf-8")
            assert "namespace UnityMCP" not in content, f"UnityMCP namespace in {f.name}"


class TestJsonHelper:
    def _read(self) -> str:
        return (PLUGIN_ROOT / "JsonHelper.cs").read_text(encoding="utf-8")

    def test_has_ok_method(self):
        assert "static string Ok(" in self._read() or "string Ok(" in self._read()

    def test_has_error_method(self):
        assert "static string Error(" in self._read() or "string Error(" in self._read()

    def test_has_extract_string(self):
        assert "ExtractString" in self._read()

    def test_no_godot_reference(self):
        assert "using Godot" not in self._read()

    def test_no_unity_reference(self):
        assert "using Unity" not in self._read()


class TestPingCommand:
    def _read(self) -> str:
        return (COMMANDS_DIR / "PingCommand.cs").read_text(encoding="utf-8")

    def test_returns_pong(self):
        assert "pong" in self._read()


class TestPortFileManager:
    def _read(self) -> str:
        return (PLUGIN_ROOT / "PortFileManager.cs").read_text(encoding="utf-8")

    def test_uses_godot_biome_mcp_dir(self):
        assert ".godot-biome-mcp" in self._read()

    def test_uses_ports_subdir(self):
        assert '"ports"' in self._read() or "ports" in self._read()

    def test_no_unity_biome_mcp_dir(self):
        assert ".unity-biome-mcp" not in self._read()

    def test_has_write_method(self):
        assert "Write" in self._read()

    def test_has_remove_method(self):
        assert "Remove" in self._read()


class TestConnectionHandler:
    def _read(self) -> str:
        return (PLUGIN_ROOT / "ConnectionHandler.cs").read_text(encoding="utf-8")

    def test_uses_call_deferred(self):
        """Godot API calls must go through CallDeferred."""
        assert "CallDeferred" in self._read()

    def test_uses_callable_from(self):
        assert "Callable.From" in self._read()

    def test_has_start_method(self):
        assert "void Start(" in self._read()

    def test_has_stop_method(self):
        assert "void Stop(" in self._read()

    def test_has_accept_loop(self):
        assert "AcceptLoop" in self._read()

    def test_has_tcp_listener(self):
        assert "TcpListener" in self._read()


class TestBiomeMCPPlugin:
    def _read(self) -> str:
        return (PLUGIN_ROOT / "BiomeMCPPlugin.cs").read_text(encoding="utf-8")

    def test_has_tool_attribute(self):
        assert "[Tool]" in self._read()

    def test_extends_editor_plugin(self):
        assert "EditorPlugin" in self._read()

    def test_has_enter_tree(self):
        assert "_EnterTree" in self._read()

    def test_has_exit_tree(self):
        assert "_ExitTree" in self._read()

    def test_uses_godot(self):
        assert "using Godot" in self._read()
