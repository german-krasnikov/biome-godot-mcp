using System;
using System.Collections.Generic;
using System.Text;
using Godot;
using Godot.Collections;

/// <summary>Asset filesystem commands: list, inspect, create, and import.</summary>
public static class AssetCommands
{
    private static readonly HashSet<string> _allowedResourceTypes = new(StringComparer.OrdinalIgnoreCase)
    {
        "Resource", "PackedScene", "ShaderMaterial", "StandardMaterial3D",
        "ORMMaterial3D", "Environment", "AudioStreamWAV", "AudioStreamOggVorbis",
        "Gradient", "GradientTexture2D", "Curve", "Animation",
        "AnimationLibrary", "Theme", "StyleBoxFlat", "StyleBoxTexture",
        "Font", "FontVariation", "LabelSettings",
    };

    private static readonly HashSet<string> _blockedProperties = new(StringComparer.OrdinalIgnoreCase)
    {
        "script", "source_code", "resource_path",
    };

    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "list_assets"        => ListAssets(id, json),
                "get_asset_info"     => GetAssetInfo(id, json),
                "create_resource"    => CreateResource(id, json),
                "import_asset"       => ImportAsset(id, json),
                "rescan_filesystem"  => RescanFilesystem(id),
                _                    => JsonHelper.Error(id, $"Unknown asset cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string ListAssets(string id, string json)
    {
        var path   = JsonHelper.ExtractString(json, "path");
        var filter = JsonHelper.ExtractString(json, "filter");
        if (string.IsNullOrEmpty(path)) path = "res://";

        var fs  = EditorInterface.Singleton.GetResourceFilesystem();
        var dir = fs.GetFilesystemPath(path);
        if (dir == null) return JsonHelper.Error(id, $"Path not found: {path}");

        var sb = new StringBuilder();
        CollectFiles(dir, filter, sb, 0);
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no assets)");
    }

    private static void CollectFiles(EditorFileSystemDirectory dir, string filter, StringBuilder sb, int depth)
    {
        if (depth > 10) return;
        for (int i = 0; i < dir.GetFileCount(); i++)
        {
            var filePath = dir.GetFilePath(i);
            if (!string.IsNullOrEmpty(filter) &&
                !filePath.EndsWith(filter, StringComparison.OrdinalIgnoreCase)) continue;
            if (sb.Length > 0) sb.Append('\n');
            sb.Append(filePath);
        }
        for (int i = 0; i < dir.GetSubdirCount(); i++)
            CollectFiles(dir.GetSubdir(i), filter, sb, depth + 1);
    }

    private static string GetAssetInfo(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        if (!ResourceLoader.Exists(path)) return JsonHelper.Error(id, $"Asset not found: {path}");

        var typeName = GetFileType(path);
        var deps     = ResourceLoader.GetDependencies(path);

        var sb = new StringBuilder();
        sb.Append($"path: {path}");
        if (!string.IsNullOrEmpty(typeName)) sb.Append($"\ntype: {typeName}");
        sb.Append($"\ndeps: {deps.Length}");
        return JsonHelper.Ok(id, sb.ToString());
    }

    private static string GetFileType(string filePath)
    {
        int lastSlash = filePath.LastIndexOf('/');
        var dirPath   = lastSlash > 0 ? filePath.Substring(0, lastSlash + 1) : "res://";
        var fs        = EditorInterface.Singleton.GetResourceFilesystem();
        var dir       = fs.GetFilesystemPath(dirPath);
        if (dir == null) return string.Empty;
        for (int i = 0; i < dir.GetFileCount(); i++)
            if (dir.GetFilePath(i) == filePath) return dir.GetFileType(i);
        return string.Empty;
    }

    private static string CreateResource(string id, string json)
    {
        var type = JsonHelper.ExtractString(json, "type");
        var path = JsonHelper.ExtractString(json, "path");
        if (string.IsNullOrEmpty(type)) type = "Resource";
        if (string.IsNullOrEmpty(path)) return JsonHelper.Error(id, "path is required");
        if (!path.StartsWith("res://", StringComparison.Ordinal))
            return JsonHelper.Error(id, "path must begin with res://");
        if (!_allowedResourceTypes.Contains(type))
            return JsonHelper.Error(id, $"resource type not allowed: {type}");

        Resource resource;
        if (ClassDB.CanInstantiate(type))
            resource = (Resource)ClassDB.Instantiate(type).AsGodotObject();
        else
            resource = new Resource();

        ApplyProperties(resource, json);

        var err = ResourceSaver.Save(resource, path);
        if (err != Error.Ok) return JsonHelper.Error(id, $"Save failed: {err}");
        return JsonHelper.Ok(id, $"created: {path}");
    }

    private static void ApplyProperties(Resource resource, string json)
    {
        var parsed = Json.ParseString(json);
        if (parsed.VariantType != Variant.Type.Dictionary) return;
        var root = parsed.AsGodotDictionary();
        if (!root.ContainsKey("properties")) return;
        var propsVar = root["properties"];
        if (propsVar.VariantType != Variant.Type.Dictionary) return;
        foreach (var key in propsVar.AsGodotDictionary().Keys)
        {
            var propName = key.AsString();
            if (_blockedProperties.Contains(propName)) continue;
            resource.Set(propName, propsVar.AsGodotDictionary()[key]);
        }
    }

    private static string ImportAsset(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        EditorInterface.Singleton.GetResourceFilesystem().Scan();
        return JsonHelper.Ok(id, $"full scan triggered (Godot does not support per-file rescan): {(string.IsNullOrEmpty(path) ? "res://" : path)}");
    }

    private static string RescanFilesystem(string id)
    {
        EditorInterface.Singleton.GetResourceFilesystem().Scan();
        return JsonHelper.Ok(id, "filesystem scan triggered");
    }
}
