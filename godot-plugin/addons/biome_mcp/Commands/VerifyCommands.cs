using System;
using System.Collections.Generic;
using System.Text.Json;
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
        var files = EditorInterface.Singleton.GetResourceFilesystem();
        var root = files.GetFilesystemPath("res://");
        var scanning = files.IsScanning();
        var scriptErrors = CompileCommands.CollectScriptErrors(root);
        return JsonHelper.Ok(id, JsonSerializer.Serialize(new
        {
            compile = new
            {
                compiling = scanning,
                observed = root != null && !scanning,
                errors = scriptErrors.Count,
                scope = "editor GDScript resource loads (no build triggered)",
                details = scriptErrors,
            },
            references = ReferenceScan(root, scanning),
        }));
    }

    private static string ValidateReferences(string id)
    {
        var files = EditorInterface.Singleton.GetResourceFilesystem();
        return JsonHelper.Ok(id, JsonSerializer.Serialize(
            ReferenceScan(files.GetFilesystemPath("res://"), files.IsScanning())));
    }

    private static object ReferenceScan(EditorFileSystemDirectory? root, bool scanning)
    {
        var details = new List<string>();
        ScanDir(root, details);
        return new
        {
            missing_refs = details.Count,
            errors = details.Count,
            details,
            complete = root != null && !scanning,
            scope = "ExtResource paths in indexed .tscn and .tres files",
        };
    }

    private static void ScanDir(EditorFileSystemDirectory? dir, List<string> details)
    {
        if (dir == null) return;
        for (int i = 0; i < dir.GetFileCount(); i++)
        {
            var fp = dir.GetFilePath(i);
            if (fp.EndsWith(".tscn", StringComparison.OrdinalIgnoreCase) ||
                fp.EndsWith(".tres", StringComparison.OrdinalIgnoreCase))
                CheckRefs(fp, details);
        }
        for (int i = 0; i < dir.GetSubdirCount(); i++)
            ScanDir(dir.GetSubdir(i), details);
    }

    private static void CheckRefs(string sceneFile, List<string> details)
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
            if (!string.IsNullOrEmpty(refPath) && IsMissingReference(refPath))
                details.Add($"broken: {sceneFile} -> {refPath}");
            pos = end + 1;
        }
    }

    private static bool IsMissingReference(string path)
    {
        // The editor can retain a cached resource after its backing file is deleted.
        if (path.StartsWith("res://", StringComparison.Ordinal) && !FileAccess.FileExists(path))
            return true;
        return !ResourceLoader.Exists(path);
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
