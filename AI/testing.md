# Testing

Run everything from the repository root in a POSIX shell. You need [uv](https://docs.astral.sh/uv/), Git and, for the add-on, the .NET SDK.

## Set up the test environment

```sh
cd server
uv sync --locked
```

This creates `server/.venv` with the versions in `server/uv.lock`. `biome-editor-core` and `biome-mcp` come from public Git commits. The commands below run in `server/`, unless they say otherwise.

## Run the tests

After an add-on edit, start with the two quick checks. They take seconds. Several tests look for strings in the C# files, so a rename can fail them.

```sh
dotnet build ../godot-plugin/GodotPlugin.csproj
uv run --locked pytest ../tests/test_plugin_structure.py -q
```

The tests that CI runs. They need no other repository:

```sh
uv run --locked pytest ../tests -m "not dsl_compiler" -q -n 3 --dist worksteal
```

The full suite adds the tests marked `dsl_compiler`. They need the [generator toolchain](#generated-files):

```sh
uv run --locked pytest ../tests -q -n 3 --dist worksteal
```

Lint and catalog checks:

```sh
uv tool run ruff check src/ --config pyproject.toml
python3 ../dsl/check_content_lock.py
```

### Baseline

Measured on December 25, 2026 on macOS with Python 3.12 and uv 0.12.1:

| Check | Result |
|---|---|
| Tests without `dsl_compiler` | 1258 passed, 1 skipped, about 11 s |
| Full suite with the toolchain | 1326 passed, 1 skipped, about 17 s |
| Ruff | No findings |
| `check_content_lock.py` | 13 inputs and 16 outputs match |
| `dotnet build` of the add-on project | 0 errors, 10 warnings |
| The same with `-c ExportDebug` or `-c ExportRelease` | 15 errors |

The skipped test is the [editor test](#check-in-a-live-editor). The export configurations fail because no add-on file is guarded from them: editor types are compiled into the game. The README shows how to [exclude the add-on](../README.md#before-you-export-your-game).

## What CI checks

[ci-python.yml](../.github/workflows/ci-python.yml) has three jobs:

| Job | Check |
|---|---|
| Lint | Ruff on `server/src/`, with the newest Ruff version |
| Test (four variants) | Tests without `dsl_compiler` on Python 3.11 and 3.12, Ubuntu and macOS |
| DSL freshness | `dsl/check_content_lock.py`: the hashes of the catalog sources, the generator and its outputs |

CI builds no C#, starts no editor and does not run the generator. It does not notice a stale [tool catalog page](../docs/tools/index.md).

A push starts the workflow only for changes under `server/`, `tests/`, `dsl/` or the workflow file. A pull request to `master` starts it for any change.

## Check in a live editor

[test_verify_editor.py](../tests/test_verify_editor.py) is the automated check. It copies the add-on into a temporary project, builds it, starts a headless editor on a free port with its own profile folder, and closes it at the end. It covers scene trees, node pages, renames, edits (`check_edits` in `tests/godot_live_checks.py`), batches, particles and reference reports, through the MCP server and the CLI. On December 25, 2026 it passed in about ten seconds with Godot 4.7.2 .NET on Apple Silicon macOS.

```sh
GODOT_TEST_EDITOR=/path/to/the/godot/dotnet/executable uv run --locked pytest ../tests/test_verify_editor.py -q
```

It does not cover undo or saving. To check those by hand, use a disposable Godot 4.7.2 .NET project. From the repository root:

```sh
GAME=/path/to/disposable/project
mkdir -p "$GAME/addons"
cp -R godot-plugin/addons/biome_mcp "$GAME/addons/"
```

1. Create a C# solution if the project has none, build it, and enable **Biome MCP** under project plugins.
2. Open a scene. Leave only this editor running: [two editors can share a port](architecture.md#two-editors).
3. Follow the [quickstart](../README.md#read-an-open-scene), then read back every edit you make. Type `server/.venv/bin/gbiome` instead of `gbiome`: the quickstart installs a copy, and this one runs your working tree.
4. Close without saving.

Record what you checked in [verification](../docs/verification.md).

## Build the documentation

Keep the environment outside the repository: `.gitignore` does not cover every venv name.

```sh
python3 -m venv /tmp/biome-godot-docs-venv
. /tmp/biome-godot-docs-venv/bin/activate
python -m pip install -r requirements-docs.txt
bash .github/scripts/build-pages.sh /tmp/biome-godot-docs
```

[pages.yml](../.github/workflows/pages.yml) runs the same script. It publishes [README.md](../README.md) as `getting-started.md`, [AI/README.md](README.md) as `developer-guide.md`, the pages in `docs/`, and the SVG files in `docs/assets/`. Then it checks the links in the built site.

Rules for published pages ([build_docs.py](../.github/scripts/build_docs.py)):

- Link local files with inline Markdown links. HTML `img` or `a` tags, reference links and link titles are not rewritten.
- Do not use root-relative paths. A missing target fails the build.
- The rewrite also applies inside code blocks.
- Keep the README headings `Quickstart` and `Read an open scene`: other pages link to them.
- Links to unpublished files, such as the other files in `AI/`, become GitHub links.

## Generated files

Do not edit these by hand. The sources are in `dsl/`.

`dsl/generate.py` writes 16 files:

- `server/src/godot_mcp/tools/`: `_generated_catalog.py`, `_generated_help.py`, `_generated_effort_levels.py`, `_generated_server.py`, `_generated_blast.py`, `_generated_tags.py`, `_generated_reads.py`, `_generated_expect.py`, `_generated_protocol.py`, `_generated_settings.py`
- `godot-plugin/addons/biome_mcp/Generated/`: `CommandRouter.g.cs`, `Protocol.g.cs`, `ToolMeta.g.cs`, `ActionReads.g.cs`, `ToolRoster.g.cs`, `Settings.g.cs`

The block between the `biome:begin` and `biome:end` markers in [docs/tools/index.md](../docs/tools/index.md) comes from the `md-tools` step in [biome.project](../dsl/biome.project). `dsl/content-lock.json` records the hashes of the generator inputs and of the 16 files.

Regeneration needs Node.js and two checkouts beside this repository, both named in `dsl/biome.project`:

- `biome-game-engine-core-mcp`, exactly at the `AT` commit. It is public.
- `biome-dsl`, the generator toolchain, at the `TOOLCHAIN` commit. A newer one is accepted while its tool files are the same. It is not published. `BIOME_DSL_ROOT` or `BIOME_CLI` can point to another place.

From the repository root, with `server/.venv/bin` first on your `PATH`:

```sh
npm ci --prefix ../biome-dsl/implementations/typescript
cli=../biome-dsl/implementations/typescript/packages/biome/src/bin.mjs
node "$cli" lock check --project dsl
node "$cli" generate --project dsl
python3 dsl/generate.py --write-lock
node "$cli" generate --check --project dsl
```

`python3 dsl/check.py` then compares the catalog with the registered tools. Without the toolchain these commands fail, even for a change to `protocol.biome` or `settings.biome` only. Do not patch generated files to compensate.

Rules for the sources:

- `protocol.biome` holds one `SURFACE protocol` block: `CONST` rows and a closing `END`. Values are JSON strings, integers in the C# `int` range or finite decimal numbers. Anything else is an error.
- In `godot-tools.biome`, `CMD` and `FUNC` keep the wire command and the Python function when a public name changes.
