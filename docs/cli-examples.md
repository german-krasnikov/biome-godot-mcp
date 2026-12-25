# Godot .NET CLI examples

These transcripts were recorded with the version of December 5, 2026. Four things are different today: `set_property` is called [`set_node_property`](#current-commands), `create_node` takes `node_type` instead of `type`, `validate_references` replies with a JSON report, and errors are plain text instead of JSON.

The transcripts keep the original `biome-godot-mcp` spelling. `gbiome` is the short name of the same CLI.

## Current commands

Use these forms today. The successful replies in the transcripts below still apply, except for `validate_references`. An error now prints a log line and its message, for example `Parent not found: .`.

```sh
gbiome call get_scene_tree --args '{"depth":2}'
gbiome call create_node --args '{"node_type":"Marker2D","parent":"Smoke","name":"SpawnPoint"}'
gbiome call set_node_property --args '{"path":"SpawnPoint","prop":"position","value":"128,64"}'
gbiome call get_node_properties --args '{"path":"SpawnPoint"}'
gbiome call rename_node --args '{"path":"SpawnPoint","new_name":"EastSpawn"}'
gbiome call find_nodes --args '{"pattern":"EastSpawn"}'
gbiome call describe_node --args '{"path":"EastSpawn"}'
gbiome call validate_references
```

The [command guide](command-guide.md) explains the argument format.

## Prepare the sample scene

Install the CLI and C# add-on using the [README setup](../README.md#quickstart). Open the sample scene below in Godot 4.7.2 .NET and leave only that test editor connected. Use a disposable project, because some examples edit the scene without saving. If multiple editors are running, add `--port` with the test editor’s port to each call.

## Claude Code via Bash

![Claude Code-style workflow replay](assets/claude-code-terminal.svg)

Illustrated from an actual Claude Code session. The prompts are verbatim and the replies summarize verified CLI results.

## Claude Desktop-style replay

![Illustrative Claude Desktop-style replay](assets/cli-claude.svg)

Illustrated Claude Desktop-style conversation with manually relayed Godot CLI results. This is not a native MCP recording.

## System-shell walkthrough

![Verified system-shell walkthrough](assets/cli-terminal.svg)

A system-shell walkthrough.

<details>
<summary>Copy the sample Godot scene</summary>

Save this scene as `Main.tscn` in your disposable project and open it in Godot.

```text
[gd_scene format=3]

[node name="Main" type="Node"]

[node name="Player" type="Node" parent="."]
```

</details>

## Recorded workflow

The five requests below were sent in English to one Claude Code 2.1.337
print-mode session per project. The display is illustrated, not a screen
recording. Each collapsed turn includes the actual Bash calls and their
tool results, with trailing whitespace trimmed. No MCP servers were loaded
for this capture.

<details>
<summary>Prepare this workflow fixture</summary>

Follow the [Godot setup](../README.md#quickstart). For this capture, the
disposable scene contains only a `Node2D` named `Smoke` at the root and a
`Marker2D` named `Marker` beneath it. The CLI connects to the open test editor
on port `9600`. Use the port of your own editor. This workflow adds an
`Area2D` node but does not configure a collision shape, and does not save
the scene.

</details>

<details>
<summary>1. Add a spawn point to the scene.</summary>

```sh
./biome-godot-mcp call create_node --port 9600 --args '{"type":"Marker2D","parent":".","name":"SpawnPoint"}'
```

The first attempt returned an error.

```text
Exit code 1
{"id": "0001", "ok": false, "err": "Parent not found: ."}
```

```sh
./biome-godot-mcp call get_scene_tree --port 9600 --args '{"depth":2}'
```

```text
Smoke [Node2D]
  Marker [Marker2D]
```

```sh
./biome-godot-mcp call create_node --port 9600 --args '{"type":"Marker2D","parent":"Smoke","name":"SpawnPoint"}'
```

```text
created: /Smoke/SpawnPoint [Marker2D]
```

```sh
./biome-godot-mcp call get_scene_tree --port 9600 --args '{"depth":2}'
```

```text
Smoke [Node2D]
  Marker [Marker2D]
  SpawnPoint [Marker2D]
```

</details>

<details>
<summary>2. Move the spawn point to (128, 64).</summary>

```sh
./biome-godot-mcp call set_property --port 9600 --args '{"path":"SpawnPoint","prop":"position","value":"128,64"}'
```

```text
position = (128, 64)
```

```sh
./biome-godot-mcp call get_node_properties --port 9600 --args '{"path":"SpawnPoint"}'
```

```text
process_mode: 0
process_priority: 0
process_physics_priority: 0
process_thread_group: 0
physics_interpolation_mode: 0
auto_translate_mode: 0
editor_description:
visible: true
modulate: (1, 1, 1, 1)
self_modulate: (1, 1, 1, 1)
show_behind_parent: false
top_level: false
oversampling_with_scale: 0
light_mask: 1
visibility_layer: 1
z_index: 0
z_as_relative: true
y_sort_enabled: false
texture_filter: 0
texture_repeat: 0
material: <Object#null>
use_parent_material: false
position: (128, 64)
rotation: 0.0
scale: (1, 1)
skew: 0.0
gizmo_extents: 10.0
script:
```

</details>

<details>
<summary>3. Add a trigger area under the spawn point.</summary>

```sh
./biome-godot-mcp call create_node --port 9600 --args '{"type":"Area2D","parent":"SpawnPoint","name":"Trigger"}'
```

```text
created: /Smoke/SpawnPoint/Trigger [Area2D]
```

```sh
./biome-godot-mcp call get_scene_tree --port 9600 --args '{"depth":3}'
```

```text
Smoke [Node2D]
  Marker [Marker2D]
  SpawnPoint [Marker2D]
    Trigger [Area2D]
```

</details>

<details>
<summary>4. Rename the spawn point to EastSpawn.</summary>

```sh
./biome-godot-mcp call rename_node --port 9600 --args '{"path":"SpawnPoint","new_name":"EastSpawn"}'
```

```text
renamed: SpawnPoint -> EastSpawn
```

```sh
./biome-godot-mcp call get_scene_tree --port 9600 --args '{"depth":3}'
```

```text
Smoke [Node2D]
  Marker [Marker2D]
  EastSpawn [Marker2D]
    Trigger [Area2D]
```

</details>

<details>
<summary>5. Verify the spawn position and trigger path.</summary>

```sh
./biome-godot-mcp call get_node_properties --port 9600 --args '{"path":"EastSpawn"}'
```

```text
process_mode: 0
process_priority: 0
process_physics_priority: 0
process_thread_group: 0
physics_interpolation_mode: 0
auto_translate_mode: 0
editor_description:
visible: true
modulate: (1, 1, 1, 1)
self_modulate: (1, 1, 1, 1)
show_behind_parent: false
top_level: false
oversampling_with_scale: 0
light_mask: 1
visibility_layer: 1
z_index: 0
z_as_relative: true
y_sort_enabled: false
texture_filter: 0
texture_repeat: 0
material: <Object#null>
use_parent_material: false
position: (128, 64)
rotation: 0.0
scale: (1, 1)
skew: 0.0
gizmo_extents: 10.0
script:
```

```sh
./biome-godot-mcp call get_scene_tree --port 9600 --args '{"depth":3}'
```

```text
Smoke [Node2D]
  Marker [Marker2D]
  EastSpawn [Marker2D]
    Trigger [Area2D]
```

</details>

## Captured Claude Code Bash calls

These five calls came from one Claude Code 2.1.337 print-mode session with
Bash enabled and no MCP servers. The transcript shows the actual commands and
tool results, not a simulated assistant response.

<details>
<summary>Prepare a disposable capture workspace</summary>

Follow the quickstart and open only the disposable fixture described above.
For these captures the installed CLI was linked into an otherwise empty
directory. From the repository root:

```sh
DEMO_DIR="$(mktemp -d)"
ln -s "$PWD/server/.venv/bin/biome-godot-mcp" "$DEMO_DIR/biome-godot-mcp"
cd "$DEMO_DIR"
```

Keep the disposable Godot editor and add-on running with the sample scene open. The capture used port `29723`. Replace it with the port of your own test editor. Do not save the scene after adding `SpawnPoint`.

</details>

<details>
<summary>1. Read the open scene hierarchy</summary>

```sh
./biome-godot-mcp call get_scene_tree --port 29723 --args '{"depth":2}'
```

```text
Main [Node]
  Player [Node]
```

</details>

<details>
<summary>2. Find the Player by name</summary>

```sh
./biome-godot-mcp call find_nodes --port 29723 --args '{"pattern":"Player"}'
```

```text
/Main/Player [Node]
```

</details>

<details>
<summary>3. Check Player before adding a marker</summary>

```sh
./biome-godot-mcp call describe_node --port 29723 --args '{"path":"Player"}'
```

```text
type: Node
children: 0
```

</details>

<details>
<summary>4. Create a Marker2D under Player without saving</summary>

```sh
./biome-godot-mcp call create_node --port 29723 --args '{"type":"Marker2D","parent":"Player","name":"SpawnPoint"}'
```

```text
created: /Main/Player/SpawnPoint [Marker2D]
```

</details>

<details>
<summary>5. Confirm the new SpawnPoint path</summary>

```sh
./biome-godot-mcp call find_nodes --port 29723 --args '{"pattern":"SpawnPoint"}'
```

```text
/Main/Player/SpawnPoint [Marker2D]
```

</details>

<details>
<summary>1. Read the open scene hierarchy</summary>

```sh
server/.venv/bin/biome-godot-mcp call get_scene_tree --args '{"depth":2}'
```

```text
Main [Node]
  Player [Node]
```

</details>


<details>
<summary>2. Find a node by name</summary>

```sh
server/.venv/bin/biome-godot-mcp call find_nodes --args '{"pattern":"Player"}'
```

```text
/Main/Player [Node]
```

</details>


<details>
<summary>3. Check a node type and child count</summary>

```sh
server/.venv/bin/biome-godot-mcp call describe_node --args '{"path":"Player"}'
```

```text
type: Node
children: 0
```

</details>


<details>
<summary>4. Check the scene for broken references</summary>

```sh
server/.venv/bin/biome-godot-mcp call validate_references
```

```text
no broken references
```

</details>


<details>
<summary>5. Add a temporary spawn marker and locate it</summary>

```sh
server/.venv/bin/biome-godot-mcp call create_node   --args '{"type":"Marker2D","parent":"Player","name":"SpawnPoint"}'
server/.venv/bin/biome-godot-mcp call find_nodes --args '{"pattern":"SpawnPoint"}'
```

```text
created: /Main/Player/SpawnPoint [Marker2D]
/Main/Player/SpawnPoint [Marker2D]
```

</details>


Close the disposable scene without saving, or remove the marker after the example with `gbiome call delete_node --args '{"path":"Player/SpawnPoint"}'`.
