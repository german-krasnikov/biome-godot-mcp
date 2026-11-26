using System;
using Godot;

/// <summary>Navigation mesh baking commands. Runs on Godot main thread.</summary>
public static class NavigationCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "navigation_bake" => NavigationBake(id, json),
                _                 => JsonHelper.Error(id, $"Unknown navigation cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string NavigationBake(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        if (node is NavigationRegion3D region)
        {
            region.BakeNavigationMesh();
            return JsonHelper.Ok(id, $"baked: {path}");
        }
        return JsonHelper.Error(id, $"Node at {path} is not a NavigationRegion3D (got {node.GetClass()})");
    }
}
