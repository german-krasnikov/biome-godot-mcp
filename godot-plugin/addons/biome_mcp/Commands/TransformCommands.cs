using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using Godot;

/// <summary>Node transform commands: move and spatial context.</summary>
public static class TransformCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "move_node_transform" => MoveNodeTransform(id, json),
                "get_spatial_context" => GetSpatialContext(id, json),
                _                     => JsonHelper.Error(id, $"Unknown transform cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string MoveNodeTransform(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        if (node is not (Node3D or Node2D)) return JsonHelper.Error(id, $"Node is not Node3D or Node2D: {path}");

        // Read every value before the first change, so that a wrong one leaves the node as it was.
        var changes = new List<(string Property, Variant Value)>();
        foreach (var (key, property) in new[] { ("position", "position"), ("rotation", "rotation_degrees"), ("scale", "scale") })
        {
            var text = JsonHelper.ExtractString(json, key);
            if (!string.IsNullOrWhiteSpace(text)) changes.Add((property, PropertyValue.Parse(node, property, text)));
        }
        if (changes.Count == 0) return JsonHelper.Ok(id, "no changes");

        var undo = PluginContext.GetUndoRedo();
        undo?.CreateAction($"BiomeMCP: Set transform of {node.Name}");
        foreach (var (property, value) in changes)
        {
            if (undo == null) { node.Set(property, value); continue; }
            undo.AddDoProperty(node, property, value);
            undo.AddUndoProperty(node, property, node.Get(property));
        }
        undo?.CommitAction();
        return JsonHelper.Ok(id, string.Join('\n',
            changes.Select(change => $"{change.Property}: {PropertyValue.Format(node.Get(change.Property))}")));
    }

    private static string GetSpatialContext(string id, string json)
    {
        var path   = JsonHelper.ExtractString(json, "path");
        var radius = (float)JsonHelper.ExtractDouble(json, "radius", 10.0);
        var node   = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var sb = new StringBuilder();

        if (node is Node3D n3)
        {
            var gp = n3.GlobalPosition;
            sb.AppendLine($"global_pos: ({gp.X}, {gp.Y}, {gp.Z})");
            AppendNearby3D(sb, n3, radius);
        }
        else if (node is Node2D n2)
        {
            var gp = n2.GlobalPosition;
            sb.AppendLine($"global_pos: ({gp.X}, {gp.Y})");
            AppendNearby2D(sb, n2, radius);
        }
        else
        {
            sb.AppendLine($"type: {node.GetClass()} (no spatial data)");
        }

        return JsonHelper.Ok(id, sb.ToString().TrimEnd());
    }

    private static void AppendNearby3D(StringBuilder sb, Node3D node, float radius)
    {
        var parent = node.GetParent();
        if (parent == null) return;
        sb.Append("nearby:");
        bool any = false;
        foreach (var child in parent.GetChildren())
        {
            if (child == node) continue;
            if (child is Node3D sibling && node.GlobalPosition.DistanceTo(sibling.GlobalPosition) <= radius)
            {
                sb.Append($" {NodeHelper.GetScenePath(sibling)}");
                any = true;
            }
        }
        if (!any) sb.Append(" (none)");
    }

    private static void AppendNearby2D(StringBuilder sb, Node2D node, float radius)
    {
        var parent = node.GetParent();
        if (parent == null) return;
        sb.Append("nearby:");
        bool any = false;
        foreach (var child in parent.GetChildren())
        {
            if (child == node) continue;
            if (child is Node2D sibling && node.GlobalPosition.DistanceTo(sibling.GlobalPosition) <= radius)
            {
                sb.Append($" {NodeHelper.GetScenePath(sibling)}");
                any = true;
            }
        }
        if (!any) sb.Append(" (none)");
    }
}
