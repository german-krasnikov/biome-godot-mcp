using System;
using System.Collections.Generic;
using System.Linq;
using Godot;

[Tool]
public partial class BiomeMCPSettingsWindow : VBoxContainer
{
    private static readonly HashSet<string> VisualTools = new()
    {
        "godot_screenshot", "screenshot_game", "render_probe",
        "debug_draw", "compare_screenshots", "ui_snapshot",
    };

    private readonly Dictionary<string, CheckBox> _toolChecks = new();
    private Label? _statusLabel;

    public override void _EnterTree()
    {
        Name = $"{BiomeLabel.DisplayName} Settings";
        SizeFlagsVertical = SizeFlags.ExpandFill;
        SizeFlagsHorizontal = SizeFlags.ExpandFill;
        BuildUI();
    }

    private void BuildUI()
    {
        var tabs = new TabContainer
        {
            SizeFlagsVertical = SizeFlags.ExpandFill,
            SizeFlagsHorizontal = SizeFlags.ExpandFill,
        };
        tabs.AddChild(BuildGeneralTab());
        tabs.AddChild(BuildToolsTab());
        AddChild(tabs);
    }

    private Control BuildGeneralTab()
    {
        var margin = new MarginContainer { Name = "General" };
        margin.AddThemeConstantOverride("margin_left", 12);
        margin.AddThemeConstantOverride("margin_right", 12);
        margin.AddThemeConstantOverride("margin_top", 12);
        margin.AddThemeConstantOverride("margin_bottom", 12);

        var page = new VBoxContainer();
        page.AddThemeConstantOverride("separation", 8);

        var portRow = new HBoxContainer();
        portRow.AddThemeConstantOverride("separation", 8);
        portRow.AddChild(new Label { Text = "Port", CustomMinimumSize = new Vector2(100, 0) });
        var portSpin = new SpinBox
        {
            MinValue = SettingsSchema.PortMin,
            MaxValue = SettingsSchema.PortMax,
            Value = BiomeMCPSettings.GetPort(),
            Step = 1,
            SizeFlagsHorizontal = SizeFlags.ExpandFill,
        };
        portSpin.ValueChanged += v => BiomeMCPSettings.SetPort((int)v);
        portRow.AddChild(portSpin);
        page.AddChild(portRow);

        var secRow = new HBoxContainer();
        secRow.AddThemeConstantOverride("separation", 8);
        secRow.AddChild(new Label { Text = "Security", CustomMinimumSize = new Vector2(100, 0) });
        var secOpt = new OptionButton { SizeFlagsHorizontal = SizeFlags.ExpandFill };
        foreach (var lvl in SettingsSchema.SecurityLevelValues)
            secOpt.AddItem(lvl);
        var idx = Array.IndexOf(SettingsSchema.SecurityLevelValues, BiomeMCPSettings.GetSecurityLevel());
        secOpt.Selected = Mathf.Max(0, idx);
        secOpt.ItemSelected += i =>
            BiomeMCPSettings.SetSecurityLevel(SettingsSchema.SecurityLevelValues[(int)i]);
        secRow.AddChild(secOpt);
        page.AddChild(secRow);

        page.AddChild(new HSeparator());

        var mutCb = new CheckBox
        {
            Text = "Allow scene mutations",
            ButtonPressed = BiomeMCPSettings.GetMutationMode(),
        };
        mutCb.Toggled += v => BiomeMCPSettings.SetMutationMode(v);
        page.AddChild(mutCb);

        var emojiCb = new CheckBox
        {
            Text = "Use emoji label (🧬)",
            ButtonPressed = BiomeLabel.UseEmoji,
        };
        emojiCb.Toggled += v => BiomeLabel.UseEmoji = v;
        page.AddChild(emojiCb);

        margin.AddChild(page);
        return margin;
    }

    private Control BuildToolsTab()
    {
        var margin = new MarginContainer
        {
            Name = "Tools",
            SizeFlagsVertical = SizeFlags.ExpandFill,
        };
        margin.AddThemeConstantOverride("margin_left", 12);
        margin.AddThemeConstantOverride("margin_right", 12);
        margin.AddThemeConstantOverride("margin_top", 8);
        margin.AddThemeConstantOverride("margin_bottom", 8);

        var page = new VBoxContainer { SizeFlagsVertical = SizeFlags.ExpandFill };
        page.AddThemeConstantOverride("separation", 6);

        var presetRow = new HBoxContainer();
        presetRow.AddThemeConstantOverride("separation", 6);
        foreach (var name in SettingsSchema.PresetNames)
        {
            var btn = new Button { Text = name };
            var captured = name;
            btn.Pressed += () => ApplyPreset(captured);
            presetRow.AddChild(btn);
        }
        page.AddChild(presetRow);

        _statusLabel = new Label { Modulate = new Color(1f, 1f, 1f, 0.7f) };
        page.AddChild(_statusLabel);
        page.AddChild(new HSeparator());

        var scroll = new ScrollContainer
        {
            SizeFlagsVertical = SizeFlags.ExpandFill,
            SizeFlagsHorizontal = SizeFlags.ExpandFill,
            CustomMinimumSize = new Vector2(0, 200),
        };
        var list = new VBoxContainer { SizeFlagsHorizontal = SizeFlags.ExpandFill };
        list.AddThemeConstantOverride("separation", 2);
        scroll.AddChild(list);

        var categories = ToolRoster.Rows
            .Where(r => !ToolRoster.PythonOnly.Contains(r.Name))
            .GroupBy(r => r.Category)
            .OrderBy(g => g.Key);

        foreach (var group in categories)
        {
            list.AddChild(new Label
            {
                Text = $"  {group.Key}",
                ThemeTypeVariation = "HeaderSmall",
            });

            foreach (var (_, toolName) in group)
            {
                var cb = new CheckBox
                {
                    Text = toolName,
                    ButtonPressed = BiomeMCPSettings.IsToolEnabled(toolName),
                };
                var cap = toolName;
                cb.Toggled += v =>
                {
                    BiomeMCPSettings.SetToolEnabled(cap, v);
                    UpdateStatusLabel();
                };
                _toolChecks[toolName] = cb;
                list.AddChild(cb);
            }

            list.AddChild(new HSeparator());
        }

        page.AddChild(scroll);
        margin.AddChild(page);
        UpdateStatusLabel();
        return margin;
    }

    private void UpdateStatusLabel()
    {
        if (_statusLabel == null) return;
        int enabled = _toolChecks.Count(kv => kv.Value.ButtonPressed);
        _statusLabel.Text = $"{enabled} of {_toolChecks.Count} tools enabled";
    }

    private void ApplyPreset(string preset)
    {
        foreach (var (tool, cb) in _toolChecks)
        {
            bool enabled = preset switch
            {
                "Minimal" => false,
                "NoVisuals" => !VisualTools.Contains(tool),
                _ => true,
            };
            BiomeMCPSettings.SetToolEnabled(tool, enabled);
            cb.SetPressedNoSignal(enabled);
        }
        UpdateStatusLabel();
    }
}
