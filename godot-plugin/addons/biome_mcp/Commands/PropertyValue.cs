using System;
using System.Globalization;
using Godot;

/// <summary>Turns the text of a command into a value that fits one property. Throws instead of guessing.</summary>
public static class PropertyValue
{
    /// <summary>Set a property in one undo step and return the value that Godot now holds.</summary>
    public static Variant Set(GodotObject target, string name, string text, string action)
    {
        var newValue = Parse(target, name, text);
        var undo = PluginContext.GetUndoRedo();
        if (undo != null)
        {
            undo.CreateAction(action);
            undo.AddDoProperty(target, name, newValue);
            undo.AddUndoProperty(target, name, target.Get(name));
            undo.CommitAction();
        }
        else target.Set(name, newValue);
        return target.Get(name);
    }

    public static Variant Parse(GodotObject target, string name, string text)
    {
        const long headings = (long)(PropertyUsageFlags.Category | PropertyUsageFlags.Group | PropertyUsageFlags.Subgroup);
        foreach (var property in target.GetPropertyList())
        {
            if (property["name"].AsString() != name || (property["usage"].AsInt64() & headings) != 0) continue;
            var type = (Variant.Type)property["type"].AsInt32();
            return ParseAs(type == Variant.Type.Nil ? target.Get(name).VariantType : type, name, text);
        }
        // Godot creates a metadata entry when it is set.
        if (name.StartsWith("metadata/", StringComparison.Ordinal)) return text;
        throw new ArgumentException($"{target.GetClass()} has no property '{name}'");
    }

    public static Variant ParseAs(Variant.Type type, string name, string text)
    {
        switch (type)
        {
            case Variant.Type.Nil:
            case Variant.Type.String:     return text;
            case Variant.Type.StringName: return new StringName(text);
            case Variant.Type.NodePath:   return new NodePath(text);
            case Variant.Type.Object:     return ParseResource(name, text);
            case Variant.Type.Bool:
                switch (text.Trim().ToLowerInvariant())
                {
                    case "true" or "yes" or "1": return true;
                    case "false" or "no" or "0": return false;
                }
                break;
            case Variant.Type.Int:
                if (long.TryParse(text, NumberStyles.Integer, CultureInfo.InvariantCulture, out var integer)) return integer;
                break;
            case Variant.Type.Float:
                if (ParseNumber(text, out var number)) return number;
                break;
            case Variant.Type.Vector2 when ParseFloats(text, 2) is { } v:  return new Vector2(v[0], v[1]);
            case Variant.Type.Vector3 when ParseFloats(text, 3) is { } v:  return new Vector3(v[0], v[1], v[2]);
            case Variant.Type.Rect2 when ParseFloats(text, 4) is { } v:    return new Rect2(v[0], v[1], v[2], v[3]);
            case Variant.Type.Aabb when ParseFloats(text, 6) is { } v:
                return new Aabb(new Vector3(v[0], v[1], v[2]), new Vector3(v[3], v[4], v[5]));
            case Variant.Type.Color when ParseFloats(text, 3) is { } v:    return new Color(v[0], v[1], v[2]);
            case Variant.Type.Color when ParseFloats(text, 4) is { } v:    return new Color(v[0], v[1], v[2], v[3]);
            case Variant.Type.Vector2I when ParseInts(text, 2) is { } v:   return new Vector2I(v[0], v[1]);
            case Variant.Type.Vector3I when ParseInts(text, 3) is { } v:   return new Vector3I(v[0], v[1], v[2]);
        }
        throw new ArgumentException(Expected(type) is { } expected
            ? $"Invalid {type} value for {name}: {text}. Expected {expected}"
            : $"{name} is of type {type}, which cannot be set from text");
    }

    private static string? Expected(Variant.Type type) => type switch
    {
        Variant.Type.Bool     => "true or false",
        Variant.Type.Int      => "a whole number",
        Variant.Type.Float    => "a number",
        Variant.Type.Vector2  => "X,Y",
        Variant.Type.Vector2I => "X,Y in whole numbers",
        Variant.Type.Vector3  => "X,Y,Z",
        Variant.Type.Vector3I => "X,Y,Z in whole numbers",
        Variant.Type.Rect2    => "X,Y,WIDTH,HEIGHT",
        Variant.Type.Aabb     => "X,Y,Z,WIDTH,HEIGHT,DEPTH",
        Variant.Type.Color    => "R,G,B or R,G,B,A, each from 0 to 1",
        _ => null,
    };

    public static bool ParseNumber(string text, out double number) =>
        double.TryParse(text, NumberStyles.Float, CultureInfo.InvariantCulture, out number) && double.IsFinite(number);

    /// <summary>The text form of a value. ParseAs reads it back.</summary>
    public static string Format(Variant value) => value.VariantType switch
    {
        Variant.Type.Vector2 => FormattableString.Invariant($"({value.AsVector2().X}, {value.AsVector2().Y})"),
        Variant.Type.Vector3 => FormattableString.Invariant(
            $"({value.AsVector3().X}, {value.AsVector3().Y}, {value.AsVector3().Z})"),
        Variant.Type.Color => FormattableString.Invariant(
            $"({value.AsColor().R}, {value.AsColor().G}, {value.AsColor().B}, {value.AsColor().A})"),
        _ => value.ToString() ?? "null",
    };

    private static string[]? Split(string text, int count)
    {
        var tokens = text.Trim().TrimStart('(').TrimEnd(')').Split(',');
        return tokens.Length == count ? tokens : null;
    }

    private static float[]? ParseFloats(string text, int count)
    {
        if (Split(text, count) is not { } tokens) return null;
        var values = new float[count];
        for (int i = 0; i < count; i++)
        {
            if (!ParseNumber(tokens[i], out var number) || !float.IsFinite((float)number)) return null;
            values[i] = (float)number;
        }
        return values;
    }

    private static int[]? ParseInts(string text, int count)
    {
        if (Split(text, count) is not { } tokens) return null;
        var values = new int[count];
        for (int i = 0; i < count; i++)
            if (!int.TryParse(tokens[i], NumberStyles.Integer, CultureInfo.InvariantCulture, out values[i])) return null;
        return values;
    }

    /// <summary>A resource path, the class name of a new resource, or an empty text for none.</summary>
    private static Variant ParseResource(string name, string text)
    {
        if (string.IsNullOrEmpty(text)) return default;
        if (text.StartsWith("res://", StringComparison.Ordinal))
            return ResourceLoader.Exists(text) && GD.Load(text) is { } loaded
                ? loaded
                : throw new ArgumentException($"Cannot load the resource for {name}: {text}");
        if (ClassDB.IsParentClass(text, "Resource") && ClassDB.CanInstantiate(text))
            return ClassDB.Instantiate(text);
        throw new ArgumentException($"{name} needs a res:// path or the class name of a resource: {text}");
    }
}
