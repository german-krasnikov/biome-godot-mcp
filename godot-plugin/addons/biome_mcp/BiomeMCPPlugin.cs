using Godot;

[Tool]
public partial class BiomeMCPPlugin : EditorPlugin
{
    private ConnectionHandler? _handler;

    public override void _EnterTree()
    {
        PluginContext.Plugin = this;
        _handler = new ConnectionHandler();
        _handler.Start(ProtocolConstants.DefaultPort);
        GD.Print($"[BiomeMCP] Plugin started on :{ProtocolConstants.DefaultPort}");
    }

    public override void _ExitTree()
    {
        _handler?.Stop();
        PluginContext.Plugin = null;
        GD.Print("[BiomeMCP] Plugin stopped");
    }
}
