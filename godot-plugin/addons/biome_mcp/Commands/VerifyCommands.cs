using System;
using System.Text;
using Godot;

/// <summary>Post-change verification and reference validation commands.</summary>
public static class VerifyCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "verify_after_change" => VerifyAfterChange(id),
                "validate_references" => ValidateReferences(id),
                _                     => JsonHelper.Error(id, $"Unknown verify cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string VerifyAfterChange(string id)
    {
        var errors    = CompileCommands.GetScriptErrorsText();
        var compiling = CompileCommands.IsCompilingNow() ? "true" : "false";

        var sb = new StringBuilder();
        sb.Append($"script_errors: {errors}");
        sb.Append($"\ncompiling: {compiling}");
        return JsonHelper.Ok(id, sb.ToString());
    }

    private static string ValidateReferences(string id)
    {
        var sb = new StringBuilder();
        ScanDir(EditorInterface.Singleton.GetResourceFilesystem().GetFilesystemPath("res://"), sb);
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "no broken references");
    }

    private static void ScanDir(EditorFileSystemDirectory? dir, StringBuilder sb)
    {
        if (dir == null) return;
        for (int i = 0; i < dir.GetFileCount(); i++)
        {
            var fp = dir.GetFilePath(i);
            if (fp.EndsWith(".tscn", StringComparison.OrdinalIgnoreCase) ||
                fp.EndsWith(".tres", StringComparison.OrdinalIgnoreCase))
                CheckRefs(fp, sb);
        }
        for (int i = 0; i < dir.GetSubdirCount(); i++)
            ScanDir(dir.GetSubdir(i), sb);
    }

    private static void CheckRefs(string sceneFile, StringBuilder sb)
    {
        if (!FileAccess.FileExists(sceneFile)) return;
        using var file = FileAccess.Open(sceneFile, FileAccess.ModeFlags.Read);
        if (file == null) return;

        var content = file.GetAsText();
        int pos = 0;
        while ((pos = content.IndexOf("[ext_resource", pos, StringComparison.Ordinal)) >= 0)
        {
            int end = content.IndexOf(']', pos);
            if (end < 0) break;
            var segment = content.Substring(pos, end - pos + 1);
            var refPath = ExtractAttr(segment, "path");
            if (!string.IsNullOrEmpty(refPath) && !ResourceLoader.Exists(refPath))
            {
                if (sb.Length > 0) sb.Append('\n');
                sb.Append($"broken: {sceneFile} -> {refPath}");
            }
            pos = end + 1;
        }
    }

    private static string ExtractAttr(string text, string attr)
    {
        var needle = $"{attr}=\"";
        int start = text.IndexOf(needle, StringComparison.Ordinal);
        if (start < 0) return string.Empty;
        start += needle.Length;
        int end = text.IndexOf('"', start);
        return end > start ? text.Substring(start, end - start) : string.Empty;
    }
}
