using System;
using System.Text;
using Godot;

/// <summary>Returns the edited scene tree as compact text. Runs on Godot main thread.</summary>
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
            int maxDepth = JsonHelper.ExtractInt(json, "depth", 3);
            var sb = new StringBuilder();
            WalkNode(root, sb, 0, maxDepth);
            return JsonHelper.Ok(id, sb.ToString().TrimEnd());
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static void WalkNode(Node node, StringBuilder sb, int depth, int maxDepth)
    {
        var indent = new string(' ', depth * 2);
        var name   = node.Name.ToString();
        var type   = node.GetClass();
        var hidden = node is CanvasItem ci && !ci.Visible ? " !hidden"
                   : node is Node3D n3d && !n3d.Visible  ? " !hidden"
                   : string.Empty;
        sb.Append($"{indent}{name} [{type}]{hidden}\n");
        if (depth >= maxDepth) return;
        foreach (Node child in node.GetChildren())
            WalkNode(child, sb, depth + 1, maxDepth);
    }
}
