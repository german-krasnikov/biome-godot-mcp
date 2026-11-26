using System;
using System.Text;
using Godot;

/// <summary>Scatter node placement commands. Runs on Godot main thread.</summary>
public static class ScatterCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "scatter_nodes" => ScatterNodes(id, json),
                _               => JsonHelper.Error(id, $"Unknown scatter cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string ScatterNodes(string id, string json)
    {
        var typeName = JsonHelper.ExtractString(json, "type");
        var parent   = JsonHelper.ExtractString(json, "parent");
        int count    = JsonHelper.ExtractInt(json, "count", 1);
        var pattern  = JsonHelper.ExtractString(json, "pattern");
        if (string.IsNullOrEmpty(pattern)) pattern = "random";
        double spread = JsonHelper.ExtractDouble(json, "spread", 5.0);

        if (string.IsNullOrEmpty(typeName)) return JsonHelper.Error(id, "type is required");
        if (count < 1) return JsonHelper.Error(id, "count must be >= 1");

        var parentNode = NodeHelper.FindByPath(parent);
        if (parentNode == null) return JsonHelper.Error(id, $"Parent not found: {parent}");

        var root = EditorInterface.Singleton.GetEditedSceneRoot();
        var ur   = PluginContext.GetUndoRedo();
        ur?.CreateAction($"BiomeMCP: scatter {count} {typeName}");

        var sb = new StringBuilder();
        var rng = new RandomNumberGenerator();
        rng.Randomize();

        for (int i = 0; i < count; i++)
        {
            var node = ClassDB.Instantiate(typeName).As<Node>();
            if (node == null)
            {
                ur?.CommitAction();
                return JsonHelper.Error(id, $"Cannot instantiate type: {typeName}");
            }
            node.Name = $"{typeName}_{i + 1}";
            var pos = GetPosition(pattern, i, count, spread, rng);
            if (node is Node3D n3d) n3d.Position = pos;
            else if (node is Node2D n2d) n2d.Position = new Vector2(pos.X, pos.Y);

            if (ur != null)
            {
                ur.AddDoMethod(parentNode, Node.MethodName.AddChild, node);
                ur.AddDoProperty(node, Node.PropertyName.Owner, Variant.From(root));
                ur.AddUndoMethod(parentNode, Node.MethodName.RemoveChild, node);
            }
            else
            {
                parentNode.AddChild(node);
                node.Owner = root;
            }
            sb.AppendLine($"  {node.Name} at ({pos.X:F1},{pos.Y:F1},{pos.Z:F1})");
        }
        ur?.CommitAction();
        return JsonHelper.Ok(id, $"scattered: {count} {typeName} nodes ({pattern})\n{sb.ToString().TrimEnd()}");
    }

    private static Vector3 GetPosition(string pattern, int index, int total, double spread, RandomNumberGenerator rng)
    {
        double s = spread;
        return pattern switch
        {
            "grid" => GridPos(index, total, s),
            "circle" => CirclePos(index, total, s),
            _ => new Vector3(
                (float)(rng.RandfRange(-(float)s, (float)s)),
                0,
                (float)(rng.RandfRange(-(float)s, (float)s))),
        };
    }

    private static Vector3 GridPos(int index, int total, double spread)
    {
        int cols = (int)Math.Ceiling(Math.Sqrt(total));
        int row  = index / cols;
        int col  = index % cols;
        return new Vector3((float)(col * spread), 0, (float)(row * spread));
    }

    private static Vector3 CirclePos(int index, int total, double spread)
    {
        double angle = 2.0 * Math.PI * index / Math.Max(total, 1);
        return new Vector3((float)(Math.Cos(angle) * spread), 0, (float)(Math.Sin(angle) * spread));
    }
}
