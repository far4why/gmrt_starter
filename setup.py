from setuptools import find_packages, setup
import os
from glob import glob
package_name = 'gmrt_starter'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share' , package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='frlgood',
    maintainer_email='sjhonfarel@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'talker = gmrt_starter.talker:main',
            'listener = gmrt_starter.listener:main' ,
            'cmd_vel_pub = gmrt_starter.cmd_vel_pub:main' ,
            'cmd_vel_sub = gmrt_starter.cmd_vel_sub:main' ,
            'pose_tracker = gmrt_starter.pose_tracker:main' ,
            'go_to_goal = gmrt_starter.go_to_goal:main' ,
            'serial_bridge = gmrt_starter.serial_bridge:main',
        ],
    },
)
