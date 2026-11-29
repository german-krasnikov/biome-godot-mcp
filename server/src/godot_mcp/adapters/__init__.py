"""Adapter package — ABC-compliant wrappers over GodotBridge."""
from .animation_adapter import GodotAnimationAdapter
from .asset_adapter import GodotAssetAdapter
from .batch_adapter import GodotBatchAdapter
from .compile_adapter import GodotCompileAdapter
from .console_adapter import GodotConsoleAdapter
from .editor_ops_adapter import GodotEditorOpsAdapter
from .filesystem_adapter import GodotFilesystemAdapter
from .material_adapter import GodotMaterialAdapter
from .node_ops_adapter import GodotNodeOpsAdapter
from .playmode_adapter import GodotPlayModeAdapter
from .project_settings_adapter import GodotProjectSettingsAdapter
from .property_adapter import GodotPropertyAdapter
from .scene_adapter import GodotSceneAdapter
from .settings_adapter import GodotEditorSettingsAdapter
from .signal_adapter import GodotSignalAdapter
from .testing_adapter import GodotTestingAdapter
from .timeline_adapter import GodotTimelineAdapter
from .transform_adapter import GodotTransformAdapter
from .verify_adapter import GodotVerifyAdapter
from .vfx_adapter import GodotVFXAdapter
from .viewport_adapter import GodotViewportAdapter

__all__ = [
    "GodotAssetAdapter",
    "GodotBatchAdapter",
    "GodotSceneAdapter",
    "GodotPropertyAdapter",
    "GodotConsoleAdapter",
    "GodotViewportAdapter",
    "GodotCompileAdapter",
    "GodotPlayModeAdapter",
    "GodotSignalAdapter",
    "GodotNodeOpsAdapter",
    "GodotFilesystemAdapter",
    "GodotProjectSettingsAdapter",
    "GodotEditorSettingsAdapter",
    "GodotEditorOpsAdapter",
    "GodotTransformAdapter",
    "GodotMaterialAdapter",
    "GodotAnimationAdapter",
    "GodotVFXAdapter",
    "GodotTestingAdapter",
    "GodotTimelineAdapter",
    "GodotVerifyAdapter",
]
