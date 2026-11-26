using System;
using System.Collections.Generic;
using Godot;

/// <summary>Settings dock: port, security level, mutation mode, per-tool toggles and presets.</summary>
[Tool]
public partial class BiomeMCPSettingsWindow : VBoxContainer
{
    private static readonly HashSet<string> VisualTools = new()
    {
        "godot_screenshot", "screenshot_game", "render_probe",
        "debug_draw", "compare_screenshots", "ui_snapshot",
    };

    private readonly Dictionary<string, CheckBox> _toolChecks = new();

    public override void _Ready() => BuildUI();

    private void BuildUI()
    {
        AddChild(new Label { Text = "BiomeMCP Settings" });
        AddChild(new HSeparator());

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
        AddChild(portRow);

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
        AddChild(secRow);

        // Mutation mode
        var mutCb = new CheckBox
        {
            Text          = "Mutation Mode",
            ButtonPressed = BiomeMCPSettings.GetMutationMode(),
        };
        mutCb.Toggled += v => BiomeMCPSettings.SetMutationMode(v);
        AddChild(mutCb);

        AddChild(new HSeparator());

        // Presets
        AddChild(new Label { Text = "Presets:" });
        var presetRow = new HBoxContainer();
        foreach (var name in SettingsSchema.PresetNames)
        {
            var btn      = new Button { Text = name };
            var captured = name;
            btn.Pressed += () => ApplyPreset(captured);
            presetRow.AddChild(btn);
        }
        AddChild(presetRow);

        AddChild(new HSeparator());

        // Tool list (bridge-side tools only)
        AddChild(new Label { Text = "Tools:" });
        var scroll   = new ScrollContainer { CustomMinimumSize = new Vector2(0, 180) };
        var toolList = new VBoxContainer();
        scroll.AddChild(toolList);

        foreach (var tool in ToolRoster.All)
        {
            if (ToolRoster.PythonOnly.Contains(tool)) continue;
            var cb = new CheckBox
            {
                Text          = tool,
                ButtonPressed = BiomeMCPSettings.IsToolEnabled(tool),
            };
            var captured = tool;
            cb.Toggled += v => BiomeMCPSettings.SetToolEnabled(captured, v);
            _toolChecks[tool] = cb;
            toolList.AddChild(cb);
        }

        AddChild(scroll);
    }

    private void ApplyPreset(string preset)
    {
        foreach (var (tool, cb) in _toolChecks)
        {
            bool enabled = preset switch
            {
                "Minimal"   => false,
                "NoVisuals" => !VisualTools.Contains(tool),
                _           => true,   // Full
            };
            BiomeMCPSettings.SetToolEnabled(tool, enabled);
            cb.SetPressedNoSignal(enabled);
        }
    }
}
