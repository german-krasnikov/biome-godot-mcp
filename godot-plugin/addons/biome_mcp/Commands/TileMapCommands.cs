using System;
using Godot;

/// <summary>TileMap editing commands. Runs on Godot main thread.</summary>
public static class TileMapCommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "tilemap_edit" => TileMapEdit(id, json),
                _              => JsonHelper.Error(id, $"Unknown tilemap cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string TileMapEdit(string id, string json)
    {
        var path   = JsonHelper.ExtractString(json, "path");
        var action = JsonHelper.ExtractString(json, "action");
        int layer  = JsonHelper.ExtractInt(json, "layer", 0);
        int x      = JsonHelper.ExtractInt(json, "x", 0);
        int y      = JsonHelper.ExtractInt(json, "y", 0);
        if (string.IsNullOrEmpty(action)) action = "get";

        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        if (node is not TileMap tileMap)
            return JsonHelper.Error(id, $"Node at {path} is not a TileMap (got {node.GetClass()})");

        return action switch
        {
            "get" => GetCell(id, tileMap, layer, x, y),
            "set" => SetCell(id, tileMap, json, layer, x, y),
            _     => JsonHelper.Error(id, $"Unknown action: {action}"),
        };
    }

    private static string GetCell(string id, TileMap tileMap, int layer, int x, int y)
    {
        var coords   = new Vector2I(x, y);
        int sourceId = tileMap.GetCellSourceId(layer, coords);
        var atlas    = tileMap.GetCellAtlasCoords(layer, coords);
        return JsonHelper.Ok(id, $"cell ({x},{y}) layer {layer}: source_id={sourceId} atlas=({atlas.X},{atlas.Y})");
    }

    private static string SetCell(string id, TileMap tileMap, string json, int layer, int x, int y)
    {
        int sourceId = JsonHelper.ExtractInt(json, "source_id", -1);
        int atlasX   = JsonHelper.ExtractInt(json, "atlas_x", 0);
        int atlasY   = JsonHelper.ExtractInt(json, "atlas_y", 0);
        var coords   = new Vector2I(x, y);
        var atlas    = new Vector2I(atlasX, atlasY);

        var ur = PluginContext.GetUndoRedo();
        if (ur != null)
        {
            var oldSourceId = tileMap.GetCellSourceId(layer, coords);
            var oldAtlas    = tileMap.GetCellAtlasCoords(layer, coords);
            ur.CreateAction($"BiomeMCP: TileMap set cell ({x},{y})");
            ur.AddDoMethod(tileMap, TileMap.MethodName.SetCell, layer, coords, sourceId, atlas);
            ur.AddUndoMethod(tileMap, TileMap.MethodName.SetCell, layer, coords, oldSourceId, oldAtlas);
            ur.CommitAction();
        }
        else
        {
            tileMap.SetCell(layer, coords, sourceId, atlas);
        }
        return JsonHelper.Ok(id, $"set cell ({x},{y}) layer {layer}: source_id={sourceId} atlas=({atlasX},{atlasY})");
    }
}
