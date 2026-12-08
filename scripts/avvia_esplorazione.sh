#!/usr/bin/env bash
set -e

WS="$HOME/ros2_autonomous_robot"
WORLD="$WS/src/robot_simulation/worlds/robot_lab.sdf"
NAV2_PARAMS="$WS/config/nav2_params.yaml"
SLAM_PARAMS="$WS/config/slam_params.yaml"
FRONTIER_PARAMS="$WS/src/frontier_exploration_ros2/config/params.yaml"
LOG="$WS/logs"

mkdir -p "$LOG"
exec 9>"$WS/.esplorazione.lock"
flock -n 9 || exit 1

source /opt/ros/jazzy/setup.bash
source "$WS/install/setup.bash"

start_bg() {
    local name="$1"
    shift
    nohup "$@" >"$LOG/$name.log" 2>&1 </dev/null &
    echo "$name avviato (PID $!)"
}

echo "Avvio Gazebo..."
start_bg gazebo gz sim "$WORLD"
sleep 6

echo "Avvio bridge..."
start_bg bridge_scan ros2 run ros_gz_bridge parameter_bridge \
    '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan'
start_bg bridge_odom ros2 run ros_gz_bridge parameter_bridge \
    '/model/mobile_robot/odometry@nav_msgs/msg/Odometry[gz.msgs.Odometry'
start_bg bridge_cmd_vel ros2 run ros_gz_bridge parameter_bridge \
    '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist'
start_bg bridge_tf ros2 run ros_gz_bridge parameter_bridge \
    '/model/mobile_robot/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V' \
    --ros-args -r /model/mobile_robot/tf:=/tf
start_bg bridge_clock ros2 run ros_gz_bridge parameter_bridge \
    '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'

start_bg laser_tf ros2 run tf2_ros static_transform_publisher \
    0 0 0.12 0 0 0 mobile_robot/chassis laser

sleep 3
echo "Avvio SLAM..."
start_bg slam ros2 launch slam_toolbox online_sync_launch.py \
    slam_params_file:="$SLAM_PARAMS" use_sim_time:=true

sleep 5
echo "Avvio Nav2..."
start_bg nav2 ros2 launch nav2_bringup navigation_launch.py \
    params_file:="$NAV2_PARAMS" use_sim_time:=True

sleep 5
echo "Avvio Frontier Explorer..."
start_bg frontier ros2 launch frontier_exploration_ros2 frontier_explorer.launch.py \
    params_file:="$FRONTIER_PARAMS" use_sim_time:=true

sleep 3
echo "Avvio RViz..."
start_bg rviz rviz2 --ros-args -p use_sim_time:=true

echo "Avvio completato. Premi PLAY in Gazebo."
