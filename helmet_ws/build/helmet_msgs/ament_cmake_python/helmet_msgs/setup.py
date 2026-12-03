from setuptools import find_packages
from setuptools import setup

setup(
    name='helmet_msgs',
    version='0.0.0',
    packages=find_packages(
        include=('helmet_msgs', 'helmet_msgs.*')),
)
