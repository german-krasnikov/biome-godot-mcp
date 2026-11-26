using System;
using Godot;

/// <summary>Scene management commands: instance_scene, open_scene, save_scene. Runs on Godot main thread.</summary>
public static class SceneManagementCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "instance_scene" => InstanceScene(id, json),
                "open_scene"     => OpenScene(id, json),
                "save_scene"     => SaveScene(id),
                _                => JsonHelper.Error(id, $"Unknown scene management cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string InstanceScene(string id, string json)
    {
        var scenePath = JsonHelper.ExtractString(json, "scene_path");
        var parent    = JsonHelper.ExtractString(json, "parent");
        var name      = JsonHelper.ExtractString(json, "name");

        if (!scenePath.StartsWith("res://", StringComparison.Ordinal))
            return JsonHelper.Error(id, "scene_path must start with res://");

        var root = EditorInterface.Singleton.GetEditedSceneRoot();
        if (root == null) return JsonHelper.Error(id, "No scene open");

        var parentNode = string.IsNullOrEmpty(parent) ? root : NodeHelper.FindByPath(parent);
        if (parentNode == null) return JsonHelper.Error(id, $"Parent not found: {parent}");

        var packed = ResourceLoader.Load<PackedScene>(scenePath);
        if (packed == null) return JsonHelper.Error(id, $"Scene not found: {scenePath}");

        var instance = packed.Instantiate();
        if (!string.IsNullOrEmpty(name)) instance.Name = name;

        var ur = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Instance {scenePath}");
            ur.AddDoMethod(parentNode, Node.MethodName.AddChild, instance);
            ur.AddDoProperty(instance, Node.PropertyName.Owner, Variant.From(root));
            ur.AddUndoMethod(parentNode, Node.MethodName.RemoveChild, instance);
            ur.CommitAction();
        }
        else { parentNode.AddChild(instance); instance.Owner = root; }
        return JsonHelper.Ok(id, $"instanced: {scenePath} -> {NodeHelper.GetScenePath(instance)}");
    }

    private static string OpenScene(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        if (!path.StartsWith("res://", StringComparison.Ordinal))
            return JsonHelper.Error(id, "path must start with res://");

        EditorInterface.Singleton.OpenSceneFromPath(path);
        return JsonHelper.Ok(id, $"opened: {path}");
    }

    private static string SaveScene(string id)
    {
        var err = EditorInterface.Singleton.SaveScene();
        return err == Error.Ok
            ? JsonHelper.Ok(id, "saved")
            : JsonHelper.Error(id, $"Save failed: {err}");
    }
}
