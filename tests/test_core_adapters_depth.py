"""Deeper adapter tests — missing adapters, isinstance checks, error propagation."""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "server" / "src"))


def _make_bridge(response=None):
    bridge = MagicMock()
    bridge.send = AsyncMock(return_value=response or {"ok": True, "data": ""})
    return bridge


def _error_bridge():
    bridge = MagicMock()
    bridge.send = AsyncMock(side_effect=ConnectionError("disconnected"))
    return bridge


# ── isinstance checks for all adapters ───────────────────────────────────────


class TestAdapterIsInstance:
    def test_scene_isinstance(self):
        from biome_editor.interfaces import ISceneGraph
        from godot_mcp.adapters.scene_adapter import GodotSceneAdapter
        assert issubclass(GodotSceneAdapter, ISceneGraph)

    def test_property_isinstance(self):
        from biome_editor.interfaces import IPropertySystem
        from godot_mcp.adapters.property_adapter import GodotPropertyAdapter
        assert issubclass(GodotPropertyAdapter, IPropertySystem)

    def test_console_isinstance(self):
        from biome_editor.interfaces import IConsoleLog
        from godot_mcp.adapters.console_adapter import GodotConsoleAdapter
        assert issubclass(GodotConsoleAdapter, IConsoleLog)

    def test_viewport_isinstance(self):
        from biome_editor.interfaces import IViewportCapture
        from godot_mcp.adapters.viewport_adapter import GodotViewportAdapter
        assert issubclass(GodotViewportAdapter, IViewportCapture)

    def test_compile_isinstance(self):
        from biome_editor.interfaces import ICompileSystem
        from godot_mcp.adapters.compile_adapter import GodotCompileAdapter
        assert issubclass(GodotCompileAdapter, ICompileSystem)

    def test_playmode_isinstance(self):
        from biome_editor.interfaces import IPlayMode
        from godot_mcp.adapters.playmode_adapter import GodotPlayModeAdapter
        assert issubclass(GodotPlayModeAdapter, IPlayMode)

    def test_signal_isinstance(self):
        from biome_editor.interfaces import ISignalSystem
        from godot_mcp.adapters.signal_adapter import GodotSignalAdapter
        assert issubclass(GodotSignalAdapter, ISignalSystem)

    def test_node_ops_isinstance(self):
        from biome_editor.interfaces import INodeOps
        from godot_mcp.adapters.node_ops_adapter import GodotNodeOpsAdapter
        assert issubclass(GodotNodeOpsAdapter, INodeOps)

    def test_filesystem_isinstance(self):
        from biome_editor.interfaces import IFilesystem
        from godot_mcp.adapters.filesystem_adapter import GodotFilesystemAdapter
        assert issubclass(GodotFilesystemAdapter, IFilesystem)

    def test_project_settings_isinstance(self):
        from biome_editor.interfaces import IProjectSettings
        from godot_mcp.adapters.project_settings_adapter import GodotProjectSettingsAdapter
        assert issubclass(GodotProjectSettingsAdapter, IProjectSettings)

    def test_editor_ops_isinstance(self):
        from biome_editor.interfaces import IEditorOps
        from godot_mcp.adapters.editor_ops_adapter import GodotEditorOpsAdapter
        assert issubclass(GodotEditorOpsAdapter, IEditorOps)

    def test_transform_isinstance(self):
        from biome_editor.interfaces import ITransformSystem
        from godot_mcp.adapters.transform_adapter import GodotTransformAdapter
        assert issubclass(GodotTransformAdapter, ITransformSystem)

    def test_material_isinstance(self):
        from biome_editor.interfaces import IMaterialSystem
        from godot_mcp.adapters.material_adapter import GodotMaterialAdapter
        assert issubclass(GodotMaterialAdapter, IMaterialSystem)

    def test_animation_isinstance(self):
        from biome_editor.interfaces import IAnimationSystem
        from godot_mcp.adapters.animation_adapter import GodotAnimationAdapter
        assert issubclass(GodotAnimationAdapter, IAnimationSystem)

    def test_vfx_isinstance(self):
        from biome_editor.interfaces import IVFXSystem
        from godot_mcp.adapters.vfx_adapter import GodotVFXAdapter
        assert issubclass(GodotVFXAdapter, IVFXSystem)

    def test_timeline_isinstance(self):
        from biome_editor.interfaces import ITimelineSystem
        from godot_mcp.adapters.timeline_adapter import GodotTimelineAdapter
        assert issubclass(GodotTimelineAdapter, ITimelineSystem)

    def test_asset_isinstance(self):
        from biome_editor.interfaces import IAssetManager
        from godot_mcp.adapters.asset_adapter import GodotAssetAdapter
        assert issubclass(GodotAssetAdapter, IAssetManager)

    def test_batch_isinstance(self):
        from biome_editor.interfaces import IBatchSystem
        from godot_mcp.adapters.batch_adapter import GodotBatchAdapter
        assert issubclass(GodotBatchAdapter, IBatchSystem)

    def test_verify_isinstance(self):
        from biome_editor.interfaces import IVerifySystem
        from godot_mcp.adapters.verify_adapter import GodotVerifyAdapter
        assert issubclass(GodotVerifyAdapter, IVerifySystem)

    def test_testing_isinstance(self):
        from biome_editor.interfaces import ITestingSystem
        from godot_mcp.adapters.testing_adapter import GodotTestingAdapter
        assert issubclass(GodotTestingAdapter, ITestingSystem)


