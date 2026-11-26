using System;
using System.Text;
using Godot;

/// <summary>Audio bus management commands. Runs on Godot main thread.</summary>
public static class AudioCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "audio_bus" => AudioBus(id, json),
                _           => JsonHelper.Error(id, $"Unknown audio cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string AudioBus(string id, string json)
    {
        var action   = JsonHelper.ExtractString(json, "action");
        var busName  = JsonHelper.ExtractString(json, "bus");
        double volDb = JsonHelper.ExtractDouble(json, "volume_db", 0.0);
        if (string.IsNullOrEmpty(action)) action = "list";

        return action switch
        {
            "list"   => ListBuses(id),
            "get"    => GetBus(id, busName),
            "set"    => SetBusVolume(id, busName, (float)volDb),
            "mute"   => MuteBus(id, busName, true),
            "unmute" => MuteBus(id, busName, false),
            _        => JsonHelper.Error(id, $"Unknown action: {action}"),
        };
    }

    private static string ListBuses(string id)
    {
        var sb = new StringBuilder();
        int count = AudioServer.BusCount;
        for (int i = 0; i < count; i++)
        {
            var name = AudioServer.GetBusName(i);
            var vol  = AudioServer.GetBusVolumeDb(i);
            var muted = AudioServer.IsBusMute(i) ? " [muted]" : "";
            sb.AppendLine($"{name}: {vol:F1} dB{muted}");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString().TrimEnd() : "no buses");
    }

    private static string GetBus(string id, string busName)
    {
        int idx = AudioServer.GetBusIndex(busName);
        if (idx < 0) return JsonHelper.Error(id, $"Bus not found: {busName}");
        var vol   = AudioServer.GetBusVolumeDb(idx);
        var muted = AudioServer.IsBusMute(idx) ? "muted" : "active";
        return JsonHelper.Ok(id, $"{busName}: {vol:F1} dB, {muted}");
    }

    private static string SetBusVolume(string id, string busName, float volumeDb)
    {
        int idx = AudioServer.GetBusIndex(busName);
        if (idx < 0) return JsonHelper.Error(id, $"Bus not found: {busName}");
        AudioServer.SetBusVolumeDb(idx, volumeDb);
        return JsonHelper.Ok(id, $"set {busName} volume: {volumeDb:F1} dB");
    }

    private static string MuteBus(string id, string busName, bool mute)
    {
        int idx = AudioServer.GetBusIndex(busName);
        if (idx < 0) return JsonHelper.Error(id, $"Bus not found: {busName}");
        AudioServer.SetBusMute(idx, mute);
        return JsonHelper.Ok(id, $"{busName}: {(mute ? "muted" : "unmuted")}");
    }
}
