"""Extended diagnostics: combine scene tree size, asset count, project settings, perf."""
_bridge = None


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def doctor_extended() -> str:
    """Extended diagnostics: scene size, asset count, project settings, perf monitors."""
    parts: list[str] = []

    async def _fetch(cmd: str, args: dict, label: str) -> None:
        try:
            res = await _bridge.send(cmd, args)
            data = res.get("data", "")
            parts.append(f"[{label}]\n{data}")
        except Exception as ex:  # noqa: BLE001
            parts.append(f"[{label}]\nerr: {ex}")

    await _fetch("get_scene_tree", {"depth": 2}, "scene")
    await _fetch("get_project_path", {}, "project_path")
    await _fetch("get_performance_monitors", {}, "performance")
    await _fetch("get_script_errors", {"path": ""}, "script_errors")

    return "\n\n".join(parts)
