# Biome Godot MCP

**Edit the open Godot scene from your terminal and read the result back.**

Godot 4.7.2 .NET (C#) · for you, Claude Code or another AI agent that can run commands · runs on your machine, checked on Apple Silicon macOS · free, MIT license. The `gbiome` CLI talks directly to an editor add-on. It does not need the included MCP server, which [does not start yet](docs/verification.md#mcp-stdio-status).

[![A 2D Godot scene called Smoke. A flag named EastSpawn marks x 128, y 64, with a smaller Trigger flag on the same pole. Beside it, gbiome reads the same scene tree and the same position, (128, 64).](docs/assets/film.svg)](docs/cli-examples.md#recorded-workflow)

Illustration of a recorded Claude Code run with this CLI. The flags and the tilted view are drawn. One refused attempt is [shown below](#when-the-agent-guesses-wrong) instead. [See every request, command and reply](docs/cli-examples.md#recorded-workflow).

[Quickstart](#quickstart) · [Docs](https://german-krasnikov.github.io/biome-godot-mcp/) · [Limits](#limits-and-safety) · [Other tools](#when-another-tool-fits-better)

## Quickstart

You need:

- **Godot 4.7.2 .NET.** The standard editor cannot run this C# add-on, and Godot 4.8 is not verified. Your game code can stay GDScript.
- **.NET 8 SDK or later**, for the same CPU architecture as Godot.
- **Git and [uv](https://docs.astral.sh/uv/getting-started/installation/).** uv downloads Python for you.
- **A macOS or Linux terminal.** Only macOS was checked.

**1. Install the `gbiome` command.**

```sh
git clone https://github.com/german-krasnikov/biome-godot-mcp.git
cd biome-godot-mcp
uv tool install --no-sources --python 3.12 \
  --with 'biome-mcp @ git+https://github.com/german-krasnikov/biome-mcp.git@8bfba788e90ed666bc4f1562d25bc38eefd4f33f' \
  ./server
gbiome version
```

The last line prints `biome-godot-mcp 0.1.0`. The `--with` line pins the [Python framework](https://github.com/german-krasnikov/biome-mcp) under this tool. If uv warns that its folder is not on your `PATH`, run `uv tool update-shell` and open a new terminal.

**2. Add the add-on to your Godot project.** Stay in the same folder and replace the path with your project folder:

```sh
GAME="/path/to/your/godot-project"
mkdir -p "$GAME/addons"
cp -R godot-plugin/addons/biome_mcp "$GAME/addons/"
```

Then, in Godot:

1. If the project has no C# solution, choose **Project > Tools > C# > Create C# solution**.
2. Build the project with the **Build** button at the top right of the editor. Warnings are expected. Errors are not.
3. Enable **Biome MCP** in **Project > Project Settings > Plugins**. If it is not in the list, check that the folder `addons/biome_mcp` is in your project. If it does not enable, build again.

The add-on breaks C# export builds until you exclude it. See [Before you export your game](#before-you-export-your-game).

### Read an open scene

Create a new scene, so that no real work is touched: a `Node2D` named `Smoke` with a `Marker2D` child named `Marker`. Keep it open and run:

```sh
gbiome call get_scene_tree --args '{"depth":2}'
```

```text
Smoke [Node2D]
  Marker [Marker2D]
```

**If you see `No Godot editor port file found`, or a long traceback that ends in `ConnectionRefusedError`**, check that the add-on is built and enabled and that the project is open.

Keep only one editor with the add-on open. On macOS a second one can take over the same port. For two projects at once, [give each its own port](AI/architecture.md#two-editors).

### Change it, then check it

```sh
gbiome call create_node --args '{"type":"Marker2D","parent":"Smoke","name":"SpawnPoint"}'
gbiome call set_property --args '{"path":"SpawnPoint","prop":"position","value":"128,64"}'
gbiome call get_node_properties --args '{"path":"SpawnPoint"}'
```

```text
created: /Smoke/SpawnPoint [Marker2D]
position = (128, 64)
...
position: (128, 64)
...
```

The marker is now in your open scene. The line with `=` is the edit command's own reply. The line with `:` is read from the node. The dots stand for its other properties.

The scene is not saved. Close it without saving to discard the marker. In your own scene, use the name of its root node instead of `Smoke`.

## What you can ask for

Paste this into Claude Code or another agent that can run commands:

```text
Use the gbiome command, without --port.
Copy the argument format from this page:
https://german-krasnikov.github.io/biome-godot-mcp/cli-examples/
Read the tree of the open Godot scene.
Add a Marker2D "EnemySpawn" to the root.
Move it to (256, 64).
Read its position back and show the line.
```

Or ask for one step. The main command stands next to each request, so you can also run it yourself:

- **"Add a spawn point to the scene."** `create_node`
- **"Move the spawn point to (128, 64)."** `set_property`
- **"Find the SpawnPoint node."** `find_nodes`
- **"Rename the spawn point to EastSpawn."** `rename_node` keeps its child nodes attached.
- **"Check the project for broken references."** `validate_references` scans saved `.tscn` and `.tres` files, so save first.

[See the arguments and captured output](docs/cli-examples.md) for all five. Where that page writes `./biome-godot-mcp` or `server/.venv/bin/biome-godot-mcp`, type `gbiome`, and leave out `--port`.

## When the agent guesses wrong

In the recorded run, Claude Code first gave the parent as `.`, the way a `.tscn` file refers to the scene root. The add-on refused. Shortened:

```text
create_node, parent "."
  Parent not found: .
get_scene_tree
  Smoke [Node2D] / Marker [Marker2D]
create_node, parent "Smoke"
  created: /Smoke/SpawnPoint [Marker2D]
```

The tree gave it the real name, and the next call worked. [Read the full run](docs/cli-examples.md#recorded-workflow).

Not every mistake is refused. These two still report success:

- **Parentheses in a position.** Write `"128,64"`. With `"(128, 64)"` the node moves to `(0, 0)`.
- **A misspelled `path` key.** The edit then applies to the root node of the scene.

So read after every edit, as the recorded run does.

## How it works

![You type gbiome commands in a terminal. set_property moves the SpawnPoint flag in the open Godot scene through Biome. get_node_properties reads its position back: (128, 64).](docs/assets/how-it-works.svg)

1. You or your agent run `gbiome call`. It sends one command over localhost to the C# add-on in your open Godot editor.
2. The add-on changes the open scene and replies.
3. A second command reads the node, so you can compare your request with what the scene holds.

## Limits and safety

- **Node edits stay unsaved** until you or `save_scene` save the scene. Commands for scripts, shaders, materials or project settings can write to disk at once.
- **Undo is not tested.** Node edits are registered in Godot's undo history. Use version control.
- **There is no login.** The add-on listens on `127.0.0.1` only, but any program on your machine can send it commands, even ones that write scripts. Use it on a machine you trust.
- **The add-on's security settings block nothing today:** not the security level, the mutation switch or the tool checkboxes.
- **Play tests and running games are not covered.** `gbiome list` and the command catalog also show names that the add-on does not accept, so start with the commands on this page.
- **Checked on one setup:** a [live scene read](docs/verification.md) on Apple Silicon macOS with Godot 4.7.2 .NET. The [recorded edits](docs/cli-examples.md#recorded-workflow) do not name their platform. Linux, Windows and Godot 4.8 are not verified.

### Before you export your game

With the add-on in the project, C# export builds fail, because its editor code is compiled too. Add this inside `<Project>` in your `.csproj` to leave it out:

```xml
<ItemGroup Condition="$(Configuration.StartsWith('Export'))">
  <Compile Remove="addons/biome_mcp/**" />
</ItemGroup>
```

With it, `dotnet build` passes for `Debug`, `ExportDebug` and `ExportRelease`. An export from the Godot editor was not tested.

## When another tool fits better

Stay here for Godot 4.7.2 .NET and terminal commands whose replies you can check yourself. Otherwise, checked December 25, 2026:

- **MCP tools inside Cursor, Codex or another client, or the standard editor:** [Godot AI](https://github.com/hi-godot/godot-ai). Its page asks for Godot 4.7 or a later 4.x, and says that attaching a C# script requires a .NET editor.
- **Another Godot version, or a running game:** [Godot-MCP](https://github.com/IvanMurzak/Godot-MCP). It needs the .NET editor. Its page states CI tests on Godot 4.3 to 4.8 and opt-in runtime tools.

## Documentation

| Goal | Guide |
|---|---|
| Copy commands and compare captured output | [CLI examples](docs/cli-examples.md) |
| Look up a command name | [Command catalog](docs/tools/index.md) |
| See what was checked and why MCP is blocked | [Verification](docs/verification.md) |
| Contribute: find your way in the code and check a change | [Developer guide](AI/README.md) |

## More from Biome

| Repository | What it does |
|---|---|
| [unity-biome-mcp](https://github.com/german-krasnikov/unity-biome-mcp) | Edit and playtest an open Unity project from an AI client, a terminal or a chat in the editor |
| [biome-unreal-mcp](https://github.com/german-krasnikov/biome-unreal-mcp) | Experimental Unreal Engine 5 editor bridge |
| [biome-cocos-mcp](https://github.com/german-krasnikov/biome-cocos-mcp) | Edit Cocos Creator scenes and assets from an MCP client or a terminal |
| [biome-html](https://github.com/german-krasnikov/biome-html) | Browser games, not connected to this tool. [Play Knight Platformer](https://german-krasnikov.github.io/biome-html/godot/godot.html), made with Godot |

## License

[MIT](LICENSE)
