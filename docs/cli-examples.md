# Godot .NET CLI examples

Install the CLI and C# add-on using the [README setup](../README.md#quickstart). Open the sample scene below in Godot 4.7.2 .NET and leave only that test editor connected. Use a disposable project for the last example, which edits the scene without saving. If multiple editors are running, add `--port` with the test editor’s port to each call.

Save this scene as `Main.tscn` in your disposable project and open it in Godot.

```text
[gd_scene format=3]

[node name="Main" type="Node"]

[node name="Player" type="Node" parent="."]
```

## Terminal replay

![Animated terminal replay of five verified tasks](assets/cli-terminal.svg)

## Claude Desktop-style replay

The chat replay shows a manual paste and an illustrative interpretation. The default branch’s MCP stdio entry point does not start. No tool was called from Claude.

![Illustrative Claude Desktop-style replay](assets/cli-claude.svg)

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
