using System;
using System.Text;
using Godot;
using Godot.Collections;

/// <summary>Batch node inspection command.</summary>
public static class InspectCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "inspect"            => Inspect(id, json),
                "describe_node"      => DescribeNode(id, json),
                "monitor_properties" => MonitorProperties(id, json),
                _                    => JsonHelper.Error(id, $"Unknown inspect cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string Inspect(string id, string json)
    {
        var paths = JsonHelper.ExtractString(json, "paths");
        if (string.IsNullOrWhiteSpace(paths)) return JsonHelper.Error(id, "paths is required");

        var sb = new StringBuilder();
        foreach (var raw in paths.Split(','))
        {
            var path = raw.Trim();
            if (string.IsNullOrEmpty(path)) continue;
            var node = NodeHelper.FindByPath(path);
            sb.AppendLine($"=== {path} ===");
            if (node == null) { sb.AppendLine("(not found)"); continue; }
            foreach (Dictionary propInfo in node.GetPropertyList())
            {
                var name  = propInfo["name"].AsString();
                var usage = propInfo["usage"].AsInt32();
                if ((usage & (int)PropertyUsageFlags.Editor) == 0) continue;
                if (name.StartsWith("_", StringComparison.Ordinal)) continue;
                sb.AppendLine($"{name}: {node.Get(name)}");
            }
        }
        return JsonHelper.Ok(id, sb.ToString().TrimEnd());
    }

    private static string MonitorProperties(string id, string json)
    {
        var pathsProps = JsonHelper.ExtractString(json, "paths_props");
        if (string.IsNullOrWhiteSpace(pathsProps)) return JsonHelper.Error(id, "paths_props is required");

        var sb = new StringBuilder();
        foreach (var raw in pathsProps.Split(','))
        {
            var pair = raw.Trim();
            var sep  = pair.IndexOf('|');
            if (sep < 0) { sb.AppendLine($"{pair}: (invalid format, use path|prop)"); continue; }
            var nodePath = pair.Substring(0, sep).Trim();
            var propName = pair.Substring(sep + 1).Trim();
            var node     = NodeHelper.FindByPath(nodePath);
            if (node == null) { sb.AppendLine($"{pair}: (node not found)"); continue; }
            var value = node.Get(propName);
            sb.AppendLine($"{nodePath}|{propName}: {value}");
        }
        return JsonHelper.Ok(id, sb.ToString().TrimEnd());
    }

    private static string DescribeNode(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var sb = new StringBuilder();
        sb.AppendLine($"type: {node.GetClass()}");

        var script = node.GetScript();
        if (script.VariantType != Variant.Type.Nil && script.VariantType != Variant.Type.Object)
            sb.AppendLine($"script: {script}");
        else if (script.VariantType == Variant.Type.Object && script.AsGodotObject() != null)
        {
            var res = script.As<Resource>();
            if (res != null) sb.AppendLine($"script: {res.ResourcePath}");
        }

        var groups = node.GetGroups();
        if (groups.Count > 0) sb.AppendLine($"groups: {string.Join(", ", groups)}");

        var meta = node.GetMetaList();
        if (meta.Count > 0) sb.AppendLine($"meta: {string.Join(", ", meta)}");

        sb.AppendLine($"children: {node.GetChildCount()}");

        return JsonHelper.Ok(id, sb.ToString().TrimEnd());
    }
}
