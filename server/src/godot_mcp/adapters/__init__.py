"""Adapter package — ABC-compliant wrappers over GodotBridge."""
from .asset_adapter import GodotAssetAdapter
from .batch_adapter import GodotBatchAdapter
from .scene_adapter import GodotSceneAdapter
from .property_adapter import GodotPropertyAdapter
from .console_adapter import GodotConsoleAdapter
from .viewport_adapter import GodotViewportAdapter
from .compile_adapter import GodotCompileAdapter
from .playmode_adapter import GodotPlayModeAdapter
from .signal_adapter import GodotSignalAdapter
from .node_ops_adapter import GodotNodeOpsAdapter
from .filesystem_adapter import GodotFilesystemAdapter
from .project_settings_adapter import GodotProjectSettingsAdapter
from .settings_adapter import GodotEditorSettingsAdapter
from .editor_ops_adapter import GodotEditorOpsAdapter
from .transform_adapter import GodotTransformAdapter
from .material_adapter import GodotMaterialAdapter
from .animation_adapter import GodotAnimationAdapter
from .vfx_adapter import GodotVFXAdapter
from .testing_adapter import GodotTestingAdapter
from .timeline_adapter import GodotTimelineAdapter
from .verify_adapter import GodotVerifyAdapter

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
