"""Make helmet_impact importable without a colcon build (pytest from any folder)."""
from pathlib import Path
import sys

PKG = str(Path(__file__).resolve().parent.parent)
if PKG not in sys.path:
    sys.path.insert(0, PKG)
