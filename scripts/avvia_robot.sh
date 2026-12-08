#!/usr/bin/env bash
set -e

WS="$HOME/ros2_autonomous_robot"
WORLD="$WS/src/robot_simulation/worlds/robot_lab.sdf"
MAP="$WS/maps/robot_lab_esplorata.yaml"
NAV2_PARAMS="$WS/config/nav2_params.yaml"
LOG="$WS/logs"

mkdir -p "$LOG"

exec 9>"$WS/.avvio.lock"
flock -n 9 || { echo "ERRORE: script già in esecuzione."; exit 1; }

if pgrep -f 'gz sim|bringup_launch.py|parameter_bridge|static_transform_publisher' >/dev/null; then
    echo "ERRORE: risultano processi precedenti ancora attivi."
    exit 1
fi

source /opt/ros/jazzy/setup.bash
source "$WS/install/setup.bash"

start_bg() {
    local name="$1"
    shift
    nohup "$@" >"$LOG/$name.log" 2>&1 </dev/null &
    echo "$name avviato (PID $!)"
}

echo "Avvio Gazebo..."
start_bg gazebo gz sim -r "$WORLD"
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
echo "Avvio Nav2..."
start_bg nav2 ros2 launch nav2_bringup bringup_launch.py \
    map:="$MAP" params_file:="$NAV2_PARAMS" use_sim_time:=True

echo "Attendo AMCL..."
ACTIVE=0
for i in {1..60}; do
    STATE="$(ros2 lifecycle get /amcl 2>/dev/null || true)"
    if [[ "$STATE" == active* ]]; then
        ACTIVE=1
        break
    fi
    sleep 1
done

if [[ "$ACTIVE" -ne 1 ]]; then
    echo "ERRORE: AMCL non è diventato attivo. Controlla logs/nav2.log"
    exit 1
fi

echo "Invio posizione iniziale automatica..."
ros2 topic pub --once /initialpose geometry_msgs/msg/PoseWithCovarianceStamped \
"{header: {frame_id: map}, pose: {pose: {position: {x: 0.0, y: 0.0, z: 0.0}, orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}}, covariance: [0.25, 0, 0, 0, 0, 0, 0, 0.25, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.0685]}}"

echo "Avvio RViz..."
start_bg rviz rviz2 --ros-args -p use_sim_time:=true

echo "Avvio completato: Gazebo attivo, mappa caricata, posizione iniziale inviata."
echo "Ora puoi inviare obiettivi con 2D Goal Pose in RViz."
