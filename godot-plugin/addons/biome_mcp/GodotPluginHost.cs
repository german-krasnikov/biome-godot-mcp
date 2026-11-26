using System.Collections.Generic;

/// <summary>Minimal plugin command registry for extensions to hook into the router.</summary>
public static class GodotPluginHost
{
    private static readonly List<string> _commands = new();

    /// <summary>Register a command name owned by an extension plugin.</summary>
    public static void Register(string command)
    {
        if (!_commands.Contains(command))
            _commands.Add(command);
    }

    /// <summary>All registered command names.</summary>
    public static IReadOnlyList<string> GetAll() => _commands;

    /// <summary>Commands owned by extension plugins (alias for GetAll).</summary>
    public static IReadOnlyList<string> GetOwnedCommands() => _commands;
}
