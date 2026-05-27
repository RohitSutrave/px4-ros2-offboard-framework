# PX4 ROS2 Offboard Framework

ROS2 + PX4 + Gazebo SITL framework for autonomous drone experimentation, Offboard control, telemetry monitoring, and swarm robotics research.

This repository demonstrates integration between:

- PX4 SITL flight controller
- Gazebo Harmonic simulator
- ROS2 Humble
- Micro XRCE-DDS bridge
- Offboard control nodes

The system operates as a distributed robotic architecture running locally on a single machine.

---

# Features

- PX4 Offboard control using ROS2
- Gazebo Harmonic simulation
- DDS ↔ XRCE ↔ uORB communication pipeline
- Autonomous mission execution
- Swarm takeoff experimentation
- Telemetry monitoring
- Target tracking experiments
- Multi-process robotics architecture

---

# System Architecture

```text
ROS2 Node
    ↓ DDS
MicroXRCE-DDS Agent
    ↓ XRCE (UDP 8888)
PX4 XRCE Client
    ↓ uORB
PX4 Controllers
    ↓ gz_bridge
gz-transport
    ↓
Gazebo Physics
```

---

# Full Process Architecture

```text
                   ┌────────────────────────────┐
                   │   ROS2 Offboard Node       │
                   │   mission.py               │
                   └─────────────┬──────────────┘
                                 │ DDS
                                 ▼
                   ┌────────────────────────────┐
                   │ MicroXRCE-DDS Agent        │
                   │ UDP : 8888                 │
                   └─────────────┬──────────────┘
                                 │ XRCE
                                 ▼
                   ┌────────────────────────────┐
                   │ PX4 SITL                   │
                   │                            │
                   │ EKF2                       │
                   │ Commander                  │
                   │ Position Controller        │
                   │ Attitude Controller        │
                   │ uORB                       │
                   │ gz_bridge                  │
                   └─────────────┬──────────────┘
                                 │ gz-transport
                                 ▼
                   ┌────────────────────────────┐
                   │ Gazebo Harmonic            │
                   │ Physics + Sensors + GUI    │
                   └────────────────────────────┘
```

---

# Communication Stack

| Layer | Purpose |
|---|---|
| DDS | ROS2 middleware communication |
| XRCE-DDS | Lightweight DDS transport to PX4 |
| uORB | Internal PX4 publish-subscribe bus |
| gz-transport | Gazebo communication |
| MAVLink | Ground station telemetry |

---

# Control Flow

```text
ROS2 Node
→ OffboardControlMode
→ TrajectorySetpoint
→ VehicleCommand
→ PX4 Controllers
→ actuator_motors
→ Gazebo motors
```

---

# Sensor Feedback Flow

```text
Gazebo sensors
→ gz_bridge
→ uORB
→ EKF2
→ vehicle_local_position
→ ROS2 telemetry topics
```

---

# Repository Structure

```text
px4-ros2-offboard-framework/
│
├── README.md
├── requirements.txt
│
├── docs/
│   ├── architecture.md
│   ├── communication_stack.md
│   └── setup_guide.md
│
├── launch/
│   └── full_stack.launch.py
│
├── scripts/
│   ├── mission.py
│   ├── swarm_takeoff.py
│   ├── master_takeoff.py
│   ├── target_tracker.py
│   └── telemetry_hunter.py
│
├── diagrams/
│
└── configs/
```

---

# Scripts

| Script | Purpose |
|---|---|
| mission.py | Autonomous mission execution |
| swarm_takeoff.py | Multi-drone takeoff experiments |
| master_takeoff.py | Basic Offboard takeoff |
| target_tracker.py | Vision/target tracking experiments |
| telemetry_hunter.py | Telemetry monitoring and diagnostics |

---

# Runtime Components

The system runs multiple independent Linux processes:

1. PX4 SITL
2. Gazebo physics server
3. Gazebo GUI renderer
4. MicroXRCE-DDS Agent
5. ROS2 Offboard node
6. Optional QGroundControl

---

# Timing

PX4 internal loops:

- IMU processing ~250Hz
- Attitude control ~250Hz
- Position control ~100Hz

ROS2 Offboard setpoint publishing:

- Typical: 10Hz–50Hz

---

# Startup Sequence

## Terminal 1

```bash
MicroXRCEAgent udp4 -p 8888
```

## Terminal 2

```bash
cd ~/PX4-Autopilot
make px4_sitl gz_x500
```

## Terminal 3

```bash
source /opt/ros/humble/setup.bash
source ~/px4_ws/install/setup.bash

python3 scripts/mission.py
```

---

# Verify Communication

Check PX4 DDS topics:

```bash
ros2 topic list | grep fmu
```

Check setpoint frequency:

```bash
ros2 topic hz /fmu/in/trajectory_setpoint
```

---

# Key Concepts

## PX4 Is Not a ROS Node

PX4 runs as a standalone flight controller process.

ROS2 communicates externally through XRCE-DDS bridge transport.

---

## Control Ownership

ROS2 provides:
- trajectory references
- mission goals
- external commands

PX4 owns:
- stabilization
- actuator generation
- failsafe handling
- state estimation

---

# Failure Conditions

## XRCE Failure

If XRCE communication stops:
- Offboard heartbeat lost
- PX4 exits Offboard mode
- failsafe activates

---

## Gazebo Failure

If Gazebo physics stops:
- sensor updates stop
- EKF2 timeouts occur
- failsafe activates

---

# Current Limitations

- intermittent failsafe events under high CPU load
- basic launch orchestration
- no distributed swarm synchronization yet
- limited fault recovery handling

---

# Future Work

- multi-agent swarm coordination
- distributed Offboard synchronization
- ROS2 launch orchestration
- AI-assisted navigation
- thermal/vision integration
- autonomous task allocation

---

# Tested Environment

- Ubuntu 22.04
- ROS2 Humble
- Gazebo Harmonic
- PX4 SITL
- Micro XRCE-DDS Agent

---

# License

MIT License
