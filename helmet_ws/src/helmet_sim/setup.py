from glob import glob

from setuptools import setup

package = "helmet_sim"
setup(
    name=package,
    version="0.1.0",
    packages=[package],
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package}"]),
        (f"share/{package}", ["package.xml"]),
        (f"share/{package}/scenarios", glob("scenarios/*.yaml")),
        (f"share/{package}/launch", glob("launch/*.py")),
        (f"share/{package}/config", glob("config/*")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Adhi",
    maintainer_email="lnu.adhi@northeastern.edu",
    description="Black-box helmet simulator",
    license="MIT",
    entry_points={"console_scripts": [
        "sim_node = helmet_sim.sim_node:main",
        "generate = helmet_sim.export:main",
        "bag_to_csv = helmet_sim.bag_export:main",
    ]},
)
