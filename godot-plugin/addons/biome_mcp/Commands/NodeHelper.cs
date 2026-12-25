using System;
using Godot;

/// <summary>Shared helpers for node path resolution across command handlers.</summary>
public static class NodeHelper
{
    /// <summary>Find a node in the edited scene by absolute path like "/World/Enemy".</summary>
    public static Node? FindByPath(string path)
    {
        var root = EditorInterface.Singleton.GetEditedSceneRoot();
        if (root == null) return null;
        if (path.StartsWith("id:", System.StringComparison.Ordinal))
        {
            if (!ulong.TryParse(path.AsSpan(3), out var instanceId))
                return null;
            var node = GodotObject.InstanceFromId(instanceId) as Node;
            return node != null && (node == root || root.IsAncestorOf(node)) ? node : null;
        }
        var trimmed = path.TrimStart('/');
        if (string.IsNullOrEmpty(trimmed)) return root;

        var parts = trimmed.Split('/');
        int start = 0;
        // Skip "/root" prefix (Godot scene tree virtual root)
        if (parts.Length > 0 && parts[0] == "root") start = 1;
        // Skip scene root name (e.g. "/Main/Camera3D" when root is "Main")
        if (start < parts.Length && parts[start] == root.Name.ToString()) start++;

        var current = root;
        for (int i = start; i < parts.Length; i++)
        {
            bool found = false;
            foreach (Node child in current.GetChildren())
            {
                if (child.Name.ToString() == parts[i])
                {
                    current = child;
                    found = true;
                    break;
                }
            }
            if (!found) return null;
        }
        return current;
    }

    /// <summary>Get the scene path of a node relative to edited scene root (e.g. "/World/Enemy").</summary>
    public static string GetScenePath(Node node)
    {
        var root = EditorInterface.Singleton.GetEditedSceneRoot();
        if (root == null || node == root) return "/" + node.Name;

        var parts = new System.Collections.Generic.List<string>();
        var current = node;
        while (current != null && current != root.GetParent())
        {
            parts.Insert(0, current.Name.ToString());
            if (current == root) break;
            current = current.GetParent();
        }
        return "/" + string.Join("/", parts);
    }
}
