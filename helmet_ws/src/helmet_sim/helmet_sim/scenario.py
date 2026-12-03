"""Scenario YAML loading and seeded randomisation. Pure Python.

Any value in a scenario may be a random spec, resolved once per run from the seed:
  {uniform: [lo, hi]}   {normal: [mu, sigma]}   {loguniform: [lo, hi]}
  {randint: [lo, hi]}   (inclusive)            {choice: [a, b, ...]}
An impact entry with `count` (itself possibly random) expands into that many hits, each resolved
independently, spaced by `spacing_s` (also re-drawn per hit).
The fully resolved scenario is returned so every run is reproducible and can be logged.
"""
from __future__ import annotations

import copy
import math
from pathlib import Path

import numpy as np
import yaml

RANDOM_KEYS = {"uniform", "normal", "loguniform", "randint", "choice"}

SCENARIO_DIR = Path(__file__).resolve().parent.parent / "scenarios"


def scenario_dirs() -> list[Path]:
    dirs = [SCENARIO_DIR]
    try:
        from ament_index_python.packages import get_package_share_directory
        dirs.insert(0, Path(get_package_share_directory("helmet_sim")) / "scenarios")
    except Exception:
        pass
    return [d for d in dirs if d.is_dir()]


def list_scenarios() -> list[str]:
    names = set()
    for d in scenario_dirs():
        names.update(p.stem for p in d.glob("*.yaml") if not p.stem.startswith("_"))
    return sorted(names)


def find_scenario(name_or_path: str) -> Path:
    p = Path(name_or_path)
    if p.suffix in (".yaml", ".yml") and p.exists():
        return p
    for d in scenario_dirs():
        cand = d / f"{name_or_path}.yaml"
        if cand.exists():
            return cand
    raise FileNotFoundError(f"scenario '{name_or_path}' not found; available: {list_scenarios()}")


def load_scenario(name_or_path: str) -> dict:
    path = find_scenario(name_or_path)
    with open(path) as f:
        spec = yaml.safe_load(f) or {}
    spec.setdefault("name", path.stem)
    return spec


def _is_random(v) -> bool:
    return isinstance(v, dict) and len(v) == 1 and next(iter(v)) in RANDOM_KEYS


def _draw(spec: dict, rng: np.random.Generator):
    (kind, args), = spec.items()
    if kind == "uniform":
        return float(rng.uniform(args[0], args[1]))
    if kind == "normal":
        return float(rng.normal(args[0], args[1]))
    if kind == "loguniform":
        return float(math.exp(rng.uniform(math.log(args[0]), math.log(args[1]))))
    if kind == "randint":
        return int(rng.integers(int(args[0]), int(args[1]) + 1))
    if kind == "choice":
        return copy.deepcopy(args[int(rng.integers(len(args)))])
    raise ValueError(kind)


def resolve(value, rng: np.random.Generator):
    """Recursively draw every random spec in `value`."""
    if _is_random(value):
        return resolve(_draw(value, rng), rng)
    if isinstance(value, dict):
        return {k: resolve(v, rng) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve(v, rng) for v in value]
    return value


def _expand_impacts(entries: list, rng: np.random.Generator) -> list:
    out = []
    for e in entries or []:
        if "count" not in e:
            out.append(resolve(e, rng))
            continue
        e = dict(e)
        n = int(resolve(e.pop("count"), rng))
        spacing = e.pop("spacing_s", 0.5)
        key = "offset_s" if "offset_s" in e else "t_s"
        t = resolve(e.pop(key, 0.0), rng)
        for _ in range(n):
            hit = resolve(e, rng)
            hit[key] = float(t)
            out.append(hit)
            t = float(t) + float(resolve(spacing, rng))
    return out


def resolve_scenario(spec: dict, seed: int, overrides: dict | None = None) -> dict:
    """Return a fully concrete copy of `spec` (random values drawn with `seed`)."""
    spec = copy.deepcopy(spec)
    if overrides:
        _deep_update(spec, overrides)
    rng = np.random.default_rng(seed)
    out = {}
    for k, v in spec.items():
        if k == "impacts":
            out[k] = _expand_impacts(v, rng)
        elif k == "phases":
            phases = []
            for ph in v:
                ph = dict(ph)
                imps = ph.pop("impacts", None)
                r = resolve(ph, rng)
                if imps:
                    r["impacts"] = _expand_impacts(imps, rng)
                phases.append(r)
            out[k] = phases
        else:
            out[k] = resolve(v, rng)
    out["seed"] = int(seed)
    return out


def _deep_update(dst: dict, src: dict) -> None:
    for k, v in src.items():
        if isinstance(v, dict) and isinstance(dst.get(k), dict) and not _is_random(v):
            _deep_update(dst[k], v)
        else:
            dst[k] = v
