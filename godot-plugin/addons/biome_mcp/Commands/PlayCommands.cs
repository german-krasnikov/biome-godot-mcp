using System;
using Godot;

/// <summary>Play mode commands: play_scene, stop_scene. Runs on Godot main thread.</summary>
public static class PlayCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "play_scene"           => PlayScene(id, json),
                "stop_scene"           => StopScene(id),
                "get_play_state"       => GetPlayState(id),
                "get_remote_tree"      => GetRemoteTree(id, json),
                "runtime_get_property" => RuntimeGetProperty(id, json),
                "runtime_set_property" => RuntimeSetProperty(id, json),
                _                      => JsonHelper.Error(id, $"Unknown play cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string PlayScene(string id, string json)
    {
        var scenePath = JsonHelper.ExtractString(json, "scene_path");
        if (string.IsNullOrEmpty(scenePath))
            EditorInterface.Singleton.PlayCurrentScene();
        else
            EditorInterface.Singleton.PlayCustomScene(scenePath);
        return JsonHelper.Ok(id, string.IsNullOrEmpty(scenePath) ? "playing current scene" : $"playing: {scenePath}");
    }

    private static string StopScene(string id)
    {
        EditorInterface.Singleton.StopPlayingScene();
        return JsonHelper.Ok(id, "stopped");
    }

    private static string GetPlayState(string id)
    {
        var state = EditorInterface.Singleton.IsPlayingScene() ? "playing" : "stopped";
        return JsonHelper.Ok(id, state);
    }

    private static string GetRemoteTree(string id, string json)
    {
        if (!EditorInterface.Singleton.IsPlayingScene())
            return JsonHelper.Error(id, "not in play mode");
        int depth = JsonHelper.ExtractInt(json, "depth", 3);
        var root  = EditorInterface.Singleton.GetEditedSceneRoot();
        if (root == null) return JsonHelper.Error(id, "No scene root");
        var sb = new System.Text.StringBuilder();
        sb.AppendLine("(remote)");
        AppendNode(sb, root, 0, depth);
        return JsonHelper.Ok(id, sb.ToString().TrimEnd());
    }

    private static void AppendNode(System.Text.StringBuilder sb, Node node, int indent, int maxDepth)
    {
        sb.Append(' ', indent * 2);
        sb.AppendLine($"{node.Name} [{node.GetClass()}]");
        if (indent >= maxDepth) return;
        foreach (var child in node.GetChildren())
            AppendNode(sb, child, indent + 1, maxDepth);
    }

    private static string RuntimeGetProperty(string id, string json)
    {
        if (!EditorInterface.Singleton.IsPlayingScene())
            return JsonHelper.Error(id, "not in play mode");
        var path = JsonHelper.ExtractString(json, "path");
        var prop = JsonHelper.ExtractString(json, "prop");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        var value = node.Get(prop);
        return JsonHelper.Ok(id, $"{prop}: {value}");
    }

    private static string RuntimeSetProperty(string id, string json)
    {
        if (!EditorInterface.Singleton.IsPlayingScene())
            return JsonHelper.Error(id, "not in play mode");
        var path  = JsonHelper.ExtractString(json, "path");
        var prop  = JsonHelper.ExtractString(json, "prop");
        var value = JsonHelper.ExtractString(json, "value");
        var node  = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        node.Set(prop, Variant.From(value));
        return JsonHelper.Ok(id, $"set {prop}={value}");
    }
}
