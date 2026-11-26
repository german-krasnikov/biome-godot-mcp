using System;
using System.Diagnostics;
using System.Linq;
using System.Reflection;
using System.Text;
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
                "sync_godot"       => SyncGodot(id),
                "_reload_assembly" => ReloadAssembly(id),
                _                  => JsonHelper.Error(id, $"Unknown sync cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string SyncGodot(string id)
    {
        var projectPath = ProjectSettings.GlobalizePath("res://");

        // Step 1: Run dotnet build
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

        string buildOutput;
        int exitCode;
        try
        {
            var proc = Process.Start(psi);
            buildOutput = proc!.StandardOutput.ReadToEnd() + proc.StandardError.ReadToEnd();
            proc.WaitForExit(60000);
            exitCode = proc.ExitCode;
            proc.Dispose();
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, $"dotnet build failed to start: {ex.Message}");
        }

        if (exitCode != 0)
            return JsonHelper.Error(id, $"build failed (exit {exitCode}): {buildOutput}");

        // Step 2: Trigger assembly reload via reflection
        var reloadResult = TriggerReload();

        var sb = new StringBuilder();
        sb.Append("build: ok");
        sb.Append($"\nreload: {reloadResult}");
        return JsonHelper.Ok(id, sb.ToString());
    }

    private static string ReloadAssembly(string id)
    {
        var result = TriggerReload();
        return JsonHelper.Ok(id, result);
    }

    private static string TriggerReload()
    {
        // Try GodotPlugins.Main.ReloadProjectAssemblies() via reflection
        try
        {
            var asm = AppDomain.CurrentDomain.GetAssemblies()
                .FirstOrDefault(a => a.GetName().Name == "GodotPlugins");
            if (asm != null)
            {
                var mainType = asm.GetType("GodotPlugins.Main");
                var method = mainType?.GetMethod("ReloadProjectAssemblies",
                    BindingFlags.Public | BindingFlags.Static);
                if (method != null)
                {
                    Callable.From(() => method.Invoke(null, null)).CallDeferred();
                    return "assembly reload scheduled";
                }
            }
        }
        catch (Exception ex)
        {
            GD.PrintErr($"[BiomeMCP] Reflection reload failed: {ex.Message}");
        }

        // Fallback: toggle plugin to force re-enter
        try
        {
            Callable.From(() =>
            {
                var cfgPath = "res://addons/biome_mcp/plugin.cfg";
                EditorInterface.Singleton.SetPluginEnabled(cfgPath, false);
                EditorInterface.Singleton.SetPluginEnabled(cfgPath, true);
            }).CallDeferred();
            return "plugin toggled (DLL reload requires editor restart if reflection failed)";
        }
        catch
        {
            return "reload not available — restart Godot editor";
        }
    }
}
