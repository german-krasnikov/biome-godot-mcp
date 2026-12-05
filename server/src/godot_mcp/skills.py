"""Godot batch instructions shared by CLI and MCP discovery."""

from biome_mcp.mcp.skills import BatchSkill

BATCH_SKILL = BatchSkill(
    "godot-batch",
    "Read several Godot editor values in one round trip.",
    """# Read the scene and console

Call `execute_batch` with these arguments.

```json
{"ops":[{"cmd":"get_scene_tree","args":{"depth":1}},{"cmd":"get_console_logs","args":{"count":3}}]}
```

The editor executes the commands in order. Inspect the status of each result row.
With the CLI use `gbiome call execute_batch --args '{"ops":[{"cmd":"get_scene_tree","args":{"depth":1}},{"cmd":"get_console_logs","args":{"count":3}}]}'`.
""",
)
