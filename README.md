# biome-godot-mcp

MCP server for Godot 4 Editor automation. 127 tools across 22 categories,
powered by the [biome-mcp](https://github.com/german-krasnikov/biome-mcp) framework.

## Architecture

```
MCP client ──stdio──> Python MCP server ──TCP 9600──> C# Godot editor plugin
                        │                                │
                  AgentMCP + BiomeCLI            CommandRouter
                  MCP results + BiomeError        GDScript/C# integration
                  DSL codegen (_generated_*)        16 generated C# files
```

- **127 tools** generated from `dsl/godot-tools.biome` (single source of truth)
- **22 tool categories**: Scene, Objects, Console, Screenshot, Batch, Signals, Assets, Materials, Playtest, Testing, Compile, Verify, Scripts, Editor, Meta, Media, Render, Animation, VFX, Timeline + more
- **21 core ABC adapters** from [biome-game-engine-core-mcp](https://github.com/german-krasnikov/biome-game-engine-core-mcp)
- **MCP Skills**: `godot-batch` via native FastMCP Skills, `biome://skills/godot-batch`, the `batch_guide` prompt and `gbiome skills godot-batch`
- **1059+ Python tests**, CI on GitHub Actions

## biome-mcp Integration

| Module | Usage |
|---|---|
| `CompactMCP` | Server with `strip_titles` + `forbid_extra_properties` + `truncate_descriptions(80)` |
| `CommandResult` | Typed responses via `.text` |
| `BiomeError` | Error taxonomy with `ErrorCode` enum |
| `BiomeCLI` + `ToolProvider` | CLI framework (`list`, `call`, `describe`, `batch`, `shell`) |
| `Transport` | TCP framing, heartbeat, command ledger (re-exports) |
| `SendPipelineMixin` | Shared send queue (re-export) |

## Requirements

- Godot 4.x with C# support
- Python 3.11+, [uv](https://docs.astral.sh/uv/)
- FastMCP 4.2.6 via biome-mcp 0.2.0. The uv lock pins the framework and editor contracts by Git revision.

## Quick Start

1. **Install the plugin.** Copy `godot-plugin/addons/biome_mcp/` to your Godot project.
2. **Enable the plugin** in Project Settings > Plugins.
3. **Install the server:**
   ```bash
   cd server
   uv sync --locked
   source .venv/bin/activate
   ```
4. **CLI:**
   ```bash
   biome-godot-mcp skills godot-batch
   biome-godot-mcp version        # biome-godot-mcp 0.1.0
   biome-godot-mcp list           # 127 tools
   biome-godot-mcp call ping      # pong
   biome-godot-mcp doctor         # health check
   biome-godot-mcp serve          # start MCP server (stdio)
   ```

## Scene hierarchy

`gbiome serve` starts the full MCP profile. Use `gbiome serve --profile compact`
for progressive discovery and bounded text reads. Both profiles expose the same
engine operations and batch skill.

`get_scene_tree` still returns the original indented text by default. Choose
`format="json"` for structured rows, `format="text"` for compact text with
continuation metadata, or `format="summary"` for the count. Use `depth` and
`max_nodes` to bound the visit. The `root_id` argument accepts a returned node
ID or an exact scene path. IDs remain usable across renames while the scene is
loaded. Paths can also be used with existing editor commands.

Use `get_node_children(path=..., page_size=...)` for a wide branch. Pass its
`next_cursor` back as `cursor` to continue. If the parent's children change,
restart without a cursor.

## Public commands and batches

Use the canonical names from `gbiome list` or MCP discovery. For example, use
`set_node_property` for a general node property and `get_console_logs` for the
editor log. `execute_batch` uses public names at every nesting level, reports
rejected operations in order, and continues with valid ones. A text-mode
compact batch limits each scene-tree visit natively with its outer `limit`,
unless that operation sets `max_nodes` explicitly. `execute_batch_atomic`
accepts a comma-separated list or a JSON string array of public command names
and validates them before invoking the editor transaction.

For CPU or GPU particle nodes, use `get_particle_system`,
`set_particle_property`, `play_particles`, `stop_particles`, and
`restart_particles`. Supply property values as text matching the Godot type.
For example, set `amount` with `"64"`, `emitting` with `"true"`, or
`lifetime` with `"2.5"`. Read the particle system afterward to verify the change.

## Verification after edits

`validate_references` scans `ExtResource` paths in indexed `.tscn` and `.tres`
files. `verify_after_change` returns the same reference report alongside the
editor's GDScript resource-load and scan observations. It does not start a build,
and an idle editor is not confirmation of successful compilation. Check the
reported counts and whether the reference scan completed.

## Development

Keep `biome-dsl` and `biome-game-engine-core-mcp` as sibling checkouts at
the revisions in `dsl/biome.project`. A newer `biome-dsl` checkout is accepted while its tool files equal the pinned revision.
The catalog reader uses the shared TOOL
construct. The generator also checks its native protocol and settings outputs.
The native protocol reader accepts a single `SURFACE protocol` block with
`CONST` rows and a closing `END`. Use JSON-quoted strings, signed integers in
the C# `int` range, or finite decimal numbers. Unknown directives are errors.

```bash
npm ci --prefix ../biome-dsl/implementations/typescript
(cd server && uv sync --locked && uv run --locked python -m pytest ../tests -q -n 3 --dist worksteal)
cli=../biome-dsl/implementations/typescript/packages/biome/src/bin.mjs
node "$cli" lock check --project dsl
node "$cli" generate --project dsl
node "$cli" generate --check --project dsl
```

After changing DSL inputs, regenerate the artifacts and their content lock with
`python3 dsl/generate.py --write-lock`. Hosted CI checks that lock and runs the
tests selected by `-m "not dsl_compiler"`. Run the full suite locally with the
pinned compiler and core checkouts to exercise the compiler-backed tests.

## Related Projects

- [biome-mcp](https://github.com/german-krasnikov/biome-mcp) — shared MCP/CLI framework
- [biome-game-engine-core-mcp](https://github.com/german-krasnikov/biome-game-engine-core-mcp) — shared editor ABCs
- [unity-biome-mcp](https://github.com/german-krasnikov/unity-biome-mcp) — Unity MCP server
- [biome-unreal-mcp](https://github.com/german-krasnikov/biome-unreal-mcp) — Unreal MCP server
