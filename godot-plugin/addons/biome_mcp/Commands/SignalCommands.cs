using System.Text;
using Godot;
using Godot.Collections;

/// <summary>Signal listing, wiring, and connection inspection commands.</summary>
public static class SignalCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "list_signals"           => ListSignals(id, json),
                "wire_signal"            => WireSignal(id, json),
                "disconnect_signal"      => DisconnectSignal(id, json),
                "get_signal_connections" => GetSignalConnections(id, json),
                _                        => JsonHelper.Error(id, $"Unknown signal cmd: {cmd}"),
            };
        }
        catch (System.Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string ListSignals(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var sb = new StringBuilder();
        foreach (Dictionary sig in node.GetSignalList())
        {
            var name = sig["name"].AsString();
            var args = sig.ContainsKey("args") ? sig["args"].AsGodotArray() : new Array();
            var argStr = new StringBuilder();
            foreach (Dictionary arg in args)
            {
                if (argStr.Length > 0) argStr.Append(", ");
                argStr.Append(arg.ContainsKey("name") ? arg["name"].AsString() : "?");
            }
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"{name}({argStr})");
        }
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString() : "(no signals)");
    }

    private static string WireSignal(string id, string json)
    {
        var path         = JsonHelper.ExtractString(json, "path");
        var signalName   = JsonHelper.ExtractString(json, "signal");
        var targetPath   = JsonHelper.ExtractString(json, "target_path");
        var targetMethod = JsonHelper.ExtractString(json, "target_method");

        if (string.IsNullOrEmpty(signalName)) return JsonHelper.Error(id, "signal is required");
        if (string.IsNullOrEmpty(targetMethod)) return JsonHelper.Error(id, "target_method is required");

        var source = NodeHelper.FindByPath(path);
        if (source == null) return JsonHelper.Error(id, $"Node not found: {path}");
        var target = NodeHelper.FindByPath(targetPath);
        if (target == null) return JsonHelper.Error(id, $"Target not found: {targetPath}");

        var callable = new Callable(target, targetMethod);
        if (source.IsConnected(signalName, callable))
            return JsonHelper.Error(id, $"already connected: {signalName} → {targetPath}::{targetMethod}");

        var ur = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Wire {signalName}");
            ur.AddDoMethod(source, Node.MethodName.Connect, signalName, callable);
            ur.AddUndoMethod(source, Node.MethodName.Disconnect, signalName, callable);
            ur.CommitAction();
        }
        else
        {
            source.Connect(signalName, callable);
        }
        return JsonHelper.Ok(id, $"connected: {signalName} → {targetPath}::{targetMethod}");
    }

    private static string DisconnectSignal(string id, string json)
    {
        var path         = JsonHelper.ExtractString(json, "path");
        var signalName   = JsonHelper.ExtractString(json, "signal_name");
        var targetPath   = JsonHelper.ExtractString(json, "target_path");
        var targetMethod = JsonHelper.ExtractString(json, "target_method");

        if (string.IsNullOrEmpty(signalName)) return JsonHelper.Error(id, "signal_name is required");
        if (string.IsNullOrEmpty(targetMethod)) return JsonHelper.Error(id, "target_method is required");

        var source = NodeHelper.FindByPath(path);
        if (source == null) return JsonHelper.Error(id, $"Node not found: {path}");
        var target = NodeHelper.FindByPath(targetPath);
        if (target == null) return JsonHelper.Error(id, $"Target not found: {targetPath}");

        var callable = new Callable(target, targetMethod);
        if (!source.IsConnected(signalName, callable))
            return JsonHelper.Error(id, $"not connected: {signalName} → {targetPath}::{targetMethod}");

        var ur = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            ur.CreateAction($"BiomeMCP: Disconnect {signalName}");
            ur.AddDoMethod(source, Node.MethodName.Disconnect, signalName, callable);
            ur.AddUndoMethod(source, Node.MethodName.Connect, signalName, callable);
            ur.CommitAction();
        }
        else
        {
            source.Disconnect(signalName, callable);
        }
        return JsonHelper.Ok(id, $"disconnected: {signalName} → {targetPath}::{targetMethod}");
    }

    private static string GetSignalConnections(string id, string json)
    {
        var path       = JsonHelper.ExtractString(json, "path");
        var signalName = JsonHelper.ExtractString(json, "signal");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");

        var connections = node.GetSignalConnectionList(signalName);
        if (connections.Count == 0) return JsonHelper.Ok(id, "(no connections)");

        var sb = new StringBuilder();
        foreach (Dictionary conn in connections)
        {
            if (sb.Length > 0) sb.Append('\n');
            var callable = conn.ContainsKey("callable") ? conn["callable"].AsCallable() : default;
            var target   = callable.Target;
            var targetNode = GodotObject.IsInstanceValid(target) ? target as Node : null;
            var objPath  = targetNode != null ? NodeHelper.GetScenePath(targetNode) : "?";
            var method   = callable.Method.ToString();
            sb.Append($"{objPath}::{method}");
        }
        return JsonHelper.Ok(id, sb.ToString());
    }
}
