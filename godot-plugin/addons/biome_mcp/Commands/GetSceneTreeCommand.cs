using System;
using System.Text;
using Godot;

/// <summary>Returns the edited scene tree as a nested JSON object. Runs on Godot main thread.</summary>
public static class GetSceneTreeCommand
{
    public static string Handle(string json)
    {
        var id = JsonHelper.ExtractString(json, "id");
        try
        {
            var root = EditorInterface.Singleton.GetEditedSceneRoot();
            if (root == null)
                return JsonHelper.Error(id, "No scene open");
            var tree = SerializeNode(root);
            return $"{{\"id\":\"{JsonHelper.EscapeString(id)}\",\"ok\":true,\"data\":{tree}}}";
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string SerializeNode(Node node)
    {
        var name = JsonHelper.EscapeString(node.Name);
        var type = JsonHelper.EscapeString(node.GetClass());
        var sb   = new StringBuilder();
        sb.Append($"{{\"name\":\"{name}\",\"type\":\"{type}\",\"children\":[");
        bool first = true;
        foreach (Node child in node.GetChildren())
        {
            if (!first) sb.Append(',');
            sb.Append(SerializeNode(child));
            first = false;
        }
        sb.Append("]}");
        return sb.ToString();
    }
}
