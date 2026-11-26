using System;
using System.Text;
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

    // Exposed for use by VerifyCommands without an extra round-trip.
    internal static string GetScriptErrorsText(string path = "")
    {
        var sb = new StringBuilder();
        if (!string.IsNullOrEmpty(path))
            CheckScript(path, sb);
        else
            ScanDir(EditorInterface.Singleton.GetResourceFilesystem().GetFilesystemPath("res://"), sb);
        return sb.Length > 0 ? sb.ToString() : "no errors";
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

    private static void CheckScript(string path, StringBuilder sb)
    {
        var res = ResourceLoader.Load(path);
        if (res != null) return;
        if (sb.Length > 0) sb.Append('\n');
        sb.Append($"error: {path}: failed to load (parse error — check Godot Output)");
    }

    private static void ScanDir(EditorFileSystemDirectory? dir, StringBuilder sb)
    {
        if (dir == null) return;
        for (int i = 0; i < dir.GetFileCount(); i++)
        {
            var fp = dir.GetFilePath(i);
            if (fp.EndsWith(".gd", StringComparison.OrdinalIgnoreCase))
                CheckScript(fp, sb);
        }
        for (int i = 0; i < dir.GetSubdirCount(); i++)
            ScanDir(dir.GetSubdir(i), sb);
    }
}
