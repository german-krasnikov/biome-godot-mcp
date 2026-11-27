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
        var needle = $"\"{key}\":";
        int start = json.IndexOf(needle, System.StringComparison.Ordinal);
        if (start < 0) return string.Empty;
        start += needle.Length;
        while (start < json.Length && json[start] == ' ') start++;
        if (start >= json.Length || json[start] != '"') return string.Empty;
        start++;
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

    /// <summary>Extract a boolean value for <paramref name="key"/> from a JSON object (handles optional whitespace after colon).</summary>
    public static bool ExtractBool(string json, string key, bool defaultValue = false)
    {
        var needle = $"\"{key}\":";
        int start = json.IndexOf(needle, System.StringComparison.Ordinal);
        if (start < 0) return defaultValue;
        start += needle.Length;
        while (start < json.Length && json[start] == ' ') start++;
        if (start + 4 <= json.Length && json.Substring(start, 4) == "true") return true;
        if (start + 5 <= json.Length && json.Substring(start, 5) == "false") return false;
        return defaultValue;
    }

    /// <summary>Extract a JSON array of strings for <paramref name="key"/>.</summary>
    public static string[] ExtractStringArray(string json, string key)
    {
        var needle = $"\"{key}\":";
        int start = json.IndexOf(needle, System.StringComparison.Ordinal);
        if (start < 0) return System.Array.Empty<string>();
        start += needle.Length;
        while (start < json.Length && json[start] == ' ') start++;
        if (start >= json.Length || json[start] != '[') return System.Array.Empty<string>();
        start++;
        int end = json.IndexOf(']', start);
        if (end < 0) return System.Array.Empty<string>();
        var inner = json.Substring(start, end - start);
        var result = new System.Collections.Generic.List<string>();
        int i = 0;
        while (i < inner.Length)
        {
            if (inner[i] == '"')
            {
                var sb = new StringBuilder();
                i++;
                while (i < inner.Length && inner[i] != '"')
                {
                    if (inner[i] == '\\' && i + 1 < inner.Length)
                    {
                        i++;
                        sb.Append(inner[i] switch { '"' => '"', '\\' => '\\', 'n' => '\n', _ => inner[i] });
                    }
                    else sb.Append(inner[i]);
                    i++;
                }
                result.Add(sb.ToString());
            }
            i++;
        }
        return result.ToArray();
    }

    /// <summary>Extract a JSON array of objects — returns each object as a raw JSON string.</summary>
    public static string[] ExtractJsonArray(string json, string key)
    {
        var needle = $"\"{key}\":";
        int start = json.IndexOf(needle, System.StringComparison.Ordinal);
        if (start < 0) return System.Array.Empty<string>();
        start += needle.Length;
        while (start < json.Length && json[start] == ' ') start++;
        if (start >= json.Length || json[start] != '[') return System.Array.Empty<string>();

        int peek = start + 1;
        while (peek < json.Length && json[peek] == ' ') peek++;
        if (peek >= json.Length || json[peek] != '{') return System.Array.Empty<string>();

        var result = new System.Collections.Generic.List<string>();
        int i = start + 1;
        bool done = false;
        while (i < json.Length && !done)
        {
            while (i < json.Length && json[i] != '{') { if (json[i] == ']') { done = true; break; } i++; }
            if (done) break;
            int depth = 0, objStart = i;
            do {
                if (json[i] == '{') depth++;
                else if (json[i] == '}') depth--;
                i++;
            } while (i < json.Length && depth > 0);
            result.Add(json.Substring(objStart, i - objStart));
        }
        return result.ToArray();
    }

    private static string EscapeJson(string s)
    {
        if (string.IsNullOrEmpty(s)) return s;
        return s.Replace("\\", "\\\\").Replace("\"", "\\\"")
                .Replace("\n", "\\n").Replace("\r", "\\r").Replace("\t", "\\t");
    }
}
