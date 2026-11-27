"""Godot sync tool — equivalent of Unity's sync_unity.

Copies plugin files, triggers Godot's internal BuildProject, then waits for reconnect.
"""
import asyncio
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
    """Sync plugin files and reload assembly in Godot via BuildProject."""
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

    # Step 2: Send sync_godot — C# schedules BuildProject via CallDeferred and returns immediately
    try:
        result = await _bridge.send("sync_godot", {}, timeout=timeout)
        data = result.get("data", result.get("err", ""))
        steps.append(data)
    except Exception as e:
        steps.append(f"bridge error: {e}")
        return "\n".join(steps)

    # Step 3: Wait for reconnect after BuildProject triggers assembly reload
    if "reload: pending" in "\n".join(steps):
        reconnected = await _wait_for_reconnect(deadline_seconds=30.0)
        steps.append("reconnected: ok" if reconnected else "reconnected: timeout (restart Godot)")

    return "\n".join(steps)


async def _wait_for_reconnect(deadline_seconds: float = 30.0) -> bool:
    """Poll ping until Godot reconnects after assembly reload."""
    loop = asyncio.get_running_loop()
    deadline = loop.time() + deadline_seconds
    while loop.time() < deadline:
        await asyncio.sleep(2.0)
        try:
            ping = await _bridge.send("ping", {}, timeout=5.0)
            if ping.get("data") == "pong":
                return True
        except Exception:
            pass
    return False
