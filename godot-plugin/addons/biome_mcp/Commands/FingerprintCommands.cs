using System;
using System.Security.Cryptography;
using System.Text;
using Godot;

/// <summary>Scene fingerprint: hash scene tree state for before/after comparison.</summary>
public static class FingerprintCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "fingerprint" => Fingerprint(id, json),
                _             => JsonHelper.Error(id, $"Unknown fingerprint cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string Fingerprint(string id, string json)
    {
        var depth = JsonHelper.ExtractInt(json, "depth", 5);
        var root  = EditorInterface.Singleton.GetEditedSceneRoot();
        if (root == null) return JsonHelper.Error(id, "No scene open");

        var sb = new StringBuilder();
        WalkNode(root, depth, 0, sb);

        var hash = ComputeSha1(sb.ToString());
        return JsonHelper.Ok(id, hash);
    }

    private static void WalkNode(Node node, int maxDepth, int depth, StringBuilder sb)
    {
        if (depth > maxDepth) return;
        sb.Append(new string(' ', depth * 2));
        sb.Append(node.Name).Append(':').Append(node.GetType().Name).Append('\n');
        foreach (Node child in node.GetChildren())
            WalkNode(child, maxDepth, depth + 1, sb);
    }

    private static string ComputeSha1(string input)
    {
        var bytes = SHA1.HashData(Encoding.UTF8.GetBytes(input));
        return Convert.ToHexString(bytes).ToLowerInvariant();
    }
}
