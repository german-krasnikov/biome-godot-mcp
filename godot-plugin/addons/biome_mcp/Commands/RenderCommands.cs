using System;
using System.Text;
using Godot;

/// <summary>Render visibility and debug draw commands. Runs on Godot main thread.</summary>
public static class RenderCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "render_probe" => RenderProbe(id, json),
                "debug_draw"   => DebugDraw(id, json),
                _              => JsonHelper.Error(id, $"Unknown render cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string RenderProbe(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var sb = new StringBuilder();
        var current = node;
        int depth = 0;
        while (current != null)
        {
            var prefix = depth == 0 ? path : NodeHelper.GetScenePath(current);
            if (current is Node3D n3d)
            {
                sb.AppendLine($"{prefix}: visible={n3d.Visible}, global_visible={n3d.IsVisibleInTree()}");
            }
            else if (current is CanvasItem ci)
            {
                sb.AppendLine($"{prefix}: visible={ci.Visible}, global_visible={ci.IsVisibleInTree()}");
            }
            else
            {
                sb.AppendLine($"{prefix}: [{current.GetClass()}] no visibility property");
                break;
            }
            current = current.GetParent();
            depth++;
            if (depth > 20) break;
        }
        return JsonHelper.Ok(id, sb.ToString().TrimEnd());
    }

    private static string DebugDraw(string id, string json)
    {
        var mode = JsonHelper.ExtractString(json, "mode");
        var viewport = EditorInterface.Singleton.GetEditorViewport3D();
        if (viewport == null)
            return JsonHelper.Error(id, "No 3D viewport available");

        Viewport.DebugDrawEnum drawMode = mode switch
        {
            "wireframe" => Viewport.DebugDrawEnum.Wireframe,
            "unshaded"  => Viewport.DebugDrawEnum.Unshaded,
            "overdraw"  => Viewport.DebugDrawEnum.Overdraw,
            ""          => Viewport.DebugDrawEnum.Disabled,
            _           => Viewport.DebugDrawEnum.Disabled,
        };
        viewport.DebugDraw = drawMode;
        return JsonHelper.Ok(id, $"debug_draw: {(string.IsNullOrEmpty(mode) ? "normal" : mode)}");
    }
}
