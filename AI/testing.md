# Testing

Run everything from the repository root in a POSIX shell. You need [uv](https://docs.astral.sh/uv/), Git and, for the add-on, the .NET SDK.

## Set up the test environment

The tests also need the public core repository **beside** this one, under this exact name:

```sh
git clone https://github.com/german-krasnikov/biome-game-engine-core-mcp.git ../biome-game-engine-core-mcp
```

Then create the environment:

```sh
export PYTHONDONTWRITEBYTECODE=1
uv venv --python 3.12 server/.venv
uv pip install --no-sources --python server/.venv/bin/python \
  'biome-mcp @ git+https://github.com/german-krasnikov/biome-mcp.git@8bfba788e90ed666bc4f1562d25bc38eefd4f33f' \
  -e ./server
uv pip install --python server/.venv/bin/python pytest pytest-asyncio \
  'biome-editor-core @ git+https://github.com/german-krasnikov/biome-game-engine-core-mcp.git'
```

- `PYTHONDONTWRITEBYTECODE` matters because some `.pyc` files are tracked by Git. Without it a test run changes them.
- `uv sync --project server --locked --extra core` does not work with the current public repositories: it reports conflicting URLs for `biome-mcp`.

## Run the tests

After an add-on edit, start with the two quick checks. They take seconds. Several tests look for strings in the C# files, so a rename can fail them.

```sh
dotnet build godot-plugin/GodotPlugin.csproj
server/.venv/bin/python -m pytest -p no:cacheprovider tests/test_plugin_structure.py
```

`tests/conftest.py` looks for `biome_mcp` in places under your home directory before the environment. Give the run an empty `HOME` to test the installed package.

The part that can pass from public sources:

```sh
HOME="$(mktemp -d)" server/.venv/bin/python -m pytest -p no:cacheprovider \
  --ignore=tests/test_dsl.py --ignore=tests/test_parser_typed.py \
  --ignore=tests/test_server.py --ignore=tests/test_server_registration.py
```

The full suite:

```sh
HOME="$(mktemp -d)" server/.venv/bin/python -m pytest -p no:cacheprovider
```

The run takes several minutes. Three tests wait through real retry delays: `test_multiple_sends_while_disconnected`, `test_send_while_disconnected_attempts_reconnect` and `test_send_raises_connection_error_after_max_retries`.

Lint:

```sh
uv tool run ruff check server/src/ --config server/pyproject.toml
```

### Baseline

Measured on December 25, 2026 on macOS with Python 3.12, at commit `4d6e654`:

| Check | Result |
|---|---|
| Tests without the four files above | 880 passed |
| Full suite | 971 passed, 26 failed, 41 errors |
| Ruff | 14 errors, from the invalid generated module |
| `dotnet build godot-plugin/GodotPlugin.csproj` | 0 errors, 10 warnings |
| The same with `-c ExportDebug` or `-c ExportRelease` | 13 errors |

The test failures come from two causes: `catalog_tools.py` does not compile, and the generator toolchain is missing. The export configurations fail because no add-on file is guarded from them: editor types are compiled into the game. The README shows how to [exclude the add-on](../README.md#before-you-export-your-game). CI builds no C#.

## Why CI is red

[ci-python.yml](../.github/workflows/ci-python.yml) has three jobs. All fail:

| Job | Cause |
|---|---|
| Lint | The 14 Ruff errors |
| Test (four variants) | The core repository is not checked out. Collection stops on `No module named 'product_codegen'`, so **no test runs** |
| DSL freshness | The same import fails before any file is compared |

A push starts the workflow only for changes under `server/`, `tests/`, `dsl/` or the workflow file. A pull request to `master` starts it for any change.

## Check in a live editor

No automated engine test exists. A build proves only that the add-on compiles. To check behaviour, use a disposable Godot 4.7.2 .NET project:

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

`dsl/generate.py` writes 14 files and records their hashes in `dsl/content-lock.json`:

- `server/src/godot_mcp/tools/`: `_generated_catalog.py`, `_generated_help.py`, `_generated_effort_levels.py`, `_generated_blast.py`, `_generated_tags.py`, `_generated_reads.py`, `_generated_expect.py`, `_generated_protocol.py`, `_generated_settings.py`
- `godot-plugin/addons/biome_mcp/Generated/`: `Protocol.g.cs`, `ToolMeta.g.cs`, `ActionReads.g.cs`, `ToolRoster.g.cs`, `Settings.g.cs`

The generator toolchain renders five more, listed in [biome.project](../dsl/biome.project):

- `godot-plugin/addons/biome_mcp/Generated/CommandRouter.g.cs` and `ToolArgs.g.cs`
- `server/src/godot_mcp/tools/generated/catalog_params.py` and `catalog_tools.py`
- The block between the `biome:begin` and `biome:end` markers in [docs/tools/index.md](../docs/tools/index.md)

Regeneration needs the core repository and the toolchain pinned by `TOOLCHAIN` in `dsl/biome.project`. That toolchain is not published. Without it, `python dsl/generate.py --check` and `python dsl/check.py` fail, even for a change to `protocol.biome` or `settings.biome` only, and you should not patch generated files to compensate.

If you have the toolchain, you also need Node.js. Check out the toolchain at the `TOOLCHAIN` commit and the core repository at the `AT` commit, both named in `dsl/biome.project`. Set `BIOME_CLI` to the toolchain's command-line entry script, then run both lanes:

```sh
server/.venv/bin/python dsl/generate.py
node "$BIOME_CLI" generate --project dsl
```

The first writes the 14 files and `content-lock.json`, the second the other five. These two commands are read from `product_codegen.py` in the core repository and have not been run here.

You can still check that the 14 hashed files and their four sources are unchanged:

```sh
python3 -c "import json,hashlib;d=json.load(open('dsl/content-lock.json'));print([p for s in ('sources','targets') for p,h in d[s].items() if 'sha256:'+hashlib.sha256(open(p,'rb').read()).hexdigest()!=h])"
```

`[]` means they match. This does not cover the five toolchain outputs.
