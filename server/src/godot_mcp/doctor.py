"""Doctor checks for godot-biome-mcp installation."""
import socket
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .constants import DEFAULT_PORT


@dataclass
class CheckResult:
    name: str
    ok: bool
    detail: str = ""


def check_python_version() -> CheckResult:
    vi = sys.version_info
    ok = (vi[0], vi[1]) >= (3, 11)
    detail = f"{vi[0]}.{vi[1]}.{vi[2]}"
    return CheckResult("python version", ok, detail)


def check_biome_mcp() -> CheckResult:
    try:
        mod = sys.modules.get("biome_mcp")
        if mod is None:
            import importlib
            mod = importlib.import_module("biome_mcp")
        ok = mod is not None
        detail = getattr(mod, "__version__", "installed") if ok else ""
    except Exception as exc:
        ok = False
        detail = str(exc)
    return CheckResult("biome-mcp package", ok, detail)


def check_tcp_connection(port: int = DEFAULT_PORT, timeout: float = 2.0) -> CheckResult:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=timeout) as _:
            pass
        return CheckResult("tcp connection", True, f"port {port} reachable")
    except (ConnectionRefusedError, OSError) as exc:
        return CheckResult("tcp connection", False, f"port {port}: {exc}")


def check_port_file(port: int = DEFAULT_PORT) -> CheckResult:
    from .bridge.lockfile import ports_dir
    d = ports_dir()
    path = d / f"{port}.port"
    ok = path.exists()
    detail = str(path) if ok else f"not found: {path}"
    return CheckResult("port file", ok, detail)


def run_checks(port: int = DEFAULT_PORT) -> list[CheckResult]:
    return [
        check_python_version(),
        check_biome_mcp(),
        check_tcp_connection(port),
        check_port_file(port),
    ]
