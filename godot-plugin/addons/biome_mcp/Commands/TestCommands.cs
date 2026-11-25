using System;
using System.Collections.Generic;
using Godot;

/// <summary>Runs GUT tests via OS.Execute and stores results by run_id.</summary>
public static class TestCommands
{
    private static readonly Dictionary<string, string> _results = new();

    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");

        return cmd switch
        {
            "run_tests"      => RunTests(id, json),
            "get_test_run"   => GetTestRun(id, json),
            "run_tests_wait" => RunTestsWait(id, json),
            _                => JsonHelper.Error(id, $"Unknown test cmd: {cmd}"),
        };
    }

    private static string RunTests(string id, string json)
    {
        var filter = JsonHelper.ExtractString(json, "filter");
        var path   = JsonHelper.ExtractString(json, "path");
        var runId  = Guid.NewGuid().ToString("N").Substring(0, 8);

        _results[runId] = ExecuteGut(filter, path);
        return JsonHelper.Ok(id, runId);
    }

    private static string GetTestRun(string id, string json)
    {
        var runId = JsonHelper.ExtractString(json, "run_id");
        if (!_results.TryGetValue(runId, out var result))
            return JsonHelper.Error(id, $"run_id not found: {runId}");
        return JsonHelper.Ok(id, result);
    }

    private static string RunTestsWait(string id, string json)
    {
        var filter = JsonHelper.ExtractString(json, "filter");
        var path   = JsonHelper.ExtractString(json, "path");
        return JsonHelper.Ok(id, ExecuteGut(filter, path));
    }

    private static string ExecuteGut(string filter, string path)
    {
        var testDir  = string.IsNullOrEmpty(path) ? "res://tests/" : path;
        var args     = BuildArgs(testDir, filter);
        var output   = new Godot.Collections.Array();

        OS.Execute(OS.GetExecutablePath(), args, output, true);

        return string.Join("\n", output);
    }

    private static string[] BuildArgs(string testDir, string filter)
    {
        var args = new System.Collections.Generic.List<string>
        {
            "--headless",
            "-s", "addons/gut/gut_cmdln.gd",
            $"-gdir={testDir}",
            "-gexit",
            "-glog=1",
        };
        if (!string.IsNullOrEmpty(filter))
            args.Add($"-gtest={filter}");
        return args.ToArray();
    }
}
