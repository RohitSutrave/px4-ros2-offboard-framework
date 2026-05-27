# PX4 + ROS2 + Gazebo Architecture

## Overview

This framework implements ROS2 Offboard control using PX4 SITL and Gazebo Harmonic simulation.

The system consists of:

- PX4 SITL flight controller
- Gazebo simulation environment
- ROS2 Offboard control nodes
- Micro XRCE-DDS communication bridge

The architecture is distributed even though all components run on a single machine.

---

# System Architecture

ROS2 Node
→ DDS
→ MicroXRCEAgent
→ PX4 uxrce_dds_client
→ uORB
→ PX4 Controllers
→ gz_bridge
→ Gazebo Physics

---

# Main Components

## ROS2 Nodes

External control layer.

Responsible for:
- trajectory setpoints
- mission execution
- swarm coordination
- telemetry monitoring

Scripts:
- mission.py
- swarm_takeoff.py
- target_tracker.py
- telemetry_hunter.py

---

## Micro XRCE DDS Agent

Acts as transport bridge between:
- ROS2 DDS network
- PX4 XRCE client

Communication:
- UDP port 8888

---

## PX4 SITL

Main flight controller process.

Contains:
- Commander
- EKF2
- Position controller
- Attitude controller
- uORB messaging system
- gz_bridge
- XRCE DDS client

---

## uORB

Internal PX4 publish-subscribe messaging bus.

Used for:
- sensor data
- controller outputs
- estimator outputs
- command handling

---

## Gazebo Harmonic

Simulation environment providing:
- rigid body physics
- IMU simulation
- GPS simulation
- motor dynamics
- environment simulation

---

# Data Flow

## Control Path

ROS2 Node
→ OffboardControlMode
→ TrajectorySetpoint
→ VehicleCommand
→ PX4 controllers
→ actuator_motors
→ Gazebo motors

---

## Sensor Feedback Path

Gazebo sensors
→ gz_bridge
→ uORB
→ EKF2
→ vehicle_local_position
→ ROS2 telemetry topics

---

# Control Ownership

ROS2 provides:
- high-level commands
- mission goals
- trajectory references

PX4 owns:
- stabilization
- failsafe handling
- actuator generation
- state estimation

---

# Timing

PX4 control loops:
- attitude control ~250Hz
- position control ~100Hz

ROS2 Offboard setpoints:
- typically 10Hz–50Hz

---

# Current Limitations

- intermittent failsafe events under heavy load
- GCS dependency in some missions
- basic mission/state management
- no distributed swarm synchronization yet
