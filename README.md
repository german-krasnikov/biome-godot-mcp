# biome-godot-mcp

MCP server for Godot 4 Editor automation. 126 tools across 22 categories,
powered by the [biome-mcp](https://github.com/german-krasnikov/biome-mcp) framework.

## Architecture

```
MCP client ──stdio──> Python MCP server ──TCP 9600──> C# Godot editor plugin
                        │                                │
                  CompactMCP + BiomeCLI            CommandRouter (126 handlers)
                  CommandResult + BiomeError        GDScript/C# integration
                  DSL codegen (_generated_*)        16 generated C# files
```

- **126 tools** generated from `dsl/godot-tools.biome` (single source of truth)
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
   biome-godot-mcp list           # 126 tools
   biome-godot-mcp call ping      # pong
   biome-godot-mcp doctor         # health check
   biome-godot-mcp serve          # start MCP server (stdio)
   ```

## Development

Run from the repository root with the sibling `biome-dsl` checkout at the
revision pinned in `dsl/biome.project`.

```bash
(cd server && uv run --locked python -m pytest ../tests -q)
node ../biome-dsl/implementations/typescript/packages/biome/src/bin.mjs generate --project dsl
node ../biome-dsl/implementations/typescript/packages/biome/src/bin.mjs generate --project dsl --check
```

## Related Projects

- [biome-mcp](https://github.com/german-krasnikov/biome-mcp) — shared MCP/CLI framework
- [biome-game-engine-core-mcp](https://github.com/german-krasnikov/biome-game-engine-core-mcp) — shared editor ABCs
- [unity-biome-mcp](https://github.com/german-krasnikov/unity-biome-mcp) — Unity MCP server
- [biome-unreal-mcp](https://github.com/german-krasnikov/biome-unreal-mcp) — Unreal MCP server
