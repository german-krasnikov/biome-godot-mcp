"""Help tool: documentation for all Godot MCP tools."""
from ._generated_help import TOOL_DOCS  # noqa: F401 — re-exported; source of truth in dsl/


def _format_doc(name: str, doc: dict) -> str:
    lines = [f"## {name}", doc["summary"]]
    if doc.get("args"):
        lines.append("\nArgs:")
        for arg, desc in doc["args"].items():
            lines.append(f"  {arg}: {desc}")
    if doc.get("example"):
        lines.append(f"\nExample: {doc['example']}")
    if doc.get("related"):
        lines.append(f"Related: {', '.join(doc['related'])}")
    return "\n".join(lines)


async def help(tool_name: str = None) -> str:
    """Get documentation for a specific tool, or list all tools."""
    if tool_name:
        doc = TOOL_DOCS.get(tool_name)
        if doc:
            return _format_doc(tool_name, doc)
        return f"Unknown tool: '{tool_name}'. Use help() for the full list."
    lines = ["# Godot MCP Tools\n"]
    for name, doc in TOOL_DOCS.items():
        lines.append(f"- **{name}**: {doc['summary']}")
    return "\n".join(lines)
