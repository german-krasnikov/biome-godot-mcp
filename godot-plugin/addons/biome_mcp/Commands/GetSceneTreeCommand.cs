using System;
using System.Collections.Generic;
using System.Globalization;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Godot;

/// <summary>Reads an edited scene or direct child page on the Godot main thread.</summary>
public static class GetSceneTreeCommand
{
    private const int DefaultTreeLimit = 250;
    private const int MaxTreeDepth = 64;
    private const int MaxTreeNodes = 1000;

    public static string Handle(string json)
    {
        var id = JsonHelper.ExtractString(json, "id");
        try
        {
            using var document = JsonDocument.Parse(json);
            var request = document.RootElement;
            var args = request.TryGetProperty("args", out var body) ? body : request;
            var scene = EditorInterface.Singleton.GetEditedSceneRoot();
            if (scene == null) return JsonHelper.Error(id, "No scene open");

            if (request.GetProperty("cmd").GetString() == "get_node_children")
                return JsonHelper.Ok(id, ReadPage(args));
            return JsonHelper.Ok(id, ReadTree(scene, args));
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string ReadTree(Node scene, JsonElement args)
    {
        var format = Text(args, "format", "legacy");
        if (format is not ("legacy" or "text" or "json" or "summary"))
            throw new ArgumentException("format must be legacy, text, json or summary");

        var depth = Integer(args, "depth", 3);
        if (depth < -1 || depth > MaxTreeDepth)
            throw new ArgumentException($"depth must be -1 or between 0 and {MaxTreeDepth}");
        var maxNodes = Integer(args, "max_nodes", -1);
        if (maxNodes != -1 && (maxNodes < 1 || maxNodes > MaxTreeNodes))
            throw new ArgumentException($"max_nodes must be -1 or between 1 and {MaxTreeNodes}");

        var address = Text(args, "root_id");
        var root = address == "" ? scene : Resolve(address);
        var includeIds = args.TryGetProperty("include_ids", out var ids) && ids.GetBoolean();
        int maxDepth = depth == -1 ? (format == "legacy" ? 0 : MaxTreeDepth) : depth;
        int limit = maxNodes == -1 ? (format == "legacy" ? int.MaxValue : DefaultTreeLimit) : maxNodes;
        var snapshot = new SceneTreeSnapshot(maxDepth, limit);
        snapshot.Visit(root);
        var rows = snapshot.Rows;

        if (format == "legacy")
            return SceneTreeSnapshot.FormatText(rows, includeIds);

        var truncated = snapshot.HitDepth || snapshot.HitNodes;
        var result = new Dictionary<string, object>
        {
            ["format"] = format,
            ["count"] = rows.Count,
            ["truncated"] = truncated,
        };
        if (format == "summary")
            result["text"] = $"{rows.Count} nodes returned{(truncated ? " (incomplete tree)" : "")}";
        else if (format == "text")
            result["text"] = SceneTreeSnapshot.FormatText(rows, includeIds);
        else
            result["objects"] = rows;

        if (truncated)
        {
            var reasons = new List<string>();
            if (snapshot.HitDepth) reasons.Add("depth");
            if (snapshot.HitNodes) reasons.Add("max_nodes");
            result["tree_limits"] = new
            {
                root_id = SceneTreeSnapshot.IdFor(root),
                depth = maxDepth,
                max_nodes = limit,
                reasons,
                resume_roots = snapshot.ResumeRoots,
                resume_roots_truncated = snapshot.MoreResumeRoots,
            };
        }
        return JsonSerializer.Serialize(result);
    }

    private static string ReadPage(JsonElement args)
    {
        var path = Text(args, "path");
        if (path == "") throw new ArgumentException("path must identify a parent node");
        var parent = Resolve(path);
        int pageSize = Integer(args, "page_size", 50);
        if (pageSize < 1 || pageSize > 200)
            throw new ArgumentException("page_size must be between 1 and 200");
        int count = parent.GetChildCount();
        string cursor = Text(args, "cursor");
        int offset = 0;
        string digest = "";
        if (cursor != "")
        {
            var parts = cursor.Split(':');
            if (parts.Length != 2 || parts[1].Length != 64 ||
                !int.TryParse(parts[0], NumberStyles.None, CultureInfo.InvariantCulture, out offset) || offset <= 0)
                throw new ArgumentException("Invalid child cursor; restart without it");
            digest = ChildrenDigest(parent, count);
            if (offset >= count || parts[1] != digest)
                throw new ArgumentException("Stale child cursor; restart without it");
        }

        int last = offset + Math.Min(pageSize, count - offset);
        var nodes = new List<SceneTreeSnapshot.Row>(last - offset);
        for (int i = offset; i < last; i++)
            nodes.Add(SceneTreeSnapshot.Describe(parent.GetChild(i), 0));

        bool truncated = last < count;
        string nextCursor = "";
        if (truncated)
        {
            if (digest == "") digest = ChildrenDigest(parent, count);
            nextCursor = $"{last}:{digest}";
        }
        return JsonSerializer.Serialize(new
        {
            parent_id = SceneTreeSnapshot.IdFor(parent),
            nodes,
            truncated,
            next_cursor = nextCursor,
            total = count,
        });
    }

    private static string ChildrenDigest(Node parent, int count)
    {
        using var hash = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        hash.AppendData(Encoding.UTF8.GetBytes($"{parent.GetInstanceId()}\0{parent.GetPath()}\0"));
        for (int i = 0; i < count; i++)
        {
            var child = parent.GetChild(i);
            hash.AppendData(Encoding.UTF8.GetBytes($"{child.GetInstanceId()}\0{child.Name}\0"));
        }
        return Convert.ToHexString(hash.GetHashAndReset());
    }

    private static Node Resolve(string path) =>
        NodeHelper.FindByPath(path) ?? throw new ArgumentException($"Node not found: {path}");

    private static string Text(JsonElement args, string name, string fallback = "") =>
        args.TryGetProperty(name, out var value)
            ? value.GetString() ?? throw new ArgumentException($"{name} must be a string")
            : fallback;

    private static int Integer(JsonElement args, string name, int fallback) =>
        args.TryGetProperty(name, out var value) ? value.GetInt32() : fallback;
}
