using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Text;
using Godot;

/// <summary>Runs GUT tests via Process and stores results by run_id.</summary>
public static class TestCommands
{
    private static readonly Dictionary<string, TestRun> _runs = new();

    private class TestRun
    {
        public Process? Proc;
        public StringBuilder Output = new();
        public bool Finished;
    }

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

        var run = StartGutProcess(filter, path);
        _runs[runId] = run;
        return JsonHelper.Ok(id, $"run_id={runId} state=running");
    }

    private static string GetTestRun(string id, string json)
    {
        var runId = JsonHelper.ExtractString(json, "run_id");
        if (!_runs.TryGetValue(runId, out var run))
            return JsonHelper.Error(id, $"run_id not found: {runId}");

        if (!run.Finished && run.Proc != null && run.Proc.HasExited)
        {
            run.Finished = true;
            run.Proc.Dispose();
            run.Proc = null;
        }

        var state = run.Finished ? "finished" : "running";
        return JsonHelper.Ok(id, $"state={state}\n{run.Output}");
    }

    private static string RunTestsWait(string id, string json)
    {
        var filter  = JsonHelper.ExtractString(json, "filter");
        var path    = JsonHelper.ExtractString(json, "path");
        var timeout = (int)JsonHelper.ExtractDouble(json, "timeout", 120);

        var run = StartGutProcess(filter, path);
        if (run.Proc != null)
        {
            run.Proc.WaitForExit(timeout * 1000);
            if (!run.Proc.HasExited) run.Proc.Kill();
            run.Finished = true;
            run.Proc.Dispose();
            run.Proc = null;
        }
        return JsonHelper.Ok(id, run.Output.ToString());
    }

    private static TestRun StartGutProcess(string filter, string path)
    {
        var testDir = string.IsNullOrEmpty(path) ? "res://tests/" : path;
        var exePath = OS.GetExecutablePath();
        var args    = BuildArgString(testDir, filter);

        var run = new TestRun();
        try
        {
            var psi = new ProcessStartInfo
            {
                FileName = exePath,
                Arguments = args,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                UseShellExecute = false,
                CreateNoWindow = true,
            };

            var proc = new Process { StartInfo = psi };
            proc.OutputDataReceived += (_, e) => { if (e.Data != null) run.Output.AppendLine(e.Data); };
            proc.ErrorDataReceived  += (_, e) => { if (e.Data != null) run.Output.AppendLine(e.Data); };
            proc.Start();
            proc.BeginOutputReadLine();
            proc.BeginErrorReadLine();
            run.Proc = proc;
        }
        catch (Exception ex)
        {
            run.Output.Append($"error: {ex.Message}");
            run.Finished = true;
        }
        return run;
    }

    private static string BuildArgString(string testDir, string filter)
    {
        var sb = new StringBuilder();
        sb.Append($"--headless -s addons/gut/gut_cmdln.gd -gdir={testDir} -gexit -glog=1");
        if (!string.IsNullOrEmpty(filter))
            sb.Append($" -gtest={filter}");
        return sb.ToString();
    }
}
