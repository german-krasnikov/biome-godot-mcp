"""Safety generators: blast, tags, reads, expect from .biome DSL."""
from generate_catalog import _HEADER


def generate_blast(tools: list) -> str:
    """Generate BLAST_RADIUS: risk score 0-5 for each mutating (RW) tool."""
    lines = [_HEADER, "# Risk score 0-5; higher = more destructive mutation\n"]
    lines.append("BLAST_RADIUS: dict = {\n")
    for t in tools:
        if t["blast"] is not None:
            lines.append(f"    {repr(t['name'])}: {t['blast']},\n")
    lines.append("}\n")
    return "".join(lines)


def generate_tags(tools: list) -> str:
    """Generate TOOL_TAGS: set of tags per tool (e.g. undo, reflect_noerror)."""
    lines = [_HEADER, "TOOL_TAGS: dict = {\n"]
    for t in tools:
        if t["tags"]:
            tag_set = "{" + ", ".join(repr(tag) for tag in sorted(t["tags"])) + "}"
            lines.append(f"    {repr(t['name'])}: {tag_set},\n")
    lines.append("}\n")
    return "".join(lines)


def generate_reads(tools: list) -> str:
    """Generate ACTION_READS: which actions of multi-action tools are read-only."""
    lines = [_HEADER, "# Read-only actions for multi-action tools\n"]
    lines.append("ACTION_READS: dict = {\n")
    for t in tools:
        if t["reads"]:
            read_set = "{" + ", ".join(repr(r) for r in sorted(t["reads"])) + "}"
            lines.append(f"    {repr(t['name'])}: {read_set},\n")
    lines.append("}\n")
    return "".join(lines)


def generate_expect(tools: list) -> str:
    """Generate EXPECT_RULES: success token for each mutating tool."""
    lines = [_HEADER, "# Success token for mutation verification\n"]
    lines.append("EXPECT_RULES: dict = {\n")
    for t in tools:
        if t["expect"] is not None:
            lines.append(f"    {repr(t['name'])}: {repr(t['expect'])},\n")
    lines.append("}\n")
    return "".join(lines)
