"""Template application tool — applies predefined scene templates."""
from pathlib import Path

_bridge = None
_TEMPLATES_DIR = Path(__file__).parent.parent.parent.parent.parent.parent / "dsl" / "templates"


def register(bridge) -> None:
    global _bridge
    _bridge = bridge


async def apply_template(name: str, params: str = "") -> str:
    """Apply a scene template from dsl/templates/. params: comma-sep key=value pairs."""
    if ".." in name or "/" in name or "\\" in name:
        return "error: invalid template name"
    template_file = _TEMPLATES_DIR / f"{name}.json"
    if not template_file.exists():
        return f"err: template not found: {name} (looked in {_TEMPLATES_DIR})"
    try:
        import json
        template = json.loads(template_file.read_text())
    except Exception as e:
        return f"err: failed to load template: {e}"

    parsed_params = _parse_params(params)
    steps = template.get("steps", [])
    if not steps:
        return f"err: template '{name}' has no steps"

    results = []
    for step in steps:
        cmd = step.get("cmd", "")
        args = {k: v.format(**parsed_params) if isinstance(v, str) else v
                for k, v in step.get("args", {}).items()}
        result = await _bridge.send(cmd, args)
        results.append(result.get("data", ""))

    return f"applied template '{name}': {len(steps)} steps\n" + "\n".join(results)


def _parse_params(params: str) -> dict:
    if not params:
        return {}
    result = {}
    for pair in params.split(","):
        pair = pair.strip()
        if "=" in pair:
            k, _, v = pair.partition("=")
            result[k.strip()] = v.strip()
    return result
