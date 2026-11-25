using System;
using Godot;

/// <summary>Editor mode and project path commands for CI/headless detection.</summary>
public static class HeadlessCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "get_editor_mode"   => GetEditorMode(id),
                "get_project_path"  => GetProjectPath(id),
                _ => JsonHelper.Error(id, $"Unknown headless cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string GetEditorMode(string id)
    {
        var displayName = DisplayServer.GetName();
        var mode = displayName == "headless" ? "headless" : "gui";
        return JsonHelper.Ok(id, mode);
    }

    private static string GetProjectPath(string id)
    {
        var path = ProjectSettings.GlobalizePath("res://");
        return JsonHelper.Ok(id, path);
    }
}
