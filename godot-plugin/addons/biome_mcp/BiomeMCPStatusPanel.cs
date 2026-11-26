using Godot;

/// <summary>Bottom-panel status indicator: colored dot + pill text + subtitle.</summary>
[Tool]
public partial class BiomeMCPStatusPanel : HBoxContainer
{
    private static readonly Color ColorDown   = new(0.96f, 0.26f, 0.26f);
    private static readonly Color ColorListen = new(0.96f, 0.76f, 0.26f);
    private static readonly Color ColorUp     = new(0.26f, 0.96f, 0.45f);

    private ConnectionHandler? _handler;
    private ColorRect? _dot;
    private Label?     _pill;
    private Label?     _sub;
    private Timer?     _timer;

    public void Initialize(ConnectionHandler handler) => _handler = handler;

    public override void _EnterTree()
    {
        CustomMinimumSize = new Vector2(300, 30);

        _dot = new ColorRect
        {
            CustomMinimumSize = new Vector2(12, 12),
            SizeFlagsVertical = SizeFlags.ShrinkCenter,
        };
        _pill = new Label { SizeFlagsVertical = SizeFlags.ShrinkCenter };
        _sub  = new Label
        {
            SizeFlagsVertical = SizeFlags.ShrinkCenter,
            Modulate = new Color(1f, 1f, 1f, 0.6f),
        };

        AddChild(_dot);
        AddChild(new Control { CustomMinimumSize = new Vector2(6, 0) });
        AddChild(_pill);
        AddChild(new Control { CustomMinimumSize = new Vector2(8, 0) });
        AddChild(_sub);

        _timer = new Timer { WaitTime = 1.0, Autostart = true };
        _timer.Timeout += UpdateStatus;
        AddChild(_timer);

        UpdateStatus();
    }

    public override void _ExitTree()
    {
        if (_timer != null)
        {
            _timer.Timeout -= UpdateStatus;
            _timer = null;
        }
    }

    private void UpdateStatus()
    {
        if (_handler == null || _dot == null || _pill == null || _sub == null) return;
        var state = DeriveState();
        var port  = _handler.Port;

        _dot.Color  = state switch
        {
            "Up"     => ColorUp,
            "Listen" => ColorListen,
            _        => ColorDown,
        };
        _pill.Text = StatusLabels.GetPill(state, "", port, BiomeLabel.DisplayName);
        _sub.Text  = StatusLabels.GetSub(state, "");
    }

    private string DeriveState()
    {
        if (_handler == null || !_handler.IsRunning) return "Down";
        return _handler.IsClientConnected ? "Up" : "Listen";
    }
}
