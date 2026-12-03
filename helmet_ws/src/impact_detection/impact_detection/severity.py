"""Severity classification from injury metrics. Pure Python.

Thresholds (configurable, verify before citing):
  * severe   : HIC15 >= 700 (FMVSS 208 / automotive limit)  or BrIC >= 1.0 (~50 % AIS4+, Takhounts 2013)
  * moderate : HIC15 >= 235 (~50 % mTBI, Zhang, Yang & King 2004)
               or peak linear >= 82 g or peak angular accel >= 5900 rad/s^2 (same study)
               or BrIC >= 0.5
  * low      : everything else that passed detection
"""
from __future__ import annotations

from dataclasses import dataclass, field

NONE, LOW, MODERATE, SEVERE = 0, 1, 2, 3
LABELS = {NONE: "none", LOW: "low", MODERATE: "moderate", SEVERE: "severe"}
LEVELS = {v: k for k, v in LABELS.items()}


@dataclass
class SeverityThresholds:
    hic_severe: float = 700.0
    bric_severe: float = 1.0
    hic_moderate: float = 235.0
    bric_moderate: float = 0.5
    peak_g_moderate: float = 82.0
    peak_alpha_moderate: float = 5900.0

    @classmethod
    def from_dict(cls, d: dict | None) -> "SeverityThresholds":
        d = d or {}
        return cls(**{k: float(v) for k, v in d.items() if k in cls.__dataclass_fields__})


@dataclass
class SeverityResult:
    level: int
    label: str
    reasons: list = field(default_factory=list)


def classify(hic15: float, bric: float, peak_g: float = 0.0, peak_alpha: float = 0.0,
             th: SeverityThresholds | None = None) -> SeverityResult:
    th = th or SeverityThresholds()
    severe = []
    if hic15 >= th.hic_severe:
        severe.append(f"HIC15 {hic15:.0f} >= {th.hic_severe:.0f}")
    if bric >= th.bric_severe:
        severe.append(f"BrIC {bric:.2f} >= {th.bric_severe:.2f}")
    if severe:
        return SeverityResult(SEVERE, LABELS[SEVERE], severe)
    moderate = []
    if hic15 >= th.hic_moderate:
        moderate.append(f"HIC15 {hic15:.0f} >= {th.hic_moderate:.0f}")
    if bric >= th.bric_moderate:
        moderate.append(f"BrIC {bric:.2f} >= {th.bric_moderate:.2f}")
    if peak_g >= th.peak_g_moderate:
        moderate.append(f"peak {peak_g:.0f} g >= {th.peak_g_moderate:.0f} g")
    if peak_alpha >= th.peak_alpha_moderate:
        moderate.append(f"peak ang. accel {peak_alpha:.0f} >= {th.peak_alpha_moderate:.0f} rad/s^2")
    if moderate:
        return SeverityResult(MODERATE, LABELS[MODERATE], moderate)
    return SeverityResult(LOW, LABELS[LOW], ["below moderate thresholds"])
