using System;
using System.Collections.Generic;
using System.Text;
using Godot;

/// <summary>Project analysis commands: unused resource detection. Runs on Godot main thread.</summary>
public static class ProjectAnalysisCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "find_unused_resources" => FindUnusedResources(id, json),
                _                       => JsonHelper.Error(id, $"Unknown project analysis cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string FindUnusedResources(string id, string json)
    {
        var root = JsonHelper.ExtractString(json, "path");
        if (string.IsNullOrEmpty(root)) root = "res://";

        // Collect all .tres and .material files
        var resources = new List<string>();
        CollectResources(EditorInterface.Singleton.GetResourceFilesystem().GetFilesystemPath(root), resources);

        if (resources.Count == 0)
            return JsonHelper.Ok(id, "no resources found");

        // Collect all references from scene files
        var referenced = new HashSet<string>(StringComparer.Ordinal);
        CollectSceneRefs(EditorInterface.Singleton.GetResourceFilesystem().GetFilesystemPath("res://"), referenced);

        // Also scan scripts for load/preload
        CollectScriptRefs(EditorInterface.Singleton.GetResourceFilesystem().GetFilesystemPath("res://"), referenced);

        var sb = new StringBuilder();
        foreach (var res in resources)
        {
            if (!referenced.Contains(res))
                sb.AppendLine($"unused: {res}");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString().TrimEnd() : "no unused resources");
    }

    private static void CollectResources(EditorFileSystemDirectory? dir, List<string> resources)
    {
        if (dir == null) return;
        for (int i = 0; i < dir.GetFileCount(); i++)
        {
            var fp = dir.GetFilePath(i);
            if (fp.EndsWith(".tres", StringComparison.OrdinalIgnoreCase) ||
                fp.EndsWith(".material", StringComparison.OrdinalIgnoreCase))
                resources.Add(fp);
        }
        for (int i = 0; i < dir.GetSubdirCount(); i++)
            CollectResources(dir.GetSubdir(i), resources);
    }

    private static void CollectSceneRefs(EditorFileSystemDirectory? dir, HashSet<string> refs)
    {
        if (dir == null) return;
        for (int i = 0; i < dir.GetFileCount(); i++)
        {
            var fp = dir.GetFilePath(i);
            if (fp.EndsWith(".tscn", StringComparison.OrdinalIgnoreCase))
                ScanFileForRefs(fp, refs, "[ext_resource", "path=\"");
        }
        for (int i = 0; i < dir.GetSubdirCount(); i++)
            CollectSceneRefs(dir.GetSubdir(i), refs);
    }

    private static void CollectScriptRefs(EditorFileSystemDirectory? dir, HashSet<string> refs)
    {
        if (dir == null) return;
        for (int i = 0; i < dir.GetFileCount(); i++)
        {
            var fp = dir.GetFilePath(i);
            if (fp.EndsWith(".gd", StringComparison.OrdinalIgnoreCase))
                ScanFileForRefs(fp, refs, "load(\"res://", "load(\"");
        }
        for (int i = 0; i < dir.GetSubdirCount(); i++)
            CollectScriptRefs(dir.GetSubdir(i), refs);
    }

    private static void ScanFileForRefs(string filePath, HashSet<string> refs, string marker, string attr)
    {
        if (!FileAccess.FileExists(filePath)) return;
        using var file = FileAccess.Open(filePath, FileAccess.ModeFlags.Read);
        if (file == null) return;
        var content = file.GetAsText();
        int pos = 0;
        while ((pos = content.IndexOf(attr, pos, StringComparison.Ordinal)) >= 0)
        {
            pos += attr.Length;
            int end = content.IndexOf('"', pos);
            if (end < 0) break;
            var path = content.Substring(pos, end - pos);
            if (path.StartsWith("res://", StringComparison.Ordinal))
                refs.Add(path);
            pos = end + 1;
        }
    }
}
