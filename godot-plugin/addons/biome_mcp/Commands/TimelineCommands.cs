using System;
using System.Linq;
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

        Animation.TrackType? trackType = type.ToLowerInvariant() switch
        {
            "value"     => Animation.TrackType.Value,
            "method"    => Animation.TrackType.Method,
            "bezier"    => Animation.TrackType.Bezier,
            "audio"     => Animation.TrackType.Audio,
            "animation" => Animation.TrackType.Animation,
            _           => null,
        };
        if (trackType == null)
            return JsonHelper.Error(id, $"Unknown track type: {type}. Use value, bezier, method, audio or animation");

        var idx = anim!.AddTrack(trackType.Value);
        if (!string.IsNullOrEmpty(target))
            anim.TrackSetPath(idx, target);
        SaveIfExternal(anim);
        return JsonHelper.Ok(id, $"track: {idx}");
    }

    private static string SetTimelineKey(string id, string json)
    {
        var (player, anim, err) = GetPlayerAndAnim(id, json);
        if (err != null) return err;

        var track = JsonHelper.ExtractInt(json, "track", 0);
        var time  = JsonHelper.ExtractDouble(json, "time", 0.0);
        var text  = JsonHelper.ExtractString(json, "value");
        if (track < 0 || track >= anim!.GetTrackCount()) return JsonHelper.Error(id, $"No track {track}");

        var value = ParseKey(player!, anim, track, text);
        var key = anim.TrackGetType(track) == Animation.TrackType.Bezier
            ? anim.BezierTrackInsertKey(track, time, value.AsSingle())
            : anim.TrackInsertKey(track, time, value);
        if (key < 0) return JsonHelper.Error(id, $"Godot refused the key on track {track}");
        SaveIfExternal(anim);
        return JsonHelper.Ok(id, FormattableString.Invariant($"key set at t={time}"));
    }

    /// <summary>Convert the text to the type of the property that the track animates.</summary>
    private static Variant ParseKey(AnimationPlayer player, Animation anim, int track, string text)
    {
        var type = anim.TrackGetType(track);
        // A playback track takes the name of an animation.
        if (type == Animation.TrackType.Animation) return text;
        if (type is not (Animation.TrackType.Value or Animation.TrackType.Bezier))
            throw new ArgumentException($"Track {track} has the type {type}. Only value, bezier and animation tracks take a key here");

        var path  = anim.TrackGetPath(track);
        var count = path.GetSubNameCount();
        GodotObject? owner = player.GetNodeOrNull(player.RootNode)?.GetNodeOrNull(new NodePath(path.GetConcatenatedNames()));
        if (owner == null || count == 0)
            throw new ArgumentException($"Track {track} has no node and property to animate: '{path}'");

        // In Sprite:material:blend_mode the last name belongs to the material.
        var index = 0;
        while (index < count - 1 && owner.Get(path.GetSubName(index)) is { VariantType: Variant.Type.Object } next
               && next.AsGodotObject() is { } nested)
        {
            owner = nested;
            index++;
        }
        Variant value;
        if (index == count - 1) value = PropertyValue.Parse(owner, path.GetSubName(index), text);
        else
        {
            // A part of a value, as in Sprite:position:x
            var part = string.Join(':', Enumerable.Range(index, count - index).Select(i => path.GetSubName(i)));
            var partType = owner.GetIndexed(part).VariantType;
            if (partType == Variant.Type.Nil) throw new ArgumentException($"{owner.GetClass()} has no property '{part}'");
            value = PropertyValue.ParseAs(partType, part, text);
        }
        if (type == Animation.TrackType.Bezier && value.VariantType is not (Variant.Type.Float or Variant.Type.Int))
            throw new ArgumentException($"Track {track} is a bezier track and takes one number. Its target must be a number too, such as Sprite:position:x");
        return value;
    }

    private static string GetTimelineKeys(string id, string json)
    {
        var (_, anim, err) = GetPlayerAndAnim(id, json);
        if (err != null) return err;

        var track = JsonHelper.ExtractInt(json, "track", 0);
        if (track < 0 || track >= anim!.GetTrackCount()) return JsonHelper.Error(id, $"No track {track}");
        var count = anim.TrackGetKeyCount(track);
        var sb    = new StringBuilder();
        for (int i = 0; i < count; i++)
        {
            var t = anim.TrackGetKeyTime(track, i);
            var v = anim.TrackGetKeyValue(track, i);
            if (sb.Length > 0) sb.Append('\n');
            sb.Append(FormattableString.Invariant($"t={t}: {PropertyValue.Format(v)}"));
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
        if (!player.HasAnimation(animation)) return JsonHelper.Error(id, $"Animation not found: {animation}");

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
