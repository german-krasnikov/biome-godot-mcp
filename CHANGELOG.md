# Changelog

All notable changes to biome-godot-mcp are documented here.

## [Unreleased]

### What changes for you

- **The MCP server starts.** `gbiome serve` is a stdio server for Claude Code, Codex and other clients. `gbiome serve --profile compact` offers four tools instead of 127.
- **One command name everywhere.** The CLI, MCP clients and batches use the same names, and the CLI takes the same arguments as an MCP client. 22 commands have new names, for example `set_property` is `set_node_property`. `create_node` takes `node_type` instead of `type`. The [renamed commands](#renamed-commands) are listed below.
- **Mistakes are refused early.** An unknown command, an unknown argument or a wrong type returns an error before the editor receives anything, in a single call and in a batch. Before, a misspelled `path` in a batch changed or deleted the scene root.
- **A value that does not fit is an error.** `set_node_property`, `set_transform`, `set_material_property`, `environment` and `set_keyframe` used to store zero, white or nothing and answer `ok`. An unknown property name and a value that Godot ignores are errors too. Vectors may stand in parentheses, and colours may be names or codes such as `#ff8800`.
- **`set_transform` is one undo step.** `delete_node` refuses the scene root.
- **Large scenes.** `get_scene_tree` takes `max_nodes`, `root_id` and `format`. The new `get_node_children` reads a branch page by page. Node IDs work in place of paths.
- **Particles.** `set_particle_property` checks the type and range of a value and refuses what does not fit. `particle_system` is replaced by five separate commands.
- **Reference reports.** `validate_references` and `verify_after_change` return JSON with counts. They also find a deleted file that the editor still has in memory.
- **Simpler installation.** `uv tool install --python 3.12 ./server` replaces the longer command with a separate framework pin.

To update, run `git pull`, then `uv tool install --reinstall --python 3.12 ./server`. Replace the folder `addons/biome_mcp` in your Godot project too, and build again. An older add-on does not match the new commands.

Some commands no longer work from the CLI:

- Names that are not in the catalog are refused: `ping`, `get_version`, `editor`, `editor_camera`, `editor_camera_get`, and commands registered by your own C# extensions.

If you call `gbiome` from scripts:

- `gbiome list` groups the commands and adds a summary to each. Use `gbiome list --json` for machine-readable output.
- Errors are plain text on standard error instead of JSON.
- `gbiome` without arguments starts the MCP server and waits. It used to print a usage error.
- `gbiome --help` ends with a usage error and exit code 2. Use `gbiome help`.

### Renamed commands

| Before | Now |
|---|---|
| `set_property` | `set_node_property` |
| `move_node_transform` | `set_transform` |
| `get_console` | `get_console_logs` |
| `console_mark` | `mark_console` |
| `get_console_since` | `get_console_logs_since` |
| `godot_batch`, `batch` | `execute_batch` |
| `batch_execute_atomic` | `execute_batch_atomic` |
| `screenshot` | `godot_screenshot` |
| `wire_signal` | `connect_signal` |
| `get_signal_connections` | `get_connections` |
| `play_scene` | `enter_play_mode` |
| `stop_scene` | `exit_play_mode` |
| `undo_last` | `undo` |
| `sync_godot` | `sync_compilation` |
| `get_vfx` | `get_particle_system` |
| `set_vfx` | `set_particle_property` |
| `play_vfx` | `play_particles` |
| `stop_vfx` | `stop_particles` |
| `list_timeline_tracks` | `list_tracks` |
| `add_timeline_track` | `add_track` |
| `set_timeline_key` | `set_keyframe` |
| `get_timeline_keys` | `get_keyframes` |
| `particle_system` | `get_particle_system`, `set_particle_property`, `play_particles`, `stop_particles`, `restart_particles` |

### For contributors

- The Python side uses FastMCP 4.2.6 through `biome-mcp`. `biome-editor-core` is a required dependency, pinned by commit in `server/pyproject.toml` and `server/uv.lock`.
- `dsl/generate.py` writes all generated code. `dsl/check_content_lock.py` checks it without the generator toolchain, and CI runs it.
- `ToolArgs.g.cs`, `tools/generated/catalog_params.py`, `tools/generated/catalog_tools.py` and the `IFACE` notes in the catalog are gone. Nothing uses them any more.
- 21 adapters implement the shared interfaces of `biome-game-engine-core-mcp`.
- CI installs with `uv sync --locked` and runs the tests in parallel.
