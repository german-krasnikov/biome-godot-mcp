using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using Godot;

/// <summary>Executes parsed Playtest DSL steps against the current Godot Editor scene.</summary>
public static class PlaytestExecutor
{
    public static string Execute(List<PlaytestStep> steps, bool abortOnFail, double timeoutSec)
    {
        var aliases  = new Dictionary<string, string>(StringComparer.Ordinal);
        var sb       = new StringBuilder();
        int passed   = 0, failed = 0;
        var deadline = DateTime.UtcNow.AddSeconds(timeoutSec);
        bool stopped = false;

        foreach (var step in steps)
        {
            if (stopped) break;
            if (DateTime.UtcNow >= deadline) { sb.Append("\nTIMEOUT"); break; }

            switch (step.Kind)
            {
                case StepKind.Val:
                    aliases[step.AliasName!] = step.AliasPath!;
                    break;

                case StepKind.Assert:
                    if (string.IsNullOrEmpty(step.AssertProp))
                    {
                        failed++;
                        sb.Append($"\nFAIL parse error: ASSERT requires |property");
                        if (abortOnFail) stopped = true;
                        break;
                    }
                    var (ok, msg) = RunAssert(step, aliases);
                    if (ok)
                    {
                        passed++;
                        sb.Append($"\nPASS {step.AssertPath}|{step.AssertProp}");
                    }
                    else
                    {
                        failed++;
                        sb.Append($"\nFAIL {msg}");
                        if (abortOnFail) stopped = true;
                    }
                    break;

                case StepKind.Wait:
                    WaitSeconds(step.WaitSeconds);
                    sb.Append($"\nWAIT {step.WaitSeconds}s");
                    break;

                case StepKind.Log:
                    GD.Print($"[Playtest] {step.LogMessage}");
                    sb.Append($"\nLOG {step.LogMessage}");
                    break;
            }
        }

        return $"{(failed == 0 ? "PASS" : "FAIL")} passed={passed} failed={failed}{sb}";
    }

    private static void WaitSeconds(double seconds)
    {
        var tree = Engine.GetMainLoop() as SceneTree;
        if (tree != null)
        {
            var timer = tree.CreateTimer(seconds);
            while (!timer.IsQueuedForDeletion() && timer.TimeLeft > 0)
                OS.DelayMsec(16);
        }
        else
        {
            OS.DelayMsec((int)(seconds * 1000));
        }
    }

    private static (bool ok, string message) RunAssert(PlaytestStep step, Dictionary<string, string> aliases)
    {
        var path = ExpandAlias(step.AssertPath!, aliases);
        var node = NodeHelper.FindByPath(path);
        if (node == null) return (false, $"node not found: {path}");

        var prop      = step.AssertProp!;
        string? comp  = null;
        if (prop.Contains(':'))
        {
            var parts = prop.Split(':', 2);
            prop = parts[0];
            comp = parts[1];
        }

        Variant rawVal;
        try { rawVal = node.Get(prop); }
        catch (Exception ex) { return (false, $"property error: {prop} on {path}: {ex.Message}"); }

        var actual = comp != null ? ExtractComponent(rawVal, comp) : FormatVariant(rawVal);

        if (string.IsNullOrEmpty(step.AssertOp))
        {
            var bval = rawVal.VariantType == Variant.Type.Bool
                ? rawVal.AsBool()
                : !string.IsNullOrEmpty(actual) && actual != "false" && actual != "0";
            return bval
                ? (true, "")
                : (false, $"{path}|{step.AssertProp} expected true, got {actual}");
        }

        return Compare(actual, step.AssertOp!, step.AssertValue!)
            ? (true, "")
            : (false, $"{path}|{step.AssertProp} {step.AssertOp} {step.AssertValue} (actual: {actual})");
    }

    private static string ExpandAlias(string path, Dictionary<string, string> aliases)
    {
        if (!path.StartsWith('$')) return path;
        return aliases.TryGetValue(path, out var v) ? v : path;
    }

    private static string FormatVariant(Variant v) => v.VariantType switch
    {
        Variant.Type.Bool  => v.AsBool() ? "true" : "false",
        Variant.Type.Int   => v.AsInt64().ToString(CultureInfo.InvariantCulture),
        Variant.Type.Float => v.AsDouble().ToString(CultureInfo.InvariantCulture),
        _                  => v.ToString() ?? "",
    };

    private static string ExtractComponent(Variant v, string c) => v.VariantType switch
    {
        Variant.Type.Vector2 => c switch
        {
            "x" => v.AsVector2().X.ToString(CultureInfo.InvariantCulture),
            "y" => v.AsVector2().Y.ToString(CultureInfo.InvariantCulture),
            _   => v.ToString() ?? "",
        },
        Variant.Type.Vector3 => c switch
        {
            "x"      => v.AsVector3().X.ToString(CultureInfo.InvariantCulture),
            "y"      => v.AsVector3().Y.ToString(CultureInfo.InvariantCulture),
            "z"      => v.AsVector3().Z.ToString(CultureInfo.InvariantCulture),
            "length" => v.AsVector3().Length().ToString(CultureInfo.InvariantCulture),
            _        => v.ToString() ?? "",
        },
        _ => v.ToString() ?? "",
    };

    private static bool Compare(string actual, string op, string expected)
    {
        if (double.TryParse(actual,   NumberStyles.Float, CultureInfo.InvariantCulture, out var a) &&
            double.TryParse(expected, NumberStyles.Float, CultureInfo.InvariantCulture, out var e))
        {
            return op switch
            {
                "==" => Math.Abs(a - e) < 1e-6,
                "!=" => Math.Abs(a - e) >= 1e-6,
                ">"  => a > e,
                "<"  => a < e,
                ">=" => a >= e,
                "<=" => a <= e,
                _    => false,
            };
        }
        return op switch
        {
            "==" => string.Equals(actual, expected, StringComparison.Ordinal),
            "!=" => !string.Equals(actual, expected, StringComparison.Ordinal),
            _    => false,
        };
    }
}
