using System.Text.Json;
using System.Threading.Tasks;

/// <summary>Fast-path command: ping → pong. Handled before main-thread dispatch.</summary>
public class PingCommand : ICommand
{
    public Task<string> Execute(JsonElement args, string id) =>
        Task.FromResult(JsonHelper.Ok(id, "pong"));
}
