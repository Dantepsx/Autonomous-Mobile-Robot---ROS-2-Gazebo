# Autonomous Mobile Robot – ROS 2 & Gazebo

An autonomous mobile robotics system developed using **ROS 2 Jazzy**, **Gazebo Harmonic**, and **Nav2**. The project integrates robot simulation, LiDAR-based perception, SLAM mapping, autonomous exploration, and map-based navigation with obstacle avoidance.

## Key Features

- Differential-drive mobile robot simulation in Gazebo.
- LiDAR sensor data acquisition through ROS 2.
- Environment mapping using SLAM Toolbox.
- Autonomous exploration using Frontier Exploration.
- Map generation, saving, and loading.
- Robot localization using AMCL.
- Autonomous path planning and navigation with Nav2.
- Obstacle detection and avoidance.
- Robot visualization and interaction through RViz2.

## Technologies

| Technology | Purpose |
|---|---|
| ROS 2 Jazzy | Robotics middleware and node communication |
| Gazebo Harmonic | Robot and environment simulation |
| Nav2 | Autonomous navigation and path planning |
| SLAM Toolbox | Environment mapping |
| AMCL | Robot localization |
| RViz2 | Visualization and interaction |
| ros_gz_bridge | ROS 2 – Gazebo communication |
| C++ | Autonomous exploration and algorithms |
| Python | Perception and obstacle-management nodes |

## Project Architecture

The system is organized into four main ROS 2 packages.

### 1. `robot_simulation`

Contains the package dedicated to robot and environment simulation in Gazebo.

### 2. `robot_perception`

Includes Python nodes for LiDAR data processing and obstacle detection.

### 3. `obstacle_avoidance`

Contains the node dedicated to obstacle-avoidance logic.

### 4. `frontier_exploration_ros2`

Implements the autonomous exploration system in C++, including:

- Frontier detection and search.
- Frontier management and suppression.
- Exploration decision-making and goal selection.
- MRTSP-based route ordering.
- Nav2 integration.
- Debugging tools and an RViz control panel.

## Repository Structure

```text
ros2_autonomous_robot/
├── config/
│   ├── nav2_params.yaml
│   └── slam_params.yaml
├── maps/
│   ├── robot_lab.yaml
│   ├── robot_lab.pgm
│   ├── robot_lab_esplorata.yaml
│   └── robot_lab_esplorata.pgm
├── scripts/
│   ├── avvia_robot.sh
│   └── avvia_esplorazione.sh
└── src/
    ├── frontier_exploration_ros2/
    ├── obstacle_avoidance/
    ├── robot_perception/
    └── robot_simulation/
```

Generated build directories (`build`, `install`, `log`) and runtime logs are excluded from version control.

## Requirements

- Ubuntu 24.04 LTS
- ROS 2 Jazzy
- Gazebo Harmonic
- Nav2
- SLAM Toolbox
- RViz2
- ros_gz_bridge
- Colcon
- Git

## Installation

Clone the repository:

```bash
git clone <REPOSITORY_URL>
cd ros2_autonomous_robot
```

Source the ROS 2 environment:

```bash
source /opt/ros/jazzy/setup.bash
```

Install package dependencies:

```bash
sudo apt update
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

Install the ROS 2 components used by the system, if they are not already installed:

```bash
sudo apt install \
  ros-jazzy-navigation2 \
  ros-jazzy-nav2-bringup \
  ros-jazzy-slam-toolbox \
  ros-jazzy-ros-gz \
  ros-jazzy-rviz2
```

Build the workspace:

```bash
colcon build --symlink-install
```

Source the installed workspace:

```bash
source install/setup.bash
```

Make the startup scripts executable:

```bash
chmod +x scripts/*.sh
```

**Note:** The current scripts use the absolute workspace path `~/ros2_autonomous_robot`. To run them without modifications, place the workspace in that location.

## Usage

The project supports two operating modes.

### 1. Autonomous Exploration and Mapping

Run:

```bash
cd ~/ros2_autonomous_robot
bash scripts/avvia_esplorazione.sh
```

The script launches:

1. Gazebo.
2. ROS 2 – Gazebo bridges.
3. Static LiDAR transform.
4. SLAM Toolbox.
5. Nav2.
6. Frontier Explorer.
7. RViz2.

Press **PLAY** in Gazebo to start the simulation.

The robot autonomously explores the environment by identifying frontiers between known and unexplored areas.

Once exploration is complete, save the generated map using:

```bash
ros2 run nav2_map_server map_saver_cli \
  -f maps/robot_lab_esplorata
```

### 2. Autonomous Navigation Using a Saved Map

Run:

```bash
cd ~/ros2_autonomous_robot
bash scripts/avvia_robot.sh
```

The script launches Gazebo, the ROS 2 bridges, Nav2, and RViz2, loading the previously saved map:

```text
maps/robot_lab_esplorata.yaml
```

In RViz2:

1. If necessary, select **2D Pose Estimate** to initialize the robot's position.
2. Select **2D Goal Pose**.
3. Click on a target location on the map.

Nav2 computes a path and controls the robot's movement while handling detected obstacles.

**Important:** Run only one operating mode at a time. Make sure that no Gazebo or ROS 2 processes from a previous session are still running.

## Environment Map

The explored and saved map is available in:

```text
maps/robot_lab_esplorata.yaml
maps/robot_lab_esplorata.pgm
```

Map specifications:

- Resolution: 0.05 m/cell.
- Dimensions: 99 × 69 cells.
- Approximate area: 4.95 × 3.45 m.

## ROS 2 Interfaces

The system uses the following main topics:

| Topic | Message Type | Purpose |
|---|---|---|
| `/scan` | LaserScan | LiDAR measurements |
| `/cmd_vel` | Twist | Robot velocity commands |
| `/model/mobile_robot/odometry` | Odometry | Odometry data |
| `/tf` | TFMessage | Coordinate frame transformations |
| `/clock` | Clock | Simulation time |
| `/map` | OccupancyGrid | Environment map |

Main coordinate frames:

- `map`
- `mobile_robot/odom`
- `mobile_robot/chassis`
- `laser`

## Testing and Validation

The following system capabilities have been manually tested:

- Simulation and ROS 2 component startup.
- Environment mapping and map saving.
- Loading a previously saved map.
- Robot localization using AMCL.
- Navigation to user-defined goals in RViz2.
- Reaching multiple consecutive navigation goals.
- Obstacle avoidance during navigation.
- Full system restart and successful navigation after restarting.

## Additional Components and Tests

The repository also includes perception and obstacle-avoidance packages, debugging utilities, and automated tests for the exploration system and its components.

Automated package tests can be executed using:

```bash
colcon test
```

## Author

Personal autonomous mobile robotics project developed using ROS 2 and Gazebo.

**Technical Skills:** ROS 2, C++, Python, Gazebo, Nav2, SLAM, AMCL, LiDAR, autonomous navigation, frontier-based exploration, path planning.
