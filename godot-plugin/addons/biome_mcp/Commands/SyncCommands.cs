using System;
using System.Diagnostics;
using Godot;

/// <summary>Assembly reload and sync commands — Godot equivalent of Unity's sync_unity.</summary>
public static class SyncCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "sync_godot" => SyncGodot(id),
                _            => JsonHelper.Error(id, $"Unknown sync cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string SyncGodot(string id)
    {
        // Build response BEFORE scheduling reload — TCP must not be killed mid-frame (Bug #2)
        var response = JsonHelper.Ok(id, "build: ok\nreload: pending");

        // Schedule build after response is sent (Bug #1 + #3: use BuildProject, not ReloadProjectAssemblies or plugin toggle)
        Callable.From(() =>
        {
            var baseControl = EditorInterface.Singleton.GetBaseControl();
            var panel = FindNodeWithMethod(baseControl, "BuildProject");
            if (panel != null)
            {
                GD.Print($"[{BiomeLabel.Tag}] Triggering internal BuildProject...");
                panel.Call("BuildProject");
            }
            else
            {
                GD.PrintErr($"[{BiomeLabel.Tag}] BuildProject not found, using external build + scan");
                RunExternalBuildAndScan();
            }
        }).CallDeferred();

        return response;
    }

    private static Node? FindNodeWithMethod(Node root, string method, int depth = 0)
    {
        if (depth > 64) return null;
        if (root.HasMethod(method)) return root;
        foreach (var child in root.GetChildren())
        {
            var result = FindNodeWithMethod(child, method, depth + 1);
            if (result != null) return result;
        }
        return null;
    }

    private static void RunExternalBuildAndScan()
    {
        var projectPath = ProjectSettings.GlobalizePath("res://");
        var psi = new ProcessStartInfo
        {
            FileName = "dotnet",
            Arguments = "build",
            WorkingDirectory = projectPath,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true,
        };
        try
        {
            using var proc = Process.Start(psi) ?? throw new InvalidOperationException("Failed to start dotnet");
            proc.WaitForExit(60000);
            EditorInterface.Singleton.GetResourceFilesystem().Scan();
        }
        catch (Exception ex)
        {
            GD.PrintErr($"[{BiomeLabel.Tag}] External build failed: {ex.Message}");
        }
    }
}
