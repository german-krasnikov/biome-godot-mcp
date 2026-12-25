# Command guide

Every command has one name and one set of arguments, in the terminal and in an MCP client. The [quickstart](../README.md#quickstart) installs `gbiome`. The [tool catalog](tools/index.md) lists all 127 names.

## Call a command

```sh
gbiome call set_node_property --args '{"path":"SpawnPoint","prop":"position","value":"128,64"}'
```

- Pass arguments as one JSON object in `--args`. The form `name=value` is not read by `gbiome call`.
- Add `--port 9601` to choose an editor. Without it, `gbiome` takes the newest file in `~/.biome-godot-mcp/ports/`.
- `gbiome help` lists the subcommands and `gbiome list` the commands.
- With the editor open, `gbiome call godot_help --args '{"tool_name":"set_node_property"}'` prints the arguments. `gbiome describe` prints only the summary.
- An unknown command, an unknown argument or a wrong type is refused before the editor receives anything. The exit code is then 1. [Batches](#run-several-commands-at-once) check less.
- For most commands, an empty `path` means the root node of the scene. `get_node_children` refuses it.

## Serve an MCP client

`gbiome serve` starts a stdio server. [Connect your AI client](../README.md#connect-your-ai-client) shows the setup.

| Profile | Command | Tools the client sees |
|---|---|---|
| Full, the default | `gbiome serve` | All 127 commands |
| Compact | `gbiome serve --profile compact` | `discover_tools`, `tool_help`, `read_game_tool`, `edit_game_tool` |

The compact profile reaches the same commands through its four tools. It keeps the tool list in the client short.

The server connects to port 9600, or to `GODOT_MCP_PORT`. It does not read the port files. In Claude Code:

```sh
claude mcp add --scope user godot -e GODOT_MCP_PORT=9601 -- gbiome serve
```

## Read a large scene

`get_scene_tree` returns indented text by default. These arguments bound and shape the reply:

| Argument | Meaning |
|---|---|
| `depth` | Levels below the start node, 3 by default. 0 returns only the start node |
| `max_nodes` | At most this many nodes, 1 to 1000 |
| `root_id` | Start at this node: an exact scene path or an ID from an earlier reply |
| `format` | `legacy` (the default text), `text`, `json` or `summary` |
| `include_ids` | Add IDs and paths to text rows |

With `text`, `json` or `summary`, the reply says whether it was cut and where to continue. These formats stop at 250 nodes unless you set `max_nodes`. The default text does not say that it was cut.

IDs look like `id:123`. They survive a rename and stay valid while the scene is loaded. Commands that take a node path accept them too.

For a branch with many children, read pages. Pass `next_cursor` from the reply as `cursor` to continue:

```sh
gbiome call get_node_children --args '{"path":"Enemies","page_size":50}'
```

If the children change in between, the cursor is refused. Start again without it.

## Run several commands at once

```sh
gbiome call execute_batch --args '{"ops":[{"cmd":"get_scene_tree","args":{"depth":1}},{"cmd":"get_node_properties","args":{"path":"Player"}}]}'
```

Inside a batch, `create_node` takes `type` instead of `node_type`, and [a few other names differ](../AI/architecture.md#names-and-arguments). A batch checks command names, not argument names. **A misspelled `path` makes the operation act on the scene root**, and the reply still says `ok`.

The editor runs the operations in order. Each reply row is `ok` or `err`. An error does not stop the rows after it. The 17 commands that have no editor command of their own, such as `godot_help`, are refused inside a batch.

`execute_batch_atomic` takes only command names without arguments, and its rollback does not cover scene edits. Do not rely on it to undo a change.

## Set particle properties

For GPU and CPU particle nodes, use `get_particle_system`, `set_particle_property`, `play_particles`, `stop_particles` and `restart_particles`.

```sh
gbiome call set_particle_property --args '{"path":"Rain","prop":"amount","value":"64"}'
```

Write the value as text: `"64"`, `"2.5"` or `"true"`. A value of the wrong type or outside the property's range returns an error, and the node keeps its old value.

## Check the project after edits

- `validate_references` scans saved `.tscn` and `.tres` files for missing external resources. It returns JSON with `missing_refs`, `details` and `complete`.
- `verify_after_change` returns the same report and tries to load every `.gd` script. It does not build C#.

`complete` is `false` while the editor is still scanning files. Read the report again later.
