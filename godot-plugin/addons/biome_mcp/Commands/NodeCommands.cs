using System;
using System.Globalization;
using System.Text;
using Godot;
using Godot.Collections;

/// <summary>Node property and lifecycle commands. Runs on Godot main thread.</summary>
public static class NodeCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "get_node_properties" => GetNodeProperties(id, json),
                "set_property"        => SetProperty(id, json),
                "create_node"         => CreateNode(id, json),
                "delete_node"         => DeleteNode(id, json),
                "call_method"         => CallMethod(id, json),
                "set_active"          => SetActive(id, json),
                _                     => JsonHelper.Error(id, $"Unknown node cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string GetNodeProperties(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var sb = new StringBuilder();
        foreach (Dictionary propInfo in node.GetPropertyList())
        {
            var name  = propInfo["name"].AsString();
            var usage = propInfo["usage"].AsInt32();
            if ((usage & (int)PropertyUsageFlags.Editor) == 0) continue;
            if (name.StartsWith("_", StringComparison.Ordinal)) continue;
            var val = node.Get(name);
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"{name}: {FormatVariant(val)}");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no properties)");
    }

    private static string SetProperty(string id, string json)
    {
        var path  = JsonHelper.ExtractString(json, "path");
        var prop  = JsonHelper.ExtractString(json, "prop");
        var value = JsonHelper.ExtractString(json, "value");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var oldVal   = node.Get(prop);
        var newValue = ParseVariant(value, oldVal.VariantType);
        var ur       = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Set {prop}");
            ur.AddDoProperty(node, prop, newValue);
            ur.AddUndoProperty(node, prop, oldVal);
            ur.CommitAction();
        }
        else node.Set(prop, newValue);
        return JsonHelper.Ok(id, $"{prop} = {FormatVariant(newValue)}");
    }

    private static string CreateNode(string id, string json)
    {
        var type   = JsonHelper.ExtractString(json, "type");
        var parent = JsonHelper.ExtractString(json, "parent");
        var name   = JsonHelper.ExtractString(json, "name");
        var root   = EditorInterface.Singleton.GetEditedSceneRoot();
        if (root == null) return JsonHelper.Error(id, "No scene open");

        var parentNode = string.IsNullOrEmpty(parent) ? root : NodeHelper.FindByPath(parent);
        if (parentNode == null) return JsonHelper.Error(id, $"Parent not found: {parent}");

        if (!ClassDB.CanInstantiate(type)) return JsonHelper.Error(id, $"Cannot instantiate type: {type}");
        var newNode = (Node)ClassDB.Instantiate(type).AsGodotObject();
        newNode.Name = string.IsNullOrEmpty(name) ? type : name;

        var ur = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Create {newNode.Name}");
            ur.AddDoMethod(parentNode, Node.MethodName.AddChild, newNode);
            ur.AddDoProperty(newNode, Node.PropertyName.Owner, Variant.From(root));
            ur.AddUndoMethod(parentNode, Node.MethodName.RemoveChild, newNode);
            ur.CommitAction();
        }
        else { parentNode.AddChild(newNode); newNode.Owner = root; }
        return JsonHelper.Ok(id, $"created: {NodeHelper.GetScenePath(newNode)} [{type}]");
    }

    private static string DeleteNode(string id, string json)
    {
        var path   = JsonHelper.ExtractString(json, "path");
        var node   = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        var parent = node.GetParent();
        var ur     = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Delete {path}");
            ur.AddDoMethod(parent, Node.MethodName.RemoveChild, node);
            ur.AddUndoMethod(parent, Node.MethodName.AddChild, node);
            ur.CommitAction();
        }
        else node.QueueFree();
        return JsonHelper.Ok(id, $"deleted: {path}");
    }

    private static string CallMethod(string id, string json)
    {
        var path   = JsonHelper.ExtractString(json, "path");
        var method = JsonHelper.ExtractString(json, "method");
        var args   = JsonHelper.ExtractString(json, "args");
        var node   = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        Variant result;
        if (string.IsNullOrWhiteSpace(args))
        {
            result = node.Call(method);
        }
        else
        {
            var parts   = args.Split(',');
            var varArgs = new Variant[parts.Length];
            for (int i = 0; i < parts.Length; i++)
                varArgs[i] = Variant.From(parts[i].Trim());
            result = node.Call(method, varArgs);
        }
        return JsonHelper.Ok(id, result.ToString() ?? "null");
    }

    private static Variant ParseVariant(string value, Variant.Type type)
    {
        return type switch
        {
            Variant.Type.Bool  => Variant.From(value.ToLowerInvariant() is "true" or "1" or "yes"),
            Variant.Type.Int   => int.TryParse(value, out var i) ? Variant.From(i) : Variant.From(0),
            Variant.Type.Float => double.TryParse(value, NumberStyles.Float, CultureInfo.InvariantCulture, out var f)
                                    ? Variant.From(f) : Variant.From(0.0),
            Variant.Type.Vector2 => ParseVector2(value),
            Variant.Type.Vector3 => ParseVector3(value),
            Variant.Type.Color   => ParseColor(value),
            Variant.Type.Object  => TryInstantiateResource(value),
            _                    => Variant.From(value),
        };
    }

    private static Variant TryInstantiateResource(string value)
    {
        if (string.IsNullOrEmpty(value)) return default;
        if (value.StartsWith("res://"))
        {
            var loaded = GD.Load(value);
            return loaded != null ? Variant.From(loaded) : Variant.From(value);
        }
        try
        {
            if (ClassDB.CanInstantiate(value))
            {
                var obj = ClassDB.Instantiate(value).AsGodotObject();
                return obj is Resource res ? Variant.From(res) : Variant.From(value);
            }
        }
        catch { }
        return Variant.From(value);
    }

    private static Variant ParseVector2(string value)
    {
        var parts = value.Split(',');
        if (parts.Length >= 2 &&
            float.TryParse(parts[0].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var x) &&
            float.TryParse(parts[1].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var y))
            return Variant.From(new Vector2(x, y));
        return Variant.From(Vector2.Zero);
    }

    private static Variant ParseVector3(string value)
    {
        var parts = value.Split(',');
        if (parts.Length >= 3 &&
            float.TryParse(parts[0].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var x) &&
            float.TryParse(parts[1].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var y) &&
            float.TryParse(parts[2].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var z))
            return Variant.From(new Vector3(x, y, z));
        return Variant.From(Vector3.Zero);
    }

    private static Variant ParseColor(string value)
    {
        var parts = value.Split(',');
        if (parts.Length >= 3 &&
            float.TryParse(parts[0].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var r) &&
            float.TryParse(parts[1].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var g) &&
            float.TryParse(parts[2].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var b))
        {
            var a = parts.Length >= 4 && float.TryParse(parts[3].Trim(), NumberStyles.Float,
                CultureInfo.InvariantCulture, out var af) ? af : 1f;
            return Variant.From(new Color(r, g, b, a));
        }
        return Variant.From(Colors.White);
    }

    private static string SetActive(string id, string json)
    {
        var path   = JsonHelper.ExtractString(json, "path");
        var active = json.Contains("\"active\":true", System.StringComparison.Ordinal);
        var node   = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var oldMode = node.ProcessMode;
        var newMode = active ? Node.ProcessModeEnum.Inherit : Node.ProcessModeEnum.Disabled;
        var ur      = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Set active {active}");
            ur.AddDoProperty(node, Node.PropertyName.ProcessMode, Variant.From((int)newMode));
            ur.AddUndoProperty(node, Node.PropertyName.ProcessMode, Variant.From((int)oldMode));
            ur.CommitAction();
        }
        else node.ProcessMode = newMode;
        return JsonHelper.Ok(id, $"active={active}: {path}");
    }

    private static string FormatVariant(Variant v) => v.VariantType switch
    {
        Variant.Type.Vector2 => $"({v.AsVector2().X}, {v.AsVector2().Y})",
        Variant.Type.Vector3 => $"({v.AsVector3().X}, {v.AsVector3().Y}, {v.AsVector3().Z})",
        Variant.Type.Color   => $"({v.AsColor().R}, {v.AsColor().G}, {v.AsColor().B}, {v.AsColor().A})",
        _                    => v.ToString() ?? "null",
    };
}
