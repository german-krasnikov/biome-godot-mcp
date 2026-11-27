using Godot;

/// <summary>Static holder for the active EditorPlugin — exposes editor services to static command handlers.</summary>
public static class PluginContext
{
    public static EditorPlugin? Plugin { get; set; }

    public static EditorPlugin? Instance => Plugin;

    public static bool IsValid => Plugin != null && GodotObject.IsInstanceValid(Plugin);

    /// <summary>Returns the editor's UndoRedo manager, or null if the plugin is disposed or not active.</summary>
    public static EditorUndoRedoManager? GetUndoRedo()
    {
        if (!IsValid) return null;
        try { return Plugin!.GetUndoRedo(); }
        catch { return null; }
    }
}
