/// <summary>Handles the run_playtest command: parses and executes a Playtest DSL script.</summary>
public static class PlaytestCommands
{
    public static string Handle(string json)
    {
        var id     = JsonHelper.ExtractString(json, "id");
        var script = JsonHelper.ExtractString(json, "script");

        if (string.IsNullOrEmpty(script))
            return JsonHelper.Error(id, "script is required");

        var timeout     = JsonHelper.ExtractDouble(json, "timeout", 30.0);
        var abortOnFail = json.Contains("\"abort_on_fail\":true", System.StringComparison.Ordinal);

        var parsed = PlaytestParser.Parse(script);
        if (!parsed.Ok) return JsonHelper.Error(id, parsed.Error!);

        var result = PlaytestExecutor.Execute(parsed.Steps, abortOnFail, timeout);
        return JsonHelper.Ok(id, result);
    }
}
