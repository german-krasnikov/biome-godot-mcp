using Godot;

[Tool]
public partial class BiomeMCPPlugin : EditorPlugin
{
    private ConnectionHandler?      _handler;
    private BiomeMCPStatusPanel?    _statusPanel;
    private BiomeMCPSettingsWindow? _settingsWindow;

    public override void _EnterTree()
    {
        PluginContext.Plugin = this;

        _handler = new ConnectionHandler();
        _handler.Start(BiomeMCPSettings.GetPort());
        GD.Print($"[BiomeMCP] Plugin started on :{BiomeMCPSettings.GetPort()}");

        _statusPanel = new BiomeMCPStatusPanel();
        _statusPanel.Initialize(_handler);
        AddControlToBottomPanel(_statusPanel, "BiomeMCP");

        _settingsWindow = new BiomeMCPSettingsWindow();
        AddControlToDock(DockSlot.RightUl, _settingsWindow);
    }

    public override void _ExitTree()
    {
        RemoveControlFromBottomPanel(_statusPanel);
        _statusPanel?.QueueFree();

        RemoveControlFromDocks(_settingsWindow);
        _settingsWindow?.QueueFree();

        _handler?.Stop();
        PluginContext.Plugin = null;
        GD.Print("[BiomeMCP] Plugin stopped");
    }
}
