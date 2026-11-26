"""Test configuration — wires biome_mcp into the test path."""
import os
import sys
from pathlib import Path

# Add our package source
_SRC = Path(__file__).parent.parent / "server" / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

# Expose biome_mcp. Priority order:
# 1. BIOME_MCP_SITE_PACKAGES env var (explicit override)
# 2. Sibling biome-mcp source repo (editable install, highest fidelity)
# 3. unity-biome-mcp venv fallback (older installed copy)
_biome_site_env = os.environ.get("BIOME_MCP_SITE_PACKAGES")
if _biome_site_env:
    _biome_site = Path(_biome_site_env)
    if (_biome_site / "biome_mcp").exists() and str(_biome_site) not in sys.path:
        sys.path.insert(1, str(_biome_site))
else:
    # Prefer the sibling biome-mcp source repo when present
    _BIOME_MCP_SRC = Path.home() / "Work/Python/biome-mcp/src"
    if (_BIOME_MCP_SRC / "biome_mcp").exists():
        if str(_BIOME_MCP_SRC) not in sys.path:
            sys.path.insert(1, str(_BIOME_MCP_SRC))
    else:
        # Fallback: look for sibling unity-biome-mcp repo
        _BIOME_MCP_SITE = Path.home() / "Work/Python/unity-biome-mcp/server/.venv/lib"
        for _candidate in _BIOME_MCP_SITE.glob("python*/site-packages"):
            if (_candidate / "biome_mcp").exists():
                if str(_candidate) not in sys.path:
                    sys.path.insert(1, str(_candidate))
                break
