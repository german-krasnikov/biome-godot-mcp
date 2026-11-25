@tool
## Example: add this node to an EditorPlugin scene to register my_custom_command.
extends BiomeMCPExtension

func _get_commands() -> Array[String]:
	return ["my_custom_command"]

func _handle_command(command: String, args_json: String, id: String) -> String:
	return '{"id":"' + id + '","ok":"hello from extension"}'
