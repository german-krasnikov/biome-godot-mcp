using System.Text;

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

    private static string BatchNormal(string id, string json)
    {
        // Try full-payload ops first (array of JSON objects with cmd+args)
        var opsJson = JsonHelper.ExtractJsonArray(json, "ops");
        if (opsJson.Length > 0 && opsJson[0].Contains("\"cmd\""))
            return RunOps(id, opsJson);

        // Fallback: string array of command names only
        var ops = JsonHelper.ExtractStringArray(json, "ops");
        if (ops.Length == 0)
            return JsonHelper.Ok(id, "(no ops)");

        var sb = new StringBuilder();
        for (int i = 0; i < ops.Length; i++)
        {
            var opJson  = $"{{\"cmd\":\"{JsonHelper.EscapeString(ops[i])}\",\"id\":\"b{i + 1}\"}}";
            var result  = CommandRouter.Dispatch(opJson);
            var ok      = result.Contains("\"ok\":true");
            var payload = ok
                ? JsonHelper.ExtractString(result, "data")
                : JsonHelper.ExtractString(result, "err");
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"[{i + 1}] {(ok ? "ok" : "err")}:{payload}");
        }
        return JsonHelper.Ok(id, sb.ToString());
    }

    private static string RunOps(string id, string[] opsJson)
    {
        var sb = new StringBuilder();
        for (int i = 0; i < opsJson.Length; i++)
        {
            var opStr  = opsJson[i];
            // Inject batch sub-id if missing
            if (!opStr.Contains("\"id\""))
                opStr = opStr.TrimEnd('}') + $",\"id\":\"b{i + 1}\"}}";
            var result  = CommandRouter.Dispatch(opStr);
            var ok      = result.Contains("\"ok\":true");
            var payload = ok
                ? JsonHelper.ExtractString(result, "data")
                : JsonHelper.ExtractString(result, "err");
            if (sb.Length > 0) sb.Append('\n');
            sb.Append($"[{i + 1}] {(ok ? "ok" : "err")}:{payload}");
        }
        return JsonHelper.Ok(id, sb.ToString());
    }

    private static string BatchAtomic(string id, string json)
    {
        var opsStr = JsonHelper.ExtractString(json, "ops");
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
