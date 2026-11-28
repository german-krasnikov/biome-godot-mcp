"""GodotEditorSettingsAdapter — IEditorSettings backed by GodotBridge."""
from __future__ import annotations

try:
    from biome_editor.interfaces import IEditorSettings, SecurityLevel, ToolPreset
except ImportError:
    from abc import ABC as IEditorSettings
    from enum import Enum

    class SecurityLevel(Enum):
        Standard = "Standard"

    class ToolPreset(Enum):
        Full = "Full"


class GodotEditorSettingsAdapter(IEditorSettings):

    def __init__(self, bridge) -> None:
        self._bridge = bridge

    def get_port(self) -> int:
        return self._bridge.port

    def set_port(self, port: int) -> None:
        self._bridge.port = port

    def get_security_level(self) -> SecurityLevel:
        return SecurityLevel.Standard

    def set_security_level(self, level: SecurityLevel) -> None:
        pass  # Godot plugin doesn't expose security level via TCP

    def is_tool_enabled(self, tool_name: str) -> bool:
        return True  # all tools enabled by default in Godot

    def set_tool_enabled(self, tool_name: str, enabled: bool) -> None:
        pass  # would need bridge command for editor-side toggle

    def get_tool_names(self) -> list[str]:
        return []  # populated at runtime from DSL catalog

    def get_catalog_categories(self) -> dict[str, list[str]]:
        return {}  # populated at runtime from DSL catalog

    def apply_preset(self, preset: ToolPreset) -> None:
        pass  # Godot plugin doesn't support presets yet
