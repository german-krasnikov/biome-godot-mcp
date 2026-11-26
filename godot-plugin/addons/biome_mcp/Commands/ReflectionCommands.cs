using System;
using System.Text;
using Godot;
using Godot.Collections;

/// <summary>ClassDB reflection: describe_class with properties, methods, signals.</summary>
public static class ReflectionCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "describe_class" => DescribeClass(id, json),
                _                => JsonHelper.Error(id, $"Unknown reflection cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string DescribeClass(string id, string json)
    {
        var className = JsonHelper.ExtractString(json, "class_name");
        if (!ClassDB.ClassExists(className))
            return JsonHelper.Error(id, $"Class not found: {className}");

        var sb = new StringBuilder();

        // Properties
        sb.AppendLine("properties:");
        foreach (Dictionary p in ClassDB.ClassGetPropertyList(className, true))
        {
            var name = p.ContainsKey("name") ? p["name"].AsString() : "";
            if (string.IsNullOrEmpty(name) || name.StartsWith("_", StringComparison.Ordinal)) continue;
            var type = p.ContainsKey("type") ? ((Variant.Type)p["type"].AsInt32()).ToString() : "?";
            sb.AppendLine($"  {name}: {type}");
        }

        // Methods
        sb.AppendLine("methods:");
        foreach (Dictionary m in ClassDB.ClassGetMethodList(className, true))
        {
            var name = m.ContainsKey("name") ? m["name"].AsString() : "";
            if (string.IsNullOrEmpty(name) || name.StartsWith("_", StringComparison.Ordinal)) continue;
            sb.AppendLine($"  {name}()");
        }

        // Signals
        sb.AppendLine("signals:");
        foreach (Dictionary s in ClassDB.ClassGetSignalList(className, true))
        {
            var name = s.ContainsKey("name") ? s["name"].AsString() : "";
            if (!string.IsNullOrEmpty(name))
                sb.AppendLine($"  {name}");
        }

        return JsonHelper.Ok(id, sb.ToString().TrimEnd());
    }
}
