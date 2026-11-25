using System;
using System.Text;
using Godot;

/// <summary>Scene graph commands: find_nodes. Runs on Godot main thread.</summary>
public static class SceneCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "find_nodes" => FindNodes(id, json),
                _            => JsonHelper.Error(id, $"Unknown scene cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string FindNodes(string id, string json)
    {
        var root = EditorInterface.Singleton.GetEditedSceneRoot();
        if (root == null) return JsonHelper.Error(id, "No scene open");

        var pattern    = JsonHelper.ExtractString(json, "pattern");
        var typeFilter = JsonHelper.ExtractString(json, "type_filter");
        int depth      = JsonHelper.ExtractInt(json, "depth", 0); // 0 = unlimited

        if (string.IsNullOrEmpty(pattern))
            return JsonHelper.Error(id, "pattern is required");

        // FindChildren(pattern, type, recursive, owned)
        var matches = root.FindChildren(pattern,
            type: string.IsNullOrEmpty(typeFilter) ? "" : typeFilter,
            recursive: true, owned: true);

        var sb = new StringBuilder();
        foreach (Node node in matches)
        {
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"{NodeHelper.GetScenePath(node)} [{node.GetClass()}]");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no matches)");
    }
}
