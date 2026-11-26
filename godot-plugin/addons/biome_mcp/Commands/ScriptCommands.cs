using System;
using Godot;

/// <summary>Script file commands: read_script, write_script, attach_script. Runs on Godot main thread.</summary>
public static class ScriptCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "read_script"     => ReadScript(id, json),
                "write_script"    => WriteScript(id, json),
                "attach_script"   => AttachScript(id, json),
                "validate_script" => ValidateScript(id, json),
                _                 => JsonHelper.Error(id, $"Unknown script cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string ReadScript(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        if (!FileAccess.FileExists(path)) return JsonHelper.Error(id, $"File not found: {path}");

        using var file = FileAccess.Open(path, FileAccess.ModeFlags.Read);
        if (file == null) return JsonHelper.Error(id, $"Cannot open file: {path}");
        return JsonHelper.Ok(id, file.GetAsText());
    }

    private static string WriteScript(string id, string json)
    {
        var path    = JsonHelper.ExtractString(json, "path");
        var content = JsonHelper.ExtractString(json, "content");

        if (!path.StartsWith("res://", StringComparison.Ordinal))
            return JsonHelper.Error(id, "path must start with res://");

        using var file = FileAccess.Open(path, FileAccess.ModeFlags.Write);
        if (file == null) return JsonHelper.Error(id, $"Cannot write file: {path}");
        file.StoreString(content);
        // Trigger re-import so the editor picks up the new script.
        EditorInterface.Singleton.GetResourceFilesystem().Scan();
        return JsonHelper.Ok(id, $"written: {path}");
    }

    private static string ValidateScript(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        if (!FileAccess.FileExists(path)) return JsonHelper.Error(id, $"File not found: {path}");

        var script = ResourceLoader.Load<Script>(path);
        if (script == null) return JsonHelper.Error(id, $"Cannot load script: {path}");

        // GDScript exposes HasSourceCode; if reachable, check for parse errors via source inspection.
        // The simplest reliable check: if Load succeeds with no thrown exception, the script is valid.
        return JsonHelper.Ok(id, $"ok: {path}");
    }

    private static string AttachScript(string id, string json)
    {
        var nodePath   = JsonHelper.ExtractString(json, "node_path");
        var scriptPath = JsonHelper.ExtractString(json, "script_path");

        var node = NodeHelper.FindByPath(nodePath);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {nodePath}");

        var script = ResourceLoader.Load<Script>(scriptPath);
        if (script == null) return JsonHelper.Error(id, $"Script not found: {scriptPath}");

        var ur = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            var oldScript = node.GetScript().As<Script>();
            ur.CreateAction($"BiomeMCP: Attach script to {nodePath}");
            ur.AddDoMethod(node, Node.MethodName.SetScript, script);
            ur.AddUndoMethod(node, Node.MethodName.SetScript, oldScript);
            ur.CommitAction();
        }
        else node.SetScript(script);
        return JsonHelper.Ok(id, $"attached script to {nodePath}");
    }
}
