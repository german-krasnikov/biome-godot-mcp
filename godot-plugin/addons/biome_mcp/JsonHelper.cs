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

    /// <summary>Extract an integer value for <paramref name="key"/> from a JSON object.</summary>
    public static int ExtractInt(string json, string key, int defaultValue = 0)
    {
        var needle = $"\"{key}\":";
        int start = json.IndexOf(needle, System.StringComparison.Ordinal);
        if (start < 0) return defaultValue;
        start += needle.Length;
        while (start < json.Length && json[start] == ' ') start++;
        var sb = new StringBuilder();
        for (int i = start; i < json.Length; i++)
        {
            if (char.IsDigit(json[i]) || (sb.Length == 0 && json[i] == '-'))
                sb.Append(json[i]);
            else
                break;
        }
        return int.TryParse(sb.ToString(), out var result) ? result : defaultValue;
    }

    /// <summary>Extract a double value for <paramref name="key"/> from a JSON object.</summary>
    public static double ExtractDouble(string json, string key, double defaultValue = 0.0)
    {
        var needle = $"\"{key}\":";
        int start = json.IndexOf(needle, System.StringComparison.Ordinal);
        if (start < 0) return defaultValue;
        start += needle.Length;
        while (start < json.Length && json[start] == ' ') start++;
        var sb = new StringBuilder();
        for (int i = start; i < json.Length; i++)
        {
            if (char.IsDigit(json[i]) || json[i] == '.' || json[i] == 'e' || json[i] == 'E' ||
                (sb.Length == 0 && json[i] == '-'))
                sb.Append(json[i]);
            else
                break;
        }
        return double.TryParse(sb.ToString(), System.Globalization.NumberStyles.Float,
            System.Globalization.CultureInfo.InvariantCulture, out var result) ? result : defaultValue;
    }

    private static string EscapeJson(string s)
    {
        if (string.IsNullOrEmpty(s)) return s;
        return s.Replace("\\", "\\\\").Replace("\"", "\\\"")
                .Replace("\n", "\\n").Replace("\r", "\\r").Replace("\t", "\\t");
    }
}
