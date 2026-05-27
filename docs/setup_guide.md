# Setup Guide

## Environment

Tested on:

- Ubuntu 22.04
- ROS2 Humble
- Gazebo Harmonic
- PX4 SITL

---

# Required Packages

## ROS2

Install ROS2 Humble.

---

## PX4 Dependencies

```bash
bash Tools/setup/ubuntu.sh
```

---

## Additional ROS Packages

```bash
sudo apt update

sudo apt install \
ros-humble-cv-bridge \
ros-humble-image-transport \
python3-opencv
```

---

# Clone PX4

```bash
git clone https://github.com/PX4/PX4-Autopilot.git
cd PX4-Autopilot
```

---

# Build ROS2 Workspace

```bash
cd ~/px4_ws

source /opt/ros/humble/setup.bash

colcon build
```

---

# Start XRCE Agent

```bash
MicroXRCEAgent udp4 -p 8888
```

---

# Start PX4 SITL

```bash
cd ~/PX4-Autopilot

make px4_sitl gz_x500
```

---

# Source ROS2 Workspace

```bash
source /opt/ros/humble/setup.bash

source ~/px4_ws/install/setup.bash
```

---

# Run Offboard Script

```bash
python3 scripts/mission.py
```

---

# Verify Topics

```bash
ros2 topic list | grep fmu
```

---

# Verify Setpoint Frequency

```bash
ros2 topic hz /fmu/in/trajectory_setpoint
```

Expected:
- stable 10Hz or higher

---

# Common Problems

## No Topics Visible

Check:
- MicroXRCEAgent running
- workspace sourced
- PX4 SITL running

---

## Offboard Failsafe

Possible causes:
- low setpoint rate
- XRCE connection loss
- Gazebo lag
- CPU overload

---

## GCS Connection Lost

QGroundControl connection may be required depending on PX4 configuration.
