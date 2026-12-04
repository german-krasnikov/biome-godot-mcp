"""Test configuration — wires biome_mcp into the test path."""
import sys
from pathlib import Path

# Add our package source
_SRC = Path(__file__).parent.parent / "server" / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
