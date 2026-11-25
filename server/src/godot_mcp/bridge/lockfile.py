"""Port lockfile management for Godot MCP.

Port files live in ~/.godot-biome-mcp/ports/<port>.port
Format: line 0 = PID, line 1 = project path
"""
import os
from pathlib import Path

try:
    from biome_mcp.lockfile import is_pid_alive
except ImportError:
    # Fallback if biome_mcp not installed
    def is_pid_alive(pid: int) -> bool:
        try:
            os.kill(pid, 0)
            return True
        except (OSError, ProcessLookupError):
            return False


_MAX_PORT_FILE_BYTES = 8 * 1024
_MAX_PORT_TEXT_BYTES = 64
_MAX_PROJECT_PATH_BYTES = 8192


def ports_dir() -> Path:
    """Return ~/.godot-biome-mcp/ports/ path."""
    return Path.home() / ".godot-biome-mcp" / "ports"


def write_port_file(port: int, project_path: str | None = None) -> Path:
    """Write <port>.port with PID and optional project path."""
    d = ports_dir()
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{port}.port"
    lines = [str(os.getpid())]
    if project_path:
        lines.append(project_path)
    p.write_text("\n".join(lines), encoding="utf-8")
    return p


def remove_port_file(port: int) -> None:
    p = ports_dir() / f"{port}.port"
    p.unlink(missing_ok=True)


def _read_port_file_lines(path: Path, max_lines: int = 3) -> list[str]:
    try:
        if path.stat().st_size > _MAX_PORT_FILE_BYTES:
            return []
        data = path.read_bytes()[:_MAX_PORT_FILE_BYTES]
    except OSError:
        return []
    if not data:
        return []
    raw_lines = data.split(b"\n")
    if max_lines > 0:
        raw_lines = raw_lines[:max_lines]
    out = []
    for idx, raw_line in enumerate(raw_lines):
        if idx == 0 and len(raw_line) > _MAX_PORT_TEXT_BYTES:
            return []
        if idx > 0 and len(raw_line) > _MAX_PROJECT_PATH_BYTES:
            return []
        out.append(raw_line.decode("utf-8", errors="replace").rstrip("\r"))
    return out


def _canonical(value: str | Path) -> str:
    return os.path.normcase(os.path.realpath(os.path.abspath(os.fspath(value))))


def read_pid_from_port_file(
    port: int, project_path: str | Path | None = None
) -> int | None:
    expected = _canonical(project_path) if project_path is not None else None
    candidates: list[tuple[float, int]] = []
    d = ports_dir()
    if not d.exists():
        return None
    for f in d.glob("*.port"):
        try:
            if int(f.stem) != port:
                continue
            lines = _read_port_file_lines(f, max_lines=2)
            if not lines:
                continue
            pid = int(lines[0])
            if expected is not None:
                if len(lines) < 2 or not lines[1].strip():
                    continue
                if _canonical(lines[1].strip()) != expected:
                    continue
            if is_pid_alive(pid):
                candidates.append((f.stat().st_mtime, pid))
        except (ValueError, IndexError, OSError):
            continue
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return candidates[0][1]


def read_port_for_pid(pid: int, project_path: str | Path | None = None) -> int | None:
    if not is_pid_alive(pid):
        return None
    expected = _canonical(project_path) if project_path is not None else None
    d = ports_dir()
    if not d.exists():
        return None
    for f in d.glob("*.port"):
        try:
            lines = _read_port_file_lines(f, max_lines=2)
            if not lines or int(lines[0]) != pid:
                continue
            port = int(f.stem)
        except (ValueError, IndexError, OSError):
            continue
        if expected is not None:
            if len(lines) < 2 or not lines[1].strip():
                continue
            if _canonical(lines[1].strip()) != expected:
                continue
        return port
    return None
