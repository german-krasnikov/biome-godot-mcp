using System;
using System.Collections.Generic;
using System.Linq;
using Godot;

/// <summary>Settings window with tabs: General, Tools (grouped by category), Presets.</summary>
[Tool]
public partial class BiomeMCPSettingsWindow : VBoxContainer
{
    private static readonly HashSet<string> VisualTools = new()
    {
        "godot_screenshot", "screenshot_game", "render_probe",
        "debug_draw", "compare_screenshots", "ui_snapshot",
    };

    private readonly Dictionary<string, CheckBox> _toolChecks = new();

    public override void _EnterTree()
    {
        Name = $"{BiomeLabel.DisplayName} Settings";
        BuildUI();
    }

    private void BuildUI()
    {
        var tabs = new TabContainer { SizeFlagsVertical = SizeFlags.ExpandFill };

        tabs.AddChild(BuildGeneralTab());
        tabs.AddChild(BuildToolsTab());

        AddChild(tabs);
    }

    private Control BuildGeneralTab()
    {
        var page = new VBoxContainer { Name = "General" };

        // Port
        var portRow = new HBoxContainer();
        portRow.AddChild(new Label { Text = "Port:" });
        var portSpin = new SpinBox
        {
            MinValue = SettingsSchema.PortMin,
            MaxValue = SettingsSchema.PortMax,
            Value    = BiomeMCPSettings.GetPort(),
            Step     = 1,
        };
        portSpin.ValueChanged += v => BiomeMCPSettings.SetPort((int)v);
        portRow.AddChild(portSpin);
        page.AddChild(portRow);

        // Security level
        var secRow = new HBoxContainer();
        secRow.AddChild(new Label { Text = "Security:" });
        var secOpt = new OptionButton();
        foreach (var lvl in SettingsSchema.SecurityLevelValues)
            secOpt.AddItem(lvl);
        var idx = Array.IndexOf(SettingsSchema.SecurityLevelValues, BiomeMCPSettings.GetSecurityLevel());
        secOpt.Selected = Mathf.Max(0, idx);
        secOpt.ItemSelected += i =>
            BiomeMCPSettings.SetSecurityLevel(SettingsSchema.SecurityLevelValues[(int)i]);
        secRow.AddChild(secOpt);
        page.AddChild(secRow);

        // Mutation mode
        var mutCb = new CheckBox
        {
            Text          = "Mutation Mode",
            ButtonPressed = BiomeMCPSettings.GetMutationMode(),
        };
        mutCb.Toggled += v => BiomeMCPSettings.SetMutationMode(v);
        page.AddChild(mutCb);

        // Emoji label
        var emojiCb = new CheckBox
        {
            Text          = "Use emoji label",
            ButtonPressed = BiomeLabel.UseEmoji,
        };
        emojiCb.Toggled += v => BiomeLabel.UseEmoji = v;
        page.AddChild(emojiCb);

        return page;
    }

    private Control BuildToolsTab()
    {
        var page = new VBoxContainer { Name = "Tools" };

        // Presets row
        var presetRow = new HBoxContainer();
        foreach (var name in SettingsSchema.PresetNames)
        {
            var btn      = new Button { Text = name };
            var captured = name;
            btn.Pressed += () => ApplyPreset(captured);
            presetRow.AddChild(btn);
        }
        page.AddChild(presetRow);
        page.AddChild(new HSeparator());

        // Tools grouped by category
        var scroll = new ScrollContainer { SizeFlagsVertical = SizeFlags.ExpandFill };
        var list   = new VBoxContainer();
        scroll.AddChild(list);

        var categories = ToolRoster.Rows
            .Where(r => !ToolRoster.PythonOnly.Contains(r.Name))
            .GroupBy(r => r.Category)
            .OrderBy(g => g.Key);

        foreach (var group in categories)
        {
            var header = new Label
            {
                Text = group.Key,
                ThemeTypeVariation = "HeaderSmall",
            };
            list.AddChild(header);

            foreach (var (_, toolName) in group)
            {
                var cb = new CheckBox
                {
                    Text          = toolName,
                    ButtonPressed = BiomeMCPSettings.IsToolEnabled(toolName),
                };
                var cap = toolName;
                cb.Toggled += v => BiomeMCPSettings.SetToolEnabled(cap, v);
                _toolChecks[toolName] = cb;
                list.AddChild(cb);
            }

            list.AddChild(new HSeparator());
        }

        page.AddChild(scroll);
        return page;
    }

    private void ApplyPreset(string preset)
    {
        foreach (var (tool, cb) in _toolChecks)
        {
            bool enabled = preset switch
            {
                "Minimal"   => false,
                "NoVisuals" => !VisualTools.Contains(tool),
                _           => true,
            };
            BiomeMCPSettings.SetToolEnabled(tool, enabled);
            cb.SetPressedNoSignal(enabled);
        }
    }
}
