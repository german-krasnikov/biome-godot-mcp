using System;
using System.Collections.Generic;
using System.Text;
using Godot;

/// <summary>Console log commands: get_console, get_console_since.
/// console_mark is pure Python and does not send TCP.
/// Maintains an in-memory log buffer; callers may also call Log() to add entries.
/// Runs on Godot main thread.</summary>
public static class ConsoleCommands
{
    public record LogEntry(double Timestamp, string Level, string Message);

    private static readonly List<LogEntry> _entries = new();
    private static readonly object _lock = new();
    private const int MaxEntries = 1000;

    /// <summary>Add an entry to the in-memory buffer (call from plugin or error hooks).</summary>
    public static void Log(string message, string level = "info")
    {
        lock (_lock)
        {
            _entries.Add(new LogEntry(Time.GetUnixTimeFromSystem(), level, message));
            if (_entries.Count > MaxEntries) _entries.RemoveAt(0);
        }
    }

    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "get_console"       => GetConsole(id, json),
                "get_console_since" => GetConsoleSince(id, json),
                "console_clear"     => ConsoleClear(id),
                "game_logs"         => GameLogs(id, json),
                _                   => JsonHelper.Error(id, $"Unknown console cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string GetConsole(string id, string json)
    {
        int count = JsonHelper.ExtractInt(json, "count", 50);
        lock (_lock)
        {
            int start = Math.Max(0, _entries.Count - count);
            var sb = new StringBuilder();
            for (int i = start; i < _entries.Count; i++)
            {
                if (sb.Length > 0) sb.Append('\n');
                sb.Append($"[{_entries[i].Level}] {_entries[i].Message}");
            }
            return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no log entries)");
        }
    }

    private static string GetConsoleSince(string id, string json)
    {
        double since = JsonHelper.ExtractDouble(json, "since", 0.0);
        int count    = JsonHelper.ExtractInt(json, "count", 500);
        lock (_lock)
        {
            var sb    = new StringBuilder();
            int found = 0;
            foreach (var entry in _entries)
            {
                if (found >= count) break;
                if (entry.Timestamp >= since)
                {
                    if (sb.Length > 0) sb.Append('\n');
                    sb.Append($"[{entry.Level}] {entry.Message}");
                    found++;
                }
            }
            return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no new entries)");
        }
    }

    private static string ConsoleClear(string id)
    {
        lock (_lock) { _entries.Clear(); }
        return JsonHelper.Ok(id, "cleared");
    }

    /// <summary>Get game-side logs from Play Mode in-memory buffer.</summary>
    private static string GameLogs(string id, string json)
    {
        int count = JsonHelper.ExtractInt(json, "count", 50);
        lock (_lock)
        {
            int start = Math.Max(0, _entries.Count - count);
            var sb = new StringBuilder();
            for (int i = start; i < _entries.Count; i++)
            {
                if (sb.Length > 0) sb.Append('\n');
                sb.Append($"[{_entries[i].Level}] {_entries[i].Message}");
            }
            return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no game logs)");
        }
    }
}
