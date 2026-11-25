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
                "get_version"         => JsonHelper.Ok(id, Engine.GetVersionInfo()["string"].AsString()),
                "editor"              => EditorCommand.Handle(json),
                "get_scene_tree"      => GetSceneTreeCommand.Handle(json),
                // P1.3: Scene commands
                "find_nodes"          => SceneCommands.Handle(json),
                // P1.3: Node commands
                "get_node_properties" => NodeCommands.Handle(json),
                "set_property"        => NodeCommands.Handle(json),
                "create_node"         => NodeCommands.Handle(json),
                "delete_node"         => NodeCommands.Handle(json),
                // P1.3: Console commands
                "get_console"         => ConsoleCommands.Handle(json),
                "console_mark"        => ConsoleCommands.Handle(json),
                "get_console_since"   => ConsoleCommands.Handle(json),
                // P1.3: Screenshot
                "screenshot"          => ScreenshotCommands.Handle(json),
                _                     => JsonHelper.Error(id, $"Unknown command: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }
}
