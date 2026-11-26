using System;
using Godot;

/// <summary>Node manipulation commands: rename, reparent, duplicate. Runs on Godot main thread.</summary>
public static class NodeManipulationCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "rename_node"    => RenameNode(id, json),
                "reparent_node"  => ReparentNode(id, json),
                "duplicate_node" => DuplicateNode(id, json),
                _                => JsonHelper.Error(id, $"Unknown node manipulation cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string RenameNode(string id, string json)
    {
        var path    = JsonHelper.ExtractString(json, "path");
        var newName = JsonHelper.ExtractString(json, "new_name");
        if (string.IsNullOrEmpty(newName)) return JsonHelper.Error(id, "new_name is required");

        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var oldName = node.Name;
        var ur      = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Rename {oldName} -> {newName}");
            ur.AddDoProperty(node, Node.PropertyName.Name, Variant.From(newName));
            ur.AddUndoProperty(node, Node.PropertyName.Name, Variant.From(oldName));
            ur.CommitAction();
        }
        else node.Name = newName;
        return JsonHelper.Ok(id, $"renamed: {path} -> {newName}");
    }

    private static string ReparentNode(string id, string json)
    {
        var path      = JsonHelper.ExtractString(json, "path");
        var newParent = JsonHelper.ExtractString(json, "new_parent");
        var node      = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var newParentNode = NodeHelper.FindByPath(newParent);
        if (newParentNode == null) return JsonHelper.Error(id, $"Parent not found: {newParent}");

        var oldParent = node.GetParent();
        var ur        = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Reparent {path}");
            ur.AddDoMethod(node, Node.MethodName.Reparent, newParentNode);
            ur.AddUndoMethod(node, Node.MethodName.Reparent, oldParent);
            ur.CommitAction();
        }
        else node.Reparent(newParentNode);
        return JsonHelper.Ok(id, $"reparented: {path} -> {newParent}");
    }

    private static string DuplicateNode(string id, string json)
    {
        var path    = JsonHelper.ExtractString(json, "path");
        var newName = JsonHelper.ExtractString(json, "new_name");
        var node    = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var root   = EditorInterface.Singleton.GetEditedSceneRoot();
        var parent = node.GetParent();
        var copy   = node.Duplicate();
        if (!string.IsNullOrEmpty(newName)) copy.Name = newName;

        var ur = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Duplicate {path}");
            ur.AddDoMethod(parent, Node.MethodName.AddChild, copy);
            ur.AddDoProperty(copy, Node.PropertyName.Owner, Variant.From(root));
            ur.AddUndoMethod(parent, Node.MethodName.RemoveChild, copy);
            ur.CommitAction();
        }
        else { parent.AddChild(copy); copy.Owner = root; }
        return JsonHelper.Ok(id, $"duplicated: {path} -> {NodeHelper.GetScenePath(copy)}");
    }
}
