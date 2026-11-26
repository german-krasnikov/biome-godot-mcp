using System;
using System.Text;
using Godot;

/// <summary>AnimationPlayer control: list clips, play, stop, pause, seek.</summary>
public static class AnimationCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "animation_player" => AnimationPlayer(id, json),
                _                  => JsonHelper.Error(id, $"Unknown animation cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string AnimationPlayer(string id, string json)
    {
        var path   = JsonHelper.ExtractString(json, "path");
        var action = JsonHelper.ExtractString(json, "action");
        var clip   = JsonHelper.ExtractString(json, "clip");
        var time   = (float)JsonHelper.ExtractDouble(json, "time");

        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        if (node is not AnimationPlayer player)
            return JsonHelper.Error(id, $"Node is not an AnimationPlayer: {path}");

        return action switch
        {
            "get"   => GetClips(id, player),
            "play"  => PlayClip(id, player, clip),
            "stop"  => StopPlayer(id, player),
            "pause" => PausePlayer(id, player),
            "seek"  => SeekPlayer(id, player, clip, time),
            _       => JsonHelper.Error(id, $"Unknown action: {action}"),
        };
    }

    private static string GetClips(string id, AnimationPlayer player)
    {
        var lib = player.GetAnimationLibraryList();
        var sb  = new StringBuilder();
        foreach (var libName in lib)
        {
            var library = player.GetAnimationLibrary(libName);
            foreach (var animName in library.GetAnimationList())
            {
                if (sb.Length > 0) sb.Append('\n');
                var fullName = libName.ToString().Length > 0
                    ? $"{libName}/{animName}"
                    : animName.ToString();
                sb.Append(fullName);
            }
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no animations)");
    }

    private static string PlayClip(string id, AnimationPlayer player, string clip)
    {
        if (string.IsNullOrEmpty(clip)) return JsonHelper.Error(id, "clip is required for play");
        player.Play(clip);
        return JsonHelper.Ok(id, $"playing: {clip}");
    }

    private static string StopPlayer(string id, AnimationPlayer player)
    {
        player.Stop();
        return JsonHelper.Ok(id, "stopped");
    }

    private static string PausePlayer(string id, AnimationPlayer player)
    {
        player.Pause();
        return JsonHelper.Ok(id, "paused");
    }

    private static string SeekPlayer(string id, AnimationPlayer player, string clip, float time)
    {
        if (!string.IsNullOrEmpty(clip)) player.Play(clip);
        player.Seek(time, true);
        return JsonHelper.Ok(id, $"seeked to {time}s");
    }
}
