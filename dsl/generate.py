"""Codegen: parse godot-tools.biome + protocol.biome → generated Python + C# files.

Outputs:
  tools/_generated_catalog.py        — TOOL_CATALOG dict
  tools/_generated_help.py           — TOOL_DOCS dict
  tools/_generated_effort_levels.py  — EFFORT_LEVELS dict
  tools/_generated_server.py         — register_all(mcp, bridge)
  tools/_generated_blast.py          — BLAST_RADIUS dict
  tools/_generated_tags.py           — TOOL_TAGS dict
  tools/_generated_reads.py          — ACTION_READS dict
  tools/_generated_expect.py         — EXPECT_RULES dict
  tools/_generated_protocol.py       — wire protocol constants
  godot-plugin/.../Generated/CommandRouter.g.cs — DispatchGenerated switch
  godot-plugin/.../Generated/Protocol.g.cs      — ProtocolConstants class
  godot-plugin/.../Generated/ToolMeta.g.cs      — IsMutating / BlastRadius
  godot-plugin/.../Generated/ActionReads.g.cs   — IsRead switch
  godot-plugin/.../Generated/ToolRoster.g.cs    — All / PythonOnly

Usage:
    python dsl/generate.py [--biome PATH] [--out-dir PATH]
    python dsl/generate.py --check   # verify generated files match disk, exit 0/1
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import biome_parser  # noqa: E402
from generate_catalog import (  # noqa: E402
    generate_catalog, generate_effort_levels,
    generate_help, generate_router, generate_server,
    generate_tool_meta_cs, generate_action_reads_cs, generate_tool_roster_cs,
)
from generate_safety import (  # noqa: E402
    generate_blast, generate_expect, generate_reads, generate_tags,
)
from generate_protocol import generate_protocol_py, generate_protocol_cs  # noqa: E402
from generate_settings import generate_settings_py, generate_settings_cs  # noqa: E402

_DEFAULT_BIOME = Path(__file__).parent / "godot-tools.biome"
_DEFAULT_PROTOCOL_BIOME = Path(__file__).parent / "protocol.biome"
_DEFAULT_SETTINGS_BIOME = Path(__file__).parent / "settings.biome"
_DEFAULT_OUT = Path(__file__).parent.parent / "server" / "src" / "godot_mcp" / "tools"
_DEFAULT_ROUTER_OUT = (
    Path(__file__).parent.parent
    / "godot-plugin" / "addons" / "biome_mcp" / "Generated"
)


def _check_file(path: Path, expected: str) -> str | None:
    if not path.exists():
        return f"MISSING: {path}"
    if path.read_text() != expected:
        return f"STALE: {path}"
    return None


def check_mode(biome: Path, out_dir: Path, router_out: Path,
               protocol_biome: Path | None = None,
               settings_biome: Path | None = None) -> int:
    tools = biome_parser.parse_biome(biome)
    if protocol_biome is None:
        protocol_biome = biome.parent / "protocol.biome"
    if settings_biome is None:
        settings_biome = biome.parent / "settings.biome"
    consts = biome_parser.parse_protocol(protocol_biome)
    settings_data = biome_parser.parse_settings(settings_biome)

    checks = [
        (out_dir / "_generated_catalog.py", generate_catalog(tools)),
        (out_dir / "_generated_help.py", generate_help(tools)),
        (out_dir / "_generated_effort_levels.py", generate_effort_levels(tools)),
        (out_dir / "_generated_server.py", generate_server(tools)),
        (out_dir / "_generated_blast.py", generate_blast(tools)),
        (out_dir / "_generated_tags.py", generate_tags(tools)),
        (out_dir / "_generated_reads.py", generate_reads(tools)),
        (out_dir / "_generated_expect.py", generate_expect(tools)),
        (out_dir / "_generated_protocol.py", generate_protocol_py(consts)),
        (out_dir / "_generated_settings.py", generate_settings_py(settings_data)),
        (router_out / "CommandRouter.g.cs", generate_router(tools)),
        (router_out / "Protocol.g.cs", generate_protocol_cs(consts)),
        (router_out / "ToolMeta.g.cs", generate_tool_meta_cs(tools)),
        (router_out / "ActionReads.g.cs", generate_action_reads_cs(tools)),
        (router_out / "ToolRoster.g.cs", generate_tool_roster_cs(tools)),
        (router_out / "Settings.g.cs", generate_settings_cs(settings_data)),
    ]
    issues = [_check_file(p, c) for p, c in checks if _check_file(p, c)]
    if issues:
        print(f"stale files={len(issues)}")
        for i in issues:
            print(f"  {i}")
        return 1
    print(f"ok up-to-date ({len(checks)} files verified)")
    return 0


def _write_lock(out_dir: Path, router_out: Path, dsl_dir: Path) -> None:
    """Write dsl/biome.project and dsl/content-lock.json with SHA256 of generated files."""
    import hashlib
    import json

    # biome.project — toolchain pin (informational)
    biome_project = dsl_dir / "biome.project"
    biome_project.write_text(
        "# biome-godot-mcp dsl pin\n"
        "TOOLCHAIN biome-dsl VERSION 1.0.0\n"
        f"GENERATE {out_dir.relative_to(dsl_dir.parent)} FROM dsl/godot-tools.biome\n"
        f"GENERATE {router_out.relative_to(dsl_dir.parent)} FROM dsl/godot-tools.biome\n",
        encoding="utf-8",
    )
    print(f"  → {biome_project}")

    # Collect targets: all generated files
    targets = {}
    for path in sorted(out_dir.glob("_generated_*.py")):
        rel = str(path.relative_to(dsl_dir.parent))
        targets[rel] = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
    for path in sorted(router_out.glob("*.g.cs")):
        rel = str(path.relative_to(dsl_dir.parent))
        targets[rel] = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()

    lock = {"schema": 1, "sources": {"dsl/godot-tools.biome": "sha256:" + hashlib.sha256(
        (dsl_dir / "godot-tools.biome").read_bytes()).hexdigest()}, "targets": targets}
    lock_path = dsl_dir / "content-lock.json"
    lock_path.write_bytes(json.dumps(lock, indent=2).encode("utf-8") + b"\n")
    print(f"  → {lock_path}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate tool catalog from .biome file")
    ap.add_argument("mode", nargs="?", choices=["check"])
    ap.add_argument("--biome", default=str(_DEFAULT_BIOME))
    ap.add_argument("--protocol-biome", default=str(_DEFAULT_PROTOCOL_BIOME))
    ap.add_argument("--settings-biome", default=str(_DEFAULT_SETTINGS_BIOME))
    ap.add_argument("--out-dir", default=str(_DEFAULT_OUT))
    ap.add_argument("--router-out", default=str(_DEFAULT_ROUTER_OUT))
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--write-lock", action="store_true", help="Write dsl/biome.project and content-lock.json")
    args = ap.parse_args()

    biome = Path(args.biome)
    protocol_biome = Path(args.protocol_biome)
    out = Path(args.out_dir)
    router_out = Path(args.router_out)

    settings_biome = Path(args.settings_biome)

    if args.check or args.mode == "check":
        sys.exit(check_mode(biome, out, router_out, protocol_biome, settings_biome))

    out.mkdir(parents=True, exist_ok=True)
    router_out.mkdir(parents=True, exist_ok=True)

    tools = biome_parser.parse_biome(biome)
    consts = biome_parser.parse_protocol(protocol_biome)
    settings_data = biome_parser.parse_settings(settings_biome)
    print(f"Parsed {len(tools)} tools from {biome}")
    print(f"Parsed {len(consts)} protocol constants from {protocol_biome}")
    print(f"Parsed {len(settings_data['settings'])} settings + {len(settings_data['states'])} states from {settings_biome}")

    py_files = [
        ("_generated_catalog.py", generate_catalog(tools)),
        ("_generated_help.py", generate_help(tools)),
        ("_generated_effort_levels.py", generate_effort_levels(tools)),
        ("_generated_server.py", generate_server(tools)),
        ("_generated_blast.py", generate_blast(tools)),
        ("_generated_tags.py", generate_tags(tools)),
        ("_generated_reads.py", generate_reads(tools)),
        ("_generated_expect.py", generate_expect(tools)),
        ("_generated_protocol.py", generate_protocol_py(consts)),
        ("_generated_settings.py", generate_settings_py(settings_data)),
    ]
    for name, content in py_files:
        (out / name).write_text(content)
        print(f"  → {out / name}")

    cs_files = [
        ("CommandRouter.g.cs", generate_router(tools)),
        ("Protocol.g.cs", generate_protocol_cs(consts)),
        ("ToolMeta.g.cs", generate_tool_meta_cs(tools)),
        ("ActionReads.g.cs", generate_action_reads_cs(tools)),
        ("ToolRoster.g.cs", generate_tool_roster_cs(tools)),
        ("Settings.g.cs", generate_settings_cs(settings_data)),
    ]
    for name, content in cs_files:
        (router_out / name).write_text(content)
        print(f"  → {router_out / name}")

    if args.write_lock:
        _write_lock(out, router_out, biome.parent)

    print("Done.")


if __name__ == "__main__":
    main()
