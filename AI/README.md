# Godot contributor guide

This repository holds a C# editor add-on for Godot 4.7.2 .NET and a Python package that reads and edits the open scene over a loopback TCP socket.
The command `gbiome` is a CLI, and `gbiome serve` is an MCP stdio server. [Both run the same tool functions](architecture.md#two-paths).
`biome-godot-mcp` is a second name for the same command.

## Where things live

| Path | Contents |
|---|---|
| [godot-plugin/addons/biome_mcp](../godot-plugin/addons/biome_mcp) | Editor add-on: TCP listener, command router, command handlers |
| [server/src/godot_mcp](../server/src/godot_mcp) | CLI, MCP server, tool functions, TCP client |
| [dsl](../dsl) | Command catalog, protocol and settings sources, generator |
| [tests](../tests) | Python tests. [One](../tests/test_verify_editor.py) can start a headless Godot editor |
| [docs](../docs) | Published pages and images |
| [.github](../.github) | Python CI, documentation build |
| [architecture.layers](../architecture.layers) | Written layer rule (DSL, server, plugin). Checked by review only |

## Which file owns which fact

| Fact | Owner |
|---|---|
| Command names, arguments, wire names, read or write effect | [dsl/godot-tools.biome](../dsl/godot-tools.biome) |
| What the editor really accepts | [CommandRouter.cs](../godot-plugin/addons/biome_mcp/CommandRouter.cs) and `Generated/CommandRouter.g.cs` beside it |
| Argument keys on the wire | The functions in [tools](../server/src/godot_mcp/tools) and the handlers in [Commands](../godot-plugin/addons/biome_mcp/Commands) |
| Default port `9600` | Twice: [dsl/settings.biome](../dsl/settings.biome) for the add-on, [dsl/protocol.biome](../dsl/protocol.biome) for the Python side |
| Bind retries, port scan range | [dsl/protocol.biome](../dsl/protocol.biome) |
| Editor settings and status labels | [dsl/settings.biome](../dsl/settings.biome) |
| Godot SDK and target framework | [GodotPlugin.csproj](../godot-plugin/GodotPlugin.csproj) |
| Framework and shared editor contracts | The commit in [pyproject.toml](../server/pyproject.toml) and [uv.lock](../server/uv.lock). The same core commit stands in [biome.project](../dsl/biome.project) |
| Version `0.1.0` | Three places: [pyproject.toml](../server/pyproject.toml), [plugin.cfg](../godot-plugin/addons/biome_mcp/plugin.cfg), `__version__` in [`__init__.py`](../server/src/godot_mcp/__init__.py). Also update `server/uv.lock` and the output shown in the [quickstart](../README.md#quickstart) |
| Environments checked by hand | [docs/verification.md](../docs/verification.md) |

Many files are generated. Check the [list](testing.md#generated-files) before you edit one.

## Commands

Install the command with the [quickstart](../README.md#quickstart). Run the tests from the [locked environment](testing.md#set-up-the-test-environment):

```sh
cd server
uv sync --locked
uv run --locked pytest ../tests -m "not dsl_compiler" -q
```

From the repository root, build the add-on:

```sh
dotnet build godot-plugin/GodotPlugin.csproj
```

Build the published documentation, after [installing its requirements](testing.md#build-the-documentation):

```sh
bash .github/scripts/build-pages.sh /tmp/biome-godot-docs
```

## Known limits

- [Eight tools fail](architecture.md#broken-tools) before they reach the editor.
- The quickstart does not use `server/uv.lock`. It installs the newest dependencies that the package allows, so an install can differ from what CI tests.
- Without an editor, a call from an MCP client fails only after about 72 s.
- The MCP server does not read the port files. It needs `GODOT_MCP_PORT` when the port is not 9600.
- The add-on has no authentication. Any local process can send it commands.
- An empty `path`, or a misspelled one inside a batch, makes an edit act on the [scene root](architecture.md#node-paths).
- `set_node_property` replaces a value it cannot read by zero and [reports success](architecture.md#value-encoding).
- [C# export builds fail](testing.md#baseline) unless the project excludes the add-on.
- On macOS, [two editors can share one port](architecture.md#two-editors).
- The security level, mutation switch and tool checkboxes in the editor settings window block nothing.
- [Several commands do less than their catalog summary says](architecture.md#commands-that-differ-from-their-summary).
- [CI](testing.md#what-ci-checks) builds no C# and starts no editor.
- You cannot regenerate the generated files from public sources alone. See [generated files](testing.md#generated-files).

## More

- [Architecture](architecture.md): request path, modules, invariants, failures, extension points.
- [Testing](testing.md): environment, baseline, CI, editor test, documentation build, generated files.
- [Command guide](../docs/command-guide.md): for users. Calls, MCP profiles, large scenes, batches, particles.
- [Verification](../docs/verification.md): what was checked, and how.
- [Command catalog](../docs/tools/index.md): generated table.
- [Command examples](../docs/cli-examples.md): requests and recorded replies.
