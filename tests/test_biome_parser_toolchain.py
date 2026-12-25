"""The TOOLCHAIN check of dsl/biome_parser.parse_biome: the tool in the compiler checkout must equal the pin."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "dsl"))
import biome_parser  # noqa: E402

pytestmark = pytest.mark.dsl_compiler  # reads dsl/product_codegen.py of the sibling core checkout

SRC = "implementations/typescript/packages/biome/src"


def git(cwd: Path, *args: str) -> str:
    command = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args]
    return subprocess.check_output(command, cwd=cwd, text=True).strip()


def commit(cwd: Path, path: str) -> str:
    (cwd / path).parent.mkdir(parents=True, exist_ok=True)
    (cwd / path).write_text(f"{path}\n")
    git(cwd, "add", "--all")
    git(cwd, "commit", "--quiet", "-m", path)
    return git(cwd, "rev-parse", "HEAD")


@pytest.fixture
def compiler(tmp_path, monkeypatch):
    """A throwaway compiler checkout that parse_biome is pinned to; the core's check is real, its reader is not run."""
    checkout = tmp_path / "biome-dsl"
    checkout.mkdir()
    git(checkout, "init", "--quiet")
    commit(checkout, f"{SRC}/bin.mjs")
    pin = commit(checkout, f"{SRC}/support/render-surface.mjs")
    core = biome_parser._core_codegen()
    monkeypatch.setattr(core, "read_tool_catalog", lambda *_: [])
    monkeypatch.setattr(biome_parser, "_core_codegen", lambda: core)
    monkeypatch.setattr(biome_parser, "_DSL", tmp_path)
    (tmp_path / "biome.project").write_text(f"TOOLCHAIN {pin}\n")
    monkeypatch.setenv("BIOME_CLI", str(checkout / SRC / "bin.mjs"))
    return checkout


def test_a_commit_that_touches_only_a_document_passes(compiler):
    commit(compiler, "docs/note.md")
    assert biome_parser.parse_biome("tools.biome") == []


@pytest.mark.parametrize("change", [
    pytest.param(lambda src: (src / "bin.mjs").write_text("changed\n"), id="changed"),
    pytest.param(lambda src: (src / "new.mjs").write_text("new\n"), id="untracked"),
    pytest.param(lambda src: (src / "bin.mjs").unlink(), id="deleted"),
])
def test_a_tool_file_that_differs_from_the_pin_fails_and_is_named(compiler, change):
    change(compiler / SRC)
    with pytest.raises(RuntimeError, match=rf"differs from pin [0-9a-f]{{40}} in {SRC}/"):
        biome_parser.parse_biome("tools.biome")


def test_an_unknown_pin_fails(compiler):
    (compiler.parent / "biome.project").write_text(f"TOOLCHAIN {'f' * 40}\n")
    with pytest.raises(RuntimeError, match=rf"{git(compiler, 'rev-parse', 'HEAD')}.*{'f' * 40}"):
        biome_parser.parse_biome("tools.biome")


def test_the_core_check_stays_exact(compiler):
    pin = git(compiler, "rev-parse", "HEAD")
    commit(compiler, "docs/note.md")
    with pytest.raises(RuntimeError, match=f"expected {pin}"):
        biome_parser._require_checkout(compiler, pin)
