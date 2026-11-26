using System;
using System.Text;
using Godot;

/// <summary>File system commands: read_file, list_dir, search_files.</summary>
public static class FilesystemCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "read_file"    => ReadFile(id, json),
                "list_dir"     => ListDir(id, json),
                "search_files" => SearchFiles(id, json),
                _              => JsonHelper.Error(id, $"Unknown filesystem cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string ReadFile(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        if (!path.StartsWith("res://", StringComparison.Ordinal))
            return JsonHelper.Error(id, "path must start with res://");
        if (!FileAccess.FileExists(path))
            return JsonHelper.Error(id, $"File not found: {path}");

        using var file = FileAccess.Open(path, FileAccess.ModeFlags.Read);
        if (file == null) return JsonHelper.Error(id, $"Cannot open file: {path}");
        return JsonHelper.Ok(id, file.GetAsText());
    }

    private static string ListDir(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var dir  = DirAccess.Open(path);
        if (dir == null) return JsonHelper.Error(id, $"Cannot open dir: {path}");

        var sb = new StringBuilder();
        dir.ListDirBegin();
        var item = dir.GetNext();
        while (!string.IsNullOrEmpty(item))
        {
            if (item != "." && item != "..")
            {
                var label = dir.CurrentIsDir() ? "[dir]" : "[file]";
                if (sb.Length > 0) sb.Append('\n');
                sb.Append($"{label} {item}");
            }
            item = dir.GetNext();
        }
        dir.ListDirEnd();
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(empty)");
    }

    private static string SearchFiles(string id, string json)
    {
        var pattern = JsonHelper.ExtractString(json, "pattern");
        var root    = JsonHelper.ExtractString(json, "path");
        if (string.IsNullOrEmpty(root)) root = "res://";

        var sb = new StringBuilder();
        CollectMatches(root, pattern, sb);
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString().TrimEnd() : "(no matches)");
    }

    private static void CollectMatches(string dirPath, string pattern, StringBuilder sb)
    {
        var dir = DirAccess.Open(dirPath);
        if (dir == null) return;

        dir.ListDirBegin();
        var item = dir.GetNext();
        while (!string.IsNullOrEmpty(item))
        {
            if (item != "." && item != "..")
            {
                var fullPath = dirPath.TrimEnd('/') + "/" + item;
                if (dir.CurrentIsDir())
                {
                    CollectMatches(fullPath, pattern, sb);
                }
                else if (MatchesGlob(item, pattern))
                {
                    sb.AppendLine(fullPath);
                }
            }
            item = dir.GetNext();
        }
        dir.ListDirEnd();
    }

    private static bool MatchesGlob(string name, string pattern)
    {
        // Simple glob: only supports leading * and trailing *
        if (pattern == "*") return true;
        if (pattern.StartsWith("*", StringComparison.Ordinal) && pattern.EndsWith("*", StringComparison.Ordinal))
            return name.Contains(pattern.Substring(1, pattern.Length - 2), StringComparison.OrdinalIgnoreCase);
        if (pattern.StartsWith("*", StringComparison.Ordinal))
            return name.EndsWith(pattern.Substring(1), StringComparison.OrdinalIgnoreCase);
        if (pattern.EndsWith("*", StringComparison.Ordinal))
            return name.StartsWith(pattern.Substring(0, pattern.Length - 1), StringComparison.OrdinalIgnoreCase);
        return name.Equals(pattern, StringComparison.OrdinalIgnoreCase);
    }
}
