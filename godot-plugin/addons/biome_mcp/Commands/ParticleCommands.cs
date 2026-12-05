using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using Godot;

/// <summary>Reads and edits native GPU/CPU particle nodes without string-typed writes.</summary>
public static class ParticleCommands
{
    private static readonly string[] Watched =
    {
        "emitting", "amount", "lifetime", "one_shot", "preprocess", "speed_scale",
        "explosiveness", "randomness", "visibility_aabb", "visibility_rect",
    };

    public static string Handle(string json)
    {
        var id = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            var path = JsonHelper.ExtractString(json, "path");
            var node = NodeHelper.FindByPath(path);
            if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
            if (node is not (GpuParticles2D or GpuParticles3D or CpuParticles2D or CpuParticles3D))
                return JsonHelper.Error(id, $"Node is not a GPU or CPU particle system: {path}");

            return cmd switch
            {
                "get_vfx" => JsonHelper.Ok(id, Describe(node)),
                "set_vfx" => JsonHelper.Ok(id, SetParameter(node, json)),
                "play_vfx" => JsonHelper.Ok(id, SetEmitting(node, true)),
                "stop_vfx" => JsonHelper.Ok(id, SetEmitting(node, false)),
                "restart_particles" => JsonHelper.Ok(id, Restart(node)),
                _ => JsonHelper.Error(id, $"Unknown particle command: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string Describe(Node node)
    {
        var names = new HashSet<string>();
        foreach (var property in node.GetPropertyList())
            names.Add(property["name"].AsString());
        var result = new StringBuilder();
        foreach (var property in Watched)
        {
            if (!names.Contains(property)) continue;
            if (result.Length > 0) result.Append('\n');
            result.Append($"{property}: {node.Get(property)}");
        }
        return result.ToString();
    }

    private static string SetParameter(Node node, string json)
    {
        var name = JsonHelper.ExtractString(json, "prop");
        var input = JsonHelper.ExtractString(json, "value");
        foreach (var property in node.GetPropertyList())
        {
            if (property["name"].AsString() != name) continue;
            var oldValue = node.Get(name);
            var newValue = ParseValue(name, oldValue.VariantType, input);
            ValidateRange(name, property, newValue);
            ChangeProperty(node, name, oldValue, newValue);
            return $"{name} = {node.Get(name)}";
        }
        throw new ArgumentException($"Unknown particle property: {name}");
    }

    private static Variant ParseValue(string name, Variant.Type type, string input)
    {
        switch (type)
        {
            case Variant.Type.Bool:
                if (bool.TryParse(input, out var flag)) return Variant.From(flag);
                break;
            case Variant.Type.Int:
                if (long.TryParse(input, NumberStyles.Integer, CultureInfo.InvariantCulture, out var integer))
                    return Variant.From(integer);
                break;
            case Variant.Type.Float:
                if (ParseNumber(input, out var number)) return Variant.From(number);
                break;
            case Variant.Type.Rect2:
            {
                var values = ParseFloats(input, 4);
                if (values != null) return Variant.From(new Rect2(values[0], values[1], values[2], values[3]));
                break;
            }
            case Variant.Type.Aabb:
            {
                var values = ParseFloats(input, 6);
                if (values != null)
                    return Variant.From(new Aabb(new Vector3(values[0], values[1], values[2]),
                                                 new Vector3(values[3], values[4], values[5])));
                break;
            }
            default:
                throw new ArgumentException($"Particle property {name} has unsupported type {type}");
        }
        throw new ArgumentException($"Invalid {type} value for particle property {name}: {input}");
    }

    private static bool ParseNumber(string text, out double number) =>
        double.TryParse(text, NumberStyles.Float, CultureInfo.InvariantCulture, out number) && double.IsFinite(number);

    private static float[]? ParseFloats(string input, int count)
    {
        var tokens = input.Split(',');
        if (tokens.Length != count) return null;
        var values = new float[count];
        for (int i = 0; i < count; i++)
        {
            if (!ParseNumber(tokens[i], out var number) || !float.IsFinite((float)number))
                return null;
            values[i] = (float)number;
        }
        return values;
    }

    private static void ValidateRange(string name, Godot.Collections.Dictionary property, Variant value)
    {
        if (value.VariantType is not (Variant.Type.Int or Variant.Type.Float) ||
            property["hint"].AsInt32() != (int)PropertyHint.Range) return;
        var hint = property["hint_string"].AsString().Split(',');
        if (hint.Length < 2 || !ParseNumber(hint[0], out var min) || !ParseNumber(hint[1], out var max)) return;
        var number = value.AsDouble();
        if ((number < min && !Array.Exists(hint, part => part == "or_less")) ||
            (number > max && !Array.Exists(hint, part => part == "or_greater")))
            throw new ArgumentException($"Particle property {name} must be in range {min}..{max}");
    }

    private static void ChangeProperty(Node node, string name, Variant oldValue, Variant newValue)
    {
        node.Set(name, newValue);
        var actual = node.Get(name);
        var equal = newValue.VariantType == Variant.Type.Float && actual.VariantType == Variant.Type.Float
            ? Math.Abs(actual.AsDouble() - newValue.AsDouble()) <= 1e-6 * Math.Max(1, Math.Abs(newValue.AsDouble()))
            : actual.Equals(newValue);
        if (!equal)
        {
            node.Set(name, oldValue);
            throw new ArgumentException($"Godot rejected the value for particle property {name}");
        }
        var undo = PluginContext.GetUndoRedo();
        if (undo == null) return;
        undo.CreateAction($"BiomeMCP: Set particle {name}");
        undo.AddDoProperty(node, name, newValue);
        undo.AddUndoProperty(node, name, oldValue);
        undo.CommitAction(execute: false);
    }

    private static string SetEmitting(Node node, bool enabled)
    {
        ChangeProperty(node, "emitting", node.Get("emitting"), Variant.From(enabled));
        return enabled ? "emitting" : "stopped";
    }

    private static string Restart(Node node)
    {
        node.Call("restart");
        return "restarted";
    }
}
