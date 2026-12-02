"""Parity checker: compare godot-tools.biome against catalog_tools.py registered tools.

Usage:
    python dsl/check.py [--biome PATH] [--server PATH]
Exit 0 if no mismatches; exit 1 if any mismatches found.
"""
import argparse
import re
import sys
from pathlib import Path

_DSL = Path(__file__).resolve().parent
sys.path.insert(0, str(_DSL.parent.parent / "biome-game-engine-core-mcp/dsl"))
from product_codegen import read_tool_catalog  # noqa: E402
_NO_DEFAULT = object()

_DEFAULT_BIOME = _DSL / "godot-tools.biome"
_DEFAULT_SERVER = (
    Path(__file__).parent.parent
    / "server" / "src" / "godot_mcp" / "tools" / "generated" / "catalog_tools.py"
)
_TOOL_PATTERN = re.compile(r"async def (\w+)\(", re.MULTILINE)


def get_server_tools(server_path: Path) -> set[str]:
    """Extract tool names from async def declarations in catalog_tools.py."""
    text = server_path.read_text()
    return set(_TOOL_PATTERN.findall(text))


def check_parity(biome_tools: list, server_tools: set) -> list[str]:
    """Return list of issue strings; empty = no mismatches."""
    issues = []
    biome_names = {t["name"] for t in biome_tools}

    for name in sorted(biome_names - server_tools):
        issues.append(f"  BIOME_ONLY  {name}")
    for name in sorted(server_tools - biome_names):
        issues.append(f"  SERVER_ONLY {name}")

    return issues


def main() -> None:
    ap = argparse.ArgumentParser(description="Check .biome catalog parity with catalog_tools.py")
    ap.add_argument("--biome", default=str(_DEFAULT_BIOME), help=".biome input file")
    ap.add_argument("--server", default=str(_DEFAULT_SERVER), help="catalog_tools.py path")
    args = ap.parse_args()

    biome = Path(args.biome)
    server = Path(args.server)

    biome_tools = read_tool_catalog(biome, _NO_DEFAULT)
    server_tools = get_server_tools(server)

    issues = check_parity(biome_tools, server_tools)

    if issues:
        print(f"mismatches={len(issues)}")
        for issue in issues:
            print(issue)
        sys.exit(1)
    else:
        print(f"mismatches=0  ({len(biome_tools)} tools verified)")


if __name__ == "__main__":
    main()
