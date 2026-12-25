# Godot MCP Tool Catalog

Generated from `dsl/godot-tools.biome`. Do not edit this section by hand.

These are the names for `gbiome call`, MCP clients and batches. [Eight of them fail](../../AI/architecture.md#broken-tools), and [some do less than their summary](../../AI/architecture.md#commands-that-differ-from-their-summary). The [command guide](../command-guide.md) shows the common ones.

<!-- biome:begin catalog -->
| Tool | Category | Effect | Summary |
|---|---|---|---|
| `get_scene_tree` | SCENE | RO | Get the scene tree with optional depth limit. |
| `get_node_children` | SCENE | RO | Page the direct children of an addressed scene node. |
| `find_nodes` | SCENE | RO | Find nodes matching a glob pattern and optional type filter. |
| `instance_scene` | SCENE | RW | Instance a PackedScene as child of a node. |
| `open_scene` | SCENE | RW | Open a .tscn file in the editor. |
| `save_scene` | SCENE | RW | Save the current scene. |
| `get_node_properties` | OBJECTS | RO | Get all properties of a node at the given scene path. |
| `set_node_property` | OBJECTS | RW | Set a property on a node. |
| `create_node` | OBJECTS | RW | Create a new node under parent path. |
| `delete_node` | OBJECTS | RW | Delete (QueueFree) the node at the given scene path. |
| `rename_node` | OBJECTS | RW | Rename a node in the scene tree. |
| `reparent_node` | OBJECTS | RW | Move a node to a new parent in the scene tree. |
| `duplicate_node` | OBJECTS | RW | Duplicate a node, optionally renaming the copy. |
| `call_method` | OBJECTS | RW | Call a method on a node. args is comma-separated values. |
| `describe_node` | OBJECTS | RO | Get detailed info about a node: type, groups, metadata, script, children count. |
| `set_active` | OBJECTS | RW | Enable or disable a node's processing via process_mode. |
| `set_transform` | OBJECTS | RW | Set position/rotation/scale on a 2D or 3D node. |
| `get_spatial_context` | OBJECTS | RO | Get spatial info: global position and nearby siblings within radius. |
| `inspect` | OBJECTS | RO | Batch inspect: get properties of N nodes in one call. |
| `get_console_logs` | CONSOLE | RO | Get the last N console log entries from Godot. |
| `mark_console` | CONSOLE | RW | Create a console watermark. Returns mark_id. |
| `get_console_logs_since` | CONSOLE | RO | Get console entries after a watermark. |
| `console_clear` | CONSOLE | RW | Clear the in-memory console log buffer. |
| `godot_screenshot` | SCREENSHOT | RO | Capture the editor viewport as base64 PNG. |
| `screenshot_game` | SCREENSHOT | RO | Capture a screenshot from the game viewport (Play Mode only). |
| `execute_batch` | BATCH | RW | Execute multiple commands in one round-trip. |
| `list_signals` | SIGNALS | RO | List all signals defined on the node at path. |
| `connect_signal` | SIGNALS | RW | Connect a signal on a node to a method on another node. |
| `get_connections` | SIGNALS | RO | Get all connections for the named signal on the node at path. |
| `disconnect_signal` | SIGNALS | RW | Disconnect a signal from a target node method. |
| `list_assets` | ASSETS | RO | List assets in a folder, optionally filtered by extension. |
| `get_asset_info` | ASSETS | RO | Get type and dependency info for an asset. |
| `create_resource` | ASSETS | RW | Create a new .tres resource of the given Godot type. |
| `import_asset` | ASSETS | RW | Trigger an asset filesystem scan to import or re-import a file. |
| `get_material` | MATERIALS | RO | Get properties of the material at the given resource path. |
| `set_material_property` | MATERIALS | RW | Set a property on a material resource and save it. |
| `create_material` | MATERIALS | RW | Create a new material resource. |
| `assign_material` | MATERIALS | RW | Assign material to a mesh slot. |
| `list_material_properties` | MATERIALS | RO | List all properties of a material. |
| `run_playtest` | PLAYTEST | RW | Run a Playtest DSL script against the current Godot scene. |
| `run_tests` | TESTING | RW | Run GUT tests. Returns run_id for use with get_test_run. |
| `get_test_run` | TESTING | RO | Get results for a previously started test run. |
| `run_tests_wait` | TESTING | RW | Run GUT tests and wait for results. Returns pass/fail summary. |
| `get_script_errors` | COMPILE | RO | Get GDScript parse errors for a specific file or the whole project. |
| `is_compiling` | COMPILE | RO | Check if the editor filesystem is currently scanning. |
| `build_csharp` | COMPILE | RO | Run dotnet build on the Godot project and return results. |
| `verify_after_change` | VERIFY | RO | Report editor compile observation and broken ExtResource references without starting a build. |
| `validate_references` | VERIFY | RO | Scan scene and resource files for broken ExtResource references. |
| `read_script` | SCRIPTS | RO | Read the contents of a GDScript or C# file. |
| `write_script` | SCRIPTS | RW | Write/create a script file. Path must start with res://. |
| `attach_script` | SCRIPTS | RW | Attach a script to a node. |
| `validate_script` | SCRIPTS | RO | Validate a GDScript file and report parse errors. |
| `get_editor_mode` | EDITOR | RO | Get the current editor display mode: 'headless' or 'gui'. |
| `get_project_path` | EDITOR | RO | Get the absolute path of the currently open Godot project. |
| `enter_play_mode` | EDITOR | RW | Start Play Mode. Empty scene_path plays the current scene. |
| `exit_play_mode` | EDITOR | RW | Stop Play Mode. |
| `get_play_state` | EDITOR | RO | Check if Play Mode is running. Returns 'playing' or 'stopped'. |
| `get_remote_tree` | EDITOR | RO | Get the scene tree in Play Mode (remote tree with node states). |
| `get_performance_monitors` | EDITOR | RO | Get Godot Performance counters: FPS, draw calls, objects, etc. |
| `undo` | EDITOR | RW | Undo the last editor action. |
| `get_selection` | EDITOR | RO | Get the currently selected nodes in the editor. |
| `select_node` | EDITOR | RW | Select a node in the editor's SceneTree. |
| `describe_class` | EDITOR | RO | List properties, methods, and signals of a Godot class via ClassDB. |
| `read_file` | EDITOR | RO | Read any file from res://. Path must start with res://. |
| `list_dir` | EDITOR | RO | List directory contents with file type indicators. |
| `search_files` | EDITOR | RO | Search for files matching a glob pattern in the project. |
| `get_project_setting` | EDITOR | RO | Read a ProjectSettings value by key. |
| `set_project_setting` | EDITOR | RW | Set a ProjectSettings value and save the project. |
| `set_effort` | META | RW | Set effort level 1-5 to control how many tools are visible. Lower = fewer tools. |
| `get_effort` | META | RO | Get the current effort level (1-5). |
| `godot_help` | META | RO | Get documentation for a tool, or list all available tools when tool_name is omitted. |
| `animation_player` | MEDIA | RW | Control AnimationPlayer: list clips, play, stop, pause, seek. |
| `restart_particles` | MEDIA | RW | Restart an addressed particle system. |
| `environment` | MEDIA | RW | Get or set WorldEnvironment / Camera3D environment properties. |
| `rescan_filesystem` | ASSETS | RW | Trigger a full editor filesystem rescan (EditorFileSystem.Scan). |
| `scene_diff` | EDITOR | RO | Compute a text diff between two scene tree snapshots. |
| `fingerprint` | EDITOR | RO | Hash the current scene state for before/after comparison. |
| `scan_scene` | VERIFY | RO | Full scene audit: orphan nodes, missing scripts, naming conventions. |
| `render_probe` | RENDER | RO | Explain why a 3D node is visible/invisible: check layers and parent chain. |
| `debug_draw` | RENDER | RW | Toggle editor debug draw mode (wireframe, overdraw, etc.). |
| `script_patch` | SCRIPTS | RW | Surgical edit: replace a line range in a script file. |
| `compare_screenshots` | SCREENSHOT | RO | Diff two base64 PNG screenshots and return similarity info. |
| `simulate_input` | EDITOR | RW | Simulate an input action in Play Mode. |
| `export_project` | EDITOR | RW | List export presets or trigger a project export. |
| `doctor_extended` | EDITOR | RO | Extended diagnostics: scene size, asset count, project settings, perf. |
| `ui_snapshot` | EDITOR | RO | Get Control hierarchy as text with rect info. |
| `execute_batch_atomic` | BATCH | RW | Execute multiple commands atomically; undo all on first error. |
| `runtime_get_property` | EDITOR | RO | Read a node property value during Play Mode. |
| `get_project_statistics` | EDITOR | RO | Quick project stats: node count, script count, scene count. |
| `find_unused_resources` | VERIFY | RO | Search for .tres/.material files not referenced by any scene or script. |
| `detect_circular_deps` | VERIFY | RO | Detect circular dependencies between GDScript files. |
| `scatter_nodes` | OBJECTS | RW | Mass-place nodes in a pattern (grid, random, circle) under a parent. |
| `click_button_by_text` | EDITOR | RW | Find and simulate a click on a Button node matching the given text. |
| `click_control` | EDITOR | RW | Simulate a click on a Control node at the given scene path. |
| `monitor_properties` | OBJECTS | RO | Get current values of multiple node properties in one call. |
| `apply_template` | EDITOR | RW | Apply a scene template from the dsl/templates/ directory. |
| `shader_manage` | ASSETS | RW | Create or read .gdshader files. |
| `navigation_bake` | EDITOR | RW | Bake navigation mesh for a NavigationRegion3D node. |
| `audio_bus` | EDITOR | RW | Audio bus management: list buses, get/set volume, mute. |
| `tilemap_edit` | OBJECTS | RW | TileMap operations: get or set a cell. |
| `runtime_set_property` | EDITOR | RW | Set a node property value during Play Mode. |
| `asset_lib_search` | ASSETS | RO | Search Godot Asset Library via REST API. |
| `asset_lib_install` | ASSETS | RW | Download and install an asset from the Asset Library into addons/. |
| `record_input` | EDITOR | RW | Start, stop, or query status of input event recording. |
| `replay_input` | EDITOR | RW | Replay a list of previously recorded input events. |
| `assert_node_state` | VERIFY | RO | Assert a node property matches an expected value outside Playtest DSL. |
| `runtime_call` | EDITOR | RW | Call a method on a node during Play Mode. |
| `wait_until` | EDITOR | RO | Poll a node property until it matches expected value or timeout expires. |
| `wait_for_node` | EDITOR | RO | Poll the scene tree until a node at path exists or timeout expires. |
| `game_logs` | CONSOLE | RO | Get in-game log entries from the Play Mode log buffer. |
| `job_status` | EDITOR | RO | Check the status of a background job (export, bake, test run). |
| `get_groups` | OBJECTS | RO | List all node groups in the scene and which nodes belong to each. |
| `sync_compilation` | EDITOR | RW | Build C# project and reload assembly — Godot equivalent of sync_unity. |
| `list_animations` | ANIMATION | RO | List animations on an AnimationPlayer. |
| `play_animation` | ANIMATION | RW | Play an animation. |
| `stop_animation` | ANIMATION | RW | Stop the current animation. |
| `get_animation` | ANIMATION | RO | Get animation details (tracks, length). |
| `get_particle_system` | VFX | RO | Get particle system properties. |
| `set_particle_property` | VFX | RW | Set a particle system property. |
| `play_particles` | VFX | RW | Start emitting particles. |
| `stop_particles` | VFX | RW | Stop emitting particles. |
| `list_tracks` | TIMELINE | RO | List tracks in an animation. |
| `add_track` | TIMELINE | RW | Add a track to an animation. |
| `set_keyframe` | TIMELINE | RW | Set a keyframe on a track. |
| `get_keyframes` | TIMELINE | RO | Get keyframes from a track. |
| `play_timeline` | TIMELINE | RW | Play an animation from a given time. |
| `stop_timeline` | TIMELINE | RW | Stop timeline playback. |

<!-- biome:end catalog -->
