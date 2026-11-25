using System;
using Godot;

/// <summary>Viewport screenshot command. 3D viewport only (GetEditorViewport3D).
/// Runs on Godot main thread.</summary>
public static class ScreenshotCommands
{
    public static string Handle(string json)
    {
        var id = JsonHelper.ExtractString(json, "id");
        try
        {
            // GetEditorViewport3D() → SubViewport → texture → image → PNG bytes
            var viewport = EditorInterface.Singleton.GetEditorViewport3D();
            var image    = viewport.GetTexture().GetImage();
            if (image == null) return JsonHelper.Error(id, "Viewport image is null");
            var pngBytes = image.SavePngToBuffer();
            return JsonHelper.Ok(id, Convert.ToBase64String(pngBytes));
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }
}
