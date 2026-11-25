"""TDD tests for P2.6 headless runner (mock subprocess, no Godot required)."""
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


class TestRunHeadless:
    def test_builds_headless_editor_command(self):
        from godot_mcp.headless import run_headless

        mock_result = MagicMock(stdout="ok\n", stderr="", returncode=0)
        with patch("subprocess.run", return_value=mock_result) as mock_run:
            run_headless("/path/to/project")

        cmd = mock_run.call_args[0][0]
        assert "godot" in cmd[0]
        assert "--headless" in cmd
        assert "--editor" in cmd
        assert "--path" in cmd
        assert "/path/to/project" in cmd

    def test_includes_script_when_given(self):
        from godot_mcp.headless import run_headless

        mock_result = MagicMock(stdout="done\n", stderr="", returncode=0)
        with patch("subprocess.run", return_value=mock_result) as mock_run:
            run_headless("/path/to/project", script="res://test.gd")

        cmd = mock_run.call_args[0][0]
        assert "--script" in cmd
        assert "res://test.gd" in cmd

    def test_no_script_arg_without_script(self):
        from godot_mcp.headless import run_headless

        mock_result = MagicMock(stdout="ok\n", stderr="", returncode=0)
        with patch("subprocess.run", return_value=mock_result) as mock_run:
            run_headless("/path/to/project")

        cmd = mock_run.call_args[0][0]
        assert "--script" not in cmd

    def test_returns_combined_stdout_stderr(self):
        from godot_mcp.headless import run_headless

        mock_result = MagicMock(stdout="stdout line\n", stderr="stderr line\n", returncode=0)
        with patch("subprocess.run", return_value=mock_result):
            result = run_headless("/path/to/project")

        assert "stdout line" in result
        assert "stderr line" in result

    def test_timeout_forwarded_to_subprocess(self):
        from godot_mcp.headless import run_headless

        mock_result = MagicMock(stdout="", stderr="", returncode=0)
        with patch("subprocess.run", return_value=mock_result) as mock_run:
            run_headless("/path/to/project", timeout=60)

        kwargs = mock_run.call_args[1]
        assert kwargs.get("timeout") == 60

    def test_default_timeout_300(self):
        from godot_mcp.headless import run_headless

        mock_result = MagicMock(stdout="", stderr="", returncode=0)
        with patch("subprocess.run", return_value=mock_result) as mock_run:
            run_headless("/path/to/project")

        kwargs = mock_run.call_args[1]
        assert kwargs.get("timeout") == 300
