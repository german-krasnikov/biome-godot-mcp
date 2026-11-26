using System;
using System.Text;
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

        var exportPlugin = EditorInterface.Singleton.GetEditorExportPresets();
        if (exportPlugin == null) return JsonHelper.Error(id, "ExportPresets not available");

        // List presets when no preset specified
        if (string.IsNullOrEmpty(preset))
        {
            var sb = new StringBuilder();
            for (int i = 0; i < exportPlugin.Count; i++)
            {
                var p = exportPlugin[i].AsGodotObject() as EditorExportPreset;
                if (p == null) continue;
                if (sb.Length > 0) sb.Append('\n');
                sb.Append(p.Name);
            }
            return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no export presets configured)");
        }

        // Find and trigger export
        EditorExportPreset? found = null;
        for (int i = 0; i < exportPlugin.Count; i++)
        {
            var p = exportPlugin[i].AsGodotObject() as EditorExportPreset;
            if (p?.Name == preset) { found = p; break; }
        }
        if (found == null) return JsonHelper.Error(id, $"Preset not found: {preset}");
        if (string.IsNullOrEmpty(path)) return JsonHelper.Error(id, "path is required for export");

        var platform = found.GetPlatform();
        if (platform == null) return JsonHelper.Error(id, "Platform not available for preset");

        var err = platform.Export(found, path, false, null, null);
        return err == Error.Ok
            ? JsonHelper.Ok(id, $"exported: {path}")
            : JsonHelper.Error(id, $"export failed: {err}");
    }
}
