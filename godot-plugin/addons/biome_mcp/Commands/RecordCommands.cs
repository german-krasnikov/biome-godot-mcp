using System;
using System.Collections.Generic;
using System.Text;
using Godot;

/// <summary>Input recording commands: record_input, replay_input.
/// Records InputEvent sequences during Play Mode for later replay.
/// Runs on Godot main thread.</summary>
public static class RecordCommands
{
    private static bool _recording;
    private static readonly List<string> _events = new();

    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "record_input" => RecordInput(id, json),
                "replay_input" => ReplayInput(id, json),
                _              => JsonHelper.Error(id, $"Unknown record cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    /// <summary>Add an event to the recording buffer (call from plugin _Input hook).</summary>
    public static void CaptureEvent(InputEvent ev)
    {
        if (_recording)
            _events.Add(ev.AsText());
    }

    private static string RecordInput(string id, string json)
    {
        var action = JsonHelper.ExtractString(json, "action");
        if (string.IsNullOrEmpty(action)) action = "start";
        return action switch
        {
            "start"  => StartRecording(id),
            "stop"   => StopRecording(id),
            "status" => StatusRecording(id),
            _        => JsonHelper.Error(id, $"Unknown action: {action}"),
        };
    }

    private static string StartRecording(string id)
    {
        _recording = true;
        _events.Clear();
        return JsonHelper.Ok(id, "recording started");
    }

    private static string StopRecording(string id)
    {
        _recording = false;
        var result = string.Join(",", _events);
        _events.Clear();
        return JsonHelper.Ok(id, result.Length > 0 ? result : "(no events recorded)");
    }

    private static string StatusRecording(string id)
    {
        return JsonHelper.Ok(id, $"recording: {_recording.ToString().ToLower()}");
    }

    private static string ReplayInput(string id, string json)
    {
        if (!EditorInterface.Singleton.IsPlayingScene())
            return JsonHelper.Error(id, "not in play mode");

        var events = JsonHelper.ExtractString(json, "events");
        if (string.IsNullOrEmpty(events))
            return JsonHelper.Error(id, "events is required");

        var parts = events.Split(',', StringSplitOptions.RemoveEmptyEntries);
        int count = 0;
        foreach (var part in parts)
        {
            var trimmed = part.Trim();
            if (string.IsNullOrEmpty(trimmed)) continue;
            // Parse known action names and dispatch as InputEventAction
            var ev = new InputEventAction();
            ev.Action = trimmed;
            ev.Pressed = true;
            Input.ParseInputEvent(ev);
            count++;
        }
        return JsonHelper.Ok(id, $"replayed {count} events");
    }
}
