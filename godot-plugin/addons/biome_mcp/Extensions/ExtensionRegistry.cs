using System.Collections.Generic;
using Godot;

/// <summary>Lets Godot projects register custom MCP commands via C# or GDScript.</summary>
public static class ExtensionRegistry
{
    private static readonly Dictionary<string, Callable> _extensions = new();

    public static void Register(string command, Callable handler) =>
        _extensions[command] = handler;

    public static void Unregister(string command) =>
        _extensions.Remove(command);

    public static bool TryDispatch(string command, string json, string id, out string result)
    {
        if (_extensions.TryGetValue(command, out var handler))
        {
            result = (string)handler.Call(json, id);
            return true;
        }
        result = null!;
        return false;
    }

    public static void Clear() => _extensions.Clear();
}
