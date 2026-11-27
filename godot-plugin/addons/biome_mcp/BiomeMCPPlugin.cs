using Godot;

[Tool]
public partial class BiomeMCPPlugin : EditorPlugin
{
    private ConnectionHandler?      _handler;
    private BiomeMCPStatusPanel?    _statusPanel;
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

        AddToolMenuItem($"{BiomeLabel.DisplayName} Settings", Callable.From(OpenSettings));
    }

    public override void _ExitTree()
    {
        RemoveToolMenuItem($"{BiomeLabel.DisplayName} Settings");

        if (_statusPanel != null)
        {
            RemoveControlFromBottomPanel(_statusPanel);
            _statusPanel.QueueFree();
        }

        _handler?.Stop();
        PluginContext.Plugin = null;
        GD.Print($"[{BiomeLabel.Tag}] Plugin stopped");
    }

    private void OpenSettings()
    {
        var window = new Window
        {
            Title = $"{BiomeLabel.DisplayName} Settings",
            Size = new Vector2I(440, 620),
            Transient = true,
            Exclusive = false,
        };
        var settings = new BiomeMCPSettingsWindow();
        settings.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
        window.AddChild(settings);
        window.CloseRequested += () => window.QueueFree();
        EditorInterface.Singleton.GetBaseControl().AddChild(window);
        window.PopupCentered();
    }
}
