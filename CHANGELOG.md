# Changelog

All notable changes to biome-godot-mcp are documented here.

## [Unreleased]

### biome-mcp Framework Migration (Phase 1)

- **CompactMCP** with `strip_titles` + `forbid_extra_properties` + `truncate_descriptions(80)`.
- **CommandResult** typed responses — all 126 tools return `.text`.
- **BiomeError** in bridge — connection errors use `ErrorCode.CONNECTION_LOST`.
- **BiomeCLI** + `GodotToolProvider` replaces argparse CLI.
- **DSL `biome.project`** + `content-lock.json` for freshness verification.
- Renamed `dsl/parser.py` → `dsl/biome_parser.py` (avoid stdlib shadow).

### Shared Benefits (Phase 3)

- **MCP Skills**: `biome://catalog` resource + `batch_guide` prompt.
- **Batch metrics**: footer with command count and round-trips saved.

### Core ABC Adapters

- 21 adapters implementing biome-game-engine-core-mcp ABCs.
- 16 tool-layer ABCs + IAssetManager + IEditorSettings + IBatchSystem + IVerifySystem + ITestingSystem.
- biome-editor-core added as optional `[core]` dependency.

### Transport DRY

- `send_pipeline.py`, `state.py`, `heartbeat.py`, `command_ledger.py` — all re-exports from biome_mcp.transport.
- `lockfile.py` delegates to `biome_mcp.transport.port_file` shared primitives.

### Initial Implementation

- 126 DSL tools across 22 categories.
- C# Godot editor plugin with TCP listener and CommandRouter.
- 16 generated files (Python + C#) from DSL.
- `generate.py --check` verifies all generated files.
