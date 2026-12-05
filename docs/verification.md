# Verification

The default branch combines a C# Godot editor add-on with a Python command-line client and an MCP stdio entry point. They are separate paths. A listing from the CLI does not show that either a Godot editor connection or an MCP session works.

## Source and build checks

Use the [README quickstart](../README.md#quickstart) to install and list tools from source. From the repository root, with the .NET SDK installed, check the standalone add-on build.

```sh
dotnet build godot-plugin/GodotPlugin.csproj
```

A successful build does not enable the add-on in an editor. The [live scene read](../README.md#read-an-open-scene) was checked on Apple Silicon macOS with Godot 4.7.2 .NET, Python 3.12, and a disposable project. The command returned a `Smoke [Node2D]` root and its `Marker [Marker2D]` child.

The [Python CI workflow](../.github/workflows/ci-python.yml) runs Ruff, Python tests on Python 3.11 and 3.12, and a generated-DSL freshness check. Those jobs are not a live Godot smoke test. The [default-branch run](https://github.com/german-krasnikov/biome-godot-mcp/actions/runs/47447572140) failed in those checks.

The checked-in Python lock refers to sibling checkouts of `biome-mcp` and `biome-game-engine-core-mcp`. Running `uv sync --project server --locked --extra core` against their current default branches does not reproduce the original dependency graph. The core checkout now pins its own Git source for `biome-mcp`, which conflicts with the local path used by Godot's lock. The README uses a CLI-specific source install instead.

## MCP stdio status

The stdio entry point is `python -m godot_mcp.server`. It does not start with the checked-in dependency generation. The lock selects MCP SDK 2.3.0, but the server imports `mcp.server.fastmcp`, which the SDK removed in version 2. Using SDK 1.x alone still does not start the server. Two escaped string defaults in [the generated registration module](../server/src/godot_mcp/tools/generated/catalog_tools.py) are invalid Python. The [CLI](../README.md#quickstart) does not import that module.
