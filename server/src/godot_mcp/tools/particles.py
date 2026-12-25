"""Godot GPUParticles tools — get params, set param, restart, stop."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def restart_particles(path: str) -> str:
    """Restart a selected native particle system."""
    result = await _bridge.send("restart_particles", {"path": path})
    return result.get("data", "")


async def get_vfx(path: str) -> str:
    """Get all watched properties of a GPUParticles2D/3D node."""
    result = await _bridge.send("get_vfx", {"path": path})
    return result.get("data", "")


async def set_vfx(path: str, prop: str, value: str) -> str:
    """Set a property on a GPUParticles2D/3D node."""
    result = await _bridge.send("set_vfx", {"path": path, "prop": prop, "value": value})
    return result.get("data", "")


async def play_vfx(path: str) -> str:
    """Start particle emission on a GPUParticles2D/3D node."""
    result = await _bridge.send("play_vfx", {"path": path})
    return result.get("data", "")


async def stop_vfx(path: str) -> str:
    """Stop particle emission on a GPUParticles2D/3D node."""
    result = await _bridge.send("stop_vfx", {"path": path})
    return result.get("data", "")
