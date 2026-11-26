using System;
using System.Text;
using Godot;

/// <summary>Editor selection commands.</summary>
public static class SelectionCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "get_selection" => GetSelection(id),
                "select_node"   => SelectNode(id, json),
                _               => JsonHelper.Error(id, $"Unknown selection cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string GetSelection(string id)
    {
        var sel   = EditorInterface.Singleton.GetSelection();
        var nodes = sel.GetSelectedNodes();
        if (nodes.Count == 0) return JsonHelper.Ok(id, "(nothing selected)");

        var sb = new StringBuilder();
        foreach (var node in nodes)
        {
            if (sb.Length > 0) sb.Append('\n');
            sb.Append(NodeHelper.GetScenePath(node));
        }
        return JsonHelper.Ok(id, sb.ToString());
    }

    private static string SelectNode(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var sel = EditorInterface.Singleton.GetSelection();
        sel.Clear();
        sel.AddNode(node);
        return JsonHelper.Ok(id, $"selected: {path}");
    }
}
