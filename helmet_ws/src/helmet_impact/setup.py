from glob import glob
import os

from setuptools import find_packages, setup

package_name = 'helmet_impact'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Install launch and config files so the launch file can find them.
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='maggied',
    maintainer_email='dion.marg@northeastern.edu',
    description='Estimates helmet impact location, force, and severity '
                'from pressure and IMU data',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'impact_estimator_node = helmet_impact.impact_estimator_node:main',
        ],
    },
)
