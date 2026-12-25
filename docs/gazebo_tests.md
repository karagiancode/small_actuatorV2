# Gazebo load tests

Question: how much can small_actuatorV2 hold with the arm stretched out horizontally, and which joint gives out first?

## Setup

- ROS 2 Jazzy, Gazebo Harmonic, `gz_ros2_control` with an effort (torque) interface.
- The URDF comes from the CAD assembly: five links, with mass, centre of mass and inertia computed from the geometry. PLA parts are counted as 0.85 mm shells plus 15% infill; motors use catalogue masses.
- One PID loop per joint. Its output torque is cut at what the motor and its reduction can give. There is no gravity compensation, so the integral term has to find the holding torque.

| Joint | Torque limit at the joint | Comes from |
|---|---|---|
| Base | 1.34 N·m | NEMA 17 at 0.40 N·m x 4.8 x 0.7 |
| Shoulder | 1.08 N·m | NEMA 17 at 0.40 N·m x 3 x 0.9 |
| Elbow | 0.122 N·m | 28BYJ-48 at 0.034 N·m x 4 x 0.9 |
| Wrist | 0.034 N·m | 28BYJ-48, direct |

## Test

1. The arm starts hanging straight down.
2. The shoulder lifts the arm and the load to horizontal in 4 s and holds it.
3. The elbow and wrist lift by 0.6 rad while the base turns by 0.8 rad, then everything holds again.

A joint passes when its error stays under 2° during both holds. To find the limit of one joint, the others are given extra torque. The payload is a point mass between the gripper jaws, 86 mm from the wrist axis. In the hook version the wrist and gripper are removed and the load hangs at the end of the second link, 60 mm from the elbow and 120 mm from the shoulder.

## Results

| Tool | Joint | Holds | Fails at | Static calculation |
|---|---|---|---|---|
| Gripper | Wrist | 15 g | 20 g | 19 g |
| Gripper | Elbow | 30 g | 35 g | 33 g |
| Gripper | Shoulder | 440 g | 460 g | 455 g |
| Hook | Elbow | 130 g | 145 g | 150 g |
| Hook | Shoulder | 800 g | 850 g | 833 g |

With an elbow limit of 1.35 N·m, the arm held 500 g on the hook with less than 0.4° of error.

Holding torque for 500 g on the hook: 0.687 N·m at the shoulder and 0.330 N·m at the elbow in Gazebo, against 0.688 and 0.329 N·m by hand calculation.

All runs are in `results/summary.csv`; the time series are in `results/raw_runs.zip`.

## Limits of the model

- **Motor torque is assumed, not measured.** At a more cautious 0.26 N·m for the NEMA 17, the shoulder limit is 0.702 N·m. It still held 500 g on the hook, but with only 2% to spare.
- The steppers are modelled as torque sources. Lost steps, belt stretch, gear backlash and flexing of the PLA are not included.
- The run with the stronger elbow does not include the extra weight of a larger motor.
