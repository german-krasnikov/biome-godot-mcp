@tool
class_name BiomeMCPExtension
extends Node

## Base class for custom MCP command extensions.
## Override _get_commands() and _handle_command() in a subclass.
## Add the node to your scene tree — the C# plugin scans for extensions.

func _get_commands() -> PackedStringArray:
	## Return list of command names this extension handles.
	return PackedStringArray()

func _handle_command(command: String, args_json: String, id: String) -> String:
	## Handle a dispatched command. Return a JSON response string.
	return '{"id":"' + id + '","err":"not implemented"}'
