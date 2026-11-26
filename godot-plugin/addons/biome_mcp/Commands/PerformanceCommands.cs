using System;
using System.Collections.Generic;
using System.Text;
using Godot;

/// <summary>Performance monitor commands: get_performance_monitors.
/// Runs on Godot main thread.</summary>
public static class PerformanceCommands
{
    private static readonly Dictionary<string, Performance.Monitor> _knownMonitors = new()
    {
        ["fps"]                = Performance.Monitor.TimeFps,
        ["frame_time"]         = Performance.Monitor.TimeProcess,
        ["physics_frame_time"] = Performance.Monitor.TimePhysicsProcess,
        ["objects_count"]      = Performance.Monitor.ObjectCount,
        ["nodes_count"]        = Performance.Monitor.ObjectNodeCount,
        ["resources_count"]    = Performance.Monitor.ObjectResourceCount,
        ["draw_calls"]         = Performance.Monitor.RenderTotalDrawCallsInFrame,
        ["video_mem"]          = Performance.Monitor.RenderVideoMemUsed,
    };

    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "get_performance_monitors" => GetPerformanceMonitors(id, json),
                _                          => JsonHelper.Error(id, $"Unknown perf cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string GetPerformanceMonitors(string id, string json)
    {
        var monitorsArg = JsonHelper.ExtractString(json, "monitors");
        IEnumerable<string> names;
        if (string.IsNullOrWhiteSpace(monitorsArg))
            names = _knownMonitors.Keys;
        else
            names = monitorsArg.Split(',');

        var sb = new StringBuilder();
        foreach (var raw in names)
        {
            var key = raw.Trim();
            if (!_knownMonitors.TryGetValue(key, out var monitor)) continue;
            var value = Performance.GetMonitor(monitor);
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"{key}: {value:G6}");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no monitors)");
    }
}
