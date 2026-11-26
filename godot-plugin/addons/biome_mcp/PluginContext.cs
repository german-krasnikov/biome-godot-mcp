using Godot;

/// <summary>Static holder for the active EditorPlugin — exposes editor services to static command handlers.</summary>
public static class PluginContext
{
    public static EditorPlugin? Plugin { get; set; }

    public static EditorPlugin? Instance => Plugin;

    /// <summary>Returns the editor's UndoRedo manager, or null if the plugin is not active.</summary>
    public static EditorUndoRedoManager? GetUndoRedo() => Plugin?.GetUndoRedo();
}
