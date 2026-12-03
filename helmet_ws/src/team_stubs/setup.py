from setuptools import setup

package = "team_stubs"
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
    maintainer="Adhi",
    maintainer_email="lnu.adhi@northeastern.edu",
    description="Placeholder teammate nodes",
    license="MIT",
    entry_points={"console_scripts": ["stubs_node = team_stubs.stubs_node:main"]},
)
