using System.Text;

/// <summary>Minimal JSON builder and parser. No external dependencies, no Godot API.</summary>
public static class JsonHelper
{
    public static string Ok(string id, string data) =>
        $"{{\"id\":\"{EscapeJson(id)}\",\"ok\":true,\"data\":\"{EscapeJson(data)}\"}}";

    public static string Error(string id, string msg) =>
        $"{{\"id\":\"{EscapeJson(id)}\",\"ok\":false,\"err\":\"{EscapeJson(msg)}\"}}";

    public static string EscapeString(string s) => EscapeJson(s ?? string.Empty);

    /// <summary>Extract a string value for <paramref name="key"/> from a flat JSON object.</summary>
    public static string ExtractString(string json, string key)
    {
        var needle = $"\"{key}\":\"";
        int start = json.IndexOf(needle, System.StringComparison.Ordinal);
        if (start < 0) return string.Empty;
        start += needle.Length;
        var sb = new StringBuilder();
        for (int i = start; i < json.Length; i++)
        {
            if (json[i] == '\\' && i + 1 < json.Length)
            {
                i++;
                sb.Append(json[i] switch
                {
                    '"'  => '"',
                    '\\' => '\\',
                    'n'  => '\n',
                    'r'  => '\r',
                    't'  => '\t',
                    _    => json[i]
                });
                continue;
            }
            if (json[i] == '"') break;
            sb.Append(json[i]);
        }
        return sb.ToString();
    }

    private static string EscapeJson(string s)
    {
        if (string.IsNullOrEmpty(s)) return s;
        return s.Replace("\\", "\\\\").Replace("\"", "\\\"")
                .Replace("\n", "\\n").Replace("\r", "\\r").Replace("\t", "\\t");
    }
}
