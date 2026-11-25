"""MCP server entry point for godot-biome-mcp."""
from mcp.server.fastmcp import FastMCP

from .bridge import GodotBridge
from .tools import batch, console, objects, scene, screenshot, signals

mcp = FastMCP("godot-biome-mcp")
_bridge = GodotBridge()

# Wire bridge into tool modules
scene.register(_bridge)
objects.register(_bridge)
console.register(_bridge)
screenshot.register(_bridge)
batch.register(_bridge)
signals.register(_bridge)


# --- Tool registrations ---

@mcp.tool()
async def get_scene_tree(depth: int = 3) -> str:
    """Get the scene tree with optional depth limit."""
    return await scene.get_scene_tree(depth=depth)


@mcp.tool()
async def find_nodes(pattern: str, type_filter: str = "") -> str:
    """Find nodes matching a glob pattern and optional type filter."""
    return await scene.find_nodes(pattern=pattern, type_filter=type_filter)


@mcp.tool()
async def get_node_properties(path: str) -> str:
    """Get all properties of a node at the given scene path."""
    return await objects.get_node_properties(path=path)


@mcp.tool()
async def set_property(path: str, prop: str, value: str) -> str:
    """Set a property on a node."""
    return await objects.set_property(path=path, prop=prop, value=value)


@mcp.tool()
async def create_node(type: str, parent: str, name: str) -> str:
    """Create a new node under parent path."""
    return await objects.create_node(type=type, parent=parent, name=name)


@mcp.tool()
async def delete_node(path: str) -> str:
    """Delete (QueueFree) the node at the given scene path."""
    return await objects.delete_node(path=path)


@mcp.tool()
async def get_console(count: int = 50) -> str:
    """Get the last N console log entries from Godot."""
    return await console.get_console(count=count)


@mcp.tool()
async def console_mark(label: str = "") -> str:
    """Create a console watermark. Returns mark_id."""
    return await console.console_mark(label=label)


@mcp.tool()
async def get_console_since(mark_id: str, count: int = 500) -> str:
    """Get console entries after a watermark."""
    return await console.get_console_since(mark_id=mark_id, count=count)


@mcp.tool()
async def godot_screenshot() -> str:
    """Capture the editor viewport as base64 PNG."""
    return await screenshot.screenshot()


@mcp.tool()
async def godot_batch(ops: list) -> str:
    """Execute multiple commands in one round-trip."""
    return await batch.batch(ops=ops)


@mcp.tool()
async def list_signals(path: str) -> str:
    """List all signals defined on the node at path."""
    return await signals.list_signals(path=path)


@mcp.tool()
async def wire_signal(path: str, signal: str, target_path: str, target_method: str) -> str:
    """Connect a signal on a node to a method on another node."""
    return await signals.wire_signal(
        path=path, signal=signal, target_path=target_path, target_method=target_method
    )


@mcp.tool()
async def get_signal_connections(path: str, signal: str) -> str:
    """Get all connections for the named signal on the node at path."""
    return await signals.get_signal_connections(path=path, signal=signal)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
