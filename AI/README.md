# Godot contributor guide

Use `server/.venv/bin/gbiome` after setup. It runs the same CLI as `biome-godot-mcp`.

The [C# add-on](../godot-plugin/addons/biome_mcp) hosts the editor TCP bridge. The [Python CLI](../server/src/godot_mcp/cli.py) calls that bridge directly. The separate [stdio entry point](../server/src/godot_mcp/server.py) is currently blocked. An offline tool listing proves neither a live editor connection nor a working stdio server.

Use the [quickstart](../README.md#quickstart) to test the CLI without mutable sibling checkouts. Build the [add-on project](../godot-plugin/GodotPlugin.csproj) against the matching Godot .NET SDK, then exercise the tool in a disposable editor project. Review the [verification guide](../docs/verification.md) for the known dependency and generated-module limitations.

For catalog changes, start at [godot-tools.biome](../dsl/godot-tools.biome) and trace the native handlers. The [manifest](../dsl/biome.project) and [generator](../dsl/generate.py) describe the generation lane. The [CI workflow](../.github/workflows/ci-python.yml) includes the freshness check. Do not edit the generated tool table by hand.


## Build the public docs

From the repository root, install the docs requirements in an isolated Python environment and run the same build as CI.

```sh
python3 -m venv .venv-docs
. .venv-docs/bin/activate
python -m pip install -r requirements-docs.txt
bash .github/scripts/build-pages.sh /tmp/biome-engine-docs
```

The build stages the README as Get started, publishes this page as the developer guide, and verifies the generated links under the GitHub Pages project prefix.
