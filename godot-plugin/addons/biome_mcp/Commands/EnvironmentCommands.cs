using System;
using System.Text;
using Godot;

/// <summary>WorldEnvironment / Camera3D environment property get/set.</summary>
public static class EnvironmentCommands
{
    private static readonly string[] _watchedProps = {
        "background_mode", "background_color", "ambient_light_color",
        "ambient_light_energy", "fog_enabled", "fog_density",
        "fog_light_color", "tonemap_mode", "tonemap_exposure",
        "glow_enabled", "ssao_enabled", "sdfgi_enabled",
    };

    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "environment" => Environment(id, json),
                _             => JsonHelper.Error(id, $"Unknown environment cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string Environment(string id, string json)
    {
        var path   = JsonHelper.ExtractString(json, "path");
        var action = JsonHelper.ExtractString(json, "action");
        var param  = JsonHelper.ExtractString(json, "param");
        var value  = JsonHelper.ExtractString(json, "value");

        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var env = GetEnvironmentResource(node);
        if (env == null) return JsonHelper.Error(id, $"No Environment resource on node: {path}");

        return action switch
        {
            "get" => GetProps(id, env),
            "set" => SetProp(id, env, param, value),
            _     => JsonHelper.Error(id, $"Unknown action: {action}"),
        };
    }

    private static Godot.Environment? GetEnvironmentResource(Node node)
    {
        if (node is WorldEnvironment we) return we.Environment;
        if (node is Camera3D cam) return cam.Environment;
        return null;
    }

    private static string GetProps(string id, Godot.Environment env)
    {
        var sb = new StringBuilder();
        foreach (var prop in _watchedProps)
        {
            var val = env.Get(prop);
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"{prop}: {val}");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no properties)");
    }

    private static string SetProp(string id, Godot.Environment env, string param, string value)
    {
        if (string.IsNullOrEmpty(param)) return JsonHelper.Error(id, "param is required for set");
        var oldVal = env.Get(param);
        var ur = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Set env {param}");
            ur.AddDoProperty(env, param, Variant.From(value));
            ur.AddUndoProperty(env, param, oldVal);
            ur.CommitAction();
        }
        else env.Set(param, value);
        return JsonHelper.Ok(id, $"{param} = {value}");
    }
}
