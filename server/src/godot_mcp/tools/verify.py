"""Verification tools: post-change checks and reference validation."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def verify_after_change() -> str:
    """Check script errors + compile status after a mutation. Returns combined summary."""
    result = await _bridge.send("verify_after_change", {})
    return result.get("data", "")


async def validate_references() -> str:
    """Scan scene/resource files for broken ExtResource references."""
    result = await _bridge.send("validate_references", {})
    return result.get("data", "")


async def scan_scene() -> str:
    """Full scene audit: orphan nodes, missing scripts, naming conventions."""
    result = await _bridge.send("scan_scene", {})
    return result.get("data", "")
