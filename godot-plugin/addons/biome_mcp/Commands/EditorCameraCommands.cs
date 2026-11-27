using System;
using System.Globalization;
using Godot;

/// <summary>Editor viewport camera control — position, look-at, zoom for self-verification.</summary>
public static class EditorCameraCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "editor_camera"     => MoveCamera(id, json),
                "editor_camera_get" => GetCamera(id),
                _                   => JsonHelper.Error(id, $"Unknown camera cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string MoveCamera(string id, string json)
    {
        var cam = FindEditorCamera();
        if (cam == null) return JsonHelper.Error(id, "Editor camera not found");

        var pos    = JsonHelper.ExtractString(json, "position");
        var lookAt = JsonHelper.ExtractString(json, "look_at");

        if (!string.IsNullOrEmpty(pos))
            cam.GlobalPosition = ParseVec3(pos);

        if (!string.IsNullOrEmpty(lookAt))
            cam.LookAt(ParseVec3(lookAt));

        return JsonHelper.Ok(id, FormatCamera(cam));
    }

    private static string GetCamera(string id)
    {
        var cam = FindEditorCamera();
        if (cam == null) return JsonHelper.Error(id, "Editor camera not found");
        return JsonHelper.Ok(id, FormatCamera(cam));
    }

    private static Camera3D FindEditorCamera()
    {
        var vp = EditorInterface.Singleton.GetEditorViewport3D();
        if (vp == null) return null;
        foreach (var child in vp.GetChildren())
            if (child is Camera3D cam) return cam;
        return vp.GetCamera3D();
    }

    private static string FormatCamera(Camera3D cam)
    {
        var p = cam.GlobalPosition;
        var r = cam.GlobalRotationDegrees;
        return $"pos: {F(p.X)},{F(p.Y)},{F(p.Z)}\nrot: {F(r.X)},{F(r.Y)},{F(r.Z)}";
    }

    private static Vector3 ParseVec3(string s)
    {
        var parts = s.Split(',');
        if (parts.Length >= 3 &&
            float.TryParse(parts[0].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var x) &&
            float.TryParse(parts[1].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var y) &&
            float.TryParse(parts[2].Trim(), NumberStyles.Float, CultureInfo.InvariantCulture, out var z))
            return new Vector3(x, y, z);
        return Vector3.Zero;
    }

    private static string F(float v) => v.ToString("F2", CultureInfo.InvariantCulture);
}