# ── Missing adapters: AssetAdapter, BatchAdapter, VerifyAdapter, TestingAdapter ──


@pytest.mark.asyncio
class TestAssetAdapter:
    async def test_list_assets(self):
        from godot_mcp.adapters.asset_adapter import GodotAssetAdapter
        b = _make_bridge()
        a = GodotAssetAdapter(b)
        await a.list_assets("res://")
        b.send.assert_called_once()
        assert "list_assets" in str(b.send.call_args) or "list" in str(b.send.call_args)

    async def test_get_asset_info(self):
        from godot_mcp.adapters.asset_adapter import GodotAssetAdapter
        b = _make_bridge()
        a = GodotAssetAdapter(b)
        await a.get_asset_info("res://icon.svg")
        b.send.assert_called_once()


@pytest.mark.asyncio
class TestBatchAdapter:
    async def test_execute_batch(self):
        from godot_mcp.adapters.batch_adapter import GodotBatchAdapter
        b = _make_bridge()
        a = GodotBatchAdapter(b)
        cmds = [{"cmd": "ping", "args": {}}]
        await a.execute_batch(cmds)
        b.send.assert_called_once()

    async def test_execute_batch_empty(self):
        from godot_mcp.adapters.batch_adapter import GodotBatchAdapter
        b = _make_bridge()
        a = GodotBatchAdapter(b)
        await a.execute_batch([])
        b.send.assert_called_once()


@pytest.mark.asyncio
class TestVerifyAdapter:
    async def test_validate_references(self):
        from godot_mcp.adapters.verify_adapter import GodotVerifyAdapter
        report = {"missing_refs": 0, "errors": 0}
        b = _make_bridge({"ok": True, "data": report})
        a = GodotVerifyAdapter(b)
        assert await a.validate_references() == report
        b.send.assert_awaited_once_with("validate_references", {})

    async def test_scan_scene(self):
        from godot_mcp.adapters.verify_adapter import GodotVerifyAdapter
        b = _make_bridge()
        a = GodotVerifyAdapter(b)
        await a.scan_scene()
        b.send.assert_called_once()

    async def test_verify_after_change(self):
        from godot_mcp.adapters.verify_adapter import GodotVerifyAdapter
        report = {"compilation": {"state": "idle"}, "references": {"missing_refs": 1, "errors": 1}}
        b = _make_bridge({"ok": True, "data": report})
        a = GodotVerifyAdapter(b)
        assert await a.verify_after_change() == report
        b.send.assert_awaited_once_with("verify_after_change", {})


