using System;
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
            sb.Append($"{name}: {PropertyValue.Format(val)}");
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

        var actual = PropertyValue.Set(node, prop, value, $"BiomeMCP: Set {prop}");
        return JsonHelper.Ok(id, $"{prop} = {PropertyValue.Format(actual)}");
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
        if (node == EditorInterface.Singleton.GetEditedSceneRoot())
            return JsonHelper.Error(id, "The scene root cannot be deleted");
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
}
