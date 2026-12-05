# Biome Godot MCP

Build a spawn point and a trigger area in Godot, then verify the live scene.

![Claude Code-style workflow replay](docs/assets/claude-code-terminal.svg)

Illustrated from an actual Claude Code session. The [recorded requests and CLI results](docs/cli-examples.md#recorded-workflow) are below the previews.

![Illustrative Claude Desktop-style replay](docs/assets/cli-claude.svg)

Illustrated Claude Desktop-style conversation with manually relayed Godot CLI results. This is not a native MCP recording.

![Verified system-shell walkthrough](docs/assets/cli-terminal.svg)

A system-shell walkthrough. The installed CLI has no built-in interactive prompt.

The source checkout supports an offline tool catalog and a direct CLI path. The current default branch's [MCP stdio entry point does not start](docs/verification.md#mcp-stdio-status).

[Published documentation](https://german-krasnikov.github.io/biome-godot-mcp/)

## Quickstart

Use the installed `gbiome` command. The original `biome-godot-mcp` launcher remains available.

### Read an open scene

With a scene open in Godot .NET and the add-on enabled, read two levels of the scene hierarchy from this repository.

```sh
server/.venv/bin/gbiome call get_scene_tree --args '{"depth":2}'
```

```text
Main [Node]
  Player [Node]
```

This is the actual output from the [sample scene](docs/cli-examples.md). The command does not edit the scene.

<details>
<summary>Setup and prerequisites</summary>

Install Git, Python 3.11 or later, and [uv](https://docs.astral.sh/uv/). Run these commands from a POSIX shell to install the CLI from source.

```sh
git clone https://github.com/german-krasnikov/biome-godot-mcp.git
cd biome-godot-mcp
uv venv --python 3.12 server/.venv
uv pip install --no-sources --python server/.venv/bin/python \
  'biome-mcp @ git+https://github.com/german-krasnikov/biome-mcp.git@8bfba788e90ed666bc4f1562d25bc38eefd4f33f' \
  -e ./server
```

The Git pin supplies the shared TCP transport without depending on sibling
checkouts. Run `server/.venv/bin/gbiome list` for the offline catalog.

**Editor and add-on prerequisites**

Use the Godot **4.7.2 .NET** editor, matching the [add-on project](godot-plugin/GodotPlugin.csproj), with the .NET 8 SDK or a later SDK that supports `net8.0`. Use the same architecture for Godot and .NET. The standard non-.NET editor cannot run this C# add-on, even if the rest of your game uses GDScript.

1. Copy [`godot-plugin/addons/biome_mcp`](godot-plugin/addons/biome_mcp) into `addons/biome_mcp` in your Godot project.
2. Build the project's C# solution. If the project does not have one yet, create it from **Project → Tools → C# → Create C# solution** first.
3. Enable **Biome MCP** in **Project Settings → Plugins**. Open a scene and leave the editor running.

Run the tree command above from this repository with only the test editor
connected. The CLI uses the newest record in `~/.biome-godot-mcp/ports/`.
If you have multiple editors or stale records, add `--port` with the target
editor’s port. If no record appears, check the plugin status and build output
in Godot.

[Tool catalog](docs/tools/index.md) · [Verification and known limitations](docs/verification.md)

</details>

[Five tasks with copyable commands and actual output](docs/cli-examples.md)

## Playable demo

Play [Knight Platformer](https://german-krasnikov.github.io/biome-html/godot/godot.html) or browse the [Godot demo gallery](https://german-krasnikov.github.io/biome-html/godot/). The browser builds are standalone games. Trying the editor bridge requires a local Godot .NET project.

## License

The first-party code and documentation are licensed under the [MIT License](LICENSE).
