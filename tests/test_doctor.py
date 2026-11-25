"""TDD tests for P1.4 doctor module.

Verifies:
1. Python version check passes for ≥ 3.11
2. biome_mcp package check
3. TCP connection check with mock socket
4. Port file check
5. run_checks() returns a list of CheckResult with name/ok/detail
"""
import sys
import socket
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


class TestCheckResult:
    def test_has_name_ok_detail(self):
        from godot_mcp.doctor import CheckResult
        r = CheckResult(name="python", ok=True, detail="3.11.0")
        assert r.name == "python"
        assert r.ok is True
        assert r.detail == "3.11.0"

    def test_ok_false_works(self):
        from godot_mcp.doctor import CheckResult
        r = CheckResult(name="tcp", ok=False, detail="Connection refused")
        assert r.ok is False


class TestPythonVersionCheck:
    def test_current_python_passes(self):
        from godot_mcp.doctor import check_python_version
        result = check_python_version()
        # We're running this test, so Python must be >= 3.11
        assert result.ok is True
        assert "python" in result.name.lower()

    def test_older_python_fails(self):
        from godot_mcp.doctor import check_python_version
        with patch.object(sys, "version_info", (3, 10, 0)):
            result = check_python_version()
        assert result.ok is False

    def test_detail_contains_version(self):
        from godot_mcp.doctor import check_python_version
        result = check_python_version()
        assert "3." in result.detail


class TestBiomeMcpCheck:
    def test_passes_when_biome_mcp_importable(self):
        from godot_mcp.doctor import check_biome_mcp
        # biome_mcp is on the path via conftest
        result = check_biome_mcp()
        assert result.ok is True

    def test_fails_when_biome_mcp_missing(self):
        from godot_mcp.doctor import check_biome_mcp
        orig = sys.modules.get("biome_mcp")
        sys.modules["biome_mcp"] = None  # type: ignore[assignment]
        try:
            result = check_biome_mcp()
        finally:
            if orig is None:
                sys.modules.pop("biome_mcp", None)
            else:
                sys.modules["biome_mcp"] = orig
        assert result.ok is False


class TestTcpConnectionCheck:
    def test_passes_when_tcp_connects(self):
        from godot_mcp.doctor import check_tcp_connection

        mock_sock = MagicMock()
        mock_sock.recv.return_value = b'\x00\x00\x00\x04{"ok": true}'
        mock_sock.__enter__ = lambda s: s
        mock_sock.__exit__ = MagicMock(return_value=False)

        with patch("socket.create_connection", return_value=mock_sock):
            result = check_tcp_connection(port=9600)

        assert result.ok is True

    def test_fails_when_tcp_refuses(self):
        from godot_mcp.doctor import check_tcp_connection

        with patch("socket.create_connection", side_effect=ConnectionRefusedError("refused")):
            result = check_tcp_connection(port=9600)

        assert result.ok is False
        assert "9600" in result.detail or "refused" in result.detail.lower()

    def test_check_name_mentions_tcp_or_godot(self):
        from godot_mcp.doctor import check_tcp_connection
        with patch("socket.create_connection", side_effect=OSError("fail")):
            result = check_tcp_connection(port=9600)
        name_lower = result.name.lower()
        assert "tcp" in name_lower or "godot" in name_lower or "connection" in name_lower


class TestPortFileCheck:
    def test_passes_when_port_file_exists(self, tmp_path):
        from godot_mcp.doctor import check_port_file
        port_file = tmp_path / "9600.port"
        port_file.write_text("12345\n/fake/project\n")

        with patch("godot_mcp.bridge.lockfile.ports_dir", return_value=tmp_path):
            result = check_port_file(port=9600)

        assert result.ok is True

    def test_fails_when_no_port_file(self, tmp_path):
        from godot_mcp.doctor import check_port_file
        # tmp_path exists but has no .port files
        with patch("godot_mcp.bridge.lockfile.ports_dir", return_value=tmp_path):
            result = check_port_file(port=9600)
        assert result.ok is False


class TestRunChecks:
    def test_returns_list(self):
        from godot_mcp.doctor import run_checks
        results = run_checks()
        assert isinstance(results, list)
        assert len(results) >= 2

    def test_all_items_have_ok_attribute(self):
        from godot_mcp.doctor import run_checks
        for r in run_checks():
            assert hasattr(r, "ok")
            assert hasattr(r, "name")

    def test_first_check_is_python_version(self):
        from godot_mcp.doctor import run_checks
        results = run_checks()
        assert "python" in results[0].name.lower()
