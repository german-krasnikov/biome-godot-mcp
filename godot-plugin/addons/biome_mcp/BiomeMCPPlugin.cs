using Godot;

[Tool]
public partial class BiomeMCPPlugin : EditorPlugin
{
    private ConnectionHandler? _handler;

    public override void _EnterTree()
    {
        _handler = new ConnectionHandler();
        _handler.Start(9600);
        GD.Print("[BiomeMCP] Plugin started on :9600");
    }

    public override void _ExitTree()
    {
        _handler?.Stop();
        GD.Print("[BiomeMCP] Plugin stopped");
    }
}
