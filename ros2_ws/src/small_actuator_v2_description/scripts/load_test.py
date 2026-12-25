#!/usr/bin/env python3
"""PID joint controller + load test for the small_actuator_v2 arm.

Each joint: tau = Kp*e + Ki*int(e) + Kd*(dref - v), clamped to the torque the motor and its
reduction can give, with anti-windup. There is no gravity feed-forward: the integral term has
to find the holding torque.

Motion (minimum-jerk segments):
  0-1 s    arm hangs straight down
  1-5 s    shoulder lifts the arm and the load to horizontal (worst case for gravity)
  5-9 s    hold horizontal
  9-13 s   elbow and wrist lift 0.6 rad, base turns 0.8 rad
  13-16 s  hold
Writes a CSV. A joint passes when its error stays under 2 deg in both hold windows.

example: ros2 run small_actuator_v2_description load_test.py run.csv --tool hook --tmax elbow=1.35
"""
import argparse
import csv
import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray

# usable torque at each joint [N m]: motor torque * reduction * efficiency (assumed, not measured)
TMAX = {"yaw": 0.40 * 4.8 * 0.7, "shoulder": 0.40 * 3 * 0.9, "elbow": 0.034 * 4 * 0.9, "wrist": 0.034}
GAINS = {  # Kp [Nm/rad], Ki [Nm/(rad s)], Kd [Nm s/rad]
    "yaw": (10.0, 10.0, 0.4), "shoulder": (8.0, 16.0, 0.2), "elbow": (1.0, 2.0, 0.03), "wrist": (0.30, 0.6, 0.008)}
# URDF zero is the CAD pose (shoulder +30, elbow -50, wrist -35 deg); STRAIGHT = arm straight and horizontal
STRAIGHT = {"yaw": 0.0, "shoulder": -0.5236, "elbow": 0.8727, "wrist": 0.6109}
HOME = dict(STRAIGHT, shoulder=-2.0944)
SEGMENTS = [
    (1.0, 5.0, {"shoulder": STRAIGHT["shoulder"]}),
    (9.0, 13.0, {"elbow": STRAIGHT["elbow"] + 0.6, "wrist": STRAIGHT["wrist"] + 0.6, "yaw": 0.8}),
]
T_END = 16.0
HOLD_WINDOWS = [(7.0, 9.0), (14.0, 16.0)]
TOL = math.radians(2.0)


def minjerk(s):
    s = min(max(s, 0.0), 1.0)
    return 10 * s**3 - 15 * s**4 + 6 * s**5, 30 * s**2 - 60 * s**3 + 30 * s**4


def reference(t, joints):
    pos, vel = {j: HOME[j] for j in joints}, {j: 0.0 for j in joints}
    for t0, t1, target in SEGMENTS:
        if t < t0:
            continue
        p, dp = minjerk((t - t0) / (t1 - t0))
        for j, g in target.items():
            if j in pos:
                start = pos[j]
                pos[j] = start + (g - start) * p
                vel[j] = (g - start) * dp / (t1 - t0) if t < t1 else 0.0
    return pos, vel


class LoadTest(Node):
    def __init__(self, args):
        super().__init__("load_test", parameter_overrides=[rclpy.parameter.Parameter("use_sim_time", value=True)])
        self.joints = [j for j in ("yaw", "shoulder", "elbow", "wrist") if not (args.tool == "hook" and j == "wrist")]
        self.tmax = dict(TMAX)
        for kv in args.tmax:
            k, v = kv.split("=")
            self.tmax[k] = float(v)
        self.gains = dict(GAINS)
        for kv in args.gains:
            k, v = kv.split("=")
            self.gains[k] = tuple(float(x) for x in v.split(":"))
        self.out = args.out
        self.integral = {j: 0.0 for j in self.joints}
        self.t0 = self.last_t = None
        self.rows = []
        self.done = False
        self.pub = self.create_publisher(Float64MultiArray, "/effort_controller/commands", 10)
        self.create_subscription(JointState, "/joint_states", self.on_state, 50)

    def on_state(self, msg):
        state = {n: (p, v) for n, p, v in zip(msg.name, msg.position, msg.velocity)}
        if self.done or not all(j + "_joint" in state for j in self.joints):
            return
        now = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        if self.t0 is None:
            self.t0 = now
        t = now - self.t0
        dt = 0.0 if self.last_t is None else max(0.0, t - self.last_t)
        self.last_t = t
        ref, dref = reference(t, self.joints)
        cmd, row = [], [t]
        for j in self.joints:
            p, v = state[j + "_joint"]
            kp, ki, kd = self.gains[j]
            lim = self.tmax[j]
            e = ref[j] - p
            pd = kp * e + kd * (dref[j] - v)
            candidate = self.integral[j] + e * dt
            u = pd + ki * candidate
            if abs(u) < lim or (u > 0) != (e > 0):  # anti-windup: do not push further into saturation
                self.integral[j] = candidate
            u = max(-lim, min(lim, pd + ki * self.integral[j]))
            cmd.append(u)
            row += [ref[j], p, v, u]
        self.pub.publish(Float64MultiArray(data=cmd))
        self.rows.append(row)
        if t >= T_END:
            self.finish()

    def finish(self):
        self.done = True
        self.pub.publish(Float64MultiArray(data=[0.0] * len(self.joints)))
        with open(self.out, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["t"] + [f"{j}_joint_{k}" for j in self.joints for k in ("ref", "pos", "vel", "tau")])
            w.writerows(self.rows)
        for i, j in enumerate(self.joints):
            err = max(abs(r[1 + 4 * i] - r[2 + 4 * i]) for r in self.rows if any(a <= r[0] <= b for a, b in HOLD_WINDOWS))
            peak = max(abs(r[4 + 4 * i]) for r in self.rows)
            print(f"{j:9s} max hold error {math.degrees(err):7.2f} deg   peak torque {peak:.3f} of {self.tmax[j]:.3f} N m   "
                  f"{'PASS' if err < TOL else 'FAIL'}", flush=True)
        raise SystemExit


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", help="CSV file to write")
    ap.add_argument("--tool", choices=("gripper", "hook"), default="gripper")
    ap.add_argument("--tmax", nargs="*", default=[], metavar="JOINT=NM", help="usable torque, e.g. elbow=1.35")
    ap.add_argument("--gains", nargs="*", default=[], metavar="JOINT=KP:KI:KD")
    args = ap.parse_args(rclpy.utilities.remove_ros_args()[1:])
    rclpy.init()
    node = LoadTest(args)
    try:
        rclpy.spin(node)
    except SystemExit:
        pass
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()
