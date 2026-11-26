"""Shader management tools: create/read .gdshader files."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def shader_manage(path: str, action: str = "get", content: str = "") -> str:
    """Create or read .gdshader files. action: get, create, validate."""
    result = await _bridge.send("shader_manage", {
        "path": path, "action": action, "content": content,
    })
    return result.get("data", "")
