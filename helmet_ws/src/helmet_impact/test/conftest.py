"""Make helmet_impact importable without a colcon build (pytest from any folder)."""
import sys
from pathlib import Path

PKG = str(Path(__file__).resolve().parent.parent)
if PKG not in sys.path:
    sys.path.insert(0, PKG)
