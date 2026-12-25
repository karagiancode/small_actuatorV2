# small_actuatorV2: a 3D-printable desktop robot arm

The second version of [small_actuator](https://github.com/karagiancode/small_actuator): a small robot arm designed in Autodesk Fusion for 3D printing in PLA and driven by low-cost steppers and servos. An Arduino UNO with a CNC shield controls it. This repository holds the CAD, the print files, the wiring, a small test program, a ROS 2 / Gazebo model and the simulated load tests that show which joint limits the arm.

![small_actuatorV2](media/hero.png)

![Motion of the CAD model](media/motion.gif)

*Joint motion of the CAD model, recorded in Autodesk Fusion. Full video: [media/motion.mp4](media/motion.mp4)*

## Status

- [x] CAD of the full arm
- [x] URDF with masses and inertias from the CAD geometry
- [x] Load tests in Gazebo
- [x] Arduino test program, compiled for the UNO and checked in a simulator
- [ ] Test program on the real arm
- [ ] Load tests on the real arm
- [ ] Stronger elbow for a 500 g payload

All payload figures below come from simulation. Nothing has been measured on hardware yet.

## Joints

| Joint | Motor | Transmission | Limits |
|---|---|---|---|
| J1 Base yaw | NEMA 17 (42BYGH603) | Printed planetary gearbox 15T / 21T x3 / 57T, 4.8:1 | ±170° |
| J2 Shoulder | NEMA 17 (42BYGH603) | GT2 belt 20T to 60T, 3:1 | −25° to +100° |
| J3 Elbow | 28BYJ-48 | GT2 belt 12T to 48T, 4:1 | −75° to +100° |
| J4 Wrist pitch | 28BYJ-48 | Direct | ±90° |
| J5 Wrist roll | MG90 servo | Direct | ±90° |
| Gripper | MG90 servo | Two fingers on meshing 14T gears | |

Both links are 60 mm between axes. The shoulder is prepared for an AS5600 magnetic encoder, and the elbow and wrist have homing microswitches.

## Planetary gearbox in the base

![The planetary gearbox turning](media/planetary.gif)

The motor turns the 15-tooth sun gear. The three planets roll inside the 57-tooth ring, which is fixed to the base, and carry the turntable around with them. The ratio is 1 + 57/15 = 4.8, so the arm turns once for every 4.8 turns of the motor, in the same direction. The turntable is drawn transparent here.

## How much can it lift?

![Payload limits](media/payload_limits.png)

The arm was tested stretched out horizontally, the worst case for gravity. The goal is 500 g.

- **With the wrist and gripper as drawn**, the wrist gives out first, between 15 and 20 g. Its motor drives the joint directly and has very little torque.
- **With a simple hook in place of the wrist**, the shoulder holds 500 g. The elbow does not: it holds 130 g and drops 145 g.
- **The elbow is the part to change.** It needs about 0.33 N·m for 500 g on the hook, and a 28BYJ-48 with a 4:1 belt gives about 0.12 N·m. When the elbow was given enough torque in simulation, the arm held 500 g on the hook.

Method, assumptions and all runs: [docs/gazebo_tests.md](docs/gazebo_tests.md)

## Electronics and test program

![Wiring overview](media/wiring.png)

An Arduino UNO with a CNC Shield V3 runs the arm. Two DRV8825 drivers on the shield move the base and shoulder, two ULN2003 boards move the elbow and wrist pitch, and the two servos connect straight to the UNO.

[firmware/small_actuatorV2_test](firmware/small_actuatorV2_test/small_actuatorV2_test.ino) is a simple program for testing only. It moves one joint at a time from the Serial Monitor: `B 20` turns the base to 20°, `T` tests the four stepper joints in turn, `X` stops. It has no homing and no coordinated motion.

Read [docs/wiring.md](docs/wiring.md) before connecting power. It covers the pins, the driver current and the first test.

ROS 2 is used only for the simulation, on a PC. It does not control the real arm.

## Repository layout

```
cad/small_actuatorV2.step        full assembly
cad/stl/                         25 printable parts, quantity in the file name
docs/                            wiring, bill of materials, test method and results
firmware/small_actuatorV2_test/  Arduino test program
media/                           images and video
results/                         summary table and raw simulation logs
ros2_ws/src/                     ROS 2 package small_actuator_v2_description
```

## Run the simulation

Ubuntu 24.04 (WSL2 works) with ROS 2 Jazzy and Gazebo Harmonic.

```bash
sudo apt install ros-jazzy-ros-gz ros-jazzy-gz-ros2-control ros-jazzy-ros2-control \
                 ros-jazzy-ros2-controllers ros-jazzy-xacro python3-colcon-common-extensions
cd ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build && source install/setup.bash

# one headless load test: 130 g on the hook
ros2 run small_actuator_v2_description run_load_test.sh 0.13 hook_130g.csv hook

# 500 g on the hook, with an elbow motor that can give 1.35 N·m
ros2 run small_actuator_v2_description run_load_test.sh 0.5 hook_500g.csv hook elbow=1.35

# plot a run
ros2 run small_actuator_v2_description plot_run.py run.png hook_130g.csv
```

To watch it, start Gazebo with its window and run the test from a second terminal:

```bash
ros2 launch small_actuator_v2_description sim.launch.py gui:=true
ros2 run small_actuator_v2_description load_test.py run.csv
```

## Print

PLA, 0.2 mm layers, default infill. The STL files keep their position in the assembly, so lay each part flat in the slicer. The hardware list is in [docs/bill_of_materials.md](docs/bill_of_materials.md).

## License

All rights reserved. You are welcome to look around, but using, copying, building or selling this design needs my written permission. Open an [issue](https://github.com/karagiancode/small_actuatorV2/issues) to ask. Full text: [LICENSE](LICENSE)

## Author

Vasileios Karagiannidis, Computer Engineering, International Hellenic University
