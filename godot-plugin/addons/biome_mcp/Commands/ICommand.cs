using System.Text.Json;
using System.Threading.Tasks;

public interface ICommand
{
    Task<string> Execute(JsonElement args, string id);
}
