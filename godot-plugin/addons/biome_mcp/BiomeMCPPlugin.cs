using Godot;

[Tool]
public partial class BiomeMCPPlugin : EditorPlugin
{
    private ConnectionHandler?      _handler;
    private BiomeMCPStatusPanel?    _statusPanel;
    private BiomeMCPSettingsWindow? _settingsWindow;
    private Button?                 _bottomButton;

    public override void _EnterTree()
    {
        PluginContext.Plugin = this;

        _handler = new ConnectionHandler();
        var port = BiomeMCPSettings.GetPort();
        _handler.Start(port);
        GD.Print($"[{BiomeLabel.Tag}] Plugin started on :{port}");

        _statusPanel = new BiomeMCPStatusPanel();
        _statusPanel.Initialize(_handler);
        _bottomButton = AddControlToBottomPanel(_statusPanel, $"{BiomeLabel.DisplayName} Status");
        if (_bottomButton != null)
            GD.Print($"[{BiomeLabel.Tag}] Status panel added");
        else
            GD.PrintErr($"[{BiomeLabel.Tag}] Failed to add status panel");

        _settingsWindow = new BiomeMCPSettingsWindow();
        AddControlToDock(DockSlot.RightUl, _settingsWindow);
    }

    public override void _ExitTree()
    {
        if (_statusPanel != null)
        {
            RemoveControlFromBottomPanel(_statusPanel);
            _statusPanel.QueueFree();
        }

        if (_settingsWindow != null)
        {
#pragma warning disable CS0618
            RemoveControlFromDocks(_settingsWindow);
#pragma warning restore CS0618
            _settingsWindow.QueueFree();
        }

        _handler?.Stop();
        PluginContext.Plugin = null;
        GD.Print($"[{BiomeLabel.Tag}] Plugin stopped");
    }
}
