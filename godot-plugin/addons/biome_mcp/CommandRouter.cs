using System;
using Godot;

/// <summary>Dispatches JSON commands on the Godot main thread.</summary>
public static class CommandRouter
{
    public static string Dispatch(string json)
    {
        var cmd = JsonHelper.ExtractString(json, "cmd");
        var id  = JsonHelper.ExtractString(json, "id");

        try
        {
            return cmd switch
            {
                "get_version"         => JsonHelper.Ok(id, Engine.GetVersionInfo()["string"].AsString()),
                "editor"              => EditorCommand.Handle(json),
                "get_scene_tree"      => GetSceneTreeCommand.Handle(json),
                // Scene commands
                "find_nodes"      => SceneCommands.Handle(json),
                "instance_scene"  => SceneManagementCommands.Handle(json),
                "open_scene"      => SceneManagementCommands.Handle(json),
                "save_scene"      => SceneManagementCommands.Handle(json),
                // Node commands
                "get_node_properties" => NodeCommands.Handle(json),
                "set_property"        => NodeCommands.Handle(json),
                "create_node"         => NodeCommands.Handle(json),
                "delete_node"         => NodeCommands.Handle(json),
                "call_method"         => NodeCommands.Handle(json),
                "rename_node"         => NodeManipulationCommands.Handle(json),
                "reparent_node"       => NodeManipulationCommands.Handle(json),
                "duplicate_node"      => NodeManipulationCommands.Handle(json),
                // Script commands
                "read_script"     => ScriptCommands.Handle(json),
                "write_script"    => ScriptCommands.Handle(json),
                "attach_script"   => ScriptCommands.Handle(json),
                "validate_script" => ScriptCommands.Handle(json),
                // Play mode
                "play_scene"     => PlayCommands.Handle(json),
                "stop_scene"     => PlayCommands.Handle(json),
                "get_play_state" => PlayCommands.Handle(json),
                // Console commands (console_mark is pure Python — no TCP route)
                "get_console"         => ConsoleCommands.Handle(json),
                "get_console_since"   => ConsoleCommands.Handle(json),
                // Screenshot
                "screenshot"          => ScreenshotCommands.Handle(json),
                // Batch
                "batch"               => BatchCommand.Handle(json),
                // Signal commands
                "list_signals"           => SignalCommands.Handle(json),
                "wire_signal"            => SignalCommands.Handle(json),
                "disconnect_signal"      => SignalCommands.Handle(json),
                "get_signal_connections" => SignalCommands.Handle(json),
                // Asset commands
                "list_assets"     => AssetCommands.Handle(json),
                "get_asset_info"  => AssetCommands.Handle(json),
                "create_resource" => AssetCommands.Handle(json),
                "import_asset"    => AssetCommands.Handle(json),
                // Material commands
                "get_material"          => MaterialCommands.Handle(json),
                "set_material_property" => MaterialCommands.Handle(json),
                // Playtest DSL
                "run_playtest"          => PlaytestCommands.Handle(json),
                // GUT testing
                "run_tests"      => TestCommands.Handle(json),
                "get_test_run"   => TestCommands.Handle(json),
                "run_tests_wait" => TestCommands.Handle(json),
                // Compile / script errors
                "get_script_errors" => CompileCommands.Handle(json),
                "is_compiling"      => CompileCommands.Handle(json),
                // Verification
                "verify_after_change" => VerifyCommands.Handle(json),
                "validate_references" => VerifyCommands.Handle(json),
                // Headless / editor mode
                "get_editor_mode"  => HeadlessCommands.Handle(json),
                "get_project_path" => HeadlessCommands.Handle(json),
                "undo_last"        => HeadlessCommands.Handle(json),
                // Selection
                "get_selection" => SelectionCommands.Handle(json),
                "select_node"   => SelectionCommands.Handle(json),
                // Transform
                "move_node_transform" => TransformCommands.Handle(json),
                "get_spatial_context" => TransformCommands.Handle(json),
                // Inspect / describe
                "inspect"       => InspectCommands.Handle(json),
                "describe_node" => InspectCommands.Handle(json),
                // Reflection
                "describe_class"   => ReflectionCommands.Handle(json),
                // Filesystem
                "read_file"        => FilesystemCommands.Handle(json),
                "list_dir"         => FilesystemCommands.Handle(json),
                "search_files"     => FilesystemCommands.Handle(json),
                // Project settings
                "get_project_setting" => SettingsCommands.Handle(json),
                "set_project_setting" => SettingsCommands.Handle(json),
                _ => ExtensionRegistry.TryDispatch(cmd, json, id, out var ext) ? ext : JsonHelper.Error(id, $"Unknown command: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }
}
