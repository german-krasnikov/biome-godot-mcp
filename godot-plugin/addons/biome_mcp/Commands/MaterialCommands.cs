using System;
using System.Globalization;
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
            sb.Append($"{name}: {FormatVariant(val)}");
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

        var oldVal   = mat.Get(property);
        var newValue = ParseVariant(value, oldVal.VariantType);
        var ur       = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Set material {property}");
            ur.AddDoProperty(mat, property, newValue);
            ur.AddUndoProperty(mat, property, oldVal);
            ur.CommitAction();
        }
        else mat.Set(property, newValue);

        // Save persists the do-action value; Undo reverts in-memory but not on disk
        ResourceSaver.Save(mat, path);
        return JsonHelper.Ok(id, $"{property} = {FormatVariant(newValue)} (saved to disk)");
    }

    private static string CreateMaterial(string id, string json)
    {
        var path   = JsonHelper.ExtractString(json, "path");
        var shader = JsonHelper.ExtractString(json, "shader");
        if (string.IsNullOrEmpty(shader)) shader = "StandardMaterial3D";

        Material mat = shader switch
        {
            "ORMMaterial3D"  => new ORMMaterial3D(),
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

    private static Variant ParseVariant(string value, Variant.Type type) => type switch
    {
        Variant.Type.Bool  => Variant.From(value.ToLowerInvariant() is "true" or "1" or "yes"),
        Variant.Type.Int   => int.TryParse(value, out var i) ? Variant.From(i) : Variant.From(0),
        Variant.Type.Float => double.TryParse(value, NumberStyles.Float,
            CultureInfo.InvariantCulture, out var f) ? Variant.From(f) : Variant.From(0.0),
        Variant.Type.Color => ParseColor(value),
        _                  => Variant.From(value),
    };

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

    private static string FormatVariant(Variant v) => v.VariantType switch
    {
        Variant.Type.Color   => $"({v.AsColor().R}, {v.AsColor().G}, {v.AsColor().B}, {v.AsColor().A})",
        Variant.Type.Vector2 => $"({v.AsVector2().X}, {v.AsVector2().Y})",
        Variant.Type.Vector3 => $"({v.AsVector3().X}, {v.AsVector3().Y}, {v.AsVector3().Z})",
        _                    => v.ToString() ?? "null",
    };
}
