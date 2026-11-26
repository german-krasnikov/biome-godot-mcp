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
                "play_scene"     => PlayScene(id, json),
                "stop_scene"     => StopScene(id),
                "get_play_state" => GetPlayState(id),
                _                => JsonHelper.Error(id, $"Unknown play cmd: {cmd}"),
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
}
