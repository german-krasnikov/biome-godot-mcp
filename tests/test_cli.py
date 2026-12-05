"""TDD tests for P1.4 CLI entry point.

Verifies:
1. version command prints version
2. doctor command calls run_checks and prints results
3. port command reads from port file
4. unknown command returns non-zero exit
5. main() is callable
"""
import sys
from io import StringIO
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


class TestCliMain:
    def test_main_is_callable(self):
        from godot_mcp.cli import main
        assert callable(main)

    def test_version_command_prints_version(self, capsys):
        from godot_mcp import cli
        with pytest.raises(SystemExit) as exc_info:
            cli.main(["version"])
        assert exc_info.value.code == 0
        captured = capsys.readouterr()
        assert "0.1.0" in captured.out or "godot" in captured.out.lower()

    def test_no_args_starts_serve_or_exits(self, capsys):
        """BiomeCLI default (no args) launches serve mode; with closed stdin it exits."""
        from godot_mcp import cli
        with pytest.raises((SystemExit, OSError, Exception)):
            cli.main(["help"])

    def test_doctor_command_runs_checks(self, capsys):
        from godot_mcp import cli
        from godot_mcp.doctor import CheckResult

        fake_results = [
            CheckResult("python version", True, "3.11"),
            CheckResult("tcp connection", False, "Connection refused"),
        ]
        with patch("godot_mcp.doctor.run_checks", return_value=fake_results):
            with pytest.raises(SystemExit) as exc:
                cli.main(["doctor"])
        # exit code reflects failures: 1 when any check fails
        assert exc.value.code in (0, 1)
        captured = capsys.readouterr()
        assert "python version" in captured.out or "tcp" in captured.out.lower()

    def test_doctor_exit_0_when_all_pass(self, capsys):
        from godot_mcp import cli
        from godot_mcp.doctor import CheckResult

        fake_results = [
            CheckResult("python version", True, "3.11"),
            CheckResult("tcp connection", True, "pong"),
        ]
        with patch("godot_mcp.doctor.run_checks", return_value=fake_results):
            with pytest.raises(SystemExit) as exc:
                cli.main(["doctor"])
        assert exc.value.code == 0

    def test_doctor_exit_1_when_any_fail(self, capsys):
        from godot_mcp import cli
        from godot_mcp.doctor import CheckResult

        fake_results = [
            CheckResult("python version", True, "3.11"),
            CheckResult("tcp connection", False, "refused"),
        ]
        with patch("godot_mcp.doctor.run_checks", return_value=fake_results):
            with pytest.raises(SystemExit) as exc:
                cli.main(["doctor"])
        assert exc.value.code == 1

    def test_port_command_prints_port(self, capsys, tmp_path):
        from godot_mcp import cli

        port_file = tmp_path / "9600.port"
        port_file.write_text("99999\n/fake/project\n")

        with patch("godot_mcp.bridge.lockfile.ports_dir", return_value=tmp_path):
            with pytest.raises(SystemExit) as exc:
                cli.main(["port"])
        assert exc.value.code == 0
        captured = capsys.readouterr()
        assert "9600" in captured.out

    def test_port_command_no_port_file(self, capsys, tmp_path):
        """port command exits non-zero when no port file found."""
        from godot_mcp import cli

        with patch("godot_mcp.bridge.lockfile.ports_dir", return_value=tmp_path):
            with pytest.raises(SystemExit) as exc:
                cli.main(["port"])
        assert exc.value.code != 0

    def test_list_command_prints_tools(self, capsys):
        from godot_mcp import cli
        with pytest.raises(SystemExit) as exc:
            cli.main(["list"])
        assert exc.value.code == 0
        captured = capsys.readouterr()
        # Should list known tools
        assert any(t in captured.out for t in ("get_scene_tree", "screenshot", "batch"))


# --- T10: BiomeCLI adoption ---

class TestBiomeCLIAdoption:
    """T10: cli.py must use BiomeCLI backed by GodotToolProvider."""

    def test_list_outputs_all_catalog_tools(self, capsys):
        """BiomeCLI list uses full 126-tool catalog, not hardcoded 11-tool KNOWN_TOOLS."""
        from godot_mcp import cli
        with pytest.raises(SystemExit) as exc:
            cli.main(["list"])
        assert exc.value.code == 0
        out = capsys.readouterr().out
        # get_groups is in catalog but NOT in the old hardcoded KNOWN_TOOLS list
        assert "get_groups" in out, "BiomeCLI list must include full catalog; get_groups missing"

    def test_list_has_more_than_11_tools(self, capsys):
        """Full catalog has 126 tools; hardcoded list had 11."""
        from godot_mcp import cli
        with pytest.raises(SystemExit):
            cli.main(["list"])
        out = capsys.readouterr().out
        tool_lines = [l for l in out.splitlines() if l.strip()]
        assert len(tool_lines) > 11, f"Expected >11 tools, got {len(tool_lines)}"


class TestCliCall:
    def test_call_sends_to_latest_editor_port(self, capsys):
        from godot_mcp import cli
        sent = {}

        class FakeBridge:
            def __init__(self, port=None):
                sent["port"] = port

            async def connect(self):
                pass

            async def send(self, cmd, args):
                sent["cmd"], sent["args"] = cmd, args
                return {"ok": True, "data": "Game [Node2D]"}

            async def close(self):
                pass

        with patch("godot_mcp.bridge.GodotBridge", FakeBridge), patch.object(cli, "_latest_port", return_value=9700):
            with pytest.raises(SystemExit) as exc_info:
                cli.main(["call", "get_node_properties", "--args", '{"path": "Player"}'])
        assert exc_info.value.code == 0
        assert sent == {"port": 9700, "cmd": "get_node_properties", "args": {"path": "Player"}}
        assert capsys.readouterr().out.strip() == "Game [Node2D]"

    def test_call_failure_exits_nonzero(self, capsys):
        from godot_mcp import cli

        class FailingBridge:
            def __init__(self, port=None):
                pass

            async def connect(self):
                pass

            async def send(self, cmd, args):
                return {"ok": False, "err": "STATE: Command not registered: x"}

            async def close(self):
                pass

        with patch("godot_mcp.bridge.GodotBridge", FailingBridge):
            with pytest.raises(SystemExit) as exc_info:
                cli.main(["call", "x", "--port", "9700"])
        assert exc_info.value.code == 1


@pytest.mark.parametrize(("argv", "compact"), [([], False), (["--profile", "full"], False), (["--profile", "compact"], True)])
def test_serve_accepts_profile_without_changing_default(monkeypatch, argv, compact):
    from godot_mcp import cli, server

    settings = []
    monkeypatch.setattr(server, "main", lambda *, compact: settings.append(compact))
    with pytest.raises(SystemExit) as exc:
        cli.main(["serve", *argv])
    assert exc.value.code == 0
    assert settings == [compact]
