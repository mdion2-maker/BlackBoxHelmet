from setuptools import setup

package = "helmet_dead_reckoning"
setup(
    name=package,
    version="0.1.0",
    packages=[package],
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package}"]),
        (f"share/{package}", ["package.xml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Adhithyan Aravind",
    author="Michael Teta",
    maintainer_email="lnu.adhi@northeastern.edu",
    description="Head-motion dead reckoning over each impact (displacement, rotation, impact speed)",
    license="MIT",
    entry_points={"console_scripts": ["dead_reckoning_node = helmet_dead_reckoning.dead_reckoning_node:main"]},
)
