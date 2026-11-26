using System;
using Godot;

/// <summary>Viewport screenshot commands: editor viewport and game viewport.
/// Runs on Godot main thread.</summary>
public static class ScreenshotCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "screenshot"      => CaptureEditorViewport(id),
                "screenshot_game" => CaptureGameViewport(id),
                _                 => CaptureEditorViewport(id), // backward compat
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string CaptureEditorViewport(string id)
    {
        var viewport = EditorInterface.Singleton.GetEditorViewport3D();
        var image    = viewport.GetTexture().GetImage();
        if (image == null) return JsonHelper.Error(id, "Viewport image is null");
        return JsonHelper.Ok(id, Convert.ToBase64String(image.SavePngToBuffer()));
    }

    private static string CaptureGameViewport(string id)
    {
        if (!EditorInterface.Singleton.IsPlayingScene())
            return JsonHelper.Error(id, "not in play mode");
        // The game SubViewport is the base viewport of the running scene
        var viewport = (SubViewport)EditorInterface.Singleton.GetEditorMainScreen()
            .FindChild("*", true, false);
        if (viewport == null)
        {
            // Fallback: use the base viewport from the scene tree
            var root = EditorInterface.Singleton.GetEditedSceneRoot();
            if (root == null) return JsonHelper.Error(id, "No scene root in play mode");
            viewport = root.GetViewport() as SubViewport;
        }
        if (viewport == null) return JsonHelper.Error(id, "Game SubViewport not found");
        var image = viewport.GetTexture().GetImage();
        if (image == null) return JsonHelper.Error(id, "Game viewport image is null");
        return JsonHelper.Ok(id, Convert.ToBase64String(image.SavePngToBuffer()));
    }
}
