using System;
using Godot;

/// <summary>Input simulation commands for Play Mode. Runs on Godot main thread.</summary>
public static class InputCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "simulate_input" => SimulateInput(id, json),
                _                => JsonHelper.Error(id, $"Unknown input cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string SimulateInput(string id, string json)
    {
        if (!EditorInterface.Singleton.IsPlayingScene())
            return JsonHelper.Error(id, "not in play mode");

        var action   = JsonHelper.ExtractString(json, "action");
        var pressed  = json.Contains("\"pressed\":true",  System.StringComparison.Ordinal);
        var strength = (float)JsonHelper.ExtractDouble(json, "strength", 1.0);

        if (string.IsNullOrEmpty(action))
            return JsonHelper.Error(id, "action is required");

        if (pressed)
            Input.ActionPress(action, strength);
        else
            Input.ActionRelease(action);

        return JsonHelper.Ok(id, $"action {(pressed ? "pressed" : "released")}: {action}");
    }
}
