using System;
using System.Text;
using Godot;

/// <summary>GPUParticles2D/3D control: get params, set param, restart, stop.</summary>
public static class ParticleCommands
{
    private static readonly string[] _watchedProps = {
        "emitting", "amount", "lifetime", "one_shot", "preprocess",
        "speed_scale", "explosiveness", "randomness", "visibility_aabb",
    };

    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "particle_system" => ParticleSystem(id, json),
                "get_vfx"         => GetVfx(id, json),
                "set_vfx"         => SetVfx(id, json),
                "play_vfx"        => PlayVfx(id, json),
                "stop_vfx"        => StopVfx(id, json),
                _                 => JsonHelper.Error(id, $"Unknown particle cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string GetVfx(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        return GetParams(id, node);
    }

    private static string SetVfx(string id, string json)
    {
        var path  = JsonHelper.ExtractString(json, "path");
        var param = JsonHelper.ExtractString(json, "prop");
        var value = JsonHelper.ExtractString(json, "value");
        var node  = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        return SetParam(id, node, param, value);
    }

    private static string PlayVfx(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        var oldVal = node.Get("emitting");
        var ur = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction("BiomeMCP: Play VFX");
            ur.AddDoProperty(node, "emitting", Variant.From(true));
            ur.AddUndoProperty(node, "emitting", oldVal);
            ur.CommitAction();
        }
        else node.Set("emitting", true);
        return JsonHelper.Ok(id, "emitting");
    }

    private static string StopVfx(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        return StopParticles(id, node);
    }

    private static string ParticleSystem(string id, string json)
    {
        var path   = JsonHelper.ExtractString(json, "path");
        var action = JsonHelper.ExtractString(json, "action");
        var param  = JsonHelper.ExtractString(json, "param");
        var value  = JsonHelper.ExtractString(json, "value");

        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        return action switch
        {
            "get"     => GetParams(id, node),
            "set"     => SetParam(id, node, param, value),
            "restart" => RestartParticles(id, node),
            "stop"    => StopParticles(id, node),
            _         => JsonHelper.Error(id, $"Unknown action: {action}"),
        };
    }

    private static string GetParams(string id, Node node)
    {
        var sb = new StringBuilder();
        foreach (var prop in _watchedProps)
        {
            var val = node.Get(prop);
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"{prop}: {val}");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no properties)");
    }

    private static string SetParam(string id, Node node, string param, string value)
    {
        if (string.IsNullOrEmpty(param)) return JsonHelper.Error(id, "param is required for set");
        var oldVal = node.Get(param);
        var ur = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Set particle {param}");
            ur.AddDoProperty(node, param, Variant.From(value));
            ur.AddUndoProperty(node, param, oldVal);
            ur.CommitAction();
        }
        else node.Set(param, value);
        return JsonHelper.Ok(id, $"{param} = {value}");
    }

    private static string RestartParticles(string id, Node node)
    {
        node.Call("restart");
        return JsonHelper.Ok(id, "restarted");
    }

    private static string StopParticles(string id, Node node)
    {
        var oldVal = node.Get("emitting");
        var ur = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction("BiomeMCP: Stop particles");
            ur.AddDoProperty(node, "emitting", Variant.From(false));
            ur.AddUndoProperty(node, "emitting", oldVal);
            ur.CommitAction();
        }
        else node.Set("emitting", false);
        return JsonHelper.Ok(id, "stopped");
    }
}
