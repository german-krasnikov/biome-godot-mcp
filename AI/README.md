# Godot contributor guide

This repository holds a C# editor add-on for Godot 4.7.2 .NET and a Python CLI, `gbiome`, that reads and edits the open scene over a loopback TCP socket.
It also holds the source of an MCP stdio server, which [does not start](architecture.md#two-paths) on this branch.
`biome-godot-mcp` is a second name for the same CLI.

## Where things live

| Path | Contents |
|---|---|
| [godot-plugin/addons/biome_mcp](../godot-plugin/addons/biome_mcp) | Editor add-on: TCP listener, command router, command handlers |
| [server/src/godot_mcp](../server/src/godot_mcp) | CLI, TCP client, MCP server source |
| [dsl](../dsl) | Command catalog, protocol and settings sources, generators |
| [tests](../tests) | Python tests. No test starts Godot |
| [docs](../docs) | Published pages and images |
| [.github](../.github) | Python CI, documentation build |
| [architecture.layers](../architecture.layers) | Written layer rule (DSL, server, plugin). Checked by review only |

## Which file owns which fact

| Fact | Owner |
|---|---|
| Catalog names, arguments, read or write effect | [dsl/godot-tools.biome](../dsl/godot-tools.biome) |
| What the editor really accepts | [CommandRouter.cs](../godot-plugin/addons/biome_mcp/CommandRouter.cs) and `Generated/CommandRouter.g.cs` beside it |
| Argument keys on the wire | The handlers in [Commands](../godot-plugin/addons/biome_mcp/Commands) |
| Default port `9600` | Twice: [dsl/settings.biome](../dsl/settings.biome) for the add-on, [dsl/protocol.biome](../dsl/protocol.biome) for the CLI |
| Bind retries, port scan range | [dsl/protocol.biome](../dsl/protocol.biome) |
| Editor settings and status labels | [dsl/settings.biome](../dsl/settings.biome) |
| Godot SDK and target framework | [GodotPlugin.csproj](../godot-plugin/GodotPlugin.csproj) |
| Version `0.1.0` | Three places: [pyproject.toml](../server/pyproject.toml), [plugin.cfg](../godot-plugin/addons/biome_mcp/plugin.cfg), `VERSION` in [cli.py](../server/src/godot_mcp/cli.py). Also update `server/uv.lock` and the output shown in the [quickstart](../README.md#quickstart) |
| Environments checked by hand | [docs/verification.md](../docs/verification.md) |

Many files are generated. Check the [list](testing.md#generated-files) before you edit one.

## Commands

Install the CLI with the [quickstart](../README.md#quickstart). Tests need a [separate environment](testing.md#set-up-the-test-environment).

From the repository root, build the add-on:

```sh
dotnet build godot-plugin/GodotPlugin.csproj
```

Build the published documentation, after [installing its requirements](testing.md#build-the-documentation):

```sh
bash .github/scripts/build-pages.sh /tmp/biome-godot-docs
```

## Known limits

- The MCP stdio server does not start.
- `gbiome list` prints the catalog. [Some names in it do not work](architecture.md#names-and-arguments) with `gbiome call`.
- The add-on has no authentication. Any local process can send it commands.
- A misspelled `path` key can make an edit act on the [scene root](architecture.md#node-paths).
- [C# export builds fail](testing.md#baseline) unless the project excludes the add-on.
- On macOS, [two editors can share one port](architecture.md#two-editors).
- The security level, mutation switch and tool checkboxes in the editor settings window block nothing.
- [Several commands do less than their catalog summary says](architecture.md#commands-that-differ-from-their-summary).
- [Python CI fails](testing.md#why-ci-is-red) before it runs a test.
- You cannot regenerate any generated file from public sources. See [generated files](testing.md#generated-files).

## More

- [Architecture](architecture.md): request path, modules, invariants, failures, extension points.
- [Testing](testing.md): environment, baseline, CI, live check, documentation build, generated files.
- [Verification](../docs/verification.md): what was checked, and the known blockers.
- [Command catalog](../docs/tools/index.md): generated table.
- [Command examples](../docs/cli-examples.md): requests and recorded replies.
