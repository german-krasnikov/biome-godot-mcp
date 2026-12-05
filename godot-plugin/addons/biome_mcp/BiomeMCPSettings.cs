using Godot;

/// <summary>Persistent MCP settings stored in project.godot under the biome_mcp/ namespace.</summary>
public static class BiomeMCPSettings
{
    private const string Prefix = "biome_mcp/";

    // ── Port ──────────────────────────────────────────────────────────────
    public static int GetPort()
    {
        const string key = Prefix + "port";
        return ProjectSettings.HasSetting(key)
            ? (int)ProjectSettings.GetSetting(key)
            : SettingsSchema.DefaultPort;
    }

    public static void SetPort(int port)
    {
        ProjectSettings.SetSetting(Prefix + "port",
            Mathf.Clamp(port, SettingsSchema.PortMin, SettingsSchema.PortMax));
        ProjectSettings.Save();
    }

    // ── Security Level ────────────────────────────────────────────────────
    public static string GetSecurityLevel()
    {
        const string key = Prefix + "security_level";
        return ProjectSettings.HasSetting(key)
            ? (string)ProjectSettings.GetSetting(key)
            : SettingsSchema.DefaultSecurityLevel;
    }

    public static void SetSecurityLevel(string level)
    {
        if (System.Array.IndexOf(SettingsSchema.SecurityLevelValues, level) < 0) return;
        ProjectSettings.SetSetting(Prefix + "security_level", level);
        ProjectSettings.Save();
    }

    // ── Mutation Mode ─────────────────────────────────────────────────────
    public static bool GetMutationMode()
    {
        const string key = Prefix + "mutation_mode";
        return ProjectSettings.HasSetting(key)
            ? (bool)ProjectSettings.GetSetting(key)
            : SettingsSchema.DefaultMutationMode;
    }

    public static void SetMutationMode(bool enabled)
    {
        ProjectSettings.SetSetting(Prefix + "mutation_mode", enabled);
        ProjectSettings.Save();
    }

    // ── Per-tool enable/disable ───────────────────────────────────────────
    public static bool IsToolEnabled(string toolName)
    {
        if (!IsValidToolName(toolName)) return false;
        var key = Prefix + "tools/" + toolName;
        if (ProjectSettings.HasSetting(key)) return (bool)ProjectSettings.GetSetting(key);
        var previous = ToolRoster.PreviousPreferenceKey(toolName);
        if (previous == null) return true;
        key = Prefix + "tools/" + previous;
        return !ProjectSettings.HasSetting(key) || (bool)ProjectSettings.GetSetting(key);
    }

    public static void SetToolEnabled(string toolName, bool enabled)
    {
        if (!IsValidToolName(toolName)) return;
        ProjectSettings.SetSetting(Prefix + "tools/" + toolName, enabled);
        ProjectSettings.Save();
    }

    // ── Emoji label ────────────────────────────────────────────────────────
    public static bool GetUseEmoji()
    {
        const string key = Prefix + "use_emoji";
        return !ProjectSettings.HasSetting(key) || (bool)ProjectSettings.GetSetting(key);
    }

    public static void SetUseEmoji(bool enabled)
    {
        ProjectSettings.SetSetting(Prefix + "use_emoji", enabled);
        ProjectSettings.Save();
    }

    private static bool IsValidToolName(string name) =>
        !string.IsNullOrWhiteSpace(name) && !name.Contains('/') && !name.Contains('\\');
}
