"""TDD tests for P1.2 + P1.3 + P2.1 + P2.2 + P2.6 Godot C# Editor Plugin structure.

Checks:
1. All expected .cs files exist
2. plugin.cfg parses and has required fields
3. Wire.cs has no Unity/Godot references (pure System.Net)
4. No `using UnityEngine` or `using UnityEditor` anywhere
5. PortFileManager uses ~/.biome-godot-mcp/ports/
6. ConnectionHandler uses CallDeferred for Godot API
7. Dead code (ICommand, PingCommand) is removed
8. CommandRouter does not duplicate ping (handled in ConnectionHandler fast-path)
9. GetSceneTreeCommand escapes id in JSON output
10. BiomeMCPPlugin uses DefaultPort constant instead of magic number
11. ConnectionHandler logs accept errors
--- P1.3 additions ---
12. SceneCommands.cs: get_scene_tree with depth, find_nodes
13. NodeCommands.cs: get_node_properties, set_property, create_node, delete_node
14. ConsoleCommands.cs: get_console, console_mark, get_console_since
15. ScreenshotCommands.cs: screenshot
16. CommandRouter handles all new commands
--- P2.1 additions ---
17. SignalCommands.cs: list_signals, wire_signal, get_signal_connections
18. CommandRouter handles all signal commands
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
    # P1.3 new command files
    COMMANDS_DIR / "SceneCommands.cs",
    COMMANDS_DIR / "NodeCommands.cs",
    COMMANDS_DIR / "ConsoleCommands.cs",
    COMMANDS_DIR / "ScreenshotCommands.cs",
    COMMANDS_DIR / "BatchCommand.cs",
    # P2.1 signal commands
    COMMANDS_DIR / "SignalCommands.cs",
    # P2.2 asset + material commands
    COMMANDS_DIR / "AssetCommands.cs",
    COMMANDS_DIR / "MaterialCommands.cs",
    # P2.6 headless commands
    COMMANDS_DIR / "HeadlessCommands.cs",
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
        """id in JSON output must go through EscapeString or JsonHelper.Ok (which escapes internally)."""
        content = self._read()
        assert ("EscapeString(id)" in content or "EscapeJson(id)" in content
                or "JsonHelper.Ok(id" in content)


class TestPortFileManager:
    def _read(self) -> str:
        return (PLUGIN_ROOT / "PortFileManager.cs").read_text(encoding="utf-8")

    def test_uses_biome_godot_mcp_dir(self):
        assert ".biome-godot-mcp" in self._read()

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
        """9600 must be a named constant or settings call, not a magic number."""
        text = self._read()
        assert "DefaultPort" in text or "BiomeMCPSettings.GetPort()" in text


# =============================================================================
# P1.3: New command files
# =============================================================================

class TestSceneCommands:
    def _read(self) -> str:
        return (COMMANDS_DIR / "SceneCommands.cs").read_text(encoding="utf-8")

    def test_has_find_nodes_handler(self):
        assert "find_nodes" in self._read()

    def test_no_unused_depth_parameter(self):
        # depth was unused in find_nodes (FindChildren handles recursive internally); removed in review
        assert "int depth" not in self._read()

    def test_no_unity_references(self):
        content = self._read()
        assert "using UnityEngine" not in content
        assert "using UnityEditor" not in content

    def test_uses_find_children(self):
        assert "FindChildren" in self._read()

    def test_uses_editor_interface(self):
        assert "EditorInterface" in self._read()


class TestNodeCommands:
    def _read(self) -> str:
        return (COMMANDS_DIR / "NodeCommands.cs").read_text(encoding="utf-8")

    def test_has_get_node_properties(self):
        assert "get_node_properties" in self._read()

    def test_has_set_property(self):
        assert "set_property" in self._read()

    def test_has_create_node(self):
        assert "create_node" in self._read()

    def test_has_delete_node(self):
        assert "delete_node" in self._read()

    def test_uses_get_property_list(self):
        assert "GetPropertyList" in self._read()

    def test_uses_queue_free(self):
        assert "QueueFree" in self._read()

    def test_no_unity_references(self):
        content = self._read()
        assert "using UnityEngine" not in content
        assert "using UnityEditor" not in content


class TestConsoleCommands:
    def _read(self) -> str:
        return (COMMANDS_DIR / "ConsoleCommands.cs").read_text(encoding="utf-8")

    def test_has_get_console(self):
        assert "get_console" in self._read()

    def test_has_console_mark(self):
        assert "console_mark" in self._read()

    def test_has_get_console_since(self):
        assert "get_console_since" in self._read()

    def test_has_log_buffer(self):
        """Must maintain a static log buffer."""
        content = self._read()
        assert "List<" in content or "Queue<" in content or "entries" in content.lower()

    def test_no_unity_references(self):
        content = self._read()
        assert "using UnityEngine" not in content
        assert "using UnityEditor" not in content


class TestScreenshotCommands:
    def _read(self) -> str:
        return (COMMANDS_DIR / "ScreenshotCommands.cs").read_text(encoding="utf-8")

    def test_has_screenshot_handler(self):
        assert "screenshot" in self._read()

    def test_uses_editor_viewport(self):
        content = self._read()
        # Either EditorViewport3D or SubViewport or RenderingServer
        assert "Viewport" in content or "RenderingServer" in content

    def test_returns_base64(self):
        content = self._read()
        assert "Base64" in content or "base64" in content.lower() or "Convert.ToBase64" in content

    def test_no_unity_references(self):
        content = self._read()
        assert "using UnityEngine" not in content
        assert "using UnityEditor" not in content


class TestCommandRouterP13:
    def _read(self) -> str:
        cs = (PLUGIN_ROOT / "CommandRouter.cs").read_text(encoding="utf-8")
        gen = (PLUGIN_ROOT / "Generated" / "CommandRouter.g.cs").read_text(encoding="utf-8")
        return cs + gen

    def test_handles_find_nodes(self):
        assert "find_nodes" in self._read()

    def test_handles_get_node_properties(self):
        assert "get_node_properties" in self._read()

    def test_handles_set_property(self):
        assert "set_property" in self._read()

    def test_handles_create_node(self):
        assert "create_node" in self._read()

    def test_handles_delete_node(self):
        assert "delete_node" in self._read()

    def test_handles_get_console(self):
        assert "get_console" in self._read()

    def test_does_not_dispatch_python_only_mark_console(self):
        assert '"mark_console" =>' not in self._read()

    def test_handles_get_console_since(self):
        assert "get_console_since" in self._read()

    def test_handles_screenshot(self):
        assert "screenshot" in self._read()

    def test_handles_batch(self):
        assert "batch" in self._read()

    def test_console_mark_removed_as_route(self):
        # console_mark is pure Python; it may appear in comments but not as a case
        content = self._read()
        assert '"console_mark"' not in content


class TestBatchCommand:
    def _read(self) -> str:
        return (COMMANDS_DIR / "BatchCommand.cs").read_text(encoding="utf-8")

    def test_has_batch_handler(self):
        assert "BatchCommand" in self._read()

    def test_dispatches_via_command_router(self):
        assert "CommandRouter" in self._read()

    def test_formats_results_with_index(self):
        content = self._read()
        # Result format: [1] ok:... or [N]
        assert "[{i" in content or "[i +" in content or '"[{"' in content or "i + 1" in content

    def test_reads_nested_batch_arguments_as_json(self):
        assert 'args["ops"] is not JsonArray' in self._read()


class TestNodeCommandsUndoRedo:
    def _read(self) -> str:
        return (COMMANDS_DIR / "NodeCommands.cs").read_text(encoding="utf-8")

    def test_uses_undo_redo_for_set_property(self):
        assert "PropertyValue.Set(" in self._read()
        content = (COMMANDS_DIR / "PropertyValue.cs").read_text(encoding="utf-8")
        assert "CreateAction" in content
        assert "AddDoProperty" in content
        assert "AddUndoProperty" in content

    def test_uses_undo_redo_for_create_node(self):
        content = self._read()
        assert "AddDoMethod" in content

    def test_uses_undo_redo_for_delete_node(self):
        content = self._read()
        assert "AddUndoMethod" in content


# =============================================================================
# P2.1: Signal commands
# =============================================================================

class TestSignalCommands:
    def _read(self) -> str:
        return (COMMANDS_DIR / "SignalCommands.cs").read_text(encoding="utf-8")

    def test_has_list_signals(self):
        assert "list_signals" in self._read()

    def test_has_wire_signal(self):
        assert "wire_signal" in self._read()

    def test_has_get_signal_connections(self):
        assert "get_signal_connections" in self._read()

    def test_uses_get_signal_list(self):
        assert "GetSignalList" in self._read()

    def test_uses_connect(self):
        assert ".Connect(" in self._read()

    def test_uses_get_signal_connection_list(self):
        assert "GetSignalConnectionList" in self._read()

    def test_uses_undo_redo_for_wire(self):
        content = self._read()
        assert "CreateAction" in content
        assert "AddDoMethod" in content
        assert "AddUndoMethod" in content

    def test_no_unity_references(self):
        content = self._read()
        assert "using UnityEngine" not in content
        assert "using UnityEditor" not in content


class TestCommandRouterP21:
    def _read(self) -> str:
        cs = (PLUGIN_ROOT / "CommandRouter.cs").read_text(encoding="utf-8")
        gen = (PLUGIN_ROOT / "Generated" / "CommandRouter.g.cs").read_text(encoding="utf-8")
        return cs + gen

    def test_handles_list_signals(self):
        assert "list_signals" in self._read()

    def test_handles_wire_signal(self):
        assert "wire_signal" in self._read()

    def test_handles_get_signal_connections(self):
        assert "get_signal_connections" in self._read()


# =============================================================================
# P2.2: Asset + Material commands
# =============================================================================

class TestAssetCommands:
    def _read(self) -> str:
        return (COMMANDS_DIR / "AssetCommands.cs").read_text(encoding="utf-8")

    def test_has_list_assets(self):
        assert "list_assets" in self._read()

    def test_has_get_asset_info(self):
        assert "get_asset_info" in self._read()

    def test_has_create_resource(self):
        assert "create_resource" in self._read()

    def test_has_import_asset(self):
        assert "import_asset" in self._read()

    def test_uses_editor_file_system(self):
        assert "EditorFileSystem" in self._read()

    def test_uses_resource_saver(self):
        assert "ResourceSaver" in self._read()

    def test_no_unity_references(self):
        content = self._read()
        assert "using UnityEngine" not in content
        assert "using UnityEditor" not in content


class TestMaterialCommands:
    def _read(self) -> str:
        return (COMMANDS_DIR / "MaterialCommands.cs").read_text(encoding="utf-8")

    def test_has_get_material(self):
        assert "get_material" in self._read()

    def test_has_set_material_property(self):
        assert "set_material_property" in self._read()

    def test_uses_resource_loader(self):
        assert "ResourceLoader" in self._read()

    def test_uses_resource_saver(self):
        assert "ResourceSaver" in self._read()

    def test_uses_undo_redo(self):
        # PropertyValue.Set registers the undo step.
        assert "PropertyValue.Set(" in self._read()

    def test_no_unity_references(self):
        content = self._read()
        assert "using UnityEngine" not in content
        assert "using UnityEditor" not in content


class TestCommandRouterP22:
    def _read(self) -> str:
        cs = (PLUGIN_ROOT / "CommandRouter.cs").read_text(encoding="utf-8")
        gen = (PLUGIN_ROOT / "Generated" / "CommandRouter.g.cs").read_text(encoding="utf-8")
        return cs + gen

    def test_handles_list_assets(self):
        assert "list_assets" in self._read()

    def test_handles_get_asset_info(self):
        assert "get_asset_info" in self._read()

    def test_handles_create_resource(self):
        assert "create_resource" in self._read()

    def test_handles_import_asset(self):
        assert "import_asset" in self._read()

    def test_handles_get_material(self):
        assert "get_material" in self._read()

    def test_handles_set_material_property(self):
        assert "set_material_property" in self._read()


# =============================================================================
# P2.6: Headless commands
# =============================================================================

class TestHeadlessCommands:
    def _read(self) -> str:
        return (COMMANDS_DIR / "HeadlessCommands.cs").read_text(encoding="utf-8")

    def test_file_exists(self):
        assert (COMMANDS_DIR / "HeadlessCommands.cs").exists()

    def test_has_get_editor_mode(self):
        assert "get_editor_mode" in self._read()

    def test_uses_display_server(self):
        assert "DisplayServer" in self._read()

    def test_returns_headless_or_gui(self):
        content = self._read()
        assert "headless" in content.lower()
        assert "gui" in content.lower()

    def test_has_get_project_path(self):
        assert "get_project_path" in self._read()

    def test_uses_project_settings(self):
        assert "ProjectSettings" in self._read()

    def test_no_unity_references(self):
        content = self._read()
        assert "using UnityEngine" not in content
        assert "using UnityEditor" not in content


class TestCommandRouterP26:
    def _read(self) -> str:
        cs = (PLUGIN_ROOT / "CommandRouter.cs").read_text(encoding="utf-8")
        gen = (PLUGIN_ROOT / "Generated" / "CommandRouter.g.cs").read_text(encoding="utf-8")
        return cs + gen

    def test_handles_get_editor_mode(self):
        assert "get_editor_mode" in self._read()

    def test_handles_get_project_path(self):
        assert "get_project_path" in self._read()
