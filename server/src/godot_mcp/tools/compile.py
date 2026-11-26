"""GDScript compile/error check tools."""
import subprocess

_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def get_script_errors(path: str = "") -> str:
    """Get GDScript parse errors. Pass path for a specific file, or leave empty for all."""
    result = await _bridge.send("get_script_errors", {"path": path})
    return result.get("data", "")


async def is_compiling() -> str:
    """Check if the editor filesystem is currently scanning/compiling."""
    result = await _bridge.send("is_compiling", {})
    return result.get("data", "")


async def build_csharp(project_path: str = "") -> str:
    """Run dotnet build. If project_path empty, fetches it from the connected project."""
    if not project_path:
        r = await _bridge.send("get_project_path", {})
        project_path = r.get("data", "")
    if not project_path:
        return "err: no project path available"
    try:
        proc = subprocess.run(
            ["dotnet", "build", project_path],
            capture_output=True, text=True, timeout=120,
        )
        out = (proc.stdout + proc.stderr).strip()
        prefix = "ok" if proc.returncode == 0 else "err"
        return f"{prefix}: {out}"
    except FileNotFoundError:
        return "err: dotnet not found in PATH"
    except subprocess.TimeoutExpired:
        return "err: build timed out after 120s"
