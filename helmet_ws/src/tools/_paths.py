"""Let the tools run straight from the source tree (no colcon build needed for pure-Python work)."""
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent
for pkg in ("helmet_sim", "impact_detection"):
    p = str(SRC / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)
