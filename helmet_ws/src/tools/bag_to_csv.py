#!/usr/bin/env python3
"""rosbag2 -> per-topic CSV and/or .mat. Needs a sourced ROS 2 environment.

    python3 src/tools/bag_to_csv.py data/run/bag --out data/run/csv --mat data/run/run.mat
(same as `ros2 run helmet_sim bag_to_csv ...`)
"""
import _paths  # noqa: F401

from helmet_sim.bag_export import main

if __name__ == "__main__":
    main()
