using System;
using System.Text;
using Godot;

/// <summary>UI hierarchy snapshot commands. Runs on Godot main thread.</summary>
public static class UICommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "ui_snapshot" => UISnapshot(id, json),
                _             => JsonHelper.Error(id, $"Unknown ui cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string UISnapshot(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        Node? root;
        if (string.IsNullOrEmpty(path))
        {
            root = EditorInterface.Singleton.GetEditedSceneRoot();
            if (root == null) return JsonHelper.Error(id, "No scene open");
        }
        else
        {
            root = NodeHelper.FindByPath(path);
            if (root == null) return JsonHelper.Error(id, $"Node not found: {path}");
        }

        var sb = new StringBuilder();
        WalkControl(root, sb, 0);
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString().TrimEnd() : "(no Control nodes found)");
    }

    private static void WalkControl(Node node, StringBuilder sb, int depth)
    {
        if (node is Control ctrl)
        {
            var indent = new string(' ', depth * 2);
            var rect   = ctrl.GetRect();
            sb.AppendLine(
                $"{indent}{ctrl.Name} [{ctrl.GetClass()}]"
                + $" rect=({(int)rect.Position.X},{(int)rect.Position.Y},{(int)rect.Size.X},{(int)rect.Size.Y})");
        }
        foreach (Node child in node.GetChildren())
            WalkControl(child, sb, depth + (node is Control ? 1 : 0));
    }
}
