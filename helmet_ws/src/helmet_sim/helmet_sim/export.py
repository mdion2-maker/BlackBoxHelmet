"""Generate datasets without running anything in real time.

    ros2 run helmet_sim generate --scenario motorcycle_crash --seed 3 --out data/crash_s3 --csv --mat
    ros2 run helmet_sim generate --all --seeds 0 1 2 --out data/    # every scenario x seed

Writes per run:  <out>/bag/ (rosbag2, mcap, stamped with sim time; play with `ros2 bag play --clock`)
                 <out>/labels.json, <out>/scenario.json
                 <out>/csv/<topic>.csv and <out>/<name>.mat  (optional; same exporter as bag_to_csv)
"""
from __future__ import annotations

import argparse
import json
import shutil
import time
from pathlib import Path

import rosbag2_py
from rclpy.serialization import serialize_message

from .ros_io import LATCHED, TOPICS, MessageFactory
from .scenario import list_scenarios
from .simulator import simulate


def _qos_yaml(latched: bool) -> str:
    return ("- history: 3\n  depth: 0\n  reliability: 1\n  durability: %d\n  deadline: {sec: 0, nsec: 0}\n"
            "  lifespan: {sec: 0, nsec: 0}\n  liveliness: 1\n  liveliness_lease_duration: {sec: 0, nsec: 0}\n"
            "  avoid_ros_namespace_conventions: false\n") % (1 if latched else 2)


def write_bag(res, bag_dir: Path, t_offset: float, include_ground_truth: bool = True, storage: str = "mcap") -> int:
    f = MessageFactory(res, t_offset)
    if bag_dir.exists():
        shutil.rmtree(bag_dir)
    writer = rosbag2_py.SequentialWriter()
    writer.open(rosbag2_py.StorageOptions(uri=str(bag_dir), storage_id=storage),
                rosbag2_py.ConverterOptions("cdr", "cdr"))
    topics = {k: v for k, v in TOPICS.items() if include_ground_truth or not k.startswith("/ground_truth")}
    for i, (name, typ) in enumerate(topics.items()):
        meta = rosbag2_py.TopicMetadata(id=i, name=name, type=typ, serialization_format="cdr")
        try:  # Jazzy: offered QoS so `ros2 bag play` re-latches layout/labels
            meta.offered_qos_profiles = _qos_yaml(name in LATCHED)
        except Exception:
            pass
        writer.create_topic(meta)

    def ns(t_rel):
        return int(round((t_offset + float(t_rel)) * 1e9))

    count = 0

    def w(topic, msg, t_rel):
        nonlocal count
        writer.write(topic, serialize_message(msg), ns(t_rel))
        count += 1

    w("/fsr/layout", f.layout(), 0.0)
    w("/sim/labels", f.labels(), 0.0)
    w("/sim/scenario", f.scenario_msg(), 0.0)
    s = res.sensors
    j = 0
    for k in range(f.n):
        t = f.t[k]
        w("/imu/data_raw", f.imu(k), t)
        if "high_g" in s:
            w("/imu/high_g", f.high_g(k), t)
        if "fsr" in s:
            w("/fsr/array", f.fsr(k), t)
        w("/helmet/imu", f.helmet_imu(k), t)
        if "fsr" in s:
            w("/helmet/pressure", f.pressure(k), t)
        while j < f.mag_t.size and f.mag_t[j] <= t:
            w("/imu/mag", f.mag(j), f.mag_t[j])
            j += 1
        if include_ground_truth:
            w("/ground_truth/state", f.gt_state(k), t)
            w("/ground_truth/pose", f.gt_pose(k), t)
    del writer
    return count


def generate_one(scenario: str, seed: int, out: Path, csv: bool, mat: bool, t_offset: float,
                 overrides: dict | None, include_gt: bool) -> Path:
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    res = simulate(scenario, seed, overrides)
    n = write_bag(res, out / "bag", t_offset, include_gt)
    f = MessageFactory(res, t_offset)
    (out / "labels.json").write_text(json.dumps(json.loads(f.labels_json()), indent=2))
    (out / "scenario.json").write_text(json.dumps(res.scenario, indent=2, default=str))
    if csv or mat:
        from .bag_export import export_bag
        export_bag(out / "bag", out / "csv" if csv else None, (out / f"{out.name}.mat") if mat else None)
    print(f"{scenario} seed {seed}: {n} messages -> {out}  ({time.time() - t0:.1f} s)")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scenario", default="motorcycle_crash", help=f"one of {list_scenarios()} or a YAML path")
    ap.add_argument("--all", action="store_true", help="every scenario")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--seeds", type=int, nargs="*", help="several seeds (overrides --seed)")
    ap.add_argument("--out", default="data")
    ap.add_argument("--csv", action="store_true")
    ap.add_argument("--mat", action="store_true")
    ap.add_argument("--no-ground-truth", action="store_true")
    ap.add_argument("--start-time", type=float, default=1.7e9,
                    help="absolute time of t=0 (s). Default 1.7e9 keeps stamps realistic and reproducible")
    ap.add_argument("--overrides", default="", help='YAML, e.g. "{sensors: {noise_scale: 2}}"')
    a = ap.parse_args(argv)
    import yaml
    overrides = yaml.safe_load(a.overrides) if a.overrides else None
    names = list_scenarios() if a.all else [a.scenario]
    seeds = a.seeds if a.seeds else [a.seed]
    base = Path(a.out)
    for name in names:
        for seed in seeds:
            out = base if (len(names) == 1 and len(seeds) == 1) else base / f"{Path(name).stem}_s{seed}"
            generate_one(name, seed, out, a.csv, a.mat, a.start_time, overrides, not a.no_ground_truth)


if __name__ == "__main__":
    main()
