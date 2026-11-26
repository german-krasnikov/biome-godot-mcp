using Godot;

/// <summary>Bottom-panel status indicator: colored dot + pill text + subtitle.</summary>
[Tool]
public partial class BiomeMCPStatusPanel : HBoxContainer
{
    private static readonly Color ColorDown   = new(0.96f, 0.26f, 0.26f);
    private static readonly Color ColorListen = new(0.96f, 0.76f, 0.26f);
    private static readonly Color ColorUp     = new(0.26f, 0.96f, 0.45f);

    private ConnectionHandler? _handler;
    private ColorRect _dot  = null!;
    private Label     _pill = null!;
    private Label     _sub  = null!;

    /// <summary>Call once after creation, before adding to the scene tree.</summary>
    public void Initialize(ConnectionHandler handler)
    {
        _handler = handler;

        _dot = new ColorRect
        {
            CustomMinimumSize = new Vector2(10, 10),
            SizeFlagsVertical = SizeFlags.ShrinkCenter,
        };

        _pill = new Label();
        _sub  = new Label { Modulate = new Color(1f, 1f, 1f, 0.6f) };

        AddChild(_dot);
        AddChild(_pill);
        AddChild(_sub);

        var timer = new Timer { WaitTime = 1.0, Autostart = true };
        timer.Timeout += UpdateStatus;
        AddChild(timer);

        UpdateStatus();
    }

    private void UpdateStatus()
    {
        if (_handler == null) return;
        var state = DeriveState();
        var port  = _handler.Port;

        _dot.Color  = state switch
        {
            "Up"     => ColorUp,
            "Listen" => ColorListen,
            _        => ColorDown,
        };
        _pill.Text = StatusLabels.GetPill(state, "", port, "BiomeMCP");
        _sub.Text  = StatusLabels.GetSub(state, "");
    }

    private string DeriveState()
    {
        if (_handler == null || !_handler.IsRunning) return "Down";
        // ChatActive: reserved for future chat backend integration
        return _handler.IsClientConnected ? "Up" : "Listen";
    }
}
