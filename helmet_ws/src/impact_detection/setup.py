from glob import glob

from setuptools import setup

package = "impact_detection"
setup(
    name=package,
    version="0.1.0",
    packages=[package],
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package}"]),
        (f"share/{package}", ["package.xml"]),
        (f"share/{package}/launch", glob("launch/*.py")),
        (f"share/{package}/config", glob("config/*")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Adhi",
    maintainer_email="lnu.adhi@northeastern.edu",
    description="Impact detection, metrics, black-box logger, EMS stub",
    license="MIT",
    entry_points={"console_scripts": [
        "detector_node = impact_detection.detector_node:main",
        "logger_node = impact_detection.logger_node:main",
        "ems_node = impact_detection.ems_node:main",
        "viz_node = impact_detection.viz_node:main",
        "imu_bridge_node = impact_detection.imu_bridge_node:main",
    ]},
)
