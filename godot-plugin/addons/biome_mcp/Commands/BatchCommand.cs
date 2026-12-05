using System.Text;
using System.Text.Encodings.Web;
using System.Text.Json;
using System.Text.Json.Nodes;

/// <summary>Executes multiple commands in one round-trip. Runs on Godot main thread.</summary>
public static class BatchCommand
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        return cmd switch
        {
            "batch_execute_atomic" => BatchAtomic(id, json),
            _                      => BatchNormal(id, json),
        };
    }

    private static readonly JsonSerializerOptions WireOptions = new()
    {
        Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping,
    };

    private static string BatchNormal(string id, string json)
    {
        var request = JsonNode.Parse(json)!.AsObject();
        var args = request["args"] as JsonObject ?? request;
        if (args["ops"] is not JsonArray ops || ops.Count == 0)
            return JsonHelper.Ok(id, "(no ops)");

        var sb = new StringBuilder();
        for (int i = 0; i < ops.Count; i++)
        {
            if (i > 0) sb.Append('\n');
            var op = ops[i] as JsonObject;
            if (ops[i] is JsonValue value && value.TryGetValue<string>(out var name))
                op = new JsonObject { ["cmd"] = name };
            if (op?["_public_rejection"] is JsonValue rejection && rejection.TryGetValue<string>(out var reason))
            {
                sb.Append($"[{i + 1}] err:{reason}");
                continue;
            }
            if (op?["cmd"] is not JsonValue cmd || !cmd.TryGetValue<string>(out _))
            {
                sb.Append($"[{i + 1}] err:Missing operation command");
                continue;
            }
            op["id"] ??= $"b{i + 1}";
            var result = CommandRouter.Dispatch(op.ToJsonString(WireOptions));
            var ok = result.Contains("\"ok\":true");
            var payload = JsonHelper.ExtractString(result, ok ? "data" : "err");
            sb.Append($"[{i + 1}] {(ok ? "ok" : "err")}:{payload}");
        }
        return JsonHelper.Ok(id, sb.ToString());
    }

    private static string BatchAtomic(string id, string json)
    {
        var request = JsonNode.Parse(json)!.AsObject();
        var args = request["args"] as JsonObject ?? request;
        var opsStr = args["ops"] is JsonValue value && value.TryGetValue<string>(out var text)
            ? text : string.Empty;
        if (string.IsNullOrEmpty(opsStr))
            return JsonHelper.Ok(id, "(no ops)");

        // Split on comma (simple; not JSON-array aware)
        var ops = opsStr.Split(',');
        var urm = PluginContext.GetUndoRedo();
        var ur  = urm?.GetHistoryUndoRedo(0);

        // Record undo position before any ops
        var sb = new StringBuilder();
        for (int i = 0; i < ops.Length; i++)
        {
            var op     = ops[i].Trim();
            var opJson = $"{{\"cmd\":\"{JsonHelper.EscapeString(op)}\",\"id\":\"ba{i + 1}\"}}";
            var result = CommandRouter.Dispatch(opJson);
            var ok     = result.Contains("\"ok\":true");
            if (!ok)
            {
                // Undo all previously applied ops
                if (ur != null)
                    for (int j = 0; j < i; j++)
                        if (ur.HasUndo()) ur.Undo();
                var errMsg = JsonHelper.ExtractString(result, "err");
                return JsonHelper.Error(id, $"op {i + 1} failed: {errMsg}; rolled back {i} op(s)");
            }
            var payload = JsonHelper.ExtractString(result, "data");
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"[{i + 1}] ok:{payload}");
        }
        return JsonHelper.Ok(id, sb.ToString());
    }
}
