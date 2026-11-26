"""Godot sync tool — equivalent of Unity's sync_unity.

Copies plugin files, builds C#, and triggers assembly reload.
"""
import subprocess
from pathlib import Path

_bridge = None
_plugin_source: str = ""
_project_path: str = ""


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


def configure(plugin_source: str, project_path: str) -> None:
    global _plugin_source, _project_path
    _plugin_source = plugin_source
    _project_path = project_path


async def sync_godot(timeout: float = 60.0) -> str:
    """Sync plugin files, build C#, and reload assembly in Godot."""
    steps = []

    # Step 1: rsync plugin files if paths configured
    if _plugin_source and _project_path:
        dest = Path(_project_path) / "addons" / "biome_mcp"
        try:
            r = subprocess.run(
                ["rsync", "-a", f"{_plugin_source}/", f"{dest}/"],
                capture_output=True, text=True, timeout=30,
            )
            steps.append(f"rsync: {'ok' if r.returncode == 0 else 'failed'}")
        except Exception as e:
            steps.append(f"rsync: error ({e})")

    # Step 2: Send sync_godot to C# plugin (runs dotnet build + reload)
    try:
        result = await _bridge.send("sync_godot", {}, timeout=timeout)
        data = result.get("data", result.get("err", ""))
        steps.append(data)
    except Exception as e:
        steps.append(f"bridge error: {e}")

    return "\n".join(steps)
