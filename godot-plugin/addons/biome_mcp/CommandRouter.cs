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

            // New standalone tools routed manually (no FORWARD in DSL yet)
            if (cmd is "create_material" or "assign_material" or "list_material_properties")
                return MaterialCommands.Handle(json);
            if (cmd is "list_animations" or "play_animation" or "stop_animation" or "get_animation")
                return AnimationCommands.Handle(json);
            if (cmd is "get_vfx" or "set_vfx" or "play_vfx" or "stop_vfx")
                return ParticleCommands.Handle(json);
            if (cmd is "list_timeline_tracks" or "add_timeline_track" or "set_timeline_key"
                    or "get_timeline_keys" or "play_timeline" or "stop_timeline")
                return TimelineCommands.Handle(json);

            // Pure-Python tools (not routed via TCP): mark_console, set_effort, get_effort, godot_help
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
