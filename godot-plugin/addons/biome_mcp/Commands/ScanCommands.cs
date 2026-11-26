using System;
using System.Text;
using Godot;

/// <summary>Scene audit commands: scan for issues. Runs on Godot main thread.</summary>
public static class ScanCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "scan_scene" => ScanScene(id),
                _            => JsonHelper.Error(id, $"Unknown scan cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string ScanScene(string id)
    {
        var root = EditorInterface.Singleton.GetEditedSceneRoot();
        if (root == null) return JsonHelper.Error(id, "No scene open");

        var sb = new StringBuilder();
        int issues = 0;
        ScanNode(root, root, sb, ref issues);
        return JsonHelper.Ok(id, issues == 0 ? "scene_ok: no issues found" : sb.ToString().TrimEnd());
    }

    private static void ScanNode(Node node, Node root, StringBuilder sb, ref int issues)
    {
        var path = NodeHelper.GetScenePath(node);

        // Check for missing script attachment (node has script slot but no script loaded)
        if (node.GetScript().AsGodotObject() is Script script)
        {
            if (!ResourceLoader.Exists(script.ResourcePath))
            {
                sb.AppendLine($"missing_script: {path} -> {script.ResourcePath}");
                issues++;
            }
        }

        // Check for orphan (not owned by root)
        if (node != root && node.Owner == null)
        {
            sb.AppendLine($"orphan: {path}");
            issues++;
        }

        // Naming convention: flag empty names
        if (string.IsNullOrWhiteSpace(node.Name.ToString()))
        {
            sb.AppendLine($"unnamed: {path}");
            issues++;
        }

        foreach (Node child in node.GetChildren())
            ScanNode(child, root, sb, ref issues);
    }
}
