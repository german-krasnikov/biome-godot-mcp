using System;
using Godot;

/// <summary>Dispatches JSON commands on the Godot main thread.</summary>
public static partial class CommandRouter
{
    public static string Dispatch(string json)
    {
        var cmd = JsonHelper.ExtractString(json, "cmd");
        var id  = JsonHelper.ExtractString(json, "id");

        try
        {
            // Inline special cases not in the DSL catalog
            if (cmd == "get_version")
                return JsonHelper.Ok(id, Engine.GetVersionInfo()["string"].AsString());
            if (cmd == "editor")
                return EditorCommand.Handle(json);
            if (cmd is "editor_camera" or "editor_camera_get")
                return EditorCameraCommands.Handle(json);

            // Pure-Python tools (not routed via TCP): console_mark, set_effort, get_effort, godot_help
            // Generated dispatch (57 tools from godot-tools.biome via CommandRouter.g.cs)
            var generated = DispatchGenerated(cmd, json, id);
            if (generated != null)
                return generated;

            return ExtensionRegistry.TryDispatch(cmd, json, id, out var ext)
                ? ext
                : JsonHelper.Error(id, $"Unknown command: {cmd}");
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }
}
