"""Play mode tools: play_scene, stop_scene."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def play_scene(scene_path: str = "") -> str:
    """Start Play Mode. Empty scene_path plays the current scene."""
    result = await _bridge.send("play_scene", {"scene_path": scene_path})
    return result.get("data", "")


async def stop_scene() -> str:
    """Stop Play Mode."""
    result = await _bridge.send("stop_scene", {})
    return result.get("data", "")


async def get_play_state() -> str:
    """Check if Play Mode is running. Returns 'playing' or 'stopped'."""
    result = await _bridge.send("get_play_state", {})
    return result.get("data", "")


async def get_remote_tree(depth: int = 3) -> str:
    """Get the scene tree in Play Mode. Returns remote tree or error if not playing."""
    result = await _bridge.send("get_remote_tree", {"depth": depth})
    return result.get("data", "")


async def runtime_get_property(path: str, prop: str) -> str:
    """Read a node property value during Play Mode."""
    result = await _bridge.send("runtime_get_property", {"path": path, "prop": prop})
    return result.get("data", "")


async def runtime_set_property(path: str, prop: str, value: str) -> str:
    """Set a node property value during Play Mode."""
    result = await _bridge.send("runtime_set_property", {"path": path, "prop": prop, "value": value})
    return result.get("data", "")


async def runtime_call(path: str, method: str, args: str = "") -> str:
    """Call a method on a node during Play Mode."""
    result = await _bridge.send("runtime_call", {"path": path, "method": method, "args": args})
    return result.get("data", "")


async def wait_until(path: str, prop: str, expected: str,
                     timeout: float = 10.0, op: str = "==") -> str:
    """Poll a node property until it matches expected value or timeout expires."""
    import asyncio

    from godot_mcp.tools.verify import _compare
    deadline = asyncio.get_event_loop().time() + timeout
    while True:
        result = await _bridge.send("runtime_get_property", {"path": path, "prop": prop})
        raw = result.get("data", "")
        actual = raw.split(":", 1)[-1].strip() if ":" in raw else raw.strip()
        if _compare(actual, expected, op):
            return f"condition met: {path}|{prop} {op} {expected}"
        if asyncio.get_event_loop().time() >= deadline:
            return f"timeout: {path}|{prop} still '{actual}' after {timeout}s"
        await asyncio.sleep(0.1)


async def wait_for_node(path: str, timeout: float = 10.0) -> str:
    """Poll the scene tree until a node at path exists or timeout expires."""
    import asyncio
    # Extract node name from path for find_nodes
    name = path.rstrip("/").split("/")[-1]
    deadline = asyncio.get_event_loop().time() + timeout
    while True:
        result = await _bridge.send("find_nodes", {"pattern": name})
        data = result.get("data", "")
        if data and "(no matches)" not in data:
            return f"found: {path}"
        if asyncio.get_event_loop().time() >= deadline:
            return f"timeout: {path} not found after {timeout}s"
        await asyncio.sleep(0.1)
