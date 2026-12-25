using System;
using System.Text;
using Godot;
using Godot.Collections;

/// <summary>Material inspection and property mutation commands.</summary>
public static class MaterialCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "get_material"             => GetMaterial(id, json),
                "set_material_property"    => SetMaterialProperty(id, json),
                "create_material"          => CreateMaterial(id, json),
                "assign_material"          => AssignMaterial(id, json),
                "list_material_properties" => ListMaterialProperties(id, json),
                _                          => JsonHelper.Error(id, $"Unknown material cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string GetMaterial(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var res  = ResourceLoader.Load(path);
        if (res == null) return JsonHelper.Error(id, $"Material not found: {path}");
        if (res is not Material mat) return JsonHelper.Error(id, $"Not a material: {path}");

        var sb = new StringBuilder();
        foreach (Dictionary propInfo in mat.GetPropertyList())
        {
            var name  = propInfo["name"].AsString();
            var usage = propInfo["usage"].AsInt32();
            if ((usage & (int)PropertyUsageFlags.Editor) == 0) continue;
            if (name.StartsWith("_", StringComparison.Ordinal)) continue;
            var val = mat.Get(name);
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"{name}: {PropertyValue.Format(val)}");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no properties)");
    }

    private static string SetMaterialProperty(string id, string json)
    {
        var path     = JsonHelper.ExtractString(json, "path");
        var property = JsonHelper.ExtractString(json, "property");
        var value    = JsonHelper.ExtractString(json, "value");

        var res = ResourceLoader.Load(path);
        if (res == null) return JsonHelper.Error(id, $"Material not found: {path}");
        if (res is not Material mat) return JsonHelper.Error(id, $"Not a material: {path}");

        var actual = PropertyValue.Set(mat, property, value, $"BiomeMCP: Set material {property}");

        // Save persists the do-action value; Undo reverts in-memory but not on disk
        ResourceSaver.Save(mat, path);
        return JsonHelper.Ok(id, $"{property} = {PropertyValue.Format(actual)} (saved to disk)");
    }

    private static string CreateMaterial(string id, string json)
    {
        var path   = JsonHelper.ExtractString(json, "path");
        var shader = JsonHelper.ExtractString(json, "shader");
        if (string.IsNullOrEmpty(shader)) shader = "StandardMaterial3D";

        Material mat = shader switch
        {
            "ShaderMaterial" => new ShaderMaterial(),
            _                => new StandardMaterial3D(),
        };

        var err = ResourceSaver.Save(mat, path);
        if (err != Error.Ok) return JsonHelper.Error(id, $"Save failed: {err}");
        return JsonHelper.Ok(id, $"created: {path}");
    }

    private static string AssignMaterial(string id, string json)
    {
        var nodePath = JsonHelper.ExtractString(json, "path");
        var matPath  = JsonHelper.ExtractString(json, "material");
        var slot     = JsonHelper.ExtractInt(json, "slot", 0);

        var node = NodeHelper.FindByPath(nodePath);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {nodePath}");
        if (node is not MeshInstance3D mesh) return JsonHelper.Error(id, $"Not a MeshInstance3D: {nodePath}");

        var mat = ResourceLoader.Load<Material>(matPath);
        if (mat == null) return JsonHelper.Error(id, $"Material not found: {matPath}");

        mesh.SetSurfaceOverrideMaterial(slot, mat);
        return JsonHelper.Ok(id, $"slot {slot}: {matPath}");
    }

    private static string ListMaterialProperties(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var res  = ResourceLoader.Load(path);
        if (res == null) return JsonHelper.Error(id, $"Material not found: {path}");
        if (res is not Material mat) return JsonHelper.Error(id, $"Not a material: {path}");

        var sb = new StringBuilder();
        foreach (Godot.Collections.Dictionary propInfo in mat.GetPropertyList())
        {
            var name  = propInfo["name"].AsString();
            var usage = propInfo["usage"].AsInt32();
            var type  = propInfo["type"].AsInt32();
            if ((usage & (int)PropertyUsageFlags.Editor) == 0) continue;
            if (name.StartsWith("_", StringComparison.Ordinal)) continue;
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"{name}: {(Variant.Type)type}");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no properties)");
    }
}
