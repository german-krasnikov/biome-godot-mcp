"""CLI entry point for godot-biome-mcp."""
import argparse
import sys

from .constants import DEFAULT_PORT

VERSION = "0.1.0"

KNOWN_TOOLS = [
    "get_scene_tree",
    "find_nodes",
    "get_node_properties",
    "set_property",
    "create_node",
    "delete_node",
    "get_console",
    "console_mark",
    "get_console_since",
    "screenshot",
    "batch",
]


def _cmd_version(_args) -> int:
    print(f"godot-biome-mcp {VERSION}")
    return 0


def _cmd_doctor(_args) -> int:
    from . import doctor
    results = doctor.run_checks()
    all_ok = True
    for r in results:
        mark = "✓" if r.ok else "✗"
        detail = f" — {r.detail}" if r.detail else ""
        print(f"  {mark} {r.name}{detail}")
        if not r.ok:
            all_ok = False
    return 0 if all_ok else 1


def _cmd_port(_args) -> int:
    from .bridge.lockfile import ports_dir
    d = ports_dir()
    if not d.exists():
        print(f"No port files found in {d}", file=sys.stderr)
        return 1
    files = sorted(d.glob("*.port"))
    if not files:
        print(f"No port files found in {d}", file=sys.stderr)
        return 1
    # Print the most recently modified port
    latest = max(files, key=lambda p: p.stat().st_mtime)
    port = int(latest.stem)
    print(port)
    return 0


def _cmd_list(_args) -> int:
    for tool in KNOWN_TOOLS:
        print(f"  {tool}")
    return 0


def _cmd_headless(args) -> int:
    from .headless import run_headless
    output = run_headless(args.project, script=args.script, timeout=args.timeout)
    print(output, end="")
    return 0


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="godot-biome-mcp",
        description="Godot Biome MCP — CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("version", help="Print version")
    sub.add_parser("doctor", help="Run health checks")
    sub.add_parser("port", help="Print active Godot TCP port")
    sub.add_parser("list", help="List available MCP tools")

    call_p = sub.add_parser("call", help="Call one Godot command")
    call_p.add_argument("cmd", help="Command name")
    call_p.add_argument("--args", default="{}", help="JSON args")

    headless_p = sub.add_parser("headless", help="Run Godot headless for CI")
    headless_p.add_argument("--project", required=True, help="Path to Godot project")
    headless_p.add_argument("--script", default=None, help="GDScript to run (e.g. res://test.gd)")
    headless_p.add_argument("--timeout", type=int, default=300, help="Timeout in seconds")

    args = parser.parse_args(argv)

    dispatch = {
        "version": _cmd_version,
        "doctor": _cmd_doctor,
        "port": _cmd_port,
        "list": _cmd_list,
        "headless": _cmd_headless,
    }

    handler = dispatch.get(args.command)
    if handler:
        code = handler(args)
        sys.exit(code)
    else:
        parser.print_help()
        sys.exit(1)
