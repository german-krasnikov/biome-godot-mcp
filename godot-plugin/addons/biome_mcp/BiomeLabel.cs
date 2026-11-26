/// <summary>Single source of truth for the display name and log tag — mirrors Unity BiomeLabel.</summary>
public static class BiomeLabel
{
    public static bool UseEmoji
    {
        get => BiomeMCPSettings.GetUseEmoji();
        set => BiomeMCPSettings.SetUseEmoji(value);
    }

    public static string Tag => UseEmoji ? "🧬" : "Biome";
    public static string DisplayName => UseEmoji ? "🧬" : "Biome";
}
