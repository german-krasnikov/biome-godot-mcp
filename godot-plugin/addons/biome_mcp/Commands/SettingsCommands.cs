using System;
using Godot;

/// <summary>ProjectSettings commands: get_project_setting, set_project_setting.</summary>
public static class SettingsCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "get_project_setting" => GetProjectSetting(id, json),
                "set_project_setting" => SetProjectSetting(id, json),
                _                     => JsonHelper.Error(id, $"Unknown settings cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string GetProjectSetting(string id, string json)
    {
        var key = JsonHelper.ExtractString(json, "key");
        if (!ProjectSettings.HasSetting(key))
            return JsonHelper.Error(id, $"Setting not found: {key}");
        var value = ProjectSettings.GetSetting(key);
        return JsonHelper.Ok(id, value.ToString() ?? "null");
    }

    private static string SetProjectSetting(string id, string json)
    {
        var key   = JsonHelper.ExtractString(json, "key");
        var value = JsonHelper.ExtractString(json, "value");
        ProjectSettings.SetSetting(key, Variant.From(value));
        ProjectSettings.Save();
        return JsonHelper.Ok(id, $"set: {key} = {value}");
    }
}
