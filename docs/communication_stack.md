# Communication Stack

## Overview

The system uses multiple communication layers simultaneously.

Each subsystem uses a different transport protocol.

---

# Communication Layers

| Layer | Purpose |
|---|---|
| DDS | ROS2 middleware communication |
| XRCE-DDS | Lightweight DDS transport to PX4 |
| uORB | Internal PX4 messaging |
| gz-transport | Gazebo simulator communication |
| MAVLink | Ground station telemetry |

---

# ROS2 DDS

ROS2 nodes communicate using DDS.

Topics include:
- /fmu/in/trajectory_setpoint
- /fmu/in/offboard_control_mode
- /fmu/in/vehicle_command

---

# XRCE-DDS

PX4 does not run full DDS internally.

PX4 uses:
- uxrce_dds_client

Communication path:
ROS2 DDS
→ MicroXRCEAgent
→ UDP port 8888
→ PX4 XRCE client

---

# uORB

uORB is PX4's internal messaging system.

Examples:
- vehicle_local_position
- actuator_motors
- sensor_combined

Used internally by:
- EKF2
- Commander
- Position controller
- Attitude controller

---

# gz-transport

Used between:
- PX4 gz_bridge
- Gazebo simulator

Transfers:
- sensor data
- motor commands
- physics updates

---

# MAVLink

Used for:
- QGroundControl telemetry
- mission upload
- parameter handling

Common port:
- UDP 14550

---

# Offboard Communication Flow

ROS2 Node
→ DDS
→ XRCE Agent
→ PX4 XRCE client
→ uORB
→ PX4 controllers

---

# Sensor Feedback Flow

Gazebo
→ gz-transport
→ gz_bridge
→ uORB
→ ROS2 DDS topics

---

# Failure Conditions

## XRCE Failure

If XRCE connection drops:
- Offboard heartbeat lost
- PX4 exits Offboard mode
- failsafe activated

---

## Gazebo Failure

If Gazebo physics stops:
- sensor updates stop
- EKF2 timeouts occur
- failsafe activates

---

## GCS Failure

Loss of MAVLink/QGC may trigger:
- preflight failure
- failsafe depending on configuration
