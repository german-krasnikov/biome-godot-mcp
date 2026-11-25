"""TDD tests for P2.6 CLI headless command."""
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


class TestCliHeadless:
    def test_headless_command_exists(self):
        from godot_mcp import cli
        # Must not raise SystemExit(2) with --help
        with pytest.raises(SystemExit) as exc:
            cli.main(["headless", "--help"])
        assert exc.value.code == 0

    def test_headless_requires_project(self):
        from godot_mcp import cli
        # Missing --project should fail with usage error
        with pytest.raises(SystemExit) as exc:
            cli.main(["headless"])
        assert exc.value.code != 0

    def test_headless_calls_run_headless(self, capsys):
        from godot_mcp import cli
        with patch("godot_mcp.headless.run_headless", return_value="Godot started\n") as mock_run:
            with pytest.raises(SystemExit) as exc:
                cli.main(["headless", "--project", "/fake/project"])
        assert exc.value.code == 0
        mock_run.assert_called_once_with("/fake/project", script=None, timeout=300)

    def test_headless_with_script(self, capsys):
        from godot_mcp import cli
        with patch("godot_mcp.headless.run_headless", return_value="ok\n") as mock_run:
            with pytest.raises(SystemExit) as exc:
                cli.main(["headless", "--project", "/fake/project", "--script", "res://run.gd"])
        assert exc.value.code == 0
        mock_run.assert_called_once_with("/fake/project", script="res://run.gd", timeout=300)

    def test_headless_with_custom_timeout(self, capsys):
        from godot_mcp import cli
        with patch("godot_mcp.headless.run_headless", return_value="ok\n") as mock_run:
            with pytest.raises(SystemExit) as exc:
                cli.main(["headless", "--project", "/fake/project", "--timeout", "60"])
        assert exc.value.code == 0
        mock_run.assert_called_once_with("/fake/project", script=None, timeout=60)

    def test_headless_prints_output(self, capsys):
        from godot_mcp import cli
        with patch("godot_mcp.headless.run_headless", return_value="Godot output here\n"):
            with pytest.raises(SystemExit):
                cli.main(["headless", "--project", "/fake/project"])
        captured = capsys.readouterr()
        assert "Godot output here" in captured.out
