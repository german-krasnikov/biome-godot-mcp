"""Port lockfile management for Godot MCP — delegates to biome_mcp.transport.port_file (P7).

Engine-specific: ports_dir() path only. All I/O logic is shared.
"""
from __future__ import annotations

from pathlib import Path

from biome_mcp.transport.port_file import (
    canonical_project_path,  # noqa: F401 — re-exported for bridge/__init__.py
    read_port_file_lines,  # noqa: F401 — re-exported for callers
)
from biome_mcp.transport.port_file import (
    read_pid_from_port_file as _read_pid,
)
from biome_mcp.transport.port_file import (
    read_port_for_pid as _read_port,
)
from biome_mcp.transport.port_file import (
    remove_port_file as _remove,
)
from biome_mcp.transport.port_file import (
    write_port_file as _write,
)


def ports_dir() -> Path:
    """Return ~/.biome-godot-mcp/ports/ path."""
    return Path.home() / ".biome-godot-mcp" / "ports"


def write_port_file(port: int, project_path: str | None = None) -> Path:
    """Write <port>.port with PID and optional project path."""
    return _write(ports_dir(), port, project_path)


def remove_port_file(port: int) -> None:
    _remove(ports_dir(), port)


def read_pid_from_port_file(
    port: int, project_path: str | Path | None = None
) -> int | None:
    return _read_pid(port, ports_dir(), project_path)


def read_port_for_pid(
    pid: int, project_path: str | Path | None = None
) -> int | None:
    return _read_port(pid, ports_dir(), project_path)
