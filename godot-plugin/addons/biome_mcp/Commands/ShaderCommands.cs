using System;
using Godot;

/// <summary>Shader file management commands. Runs on Godot main thread.</summary>
public static class ShaderCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "shader_manage" => ShaderManage(id, json),
                _               => JsonHelper.Error(id, $"Unknown shader cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string ShaderManage(string id, string json)
    {
        var path    = JsonHelper.ExtractString(json, "path");
        var action  = JsonHelper.ExtractString(json, "action");
        var content = JsonHelper.ExtractString(json, "content");
        if (string.IsNullOrEmpty(action)) action = "get";

        if (!path.StartsWith("res://", StringComparison.Ordinal))
            return JsonHelper.Error(id, "path must start with res://");

        return action switch
        {
            "get"      => GetShader(id, path),
            "create"   => CreateShader(id, path, content),
            "validate" => ValidateShader(id, path),
            _          => JsonHelper.Error(id, $"Unknown action: {action}"),
        };
    }

    private static string GetShader(string id, string path)
    {
        if (!FileAccess.FileExists(path))
            return JsonHelper.Error(id, $"Shader not found: {path}");
        using var file = FileAccess.Open(path, FileAccess.ModeFlags.Read);
        if (file == null) return JsonHelper.Error(id, $"Cannot open: {path}");
        return JsonHelper.Ok(id, file.GetAsText());
    }

    private static string CreateShader(string id, string path, string content)
    {
        if (string.IsNullOrEmpty(content))
            content = "shader_type spatial;\n\nvoid fragment() {\n}\n";
        using var file = FileAccess.Open(path, FileAccess.ModeFlags.Write);
        if (file == null) return JsonHelper.Error(id, $"Cannot create: {path}");
        file.StoreString(content);
        return JsonHelper.Ok(id, $"created: {path}");
    }

    private static string ValidateShader(string id, string path)
    {
        if (!FileAccess.FileExists(path))
            return JsonHelper.Error(id, $"Shader not found: {path}");
        var shader = ResourceLoader.Load<Shader>(path);
        if (shader == null)
            return JsonHelper.Ok(id, $"validate: {path}: parse error (resource load failed)");
        return JsonHelper.Ok(id, $"validate: {path}: ok");
    }
}
