using System;
using System.Text;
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
                "get_editor_mode"        => GetEditorMode(id),
                "get_project_path"       => GetProjectPath(id),
                "undo_last"              => UndoLast(id),
                "get_project_statistics" => GetProjectStatistics(id),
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

    private static string GetProjectStatistics(string id)
    {
        var fs = EditorInterface.Singleton.GetResourceFilesystem();
        if (fs == null) return JsonHelper.Error(id, "EditorFileSystem not available");

        int scenes = 0, scripts = 0, resources = 0, total = 0;
        CountFiles(fs.GetFilesystemPath("res://"), ref scenes, ref scripts, ref resources, ref total);

        var sb = new StringBuilder();
        sb.AppendLine($"scenes: {scenes}");
        sb.AppendLine($"scripts: {scripts}");
        sb.AppendLine($"resources: {resources}");
        sb.Append($"total_files: {total}");
        return JsonHelper.Ok(id, sb.ToString());
    }

    private static void CountFiles(
        EditorFileSystemDirectory? dir,
        ref int scenes, ref int scripts, ref int resources, ref int total)
    {
        if (dir == null) return;
        for (int i = 0; i < dir.GetFileCount(); i++)
        {
            var fp = dir.GetFilePath(i);
            total++;
            if (fp.EndsWith(".tscn", StringComparison.OrdinalIgnoreCase)) scenes++;
            else if (fp.EndsWith(".gd", StringComparison.OrdinalIgnoreCase)
                  || fp.EndsWith(".cs", StringComparison.OrdinalIgnoreCase)) scripts++;
            else if (fp.EndsWith(".tres", StringComparison.OrdinalIgnoreCase)) resources++;
        }
        for (int i = 0; i < dir.GetSubdirCount(); i++)
            CountFiles(dir.GetSubdir(i), ref scenes, ref scripts, ref resources, ref total);
    }
}
