from glob import glob

from setuptools import setup

package = "helmet_ekf"
setup(
    name=package,
    version="0.1.0",
    packages=[package],
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package}"]),
        (f"share/{package}", ["package.xml"]),
        (f"share/{package}/launch", glob("launch/*.launch.py")),
        (f"share/{package}/config", glob("config/*.yaml")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Mack La Rosa",
    maintainer_email="TODO@northeastern.edu",
    description="Error-state EKF for helmet head orientation",
    license="MIT",
    tests_require=["pytest"],
    entry_points={"console_scripts": ["ekf_node = helmet_ekf.ekf_node:main"]},
)
