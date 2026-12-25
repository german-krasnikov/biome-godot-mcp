"""Verify committed DSL inputs and outputs without a compiler checkout."""

import hashlib
import json
from pathlib import Path

DSL = Path(__file__).resolve().parent
SOURCES = (
    "biome.project",
    "project.lock",
    "godot-tools.biome",
    "protocol.biome",
    "protocol_parser.py",
    "settings.biome",
    "biome_parser.py",
    "generate.py",
    "generate_catalog.py",
    "generate_protocol.py",
    "generate_safety.py",
    "generate_settings.py",
    "check_content_lock.py",
)
PYTHON_OUT = DSL.parent / "server/src/godot_mcp/tools"
EDITOR_OUT = DSL.parent / "godot-plugin/addons/biome_mcp/Generated"


def content_lock(dsl_dir: Path, out_dir: Path, router_out: Path) -> dict:
    root = dsl_dir.resolve().parent

    def digests(paths):
        return {
            path.resolve().relative_to(root).as_posix(): "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
            for path in paths
        }

    targets = [*sorted(out_dir.glob("_generated_*.py")), *sorted(router_out.glob("*.g.cs"))]
    return {"schema": 1, "sources": digests(dsl_dir / name for name in SOURCES), "targets": digests(targets)}


def main() -> int:
    lock = json.loads((DSL / "content-lock.json").read_text(encoding="utf-8"))
    actual = content_lock(DSL, PYTHON_OUT, EDITOR_OUT)
    if lock != actual:
        for section in ("sources", "targets"):
            expected = lock.get(section, {})
            for path in sorted(expected.keys() | actual[section].keys()):
                if expected.get(path) != actual[section].get(path):
                    print(f"stale: {path}")
        print("Regenerate with python3 dsl/generate.py --write-lock using the pinned local compiler.")
        return 1
    print(f"Verified {len(actual['sources'])} committed DSL inputs and {len(actual['targets'])} outputs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
