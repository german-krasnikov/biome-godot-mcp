using System;
using System.Diagnostics;
using System.IO;

/// <summary>Writes and removes per-port files in ~/.godot-biome-mcp/ports/ for bridge discovery.</summary>
public static class PortFileManager
{
    private static readonly string PortsDir =
        Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.UserProfile),
            ".godot-biome-mcp",
            "ports");

    public static void Write(int port, string projectPath)
    {
        Directory.CreateDirectory(PortsDir);
        var pid = Process.GetCurrentProcess().Id;
        File.WriteAllText(Path.Combine(PortsDir, $"{port}.port"), $"{pid}\n{projectPath}");
    }

    public static void Remove(int port)
    {
        try { File.Delete(Path.Combine(PortsDir, $"{port}.port")); } catch { }
    }
}
