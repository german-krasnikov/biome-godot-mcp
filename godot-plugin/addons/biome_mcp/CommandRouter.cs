using System;
using Godot;

/// <summary>Dispatches JSON commands on the Godot main thread.</summary>
public static class CommandRouter
{
    public static string Dispatch(string json)
    {
        var cmd = JsonHelper.ExtractString(json, "cmd");
        var id  = JsonHelper.ExtractString(json, "id");

        try
        {
            return cmd switch
            {
                "ping"           => JsonHelper.Ok(id, "pong"),
                "get_version"    => JsonHelper.Ok(id, Engine.GetVersionInfo()["string"].AsString()),
                "editor"         => EditorCommand.Handle(json),
                "get_scene_tree" => GetSceneTreeCommand.Handle(json),
                _                => JsonHelper.Error(id, $"Unknown command: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }
}
