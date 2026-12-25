# Verification

This repository combines a C# Godot editor add-on with a Python command, `gbiome`, that is both a command-line client and an MCP stdio server. Each part has its own checks. A command list from `gbiome list` or from an MCP client does not show that an editor is connected.

## Source and build checks

Use the [README quickstart](../README.md#quickstart) to install from source. From the repository root, with the .NET SDK installed, check the standalone add-on build.

```sh
dotnet build godot-plugin/GodotPlugin.csproj
```

A successful build does not enable the add-on in an editor.

The [Python CI workflow](../.github/workflows/ci-python.yml) runs Ruff, the Python tests on Linux and macOS with Python 3.11 and 3.12, and a check that the generated files match their sources. It builds no C# and starts no Godot editor. The [testing guide](../AI/testing.md) has the commands and the results of the last local run.

## Checks in a Godot editor

| Check | Setup | What it shows |
|---|---|---|
| [Live scene read](../README.md#read-an-open-scene) | Apple Silicon macOS, Godot 4.7.2 .NET, Python 3.12, a disposable project, December 5, 2026 | `gbiome` returned `Smoke [Node2D]` and its child `Marker [Marker2D]` |
| [Quickstart commands](../README.md#read-an-open-scene) | The same, without an editor window, December 25, 2026 | `gbiome` read the scene, created a marker, moved it and read `position: (128, 64)` back |
| [Editor test](../tests/test_verify_editor.py) | The same | Passed in full, see below |
| [Recorded edits](cli-examples.md#recorded-workflow) | Claude Code 2.1.337 with a shell and no MCP servers. The platform is not named | Create, move and rename in an open scene, each followed by a read |

The first and the last row were made before the command names changed.

The editor test builds the add-on, starts a Godot .NET editor without a window on a temporary project, and uses it through the MCP server and the CLI. It covers scene trees, node pages, renames, property values, transforms, the environment, animation tracks, batches, particles and reference reports. It also checks that wrong names and values change nothing. It runs only when `GODOT_TEST_EDITOR` is set, so CI skips it.

## MCP stdio status

`gbiome serve` starts and answers. Checked on December 25, 2026 on Apple Silicon macOS with Python 3.12, after a clean install with the quickstart command:

| Check | Result |
|---|---|
| Session with the MCP Python SDK 2.4.1 | Starts in about a second and lists 127 tools. The compact profile lists 4 |
| Tool calls against a stand-in for the add-on | Create, move and read-back return their text. A refused edit arrives as a tool error |
| Tool call without an editor | Fails after 72 to 75 seconds with `Editor not responding. Check port :… and ensure the MCP plugin is enabled.` |
| `claude mcp add` and `claude mcp list`, Claude Code 2.1.358 | `Connected` |
| `codex mcp add` and `codex mcp list`, Codex CLI 0.180.0 | Registered and enabled. No session was run |

The stand-in is a small program that speaks the same protocol. It is not Godot. The editor test above calls the server with Godot. An edit by an AI client in a visible editor is not recorded.
