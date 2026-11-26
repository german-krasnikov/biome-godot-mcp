using System;
using System.Collections.Generic;
using Godot;

/// <summary>Plugin registration host — Godot implementation of the IPluginHost contract.</summary>
public static class GodotPluginHost
{
    private static readonly List<(string Name, string Prefix, List<string> Commands)> _plugins = new();
    private static readonly List<(string Name, string Error)> _failures = new();

    public static void Register(string name, string commandPrefix)
    {
        if (_plugins.Exists(p => p.Name == name)) return;
        _plugins.Add((name, commandPrefix, new List<string>()));
    }

    public static void RegisterCommand(string pluginName, string command)
    {
        var idx = _plugins.FindIndex(p => p.Name == pluginName);
        if (idx < 0) return;
        var cmds = _plugins[idx].Commands;
        if (!cmds.Contains(command))
            cmds.Add(command);
    }

    public static void RegisterAll(Action<string> registerFn)
    {
        _failures.Clear();
        foreach (var (name, _, commands) in _plugins)
        {
            try
            {
                foreach (var cmd in commands)
                    registerFn(cmd);
            }
            catch (Exception ex)
            {
                _failures.Add((name, ex.Message));
                GD.PrintErr($"[BiomeMCP] Plugin '{name}' registration failed: {ex.Message}");
            }
        }
    }

    public static IReadOnlyList<(string Name, string Prefix, List<string> Commands)> GetAll() => _plugins;

    public static string[] GetOwnedCommands(string pluginName)
    {
        var idx = _plugins.FindIndex(p => p.Name == pluginName);
        return idx >= 0 ? _plugins[idx].Commands.ToArray() : Array.Empty<string>();
    }

    public static IReadOnlyList<(string Name, string Error)> GetFailedPlugins() => _failures;

    public static void Clear()
    {
        _plugins.Clear();
        _failures.Clear();
    }
}
