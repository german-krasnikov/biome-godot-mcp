using Godot;

/// <summary>Editor meta-commands: project_path, etc. Runs on Godot main thread.</summary>
public static class EditorCommand
{
    public static string Handle(string json)
    {
        var id     = JsonHelper.ExtractString(json, "id");
        var action = JsonHelper.ExtractString(json, "action");

        return action switch
        {
            "project_path" => GetProjectPath(id),
            _              => JsonHelper.Error(id, $"Unknown editor action: {action}"),
        };
    }

    private static string GetProjectPath(string id)
    {
        var path = ProjectSettings.GlobalizePath("res://").TrimEnd('/');
        return JsonHelper.Ok(id, path);
    }
}
