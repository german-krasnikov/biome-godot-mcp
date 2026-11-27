using System;
using System.Text;
using Godot;

/// <summary>AnimationPlayer timeline editing: list/add tracks and get/set keyframes.</summary>
public static class TimelineCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "list_timeline_tracks" => ListTimelineTracks(id, json),
                "add_timeline_track"   => AddTimelineTrack(id, json),
                "set_timeline_key"     => SetTimelineKey(id, json),
                "get_timeline_keys"    => GetTimelineKeys(id, json),
                "play_timeline"        => PlayTimeline(id, json),
                "stop_timeline"        => StopTimeline(id, json),
                _                      => JsonHelper.Error(id, $"Unknown timeline cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    // ── helpers ──────────────────────────────────────────────────────────────

    private static (AnimationPlayer? player, Animation? anim, string? err) GetPlayerAndAnim(
        string id, string json)
    {
        var path      = JsonHelper.ExtractString(json, "path");
        var animName  = JsonHelper.ExtractString(json, "animation");
        var node      = NodeHelper.FindByPath(path);
        if (node == null)
            return (null, null, JsonHelper.Error(id, $"Node not found: {path}"));
        if (node is not AnimationPlayer player)
            return (null, null, JsonHelper.Error(id, $"Not an AnimationPlayer: {path}"));
        if (string.IsNullOrEmpty(animName))
            return (null, null, JsonHelper.Error(id, "animation is required"));
        var anim = player.GetAnimation(animName);
        if (anim == null)
            return (null, null, JsonHelper.Error(id, $"Animation not found: {animName}"));
        return (player, anim, null);
    }

    private static void SaveIfExternal(Animation anim)
    {
        var rp = anim.ResourcePath;
        if (!string.IsNullOrEmpty(rp) && !rp.Contains("::"))
            ResourceSaver.Save(anim, rp);
    }

    // ── commands ─────────────────────────────────────────────────────────────

    private static string ListTimelineTracks(string id, string json)
    {
        var (_, anim, err) = GetPlayerAndAnim(id, json);
        if (err != null) return err;

        var sb = new StringBuilder();
        for (int i = 0; i < anim!.GetTrackCount(); i++)
        {
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"track {i}: type={anim.TrackGetType(i)} path={anim.TrackGetPath(i)}");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no tracks)");
    }

    private static string AddTimelineTrack(string id, string json)
    {
        var (_, anim, err) = GetPlayerAndAnim(id, json);
        if (err != null) return err;

        var type   = JsonHelper.ExtractString(json, "type");
        var target = JsonHelper.ExtractString(json, "target");

        var trackType = type.ToLowerInvariant() switch
        {
            "method"    => Animation.TrackType.Method,
            "bezier"    => Animation.TrackType.Bezier,
            "audio"     => Animation.TrackType.Audio,
            "animation" => Animation.TrackType.Animation,
            _           => Animation.TrackType.Value,
        };

        var idx = anim!.AddTrack(trackType);
        if (!string.IsNullOrEmpty(target))
            anim.TrackSetPath(idx, target);
        SaveIfExternal(anim);
        return JsonHelper.Ok(id, $"track: {idx}");
    }

    private static string SetTimelineKey(string id, string json)
    {
        var (_, anim, err) = GetPlayerAndAnim(id, json);
        if (err != null) return err;

        var track = JsonHelper.ExtractInt(json, "track", 0);
        var time  = JsonHelper.ExtractDouble(json, "time", 0.0);
        var value = JsonHelper.ExtractString(json, "value");

        anim!.TrackInsertKey(track, time, Variant.From(value));
        SaveIfExternal(anim);
        return JsonHelper.Ok(id, $"key set at t={time}");
    }

    private static string GetTimelineKeys(string id, string json)
    {
        var (_, anim, err) = GetPlayerAndAnim(id, json);
        if (err != null) return err;

        var track = JsonHelper.ExtractInt(json, "track", 0);
        var count = anim!.TrackGetKeyCount(track);
        var sb    = new StringBuilder();
        for (int i = 0; i < count; i++)
        {
            var t = anim.TrackGetKeyTime(track, i);
            var v = anim.TrackGetKeyValue(track, i);
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"t={t}: {v}");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no keys)");
    }

    private static string PlayTimeline(string id, string json)
    {
        var path      = JsonHelper.ExtractString(json, "path");
        var animation = JsonHelper.ExtractString(json, "animation");
        var fromTime  = (float)JsonHelper.ExtractDouble(json, "from_time", 0.0);

        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        if (node is not AnimationPlayer player) return JsonHelper.Error(id, $"Not an AnimationPlayer: {path}");
        if (string.IsNullOrEmpty(animation)) return JsonHelper.Error(id, "animation is required");

        player.Play(animation);
        if (fromTime > 0f) player.Seek(fromTime, false);
        return JsonHelper.Ok(id, $"playing: {animation} from t={fromTime}");
    }

    private static string StopTimeline(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        if (node is not AnimationPlayer player) return JsonHelper.Error(id, $"Not an AnimationPlayer: {path}");
        player.Stop();
        return JsonHelper.Ok(id, "stopped");
    }
}
