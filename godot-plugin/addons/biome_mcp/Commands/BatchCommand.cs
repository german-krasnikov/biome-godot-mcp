using System.Text;

/// <summary>Executes multiple commands in one round-trip. Runs on Godot main thread.</summary>
public static class BatchCommand
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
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
}
