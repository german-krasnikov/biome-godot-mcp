using System;
using Godot;

/// <summary>Project export commands. Runs on Godot main thread.</summary>
public static class ExportCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "export_project" => ExportProject(id, json),
                _                => JsonHelper.Error(id, $"Unknown export cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string ExportProject(string id, string json)
    {
        var preset = JsonHelper.ExtractString(json, "preset");
        var path   = JsonHelper.ExtractString(json, "path");

        if (string.IsNullOrEmpty(preset) && string.IsNullOrEmpty(path))
            return JsonHelper.Ok(id, "usage: preset=<name> path=<output>. Configure export presets in Project → Export first.");

        if (string.IsNullOrEmpty(preset))
            return JsonHelper.Error(id, "preset is required");
        if (string.IsNullOrEmpty(path))
            return JsonHelper.Error(id, "path is required");

        return JsonHelper.Error(id, $"export_project requires Godot CLI: godot --headless --export-release \"{preset}\" \"{path}\"");
    }
}
