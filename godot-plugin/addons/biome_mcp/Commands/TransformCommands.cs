using System;
using System.Globalization;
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
        var path     = JsonHelper.ExtractString(json, "path");
        var position = JsonHelper.ExtractString(json, "position");
        var rotation = JsonHelper.ExtractString(json, "rotation");
        var scale    = JsonHelper.ExtractString(json, "scale");

        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var ur  = PluginContext.GetUndoRedo();
        var sb  = new StringBuilder();

        if (node is Node3D node3d)
        {
            Apply3DTransform(node3d, position, rotation, scale, ur, sb);
        }
        else if (node is Node2D node2d)
        {
            Apply2DTransform(node2d, position, rotation, scale, ur, sb);
        }
        else
        {
            return JsonHelper.Error(id, $"Node is not Node3D or Node2D: {path}");
        }

        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "no changes");
    }

    private static void Apply3DTransform(Node3D node, string position, string rotation, string scale,
        EditorUndoRedoManager ur, StringBuilder sb)
    {
        if (!string.IsNullOrWhiteSpace(position))
        {
            var pos = ParseVector3(position, node.Position);
            if (ur != null)
            {
                ur.CreateAction("BiomeMCP: Set 3D Position");
                ur.AddDoProperty(node, Node3D.PropertyName.Position, Variant.From(pos));
                ur.AddUndoProperty(node, Node3D.PropertyName.Position, Variant.From(node.Position));
                ur.CommitAction();
            }
            else node.Position = pos;
            sb.Append($"position: ({pos.X}, {pos.Y}, {pos.Z})");
        }
        if (!string.IsNullOrWhiteSpace(rotation))
        {
            var deg = ParseVector3(rotation, node.RotationDegrees);
            if (ur != null)
            {
                ur.CreateAction("BiomeMCP: Set 3D Rotation");
                ur.AddDoProperty(node, Node3D.PropertyName.RotationDegrees, Variant.From(deg));
                ur.AddUndoProperty(node, Node3D.PropertyName.RotationDegrees, Variant.From(node.RotationDegrees));
                ur.CommitAction();
            }
            else node.RotationDegrees = deg;
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"rotation_degrees: ({deg.X}, {deg.Y}, {deg.Z})");
        }
        if (!string.IsNullOrWhiteSpace(scale))
        {
            var sc = ParseVector3(scale, node.Scale);
            if (ur != null)
            {
                ur.CreateAction("BiomeMCP: Set 3D Scale");
                ur.AddDoProperty(node, Node3D.PropertyName.Scale, Variant.From(sc));
                ur.AddUndoProperty(node, Node3D.PropertyName.Scale, Variant.From(node.Scale));
                ur.CommitAction();
            }
            else node.Scale = sc;
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"scale: ({sc.X}, {sc.Y}, {sc.Z})");
        }
    }

    private static void Apply2DTransform(Node2D node, string position, string rotation, string scale,
        EditorUndoRedoManager ur, StringBuilder sb)
    {
        if (!string.IsNullOrWhiteSpace(position))
        {
            var pos = ParseVector2(position, node.Position);
            if (ur != null)
            {
                ur.CreateAction("BiomeMCP: Set 2D Position");
                ur.AddDoProperty(node, Node2D.PropertyName.Position, Variant.From(pos));
                ur.AddUndoProperty(node, Node2D.PropertyName.Position, Variant.From(node.Position));
                ur.CommitAction();
            }
            else node.Position = pos;
            sb.Append($"position: ({pos.X}, {pos.Y})");
        }
        if (!string.IsNullOrWhiteSpace(rotation))
        {
            var parts = rotation.Split(',');
            if (float.TryParse(parts[0].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var deg))
            {
                var rad = Mathf.DegToRad(deg);
                if (ur != null)
                {
                    ur.CreateAction("BiomeMCP: Set 2D Rotation");
                    ur.AddDoProperty(node, Node2D.PropertyName.RotationDegrees, Variant.From(deg));
                    ur.AddUndoProperty(node, Node2D.PropertyName.RotationDegrees, Variant.From(node.RotationDegrees));
                    ur.CommitAction();
                }
                else node.RotationDegrees = deg;
                if (sb.Length > 0) sb.Append('\n');
                sb.Append($"rotation_degrees: {deg}");
            }
        }
        if (!string.IsNullOrWhiteSpace(scale))
        {
            var sc = ParseVector2(scale, node.Scale);
            if (ur != null)
            {
                ur.CreateAction("BiomeMCP: Set 2D Scale");
                ur.AddDoProperty(node, Node2D.PropertyName.Scale, Variant.From(sc));
                ur.AddUndoProperty(node, Node2D.PropertyName.Scale, Variant.From(node.Scale));
                ur.CommitAction();
            }
            else node.Scale = sc;
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"scale: ({sc.X}, {sc.Y})");
        }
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

    private static Vector3 ParseVector3(string value, Vector3 fallback)
    {
        var parts = value.Split(',');
        if (parts.Length >= 3 &&
            float.TryParse(parts[0].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var x) &&
            float.TryParse(parts[1].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var y) &&
            float.TryParse(parts[2].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var z))
            return new Vector3(x, y, z);
        return fallback;
    }

    private static Vector2 ParseVector2(string value, Vector2 fallback)
    {
        var parts = value.Split(',');
        if (parts.Length >= 2 &&
            float.TryParse(parts[0].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var x) &&
            float.TryParse(parts[1].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var y))
            return new Vector2(x, y);
        return fallback;
    }
}
