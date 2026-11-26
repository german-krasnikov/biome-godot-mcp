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
                "get_editor_mode"  => GetEditorMode(id),
                "get_project_path" => GetProjectPath(id),
                "undo_last"        => UndoLast(id),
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

    private static string UndoLast(string id)
    {
        var urm = PluginContext.GetUndoRedo();
        if (urm == null) return JsonHelper.Error(id, "UndoRedo not available");
        var ur = urm.GetHistoryUndoRedo(0);
        if (!ur.HasUndo()) return JsonHelper.Error(id, "nothing to undo");
        ur.Undo();
        return JsonHelper.Ok(id, "undone");
    }
}
