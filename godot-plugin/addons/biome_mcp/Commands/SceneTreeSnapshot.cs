using System;
using System.Collections.Generic;
using System.Text;
using Godot;

/// <summary>Bounded depth-first visit and continuation points for one scene read.</summary>
internal sealed class SceneTreeSnapshot(int maxDepth, int maxNodes)
{
    private const int MaxResumeRoots = 16;

    internal sealed record Row(string id, string path, string name, string type, int depth, string parent_id, bool hidden);

    internal List<Row> Rows { get; } = new();
    internal List<string> ResumeRoots { get; } = new();
    internal bool HitDepth { get; private set; }
    internal bool HitNodes { get; private set; }
    internal bool MoreResumeRoots { get; private set; }

    internal static string IdFor(Node node) => $"id:{node.GetInstanceId()}";

    internal static Row Describe(Node node, int depth) => new(
        IdFor(node), NodeHelper.GetScenePath(node), node.Name.ToString(), node.GetClass(), depth,
        node != EditorInterface.Singleton.GetEditedSceneRoot() && node.GetParent() is Node parent ? IdFor(parent) : "",
        node is CanvasItem item && !item.Visible || node is Node3D spatial && !spatial.Visible
    );

    internal void Visit(Node node, int depth = 0)
    {
        Rows.Add(Describe(node, depth));
        int count = node.GetChildCount();
        if (count == 0) return;
        if (depth >= maxDepth)
        {
            HitDepth = true;
            if (ResumeRoots.Count < MaxResumeRoots) ResumeRoots.Add(IdFor(node));
            else MoreResumeRoots = true;
            return;
        }

        int i = 0;
        for (; i < count && Rows.Count < maxNodes; i++)
            Visit(node.GetChild(i), depth + 1);
        if (i == count) return;

        HitNodes = true;
        int end = i + Math.Min(count - i, MaxResumeRoots - ResumeRoots.Count);
        for (; i < end; i++)
            ResumeRoots.Add(IdFor(node.GetChild(i)));
        if (i < count) MoreResumeRoots = true;
    }

    internal static string FormatText(IEnumerable<Row> rows, bool includeIds)
    {
        var text = new StringBuilder();
        foreach (var row in rows)
        {
            text.Append(' ', row.depth * 2).Append(row.name).Append(" [").Append(row.type).Append(']');
            if (row.hidden) text.Append(" !hidden");
            if (includeIds) text.Append(' ').Append(row.id).Append(' ').Append(row.path);
            text.Append('\n');
        }
        return text.ToString().TrimEnd();
    }
}
