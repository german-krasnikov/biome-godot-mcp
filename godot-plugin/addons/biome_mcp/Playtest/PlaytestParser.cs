using System;
using System.Collections.Generic;
using System.Globalization;

public enum StepKind { Val, Assert, Wait, Log }

/// <summary>One parsed step from a Playtest DSL script.</summary>
public class PlaytestStep
{
    public StepKind Kind;
    // Val
    public string? AliasName;
    public string? AliasPath;
    // Assert
    public string? AssertPath;
    public string? AssertProp;   // may contain "prop:component"
    public string? AssertOp;     // ==, !=, >, <, >=, <=, or "" for bool
    public string? AssertValue;
    // Wait
    public double WaitSeconds;
    // Log
    public string? LogMessage;
}

/// <summary>Result of parsing a Playtest DSL script.</summary>
public class ParseResult
{
    public List<PlaytestStep> Steps = new();
    public string? Error;
    public bool Ok => Error == null;
}

/// <summary>Parses Playtest DSL text into a list of executable steps.</summary>
public static class PlaytestParser
{
    private static readonly string[] Operators = { ">=", "<=", "!=", "==", ">", "<" };

    public static ParseResult Parse(string script)
    {
        var result = new ParseResult();
        foreach (var raw in script.Split('\n'))
        {
            var line = raw.Trim();
            if (string.IsNullOrEmpty(line) || line.StartsWith('#')) continue;

            if (line.StartsWith("VAL ", StringComparison.Ordinal))
                ParseVal(line, result);
            else if (line.StartsWith("ASSERT ", StringComparison.Ordinal))
                ParseAssert(line, result);
            else if (line.StartsWith("WAIT ", StringComparison.Ordinal))
                ParseWait(line, result);
            else if (line.StartsWith("LOG ", StringComparison.Ordinal))
                result.Steps.Add(new PlaytestStep { Kind = StepKind.Log, LogMessage = line.Substring(4).Trim() });
            else
            {
                result.Error = $"Unknown statement: {line}";
                return result;
            }
        }
        return result;
    }

    private static void ParseVal(string line, ParseResult result)
    {
        // VAL $name /path
        var parts = line.Substring(4).Trim().Split(' ', 2);
        if (parts.Length < 2 || !parts[0].StartsWith('$'))
        {
            result.Error = $"Invalid VAL: {line}"; return;
        }
        result.Steps.Add(new PlaytestStep
        {
            Kind = StepKind.Val,
            AliasName = parts[0],
            AliasPath = parts[1].Trim(),
        });
    }

    private static void ParseAssert(string line, ParseResult result)
    {
        // ASSERT /path|prop [op value]
        var body = line.Substring(7).Trim();
        foreach (var op in Operators)
        {
            int idx = body.IndexOf(op, StringComparison.Ordinal);
            if (idx < 0) continue;
            var (path, prop) = SplitPathProp(body.Substring(0, idx).Trim());
            result.Steps.Add(new PlaytestStep
            {
                Kind = StepKind.Assert,
                AssertPath = path,
                AssertProp = prop,
                AssertOp = op,
                AssertValue = body.Substring(idx + op.Length).Trim(),
            });
            return;
        }
        // Bool assertion — no operator
        var (bpath, bprop) = SplitPathProp(body);
        result.Steps.Add(new PlaytestStep
        {
            Kind = StepKind.Assert,
            AssertPath = bpath,
            AssertProp = bprop,
            AssertOp = "",
            AssertValue = "",
        });
    }

    private static void ParseWait(string line, ParseResult result)
    {
        var part = line.Substring(5).Trim();
        if (!double.TryParse(part, NumberStyles.Float, CultureInfo.InvariantCulture, out var sec))
        {
            result.Error = $"Invalid WAIT: {line}"; return;
        }
        result.Steps.Add(new PlaytestStep { Kind = StepKind.Wait, WaitSeconds = sec });
    }

    private static (string path, string prop) SplitPathProp(string s)
    {
        int idx = s.IndexOf('|');
        return idx < 0 ? (s, "") : (s.Substring(0, idx), s.Substring(idx + 1));
    }
}
