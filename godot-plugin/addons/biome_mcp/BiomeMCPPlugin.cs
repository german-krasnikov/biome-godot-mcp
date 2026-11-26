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
        var port = BiomeMCPSettings.GetPort();
        _handler.Start(port);
        GD.Print($"[BiomeMCP] Plugin started on :{port}");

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

#pragma warning disable CS0618
        RemoveControlFromDocks(_settingsWindow);
#pragma warning restore CS0618
        _settingsWindow?.QueueFree();

        _handler?.Stop();
        PluginContext.Plugin = null;
        GD.Print("[BiomeMCP] Plugin stopped");
    }
}
