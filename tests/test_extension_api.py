"""TDD tests for P1.5 GDScript Extension API.

Checks:
1. ExtensionRegistry.cs exists in Extensions/ subdirectory
2. ExtensionRegistry has Register, Unregister, TryDispatch methods
3. BiomeMCPExtension.gd exists
4. BiomeMCPExtension.gd has _get_commands and _handle_command
5. CommandRouter falls through to ExtensionRegistry before "Unknown command"
6. example/custom_extension.gd exists
7. No Unity references in new files
"""
from pathlib import Path

PLUGIN_ROOT = Path(__file__).parent.parent / "godot-plugin" / "addons" / "biome_mcp"
EXT_DIR = PLUGIN_ROOT / "Extensions"
EXAMPLES_DIR = Path(__file__).parent.parent / "godot-plugin" / "examples"


class TestExtensionRegistryExists:
    def test_extensions_dir_exists(self):
        assert EXT_DIR.exists(), f"Missing directory: {EXT_DIR}"

    def test_extension_registry_file_exists(self):
        assert (EXT_DIR / "ExtensionRegistry.cs").exists()


class TestExtensionRegistryContent:
    def _read(self) -> str:
        return (EXT_DIR / "ExtensionRegistry.cs").read_text(encoding="utf-8")

    def test_has_register_method(self):
        assert "Register(" in self._read()

    def test_has_unregister_method(self):
        assert "Unregister(" in self._read()

    def test_has_try_dispatch_method(self):
        assert "TryDispatch(" in self._read()

    def test_uses_callable(self):
        assert "Callable" in self._read()

    def test_has_clear_method(self):
        assert "Clear()" in self._read()

    def test_no_unity_references(self):
        content = self._read()
        assert "using UnityEngine" not in content
        assert "using UnityEditor" not in content

    def test_uses_godot(self):
        """ExtensionRegistry uses Godot.Callable — must import Godot."""
        assert "using Godot" in self._read()


class TestBiomeMCPExtensionGd:
    def _read(self) -> str:
        return (PLUGIN_ROOT / "BiomeMCPExtension.gd").read_text(encoding="utf-8")

    def test_file_exists(self):
        assert (PLUGIN_ROOT / "BiomeMCPExtension.gd").exists()

    def test_has_tool_annotation(self):
        assert "@tool" in self._read()

    def test_has_class_name(self):
        assert "class_name BiomeMCPExtension" in self._read()

    def test_extends_node(self):
        assert "extends Node" in self._read()

    def test_has_get_commands(self):
        assert "_get_commands" in self._read()

    def test_has_handle_command(self):
        assert "_handle_command" in self._read()

    def test_get_commands_returns_array(self):
        assert "Array" in self._read() or "-> Array" in self._read()

    def test_registers_in_enter_tree(self):
        assert "_enter_tree" in self._read()

    def test_unregisters_in_exit_tree(self):
        assert "_exit_tree" in self._read()


class TestCommandRouterExtensionFallthrough:
    def _read(self) -> str:
        return (PLUGIN_ROOT / "CommandRouter.cs").read_text(encoding="utf-8")

    def test_uses_extension_registry(self):
        assert "ExtensionRegistry" in self._read()

    def test_calls_try_dispatch(self):
        assert "TryDispatch" in self._read()

    def test_unknown_command_still_exists_as_fallback(self):
        assert "Unknown command" in self._read()


class TestExampleExtension:
    def test_examples_dir_exists(self):
        assert EXAMPLES_DIR.exists(), f"Missing: {EXAMPLES_DIR}"

    def test_custom_extension_gd_exists(self):
        assert (EXAMPLES_DIR / "custom_extension.gd").exists()

    def _read(self) -> str:
        return (EXAMPLES_DIR / "custom_extension.gd").read_text(encoding="utf-8")

    def test_has_tool_annotation(self):
        assert "@tool" in self._read()

    def test_extends_biome_mcp_extension(self):
        assert "BiomeMCPExtension" in self._read()

    def test_overrides_get_commands(self):
        assert "_get_commands" in self._read()

    def test_overrides_handle_command(self):
        assert "_handle_command" in self._read()

    def test_returns_command_name(self):
        assert "my_custom_command" in self._read()
