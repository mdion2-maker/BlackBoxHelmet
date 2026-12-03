"""rosbag2 -> CSV (one file per topic) and/or MATLAB .mat. Works for any message type.

    ros2 run helmet_sim bag_to_csv <bag_dir> --out csv_dir [--mat run.mat] [--topics /imu/data_raw ...]

CSV columns: `t` (header stamp, s; bag receive time if the message has no header), `t_rel`
(seconds from the first message in the bag), then the flattened fields (linear_acceleration.x,
force.0, ...). Covariances are dropped unless --keep-covariance. In the .mat file each topic is a
struct whose fields are column vectors (dots become underscores, e.g. imu_data_raw.linear_acceleration_x).
"""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

import numpy as np
import rosbag2_py
from rclpy.serialization import deserialize_message
from rosidl_runtime_py.utilities import get_message

from impact_detection.ros_util import flatten_msg, msg_time


def _storage_id(bag: Path) -> str:
    meta = bag / "metadata.yaml"
    if meta.exists():
        m = re.search(r"storage_identifier:\s*(\S+)", meta.read_text())
        if m:
            return m.group(1)
    return "mcap" if list(bag.glob("*.mcap")) else "sqlite3"


def read_bag(bag, topics=None):
    """Yield (topic, t_seconds, msg)."""
    bag = Path(bag)
    reader = rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=str(bag), storage_id=_storage_id(bag)),
                rosbag2_py.ConverterOptions("cdr", "cdr"))
    types = {t.name: t.type for t in reader.get_all_topics_and_types()}
    if topics:
        reader.set_filter(rosbag2_py.StorageFilter(topics=list(topics)))
    classes = {}
    while reader.has_next():
        topic, data, t_ns = reader.read_next()
        if topic not in classes:
            classes[topic] = get_message(types[topic])
        msg = deserialize_message(data, classes[topic])
        yield topic, msg_time(msg, t_ns * 1e-9), msg


def export_bag(bag, csv_dir=None, mat_path=None, topics=None, keep_covariance=False) -> dict:
    tables: dict[str, dict] = {}
    for topic, t, msg in read_bag(bag, topics):
        tb = tables.setdefault(topic, {"cols": ["t"], "seen": {"t"}, "rows": []})
        d = flatten_msg(msg, keep_covariance)
        for k in d:
            if k not in tb["seen"]:
                tb["seen"].add(k)
                tb["cols"].append(k)
        tb["rows"].append((t, d))
    if not tables:
        return {}
    t_first = min(tb["rows"][0][0] for tb in tables.values())
    out = {}
    for topic, tb in tables.items():
        cols = ["t", "t_rel"] + tb["cols"][1:]
        rows = [[t, t - t_first] + [d.get(c, "") for c in tb["cols"][1:]] for t, d in tb["rows"]]
        out[topic] = (cols, rows)
    if csv_dir is not None:
        csv_dir = Path(csv_dir)
        csv_dir.mkdir(parents=True, exist_ok=True)
        for topic, (cols, rows) in out.items():
            with open(csv_dir / (topic.strip("/").replace("/", "_") + ".csv"), "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(cols)
                for r in rows:
                    w.writerow([f"{v:.9f}" if i < 2 else (f"{v:.9g}" if isinstance(v, float) else v)
                                for i, v in enumerate(r)])
    if mat_path is not None:
        from scipy.io import savemat
        mat = {}
        for topic, (cols, rows) in out.items():
            st = {}
            for i, c in enumerate(cols):
                col = [r[i] for r in rows]
                try:
                    st[re.sub(r"\W", "_", c)[:63]] = np.asarray(col, dtype=float).reshape(-1, 1)
                except (TypeError, ValueError):
                    if len(set(col)) == 1:  # constant strings (frame_id, ...) as a char field
                        st[re.sub(r"\W", "_", c)[:63]] = str(col[0])
            mat[re.sub(r"\W", "_", topic.strip("/"))[:63] or "topic"] = st
        Path(mat_path).parent.mkdir(parents=True, exist_ok=True)
        savemat(mat_path, mat, long_field_names=True, do_compression=True)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bag")
    ap.add_argument("--out", help="CSV output directory (default: <bag>_csv)")
    ap.add_argument("--mat", help="also write this .mat file")
    ap.add_argument("--no-csv", action="store_true")
    ap.add_argument("--topics", nargs="*")
    ap.add_argument("--keep-covariance", action="store_true")
    a = ap.parse_args(argv)
    csv_dir = None if a.no_csv else (a.out or str(Path(a.bag).resolve()) + "_csv")
    out = export_bag(a.bag, csv_dir, a.mat, a.topics, a.keep_covariance)
    for topic, (cols, rows) in out.items():
        print(f"{topic:28s} {len(rows):7d} rows  {len(cols)} columns")
    if csv_dir:
        print(f"CSV -> {csv_dir}")
    if a.mat:
        print(f"MAT -> {a.mat}")


if __name__ == "__main__":
    main()
