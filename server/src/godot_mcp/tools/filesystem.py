"""File system tools: read_file, list_dir, search_files."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def read_file(path: str) -> str:
    """Read any file from res://. Path must start with res://."""
    result = await _bridge.send("read_file", {"path": path})
    return result.get("data", "")


async def list_dir(path: str) -> str:
    """List directory contents with file type indicators."""
    result = await _bridge.send("list_dir", {"path": path})
    return result.get("data", "")


async def search_files(pattern: str, path: str = "res://") -> str:
    """Search for files matching a glob pattern in the project."""
    result = await _bridge.send("search_files", {"pattern": pattern, "path": path})
    return result.get("data", "")
