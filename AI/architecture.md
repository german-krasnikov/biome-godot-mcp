# Architecture

Statements about behaviour inside the editor come from reading the source. No automated test starts Godot.

Short paths: `addon/` is `godot-plugin/addons/biome_mcp/`, `py/` is `server/src/godot_mcp/`.

## Two paths

| Path | Status |
|---|---|
| `gbiome call` → TCP → add-on in the open editor | Works |
| MCP client → stdio → `py/server.py` → TCP → add-on | Does not start |

Each `gbiome call` is one short process and one connection. The add-on does not talk to the process of a running game.

The stdio server has four separate blockers:

1. `py/server.py` imports `mcp.server.fastmcp`, which MCP SDK 2 removed.
2. `py/tools/generated/catalog_tools.py` is not valid Python: two string defaults are written as `\"==\"`.
3. `register_all` in that file calls `meta.register` and `help_tool.register`. Neither module defines `register`.
4. You cannot fall back to SDK 1: the `biome-mcp` commit pinned in the [quickstart](../README.md#quickstart) requires SDK 2.

A fifth fault would show at call time: the six timeline tools are declared with `MODULE animation`, but their functions are in `py/tools/timeline.py`.

## One request

1. `_cmd_call` in `py/cli.py` takes `--port`, or the port from `_latest_port`.
2. `GodotBridge.connect` in `py/bridge/__init__.py` opens the socket (5 s timeout).
3. `GodotBridge.send` queues the command. The send pipeline, framing and port-file code come from the external `biome-mcp` package.
4. The frame is a 4-byte big-endian length followed by UTF-8 JSON: `{"id","cmd","args","op_id"}`.
5. `HandleClientAsync` in `addon/ConnectionHandler.cs` reads it. It answers `ping` itself. Everything else goes to the main thread with `CallDeferred`.
6. `CommandRouter.Dispatch` in `addon/CommandRouter.cs` tries, in order: hand-written routes, `DispatchGenerated` (`addon/Generated/CommandRouter.g.cs`), then `ExtensionRegistry`.
7. A handler in `addon/Commands/` returns `{"id","ok":true,"data":"..."}` or `{"id","ok":false,"err":"..."}`.
8. The CLI prints `data` if present, otherwise the whole reply. It exits 1 when `ok` is false.

### Discovery and ports

- The plugin reads `biome_mcp/port` from `project.godot` (default 9600) when it starts. Restart the plugin after a change.
- It binds `127.0.0.1` only. If the bind fails, it tries the configured port six times in all, blocking the editor for about 6 s, then 9601 to 9699, then a port chosen by the system.
- The bind sets `ReuseAddress`. On macOS that lets a second editor bind the same port, so no fallback happens (see [two editors](#two-editors)).
- It writes `~/.biome-godot-mcp/ports/<port>.port`: process ID on line 1, project path on line 2 (`addon/PortFileManager.cs`). `Stop` removes the file.
- The CLI takes the newest file by modification time. It checks neither the process nor the project.
- After a fallback, `Plugin started on :N` still prints the requested port, and the status panel shows a port only while a client is connected. The output also prints `Port N unavailable, using fallback :M`. Trust the port files.

### Two editors

Measured on macOS with a stand-in program that binds like `ConnectionHandler.Start`, on .NET 6 and 11: a second process bound the same port without an error, and new connections reached the second one. Godot itself was not run, and Linux and Windows were not tested.

For two add-ons on one macOS machine, the code then implies:

- Both listen on 9600 and share `9600.port`, which now names the second project.
- `--port 9600` cannot select the first editor.
- Stopping either plugin removes `9600.port`.

Give each project its own `biome_mcp/port`, restart the plugin, and pass that number to `gbiome call` with `--port`. This was not run with two Godot editors.

## Module map

| File in `addon/` | Owns |
|---|---|
| `BiomeMCPPlugin.cs` | Plugin start and stop, status panel, settings menu |
| `ConnectionHandler.cs`, `Wire.cs` | Listener, client loop, framing, hop to the main thread |
| `PortFileManager.cs` | Port files |
| `GodotPluginHost.cs` | A command registration list that nothing calls |
| `CommandRouter.cs`, `Generated/` | Routing, generated argument readers and constants |
| `Commands/` | One static handler class per domain. `NodeHelper.cs` resolves node paths |
| `JsonHelper.cs` | Hand-written JSON reader and writer |
| `Playtest/` | Parser and executor for `run_playtest` |
| `Extensions/ExtensionRegistry.cs` | Custom commands registered from C# |
| `PluginContext.cs` | Access to the plugin and its undo manager |
| `BiomeMCPSettings.cs`, `BiomeMCPSettingsWindow.cs`, `BiomeMCPStatusPanel.cs`, `BiomeLabel.cs` | Settings and editor UI |

| File in `py/` | Owns |
|---|---|
| `cli.py` | `version`, `doctor`, `port`, `list`, `call`, `headless`. `__main__.py` runs it |
| `doctor.py`, `headless.py`, `constants.py` | Health checks, headless launch, environment variables |
| `bridge/` | TCP client |
| `server.py`, `resources.py`, `tools/` | MCP lane. Python-only tools live in `tools/` |
| `adapters/` | `biome-editor-core` interfaces over the client. Only tests import them |

## Names and arguments

`gbiome call` sends the command name and the JSON **as typed**. The Python tool functions, with their renames and extra logic, are not involved. So the catalog is not the CLI contract.

These 17 catalog names exist only in Python. The editor answers `Unknown command`:

`console_mark`, `build_csharp`, `set_effort`, `get_effort`, `godot_help`, `scene_diff`, `script_patch`, `compare_screenshots`, `doctor_extended`, `detect_circular_deps`, `apply_template`, `asset_lib_search`, `asset_lib_install`, `assert_node_state`, `wait_until`, `wait_for_node`, `job_status`

Two names differ on the wire:

| Catalog name | Send |
|---|---|
| `godot_screenshot` | `screenshot` |
| `godot_batch` | `batch` |

Some argument keys differ too:

| Command | Catalog argument | Send |
|---|---|---|
| `create_node` | `node_type` | `type` |
| `create_resource` | `resource_type` | `type` |
| `set_material_property` | `prop` | `property` |
| `list_assets` | `ext` | `filter` |
| `run_tests`, `run_tests_wait` | `name_filter` | `filter` |
| `get_console_since` | `mark_id` | `since` (a Unix time, as a number) |
| `run_playtest` | `path` | Not read. Send the text as `script` |

`gbiome` has no help for arguments. When in doubt, read the handler in `addon/Commands/`.

The router also accepts names that are not in the catalog: `get_version`, `editor`, `editor_camera`, `editor_camera_get` and `ping`.

### Node paths

`NodeHelper.FindByPath` accepts `Smoke/SpawnPoint`, `/Smoke/SpawnPoint` or `SpawnPoint` when `Smoke` is the scene root. `.` is not accepted. For `create_node`, leave `parent` empty to add under the root.

**A missing or misspelled `path` key reads as empty, and for most commands empty means the scene root.** The same holds for `new_parent` and `node_path`. `set_property` or `delete_node` then act on the root. Check key names before you send an edit.

## Value encoding

- `JsonHelper` is not a JSON parser. It takes the first `"key":` in the whole request, at any depth.
- So never name an argument `id`, `cmd`, `args` or `op_id`: the key of the envelope is found first. This already breaks the `args` argument of `call_method` and `runtime_call`.
- A string argument sent as a number is read as empty. Pass `set_property` values as strings: `"value":"128,64"`, not `128`.
- Integer, float and boolean arguments must be real JSON numbers and booleans.
- `\uXXXX` escapes are not decoded. Replies escape only quotes, backslashes, newlines, returns and tabs, so other control characters break the reply.
- `set_property` converts the string by the property's current type. An unreadable number becomes 0, an unreadable vector becomes zero and an unreadable colour becomes white. The reply is still `ok`.
- `set_property` does not check that the property exists.
- The `set_property` reply shows the converted value and the `rename_node` reply repeats the request. Neither reads the node back. Read it again to verify.

## Invariants

- Call the Godot API only on the main thread. Code after `await` in `ConnectionHandler` runs on the thread pool.
- `Wire.cs` and `JsonHelper.cs` do not use Godot, and no add-on file uses Unity namespaces (`tests/test_plugin_structure.py`).
- `ping` is answered in `ConnectionHandler`, never routed (same test file).
- A reply carries the request `id`. The client drops the connection on a mismatch.
- A command already written to the socket is never sent again: `is_retry_safe` is false for every command.
- The listener binds loopback only.

## Failure behaviour

| Situation | Result |
|---|---|
| No port file | `No Godot editor port file found; pass --port`, exit 1 |
| Stale port file or closed editor | Python traceback ending in `ConnectionRefusedError` |
| Invalid `--args` JSON | Python traceback |
| Editor error | The reply JSON, exit 1 |
| No reply in 30 s, or the link drops | `Editor not responding` traceback. The edit may have happened: read the scene before you repeat it |
| Frame over 10,000,000 bytes | A larger request: the plugin closes the connection. A larger reply: the CLI rejects it (`Editor not responding`) |
| Second editor on the same machine | On macOS it shares the port: see [two editors](#two-editors). On another port, the newest port file wins: pass `--port` |
| `gbiome doctor` after a fallback | Reports a failure, because it checks only 9600 or `GODOT_MCP_PORT` |
| `gbiome headless`, Godot exits non-zero | Prints `error (exit N)` and still exits **0** |
| `gbiome headless`, no `godot` on `PATH` | Python traceback |

`GODOT_MCP_PORT` does not override the port file that `call` picks. `GODOT_MCP_HOST` changes the host.

Constants in `dsl/protocol.biome` do not all reach the code. Frame size, backoff, session timeout and protocol version are set separately in `py/bridge/`, `py/constants.py` and `addon/ConnectionHandler.cs`. The add-on takes its default port from `dsl/settings.biome`; the CLI and the bind values come from `dsl/protocol.biome`.

## Safety and undo

**Access.** No authentication. `write_script` and the shader command are limited to `res://` paths; `read_script`, `list_dir` and `search_files` are not. `create_material` and `set_material_property` save to any path they are given, and `create_material` overwrites without asking. `call_method` calls any method on a node. `run_tests` starts a Godot process.

**Settings are not enforced.** `GetSecurityLevel`, `GetMutationMode` and `IsToolEnabled` are read only by `BiomeMCPSettingsWindow.cs`. The generated `ToolMeta` and `ActionReads` classes have no caller.

**Saving.** Node edits stay unsaved until `save_scene` or an editor save. These write to disk at once: `write_script`, shader creation, `set_project_setting` (stores a string and saves `project.godot`), and resource, material and animation saves.

**Undo.** Node create, delete, rename, reparent, duplicate, property and transform edits register `EditorUndoRedoManager` actions, as do signal, script, instancing, scatter, tile, particle, material property and environment edits. No undo test exists.

- `move_node_transform` registers one action per field, so one call can need three undos.
- The undo of `delete_node` only adds the child back. It does not restore its `Owner` or position among siblings, so a scene saved after the undo may not contain the node (read from source).
- File writes, project settings, `assign_material`, `navigation_bake`, `audio_bus`, timeline track and key edits, `call_method` and `runtime_*` changes have no undo.

## Commands that differ from their summary

| Command | What the code does |
|---|---|
| `runtime_get_property`, `runtime_set_property`, `runtime_call`, `get_remote_tree` | Require Play mode, then use the **edited** scene, not the running game |
| `run_playtest` | Checks the edited scene. Do not use `WAIT`: the editor freezes for good, because the main thread waits for a timer that only it can advance |
| `call_method`, `runtime_call` | Call the method with no arguments: `args` is never read |
| `get_console`, `get_console_since`, `game_logs` | Always empty: nothing calls `ConsoleCommands.Log` |
| `screenshot` | Captures the 3D editor viewport only and replies with base64 text |
| `screenshot_game` | Does not look up the game viewport: it casts the first node under the editor main screen. Expect an error or the wrong image |
| `verify_after_change`, `get_script_errors` | Try to load `.gd` files. No C# build |
| `validate_script` | `ok` means the file loaded. No errors are listed |
| `is_compiling` | Reports a filesystem scan, not a C# build |
| `sync_godot` | Replies `build: ok` before the build starts, so a failed build is not reported. `timeout` is not read |
| `set_vfx`, `particle_system` set, `environment` set, `set_timeline_key`, `runtime_set_property` | Pass the value on as a string, unconverted, and reply as if it worked. A number or boolean property may not change |
| `record_input` | Records nothing: nothing calls `CaptureEvent` |
| `simulate_input`, `replay_input` | Require Play mode, then feed input to the editor process, not the running game |
| `run_tests`, `run_tests_wait` | Need the GUT add-on. `run_tests_wait` freezes the editor for up to `timeout` seconds (default 120), and `gbiome` gives up after 30 s |
| `find_unused_resources` | Ignores references from `.cs`, `.tres` and `project.godot`. Do not delete from its list |
| `validate_references` | Scans `.tscn` and `.tres` files on disk, so unsaved edits are not checked |
| `export_project` | With arguments, always returns an error naming the Godot command to run |
| `create_resource` | Ignores `properties`: `ApplyProperties` looks for it at the top of the request, not inside `args` |
| `undo_last`, rollback in `batch_execute_atomic` | Use history `0`, Godot's global history. Scene edits are in the scene's history |
| `batch_execute_atomic` | Splits a string on commas and sends command names without arguments. Do not rely on it being atomic |
| `set_effort`, audit log resource | MCP lane only, and unused: no code filters by effort or records a call |

## Extension points

**A command in the catalog.**

1. Add a `TOOL` entry to `dsl/godot-tools.biome` with `FORWARD`, `HANDLER <class>` and `MODULE <module>`. Without `HANDLER` no route is generated. Without `FORWARD` the command counts as Python-only.
2. Add the handler in `addon/Commands/`: read keys with `JsonHelper.Extract*`, reject an empty `path`, reply with `JsonHelper.Ok` or `JsonHelper.Error`, and register scene edits through `PluginContext.GetUndoRedo`.
3. Add the function, and `register`, in `py/tools/<module>.py`.
4. [Regenerate](testing.md#generated-files).
5. Update `EXPECTED_TOOLS` in `tests/test_dsl.py` and `tests/test_parser_typed.py`, `EXPECTED_FORWARD_TOOLS` in `tests/test_dsl.py`, and the `126` in `tests/test_server_registration.py`.

**Without the generator.** A hand-written route in `CommandRouter.Dispatch`, like the material and animation routes, makes a command callable from the CLI. `gbiome list` will not show a new name until the catalog outputs are regenerated.

**A project-specific command.** From C#, call `ExtensionRegistry.Register(name, callable)`. The callable receives the request JSON and id and returns the reply JSON. No run of this is recorded.

GDScript extensions do not work: nothing scans for `BiomeMCPExtension` or registers it, although its comment says so. `godot-plugin/examples/custom_extension.gd` therefore has no effect.
