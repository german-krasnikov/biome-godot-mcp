"""TDD tests for P1.2 Godot C# Editor Plugin structure.

Checks:
1. All expected .cs files exist
2. plugin.cfg parses and has required fields
3. Wire.cs has no Unity/Godot references (pure System.Net)
4. No `using UnityEngine` or `using UnityEditor` anywhere
5. PortFileManager uses ~/.godot-biome-mcp/ports/
6. ConnectionHandler uses CallDeferred for Godot API
7. Dead code (ICommand, PingCommand) is removed
8. CommandRouter does not duplicate ping (handled in ConnectionHandler fast-path)
9. GetSceneTreeCommand escapes id in JSON output
10. BiomeMCPPlugin uses DefaultPort constant instead of magic number
11. ConnectionHandler logs accept errors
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


class TestDeadCodeRemoved:
    def test_icommand_deleted(self):
        """ICommand is unused — CommandRouter uses a static switch, not the interface."""
        assert not (COMMANDS_DIR / "ICommand.cs").exists(), "ICommand.cs is dead code"

    def test_ping_command_deleted(self):
        """PingCommand is unused — ping is fast-pathed in ConnectionHandler."""
        assert not (COMMANDS_DIR / "PingCommand.cs").exists(), "PingCommand.cs is dead code"


class TestCommandRouter:
    def _read(self) -> str:
        return (PLUGIN_ROOT / "CommandRouter.cs").read_text(encoding="utf-8")

    def test_no_ping_case(self):
        """Ping is handled fast-path in ConnectionHandler; no duplicate in CommandRouter."""
        assert '"ping"' not in self._read()


class TestGetSceneTreeCommand:
    def _read(self) -> str:
        return (COMMANDS_DIR / "GetSceneTreeCommand.cs").read_text(encoding="utf-8")

    def test_escapes_id(self):
        """id in JSON output must go through EscapeString to prevent injection."""
        content = self._read()
        assert "EscapeString(id)" in content or "EscapeJson(id)" in content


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

    def test_logs_accept_errors(self):
        """Accept errors must be logged via PrintErr so they're visible in Godot output."""
        assert "PrintErr" in self._read()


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

    def test_has_default_port_const(self):
        """9600 must be a named constant, not a magic number."""
        assert "DefaultPort" in self._read()
