"""TDD tests for sync_godot command fixes.

Verifies the 3 bugs are fixed:
1. External dotnet build replaced by Godot's internal BuildProject()
2. Response sent before reload (not after, so TCP survives)
3. Plugin toggle race removed
Plus: Python sync.py waits for reconnect after reload.
"""
from pathlib import Path

PLUGIN_ROOT = Path(__file__).parent.parent / "godot-plugin" / "addons" / "biome_mcp"
COMMANDS_DIR = PLUGIN_ROOT / "Commands"
SYNC_PY = Path(__file__).parent.parent / "server" / "src" / "godot_mcp" / "tools" / "sync.py"


class TestSyncCommandsFile:
    def test_sync_commands_file_exists(self):
        assert (COMMANDS_DIR / "SyncCommands.cs").exists()

    def test_handles_sync_godot_cmd(self):
        content = (COMMANDS_DIR / "SyncCommands.cs").read_text(encoding="utf-8")
        assert '"sync_godot"' in content

    def test_uses_build_project(self):
        """BuildProject must be called — it handles both compile + reload."""
        content = (COMMANDS_DIR / "SyncCommands.cs").read_text(encoding="utf-8")
        assert "BuildProject" in content

    def test_no_reload_project_assemblies(self):
        """ReloadProjectAssemblies killed TCP mid-frame — must be gone."""
        content = (COMMANDS_DIR / "SyncCommands.cs").read_text(encoding="utf-8")
        lines = content.splitlines()
        actual_calls = [
            l for l in lines
            if "ReloadProjectAssemblies" in l and not l.strip().startswith("//")
        ]
        assert len(actual_calls) == 0, f"ReloadProjectAssemblies still called: {actual_calls}"

    def test_uses_call_deferred(self):
        """Reload must be deferred so response is sent over TCP first."""
        content = (COMMANDS_DIR / "SyncCommands.cs").read_text(encoding="utf-8")
        assert "CallDeferred" in content

    def test_response_before_reload(self):
        """JsonHelper.Ok must appear before CallDeferred — response before reload."""
        content = (COMMANDS_DIR / "SyncCommands.cs").read_text(encoding="utf-8")
        ok_pos = content.find("JsonHelper.Ok(id")
        deferred_pos = content.find(".CallDeferred()")
        assert ok_pos != -1, "JsonHelper.Ok not found"
        assert deferred_pos != -1, "CallDeferred not found"
        assert ok_pos < deferred_pos, "Response must be built before CallDeferred"

    def test_no_reload_assembly_command(self):
        """_reload_assembly command is removed — BuildProject supersedes it."""
        content = (COMMANDS_DIR / "SyncCommands.cs").read_text(encoding="utf-8")
        assert '"_reload_assembly"' not in content

    def test_no_plugin_toggle_race(self):
        """SetPluginEnabled false+true in same frame causes race — must be removed."""
        content = (COMMANDS_DIR / "SyncCommands.cs").read_text(encoding="utf-8")
        assert "SetPluginEnabled" not in content


class TestSyncPyReconnect:
    def test_sync_py_has_reconnect_wait(self):
        content = SYNC_PY.read_text(encoding="utf-8")
        assert "reconnect" in content.lower()

    def test_sync_py_polls_ping(self):
        content = SYNC_PY.read_text(encoding="utf-8")
        assert '"ping"' in content or "'ping'" in content

    def test_sync_py_uses_asyncio_sleep(self):
        content = SYNC_PY.read_text(encoding="utf-8")
        assert "asyncio.sleep" in content

    def test_sync_py_has_deadline(self):
        content = SYNC_PY.read_text(encoding="utf-8")
        assert "deadline" in content
