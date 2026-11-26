"""Godot asset filesystem tools — list, inspect, create, and import."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def list_assets(path: str = "res://", ext: str = None) -> str:
    """List asset files under the given path, optionally filtered by extension."""
    args = {"path": path}
    if ext is not None:
        args["filter"] = ext
    result = await _bridge.send("list_assets", args)
    return result.get("data", "")


async def get_asset_info(path: str) -> str:
    """Get type and dependency info for the asset at path."""
    result = await _bridge.send("get_asset_info", {"path": path})
    return result.get("data", "")


async def create_resource(resource_type: str, path: str, properties: dict = None) -> str:
    """Create a new .tres resource of the given type at path."""
    args = {"type": resource_type, "path": path}
    if properties is not None:
        args["properties"] = properties
    result = await _bridge.send("create_resource", args)
    return result.get("data", "")


async def import_asset(path: str) -> str:
    """Trigger an asset scan to import or re-import the file at path."""
    result = await _bridge.send("import_asset", {"path": path})
    return result.get("data", "")


async def rescan_filesystem() -> str:
    """Trigger a full editor filesystem rescan (EditorFileSystem.Scan)."""
    result = await _bridge.send("rescan_filesystem", {})
    return result.get("data", "")
