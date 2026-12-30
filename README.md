# gmrt_starter

Modular ROS 2 Jazzy starter package demonstrating core robot communication patterns: **Topics** (`String`, `Twist`, `Pose`), **Parameters**, **Services** (`Trigger`), and **Launch files**.

## Architecture

```text
[ cmd_vel_pub ] --(/cmd_vel: Twist)--> [ pose_tracker ] --(/robot_pose: Pose)
                                              ^
                                              | (/reset_pose: Trigger)
                                        [ CLI / Client ]
```

## Nodes

| Node | Role | Interface |
| :--- | :--- | :--- |
| `talker` / `listener` | Minimal pub/sub heartbeat | Topic: `/gmrt_status` (`std_msgs/msg/String`) |
| `cmd_vel_pub` | Publishes velocity commands with runtime parameters (`linear_speed`, `angular_speed`) | Topic: `/cmd_vel` (`geometry_msgs/msg/Twist`) |
| `cmd_vel_sub` | Subscribes to and logs velocity commands | Topic: `/cmd_vel` (`geometry_msgs/msg/Twist`) |
| `pose_tracker` | Integrates 2D velocity into `(x, y, yaw)` pose and exposes a reset service | Topic: `/robot_pose` (`geometry_msgs/msg/Pose`), Service: `/reset_pose` (`std_srvs/srv/Trigger`) |

## Build & Run

```bash
cd ~/gmrt_ws
colcon build --packages-select gmrt_starter --symlink-install
source install/setup.bash
ros2 launch gmrt_starter gmrt_demo.launch.py
```

## Runtime Controls

**Adjust velocity live:**
```bash
ros2 param set /cmd_vel_pub linear_speed 2.5
ros2 param set /cmd_vel_pub angular_speed 0.5
```

**Reset robot pose to origin:**
```bash
ros2 service call /reset_pose std_srvs/srv/Trigger
```