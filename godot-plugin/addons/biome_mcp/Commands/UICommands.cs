using System;
using System.Text;
using Godot;

/// <summary>UI hierarchy snapshot commands. Runs on Godot main thread.</summary>
public static class UICommands
{
    public static string Handle(string json)
    {
        var id  = JsonHelper.ExtractString(json, "id");
        var cmd = JsonHelper.ExtractString(json, "cmd");
        try
        {
            return cmd switch
            {
                "ui_snapshot"          => UISnapshot(id, json),
                "click_button_by_text" => ClickButtonByText(id, json),
                "click_control"        => ClickControl(id, json),
                _                      => JsonHelper.Error(id, $"Unknown ui cmd: {cmd}"),
            };
        }
        catch (Exception ex)
        {
            return JsonHelper.Error(id, ex.Message);
        }
    }

    private static string UISnapshot(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        Node? root;
        if (string.IsNullOrEmpty(path))
        {
            root = EditorInterface.Singleton.GetEditedSceneRoot();
            if (root == null) return JsonHelper.Error(id, "No scene open");
        }
        else
        {
            root = NodeHelper.FindByPath(path);
            if (root == null) return JsonHelper.Error(id, $"Node not found: {path}");
        }

        var sb = new StringBuilder();
        WalkControl(root, sb, 0);
        return JsonHelper.Ok(id, sb.Length > 0 ? sb.ToString().TrimEnd() : "(no Control nodes found)");
    }

    private static string ClickButtonByText(string id, string json)
    {
        var text = JsonHelper.ExtractString(json, "text");
        var root = EditorInterface.Singleton.GetEditedSceneRoot();
        if (root == null) return JsonHelper.Error(id, "No scene open");

        var button = FindButtonByText(root, text);
        if (button == null) return JsonHelper.Error(id, $"Button with text '{text}' not found");

        button.EmitSignal(Button.SignalName.Pressed);
        return JsonHelper.Ok(id, $"clicked: {button.Name} (text='{text}')");
    }

    private static Button? FindButtonByText(Node node, string text)
    {
        if (node is Button btn && btn.Text == text) return btn;
        foreach (Node child in node.GetChildren())
        {
            var found = FindButtonByText(child, text);
            if (found != null) return found;
        }
        return null;
    }

    private static string ClickControl(string id, string json)
    {
        var path = JsonHelper.ExtractString(json, "path");
        var node = NodeHelper.FindByPath(path);
        if (node == null) return JsonHelper.Error(id, $"Node not found: {path}");
        if (node is not Control ctrl) return JsonHelper.Error(id, $"Node at {path} is not a Control");

        if (ctrl is Button btn)
            btn.EmitSignal(Button.SignalName.Pressed);
        else
        {
            var ev = new InputEventMouseButton
            {
                ButtonIndex = MouseButton.Left,
                Pressed = true,
            };
            ctrl.GuiInput(ev);
        }
        return JsonHelper.Ok(id, $"clicked: {path}");
    }

    private static void WalkControl(Node node, StringBuilder sb, int depth)
    {
        if (node is Control ctrl)
        {
            var indent = new string(' ', depth * 2);
            var rect   = ctrl.GetRect();
            sb.AppendLine(
                $"{indent}{ctrl.Name} [{ctrl.GetClass()}]"
                + $" rect=({(int)rect.Position.X},{(int)rect.Position.Y},{(int)rect.Size.X},{(int)rect.Size.Y})");
        }
        foreach (Node child in node.GetChildren())
            WalkControl(child, sb, depth + (node is Control ? 1 : 0));
    }
}
