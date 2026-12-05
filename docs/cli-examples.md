# Godot .NET CLI examples

Install the CLI and C# add-on using the [README setup](../README.md#quickstart). Open the sample scene below in Godot 4.7.2 .NET and leave only that test editor connected. Use a disposable project for the last example, which edits the scene without saving. If multiple editors are running, add `--port` with the test editor’s port to each call.

## Claude Code via Bash

![Claude Code running the CLI through Bash](assets/cli-claude-code.svg)

Captured from actual Claude Code Bash calls to the installed CLI on a disposable fixture.

## Claude Desktop-style replay

![Illustrative Claude Desktop-style replay](assets/cli-claude.svg)

Illustrative conversation with manually pasted CLI output, not a screenshot. There is no native MCP call in this replay.

## System-shell walkthrough

![Verified system-shell walkthrough](assets/cli-terminal.svg)

A system-shell walkthrough. The installed CLI has no built-in interactive prompt.

<details>
<summary>Copy the sample Godot scene</summary>

Save this scene as `Main.tscn` in your disposable project and open it in Godot.

```text
[gd_scene format=3]

[node name="Main" type="Node"]

[node name="Player" type="Node" parent="."]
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


Close the disposable scene without saving, or remove the marker after the example with `server/.venv/bin/biome-godot-mcp call delete_node --args '{"path":"Player/SpawnPoint"}'`.
