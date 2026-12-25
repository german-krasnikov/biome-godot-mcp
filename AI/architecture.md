# Architecture

Statements about behaviour inside the editor come from reading the source, unless the text names a check. One automated test starts Godot, and [CI skips it](testing.md#check-in-a-live-editor).

Short paths: `addon/` is `godot-plugin/addons/biome_mcp/`, `py/` is `server/src/godot_mcp/`.

## Two paths

| Path | Process |
|---|---|
| `gbiome call` → tool function → TCP → add-on in the open editor | One short process and one connection for each call |
| MCP client → stdio → `gbiome serve` → tool function → TCP → add-on | One process for each client. It connects on the first tool call and keeps the connection |

Both paths run the same tool functions. `_call_public` in `py/cli.py` builds the MCP server object in its own process and calls the tool on it, so names, argument checks and error texts are the same. The add-on does not talk to the process of a running game.

`create_server` in `py/server.py` builds the server from the generated catalog. It offers two profiles:

- **Full:** every catalog command is a tool.
- **Compact** (`--profile compact`): the client sees `discover_tools`, `tool_help`, `read_game_tool` and `edit_game_tool`, which come from `biome-mcp`.

Both also publish the resources `godot://scene_tree`, `godot://project_info`, `godot://audit_log` and `biome://catalog`, the skill `godot-batch` from `py/skills.py`, and the prompts `batch_guide` and `namespace_guide`.

## One request

1. `_make_call_handler` in `py/cli.py` parses `--args` as a JSON object. It ignores words it does not know, such as `name=value`.
2. `_call_public` refuses names that are not in `TOOL_CATALOG`. It takes `--port`, or the port from `_latest_port`.
3. `GodotBridge.connect` in `py/bridge/__init__.py` opens the socket (5 s timeout).
4. The generated wrapper in `py/tools/_generated_server.py` checks the arguments and calls the function in `py/tools/<module>.py`. That function sets the wire command and the wire keys.
5. `GodotBridge.send` queues the command. The send pipeline, framing and port-file code come from the external `biome-mcp` package.
6. The frame is a 4-byte big-endian length followed by UTF-8 JSON: `{"id","cmd","args","op_id"}`.
7. `HandleClientAsync` in `addon/ConnectionHandler.cs` reads it. It answers `ping` itself. Everything else goes to the main thread with `CallDeferred`.
8. `CommandRouter.Dispatch` in `addon/CommandRouter.cs` tries, in order: hand-written routes, `DispatchGenerated` (`addon/Generated/CommandRouter.g.cs`), then `ExtensionRegistry`.
9. A handler in `addon/Commands/` returns `{"id","ok":true,"data":"..."}` or `{"id","ok":false,"err":"..."}`.
10. The CLI prints the text. An error goes to standard error with exit code 1. An MCP client gets a tool result or a tool error.

### Discovery and ports

- The plugin reads `biome_mcp/port` from `project.godot` (default 9600) when it starts. Restart the plugin after a change.
- It binds `127.0.0.1` only. If the bind fails, it tries the configured port six times in all, blocking the editor for about 6 s, then 9601 to 9699, then a port chosen by the system.
- The bind sets `ReuseAddress`. On macOS that lets a second editor bind the same port, so no fallback happens (see [two editors](#two-editors)).
- It writes `~/.biome-godot-mcp/ports/<port>.port`: process ID on line 1, project path on line 2 (`addon/PortFileManager.cs`). `Stop` removes the file.
- The CLI takes the newest file by modification time. It checks neither the process nor the project.
- The MCP server does not read these files. It uses `GODOT_MCP_PORT`, or 9600.
- After a fallback, `Plugin started on :N` still prints the requested port, and the status panel shows a port only while a client is connected. The output also prints `Port N unavailable, using fallback :M`. Trust the port files.

### Two editors

Measured on macOS with a stand-in program that binds like `ConnectionHandler.Start`, on .NET 6 and 11: a second process bound the same port without an error, and new connections reached the second one. Godot itself was not run, and Linux and Windows were not tested.

For two add-ons on one macOS machine, the code then implies:

- Both listen on 9600 and share `9600.port`, which now names the second project.
- `--port 9600` cannot select the first editor.
- Stopping either plugin removes `9600.port`.

Give each project its own `biome_mcp/port` and restart the plugin. Pass that number to `gbiome call` with `--port`, and to the MCP server with `GODOT_MCP_PORT`. This was not run with two Godot editors.

## Module map

| File in `addon/` | Owns |
|---|---|
| `BiomeMCPPlugin.cs` | Plugin start and stop, status panel, settings menu |
| `ConnectionHandler.cs`, `Wire.cs` | Listener, client loop, framing, hop to the main thread |
| `PortFileManager.cs` | Port files |
| `GodotPluginHost.cs` | A command registration list that nothing calls |
| `CommandRouter.cs`, `Generated/` | Routing, generated argument readers and constants |
| `Commands/` | One static handler class per domain. `NodeHelper.cs` resolves node paths, `PropertyValue.cs` converts text to a property's type, `SceneTreeSnapshot.cs` walks a bounded tree |
| `JsonHelper.cs` | Hand-written JSON reader and writer |
| `Playtest/` | Parser and executor for `run_playtest` |
| `Extensions/ExtensionRegistry.cs` | Custom commands registered from C# |
| `PluginContext.cs` | Access to the plugin and its undo manager |
| `BiomeMCPSettings.cs`, `BiomeMCPSettingsWindow.cs`, `BiomeMCPStatusPanel.cs`, `BiomeLabel.cs` | Settings and editor UI |

| File in `py/` | Owns |
|---|---|
| `cli.py` | `serve`, `call`, `version`, `doctor`, `port`, `skills`, `headless`. `list`, `describe`, `batch`, `shell` and `help` come from `biome-mcp`. `__main__.py` runs it |
| `doctor.py`, `headless.py`, `constants.py` | Health checks, headless launch, environment variables |
| `bridge/` | TCP client |
| `server.py`, `resources.py`, `skills.py` | MCP server, its resources and the batch skill |
| `tools/` | One function for each command, used by the CLI and the server. `_generated_*.py` are generated |
| `adapters/` | `biome-editor-core` interfaces over the client. `tools/verify.py` uses one. Only tests import the others |

## Names and arguments

The catalog is the contract for the CLI, MCP clients and batches. The wire is a private second vocabulary. `NATIVE_COMMANDS` in `py/tools/_generated_catalog.py` maps 110 catalog names to wire commands. 21 of them differ, for example:

| Catalog name | Wire command |
|---|---|
| `set_node_property` | `set_property` |
| `set_transform` | `move_node_transform` |
| `execute_batch` | `batch` |
| `get_console_logs` | `get_console` |

In `dsl/godot-tools.biome`, `CMD` names the wire command and `FUNC` the Python function where they differ from the tool name.

These 17 names have no wire command of their own. Python answers them, some with the help of other wire commands:

`mark_console`, `build_csharp`, `set_effort`, `get_effort`, `godot_help`, `scene_diff`, `script_patch`, `compare_screenshots`, `doctor_extended`, `detect_circular_deps`, `apply_template`, `asset_lib_search`, `asset_lib_install`, `assert_node_state`, `wait_until`, `wait_for_node`, `job_status`

Some argument keys change on the way to the wire:

| Command | Catalog argument | Wire key |
|---|---|---|
| `create_node` | `node_type` | `type` |
| `create_resource` | `resource_type` | `type` |
| `set_material_property` | `prop` | `property` |
| `list_assets` | `ext` | `filter` |
| `run_tests`, `run_tests_wait` | `name_filter` | `filter` |
| `get_console_logs_since` | `mark_id` | `since` (a Unix time) |
| `run_playtest` | `path` | Python reads the file and sends `script` |

**A batch row equals a direct call.** `_wire_arguments` in `py/tools/batch.py` checks each operation against the catalog, fills in the defaults and renames the keys with its own table `_WIRE_KEYS`. `tests/test_batch_arguments.py` compares every command with the direct call and fails if the table is wrong. A row with an unknown, missing or wrong argument carries `_public_rejection` and is not executed. Batches still take the older wire keys, such as `type` for `node_type`. The one difference: `run_playtest` needs `script` in a batch, because only the direct call reads the file in `path`.

`godot_help` prints the arguments of a command. It needs a connection, like every `gbiome call`. `gbiome describe` shows no arguments.

The router also accepts names that are not in the catalog: `get_version`, `editor`, `editor_camera`, `editor_camera_get`, `ping` and commands from `ExtensionRegistry`. The CLI and the MCP server refuse them.

### Node paths

`NodeHelper.FindByPath` accepts `Smoke/SpawnPoint`, `/Smoke/SpawnPoint` or `SpawnPoint` when `Smoke` is the scene root. `.` is not accepted. It also accepts `id:<number>`, the instance ID that `get_scene_tree` and `get_node_children` return. For `create_node`, pass an empty `parent` to add under the root.

**An empty `path` means the scene root for most commands.** The same holds for `new_parent` and `node_path`. `get_node_children` refuses an empty `path`, and `delete_node` refuses the root by any name. The handlers read a missing key as empty, so only the Python side catches a misspelled one. A client that speaks the wire protocol itself gets no such check.

## Value encoding

- `JsonHelper` is not a JSON parser. It takes the first `"key":` in the whole request, at any depth. Only the scene tree and batch handlers use `System.Text.Json`.
- So never name an argument `id`, `cmd`, `args` or `op_id`: the key of the envelope is found first. This already breaks the `args` argument of `call_method` and `runtime_call`.
- Pass `set_node_property` values as strings: `"value":"128,64"`, not `128`. A number is refused.
- `\uXXXX` escapes are not decoded. Replies escape only quotes, backslashes, newlines, returns and tabs, so other control characters break the reply.
- `addon/Commands/PropertyValue.cs` converts text to the type of a property. `set_node_property`, `set_transform`, `set_material_property`, `environment`, `set_keyframe` and `set_particle_property` use it. It throws for an unknown property and for text that does not fit, so nothing changes. `PropertyValue.Set` also reads the value back. If Godot ignored it (`z_index` 99999, a read-only property) or cleared the property (a resource of the wrong class), it restores the old value and throws. A rounded or clamped value is accepted, and the reply shows it, unless the property already held the result: then the reply is an error that names the value. It covers booleans, numbers, vectors, rectangles, colours, strings, node paths and resources. Other types, such as `Transform2D` or arrays, are refused.
- Vectors and colours may stand in parentheses, as `PropertyValue.Format` prints them. A colour can also be a name or an HTML code.
- A resource property takes a `res://` path, the class name of a new resource, or an empty text for none. New `metadata/...` entries become strings.
- `set_keyframe` takes the type from the node and property that the track animates, also through a resource, as in `Sprite:material:blend_mode`. It refuses a track without them. An `animation` track takes the name of an animation; one that starts itself freezes Godot. Audio and method tracks take no key here.
- `set_particle_property` also checks the range, and refuses a value that Godot rounds or clamps.
- The replies of `set_node_property`, `set_transform`, `environment` and `set_material_property` show the value read back from Godot. The `rename_node` reply repeats the request.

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
| No port file | `No Godot editor port file found; pass port`, exit 1 |
| Stale port file or closed editor, CLI | `[Errno …] Connect call failed`, exit 1 |
| Closed editor, MCP server | The call fails after about 72 s (three retries) with `Editor not responding` |
| Unknown command, unknown argument, missing argument, wrong type | An error text, exit 1. Nothing is sent |
| `--args` is not a JSON object | An error text, exit 1 |
| Editor error | Its text, exit 1. The FastMCP log line above it is on standard error too |
| No reply in 30 s, or the link drops | `Editor not responding`. The edit may have happened: read the scene before you repeat it |
| Request over 10,000,000 bytes | The plugin closes the connection |
| Reply over 10,485,760 bytes | The client rejects it (`Editor not responding`) |
| Second editor on the same machine | On macOS it shares the port: see [two editors](#two-editors). On another port, the newest port file wins for the CLI: pass `--port` |
| `gbiome doctor` after a fallback | Reports a failure, because it checks only 9600 or `GODOT_MCP_PORT` |
| `gbiome` without arguments | Starts the MCP server and waits for input |
| `gbiome --help` | Prints a usage error. Use `gbiome help` |
| `gbiome headless`, Godot exits non-zero | Prints `error (exit N)` and still exits **0** |
| `gbiome headless`, no `godot` on `PATH` | Python traceback |

`GODOT_MCP_PORT` sets the port of the MCP server. It does not override the port file that `call` picks. `GODOT_MCP_HOST` changes the host for both.

Constants in `dsl/protocol.biome` do not all reach the code. Frame size, backoff, session timeout and protocol version are set separately in `py/bridge/`, `py/constants.py` and `addon/ConnectionHandler.cs`. The add-on takes its default port from `dsl/settings.biome`; the CLI and the bind values come from `dsl/protocol.biome`.

## Safety and undo

**Access.** No authentication. `write_script` and the shader command are limited to `res://` paths; `read_script`, `list_dir` and `search_files` are not. `create_material` and `set_material_property` save to any path they are given, and `create_material` overwrites without asking. `call_method` calls any method on a node. `run_tests` starts a Godot process. `asset_lib_install` downloads a package from the Godot Asset Library.

**Settings are not enforced.** `GetSecurityLevel`, `GetMutationMode` and `IsToolEnabled` are read only by `BiomeMCPSettingsWindow.cs`. A tool checkbox saved under an old name is still read (`ToolRoster.PreviousPreferenceKey`). The generated `ToolMeta` and `ActionReads` classes have no caller.

**Saving.** Node edits stay unsaved until `save_scene` or an editor save. These write to disk at once: `write_script`, shader creation, `set_project_setting` (stores a string and saves `project.godot`), and resource, material and animation saves.

**Undo.** Node create, delete, rename, reparent, duplicate, property and transform edits register `EditorUndoRedoManager` actions, as do signal, script, instancing, scatter, tile, particle, material property and environment edits. No undo test exists.

- The undo of `delete_node` only adds the child back. It does not restore its `Owner` or position among siblings, so a scene saved after the undo may not contain the node (read from source).
- File writes, project settings, `assign_material`, `navigation_bake`, `audio_bus`, timeline track and key edits, `call_method` and `runtime_*` changes have no undo.

## Commands that differ from their summary

| Command | What the code does |
|---|---|
| `runtime_get_property`, `runtime_set_property`, `runtime_call`, `get_remote_tree` | Require Play mode, then use the **edited** scene, not the running game |
| `run_playtest` | Checks the edited scene. Do not use `WAIT`: the editor freezes for good, because the main thread waits for a timer that only it can advance |
| `call_method`, `runtime_call` | Call the method with no arguments: `args` is never read |
| `get_console_logs`, `get_console_logs_since`, `game_logs` | Always empty: nothing calls `ConsoleCommands.Log` |
| `godot_screenshot` | Captures the 3D editor viewport only and replies with base64 text |
| `screenshot_game` | Does not look up the game viewport: it casts the first node under the editor main screen. Expect an error or the wrong image |
| `verify_after_change`, `get_script_errors` | Try to load `.gd` files. No C# build. `verify_after_change` adds the report of `validate_references` |
| `validate_script` | `ok` means the file loaded. No errors are listed |
| `is_compiling` | Reports a filesystem scan, not a C# build |
| `sync_compilation` | The add-on replies `build: ok` before the build starts, so a failed build is not reported. `timeout` limits only the wait for that reply |
| `runtime_set_property` | Passes the value on as a string, unconverted, and replies as if it worked |
| `record_input` | Records nothing: nothing calls `CaptureEvent` |
| `simulate_input`, `replay_input` | Require Play mode, then feed input to the editor process, not the running game |
| `run_tests`, `run_tests_wait` | Need the GUT add-on. `run_tests_wait` freezes the editor for up to `timeout` seconds (default 120), and `gbiome` gives up after 30 s |
| `find_unused_resources` | Ignores references from `.cs`, `.tres` and `project.godot`. Do not delete from its list |
| `validate_references` | Scans `.tscn` and `.tres` files on disk, so unsaved edits are not checked. `complete` is false while the editor scans |
| `export_project` | With arguments, always returns an error naming the Godot command to run |
| `create_resource` | Ignores `properties`: `ApplyProperties` looks for it at the top of the request, not inside `args` |
| `undo`, rollback in `execute_batch_atomic` | Use history `0`, Godot's global history. Scene edits are in the scene's history |
| `execute_batch_atomic` | Runs command names only, and refuses those that need arguments. Do not rely on it being atomic |
| `apply_template` | Always `template not found`: the repository has no `dsl/templates` |
| `job_status` | Always `0 jobs` or `not found`: nothing registers a job |
| `asset_lib_install` | Unpacks into the folder where `gbiome` or the MCP server runs, not into the open project |
| `set_effort`, `godot://audit_log` | Unused: no code filters by effort or records a call |

## Extension points

**A command in the catalog.**

1. Add a `TOOL` entry to `dsl/godot-tools.biome` with `FORWARD`, `HANDLER <class>` and `MODULE <module>`. Without `HANDLER` no route is generated. Without `FORWARD` or `CMD` the command has no wire name.
2. Add the handler in `addon/Commands/`: read keys with `JsonHelper.Extract*`, reject an empty `path`, reply with `JsonHelper.Ok` or `JsonHelper.Error`, and register scene edits through `PluginContext.GetUndoRedo`.
3. Add the function, and `register`, in `py/tools/<module>.py`.
4. [Regenerate](testing.md#generated-files).
5. Update the count `127` in `tests/test_dsl.py`, `tests/test_parser_typed.py`, `tests/test_server_registration.py`, `tests/test_public_names.py` and `tests/test_verify_editor.py`, and `EXPECTED_FORWARD_TOOLS` in `tests/test_dsl.py`.

A hand-written route in `CommandRouter.Dispatch` alone, like the material and animation routes, does not make a command callable: the CLI and the server need the catalog entry.

**A project-specific command.** From C#, `ExtensionRegistry.Register(name, callable)` adds a wire command. The callable receives the request JSON and id and returns the reply JSON. Only a client that speaks the wire protocol itself can call it. `gbiome call`, batches and MCP clients refuse the name. No run of this is recorded.

GDScript extensions do not work: nothing scans for `BiomeMCPExtension` or registers it, although its comment says so. `godot-plugin/examples/custom_extension.gd` therefore has no effect.
