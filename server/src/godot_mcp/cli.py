"""CLI entry point for biome-godot-mcp — backed by BiomeCLI + GodotToolProvider."""
import asyncio
import json
import sys
from typing import Any

from biome_mcp.cli.app import BiomeCLI, ToolInfo

from . import __version__ as VERSION


def _latest_port():
    from .bridge.lockfile import ports_dir
    files = sorted(ports_dir().glob("*.port")) if ports_dir().exists() else []
    return int(max(files, key=lambda p: p.stat().st_mtime).stem) if files else None


class GodotToolProvider:
    """ToolProvider backed by the DSL-generated TOOL_CATALOG."""

    def __init__(self):
        from .tools._generated_catalog import TOOL_CATALOG
        self._catalog = TOOL_CATALOG

    def list_tools(self) -> list[ToolInfo]:
        return [
            ToolInfo(
                name=t["name"],
                description=t.get("summary", ""),
                input_schema={"type": "object", "properties": {}},
                effect=("write" if t.get("effect") == "RW" else "read"),
            )
            for t in self._catalog.values()
        ]

    def get_tool(self, name: str) -> ToolInfo | None:
        t = self._catalog.get(name)
        if t is None:
            return None
        return ToolInfo(
            name=t["name"],
            description=t.get("summary", ""),
            input_schema={"type": "object", "properties": {}},
            effect=("write" if t.get("effect") == "RW" else "read"),
        )

    def call_tool_sync(self, name: str, args: dict[str, Any]) -> Any:
        from .bridge import GodotBridge

        async def _run():
            port = _latest_port()
            if port is None:
                raise SystemExit("No Godot editor port file found; pass port")
            bridge = GodotBridge(port=port)
            await bridge.connect()
            try:
                return await bridge.send(name, args)
            finally:
                await bridge.close()

        return asyncio.run(_run())


def _make_version_handler():
    def handler(argv):
        print(f"biome-godot-mcp {VERSION}")
        return 0
    return handler


def _make_doctor_handler():
    def handler(argv):
        from . import doctor
        results = doctor.run_checks()
        ok = True
        for r in results:
            mark = "✓" if r.ok else "✗"
            detail = f" — {r.detail}" if r.detail else ""
            print(f"  {mark} {r.name}{detail}")
            if not r.ok:
                ok = False
        return 0 if ok else 1
    return handler


def _make_port_handler():
    def handler(argv):
        port = _latest_port()
        if port is None:
            print("No port files found", file=sys.stderr)
            return 1
        print(port)
        return 0
    return handler


def _make_call_handler():
    """Argparse-compatible call: `call CMD --args '{"k":"v"}'  [--port N]`."""
    def handler(argv):
        import argparse
        p = argparse.ArgumentParser(prog="call", add_help=False)
        p.add_argument("cmd")
        p.add_argument("--args", default="{}")
        p.add_argument("--port", type=int, default=None)
        args, _ = p.parse_known_args(argv)

        async def run():
            from .bridge import GodotBridge
            port = args.port or _latest_port()
            if port is None:
                raise SystemExit("No Godot editor port file found; pass --port")
            bridge = GodotBridge(port=port)
            await bridge.connect()
            try:
                return await bridge.send(args.cmd, json.loads(args.args))
            finally:
                await bridge.close()

        result = asyncio.run(run())
        data = result.get("data", result)
        print(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False))
        return 0 if result.get("ok", True) else 1

    return handler


def _make_headless_handler():
    def handler(argv):
        import argparse
        p = argparse.ArgumentParser(prog="biome-godot-mcp headless")
        p.add_argument("--project", required=True)
        p.add_argument("--script", default=None)
        p.add_argument("--timeout", type=int, default=300)
        args = p.parse_args(argv)
        from .headless import run_headless
        output = run_headless(args.project, script=args.script, timeout=args.timeout)
        print(output, end="")
        return 0
    return handler


def _skills(argv: list[str]) -> int:
    import argparse

    from .skills import BATCH_SKILL

    parser = argparse.ArgumentParser(prog="gbiome skills")
    parser.add_argument("name", nargs="?", choices=[BATCH_SKILL.name])
    if parser.parse_args(argv).name:
        print(BATCH_SKILL.instructions.rstrip())
    else:
        print(f"{BATCH_SKILL.name}  {BATCH_SKILL.description}")
    return 0


def _serve(argv: list[str]) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="biome-godot-mcp serve")
    parser.add_argument("--profile", choices=("full", "compact"), default="full")
    options = parser.parse_args(argv)
    from .server import main

    main(compact=options.profile == "compact")
    return 0


def main(argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "serve":
        raise SystemExit(_serve(argv[1:]))
    provider = GodotToolProvider()
    cli = BiomeCLI(
        provider,
        name="biome-godot-mcp",
        version=VERSION,
        serve=lambda: __import__("godot_mcp.server", fromlist=["main"]).main(),
    )
    cli.add("skills", _skills)
    cli.add("version", _make_version_handler())
    cli.add("doctor", _make_doctor_handler())
    cli.add("port", _make_port_handler())
    cli.add("call", _make_call_handler())
    cli.add("headless", _make_headless_handler())
    cli.dispatch(argv)
