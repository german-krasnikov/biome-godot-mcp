@tool
class_name BiomeMCPExtension
extends Node

## Base class for custom MCP command extensions.
## Override _get_commands() and _handle_command() in a subclass,
## then add the node to your scene tree to auto-register.

func _get_commands() -> Array[String]:
	## Return list of command names this extension handles.
	return []

func _handle_command(command: String, args_json: String, id: String) -> String:
	## Handle a dispatched command. Return a JSON response string.
	return '{"id":"' + id + '","err":"not implemented"}'

func _enter_tree() -> void:
	for cmd in _get_commands():
		# Lambda captures cmd so the callable matches handler.Call(json, id)
		var handler := func(json: String, id: String) -> String:
			return _handle_command(cmd, json, id)
		ExtensionRegistry.Register(cmd, handler)

func _exit_tree() -> void:
	for cmd in _get_commands():
		ExtensionRegistry.Unregister(cmd)
