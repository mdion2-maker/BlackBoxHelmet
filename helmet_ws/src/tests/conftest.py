"""Make the pure-Python package sources importable without a colcon build."""
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent
for pkg in ("helmet_sim", "impact_detection", "helmet_impact", "helmet_ekf"):
    p = str(SRC / pkg)
    if p not in sys.path:
        sys.path.insert(0, p)