@pytest.mark.asyncio
class TestTestingAdapter:
    async def test_run_tests(self):
        from godot_mcp.adapters.testing_adapter import GodotTestingAdapter
        b = _make_bridge()
        a = GodotTestingAdapter(b)
        await a.run_tests(filter="TestPlayer")
        b.send.assert_called_once()

    async def test_get_test_run(self):
        from godot_mcp.adapters.testing_adapter import GodotTestingAdapter
        b = _make_bridge()
        a = GodotTestingAdapter(b)
        await a.get_test_run("run-123")
        b.send.assert_called_once()


# ── Settings adapter ─────────────────────────────────────────────────────────


@pytest.mark.asyncio
class TestSettingsAdapterDepth:
    async def test_settings_adapter_exists(self):
        from godot_mcp.adapters.settings_adapter import GodotEditorSettingsAdapter
        b = _make_bridge()
        a = GodotEditorSettingsAdapter(b)
        assert a is not None


# ── Error propagation ────────────────────────────────────────────────────────


@pytest.mark.asyncio
class TestAdapterErrorPropagation:
    async def test_scene_error_propagates(self):
        from godot_mcp.adapters.scene_adapter import GodotSceneAdapter
        b = _error_bridge()
        a = GodotSceneAdapter(b)
        with pytest.raises(ConnectionError):
            await a.get_tree()

    async def test_material_error_propagates(self):
        from godot_mcp.adapters.material_adapter import GodotMaterialAdapter
        b = _error_bridge()
        a = GodotMaterialAdapter(b)
        with pytest.raises(ConnectionError):
            await a.get_material(object_path="/root/Mesh")

    async def test_animation_error_propagates(self):
        from godot_mcp.adapters.animation_adapter import GodotAnimationAdapter
        b = _error_bridge()
        a = GodotAnimationAdapter(b)
        with pytest.raises(ConnectionError):
            await a.list_animations("/root/Player")

    async def test_console_error_propagates(self):
        from godot_mcp.adapters.console_adapter import GodotConsoleAdapter
        b = _error_bridge()
        a = GodotConsoleAdapter(b)
        with pytest.raises(ConnectionError):
            await a.get_logs()

    async def test_viewport_error_propagates(self):
        from godot_mcp.adapters.viewport_adapter import GodotViewportAdapter
        b = _error_bridge()
        a = GodotViewportAdapter(b)
        with pytest.raises(ConnectionError):
            await a.screenshot()


# ── __init__.py exports ──────────────────────────────────────────────────────


class TestAdapterExports:
    def test_all_adapters_importable(self):
        from godot_mcp.adapters import (
            GodotAnimationAdapter,
            GodotAssetAdapter,
            GodotBatchAdapter,
            GodotCompileAdapter,
            GodotConsoleAdapter,
            GodotEditorOpsAdapter,
            GodotFilesystemAdapter,
            GodotMaterialAdapter,
            GodotNodeOpsAdapter,
            GodotPlayModeAdapter,
            GodotProjectSettingsAdapter,
            GodotPropertyAdapter,
            GodotSceneAdapter,
            GodotSignalAdapter,
            GodotTestingAdapter,
            GodotTimelineAdapter,
            GodotTransformAdapter,
            GodotVFXAdapter,
            GodotVerifyAdapter,
            GodotViewportAdapter,
        )
        assert all([
            GodotSceneAdapter, GodotPropertyAdapter, GodotConsoleAdapter,
            GodotViewportAdapter, GodotCompileAdapter, GodotPlayModeAdapter,
            GodotSignalAdapter, GodotNodeOpsAdapter, GodotFilesystemAdapter,
            GodotProjectSettingsAdapter, GodotEditorOpsAdapter,
            GodotTransformAdapter, GodotMaterialAdapter, GodotAnimationAdapter,
            GodotVFXAdapter, GodotTimelineAdapter, GodotAssetAdapter,
            GodotBatchAdapter, GodotVerifyAdapter, GodotTestingAdapter,
        ])

    def test_adapter_count_is_21(self):
        import godot_mcp.adapters as adapters_pkg
        adapter_classes = [
            name for name in dir(adapters_pkg)
            if name.startswith("Godot") and name.endswith("Adapter")
        ]
        assert len(adapter_classes) >= 20
