"""Verification tools: post-change checks and reference validation."""
import json

from ..adapters.verify_adapter import GodotVerifyAdapter

_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def verify_after_change() -> str | dict:
    """Report editor GDScript and resource reference observations without starting a build."""
    report = await GodotVerifyAdapter(_bridge).verify_after_change()
    if report.get("ok") is False:
        return report
    return json.dumps(report)


async def validate_references() -> str | dict:
    """Scan scene/resource files for broken ExtResource references."""
    report = await GodotVerifyAdapter(_bridge).validate_references()
    if report.get("ok") is False:
        return report
    return json.dumps(report)


async def scan_scene() -> str:
    """Full scene audit: orphan nodes, missing scripts, naming conventions."""
    result = await _bridge.send("scan_scene", {})
    return result.get("data", "")


async def find_unused_resources(path: str = "res://") -> str:
    """Search for .tres/.material files not referenced by any scene or script."""
    result = await _bridge.send("find_unused_resources", {"path": path})
    return result.get("data", "")


async def detect_circular_deps() -> str:
    """Detect circular dependencies between GDScript files by parsing extends/preload."""
    # list all .gd scripts
    list_result = await _bridge.send("list_assets", {"path": "res://", "ext": ".gd"})
    scripts_text = list_result.get("data", "")
    scripts = [s.strip() for s in scripts_text.splitlines() if s.strip().endswith(".gd")]

    if not scripts:
        return "no cycles: no GDScript files found"

    # read each script and extract deps
    deps: dict[str, list[str]] = {}
    for script in scripts:
        read_result = await _bridge.send("read_script", {"path": script})
        content = read_result.get("data", "")
        deps[script] = _parse_script_deps(content)

    cycles = _find_cycles(deps)
    if not cycles:
        return f"no cycles detected ({len(scripts)} scripts checked)"
    return "circular dependencies:\n" + "\n".join(f"  cycle: {' -> '.join(c)}" for c in cycles)


def _parse_script_deps(content: str) -> list[str]:
    """Extract res:// paths from extends/preload/load statements."""
    import re
    patterns = [
        r'extends\s+["\']([^"\']+\.gd)["\']',
        r'(?:preload|load)\s*\(\s*["\']([^"\']+\.gd)["\']\s*\)',
    ]
    deps = []
    for pat in patterns:
        deps.extend(re.findall(pat, content))
    return deps


def _find_cycles(deps: dict[str, list[str]]) -> list[list[str]]:
    """DFS cycle detection. Returns list of cycles (each cycle is a path list)."""
    visited: set[str] = set()
    stack: list[str] = []
    cycles: list[list[str]] = []

    def dfs(node: str) -> None:
        if node in stack:
            idx = stack.index(node)
            cycles.append(stack[idx:] + [node])
            return
        if node in visited:
            return
        visited.add(node)
        stack.append(node)
        for dep in deps.get(node, []):
            dfs(dep)
        stack.pop()

    for script in deps:
        if script not in visited:
            dfs(script)
    return cycles


async def assert_node_state(path: str, prop: str, expected: str, op: str = "==") -> str:
    """Assert a node's property matches expected value. Returns pass/fail."""
    result = await _bridge.send("runtime_get_property", {"path": path, "prop": prop})
    raw = result.get("data", "")
    # Data format: "prop: value"
    actual = raw.split(":", 1)[-1].strip() if ":" in raw else raw.strip()
    passed = _compare(actual, expected, op)
    if passed:
        return f"pass: {path}|{prop} {op} {expected}"
    return f"fail: {path}|{prop} is '{actual}', expected {op} '{expected}'"


def _compare(actual: str, expected: str, op: str) -> bool:
    """Compare two values as strings (falling back to float if possible)."""
    try:
        a, e = float(actual), float(expected)
        return {"==": a == e, "!=": a != e, ">": a > e, "<": a < e,
                ">=": a >= e, "<=": a <= e}.get(op, False)
    except ValueError:
        return {"==": actual == expected, "!=": actual != expected}.get(op, actual == expected)
