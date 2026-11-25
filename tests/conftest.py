"""Test configuration — wires biome_mcp into the test path."""
import sys
from pathlib import Path

# Add our package source
_SRC = Path(__file__).parent.parent / "server" / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

# Expose biome_mcp from the unity-biome-mcp venv (transport framing)
_BIOME_MCP_SITE = Path.home() / "Work/Python/unity-biome-mcp/server/.venv/lib"
# Find the biome_mcp package itself
for _candidate in _BIOME_MCP_SITE.glob("python*/site-packages"):
    if (_candidate / "biome_mcp").exists():
        # Only add biome_mcp, not the whole site-packages
        # We do this by inserting the site-packages dir but it must be before
        # unity-venv plugins load. The issue was hypothesis; we just insert
        # the path needed.
        if str(_candidate) not in sys.path:
            sys.path.insert(1, str(_candidate))
        break
