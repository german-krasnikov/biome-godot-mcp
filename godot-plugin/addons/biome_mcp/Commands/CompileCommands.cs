using System;
using System.Collections.Generic;
using Godot;

/// <summary>Script error and compilation-status commands.</summary>
public static class CompileCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "get_script_errors" => GetScriptErrors(id, json),
                "is_compiling"      => IsCompiling(id),
                _                   => JsonHelper.Error(id, $"Unknown compile cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    internal static List<string> CollectScriptErrors(EditorFileSystemDirectory? root)
    {
        var errors = new List<string>();
        ScanDir(root, errors);
        return errors;
    }

    private static string GetScriptErrorsText(string path)
    {
        var errors = new List<string>();
        if (!string.IsNullOrEmpty(path))
            CheckScript(path, errors);
        else
            errors = CollectScriptErrors(EditorInterface.Singleton.GetResourceFilesystem().GetFilesystemPath("res://"));
        return errors.Count == 0 ? "no errors" : string.Join("\n", errors);
    }

    internal static bool IsCompilingNow() =>
        EditorInterface.Singleton.GetResourceFilesystem().IsScanning();

    private static string GetScriptErrors(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        return JsonHelper.Ok(id, GetScriptErrorsText(path));
    }

    private static string IsCompiling(string id) =>
        JsonHelper.Ok(id, IsCompilingNow() ? "scanning" : "idle");

    private static void CheckScript(string path, List<string> errors)
    {
        var res = ResourceLoader.Load(path);
        if (res != null) return;
        errors.Add($"error: {path}: failed to load (parse error — check Godot Output)");
    }

    private static void ScanDir(EditorFileSystemDirectory? dir, List<string> errors)
    {
        if (dir == null) return;
        for (int i = 0; i < dir.GetFileCount(); i++)
        {
            var fp = dir.GetFilePath(i);
            if (fp.EndsWith(".gd", StringComparison.OrdinalIgnoreCase))
                CheckScript(fp, errors);
        }
        for (int i = 0; i < dir.GetSubdirCount(); i++)
            ScanDir(dir.GetSubdir(i), errors);
    }
}
