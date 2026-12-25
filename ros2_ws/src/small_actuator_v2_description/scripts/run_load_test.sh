#!/bin/bash
# Start headless Gazebo, run one load test, stop Gazebo.
# usage: run_load_test.sh PAYLOAD_KG OUT.csv [gripper|hook] [JOINT=NM ...]
#   ros2 run small_actuator_v2_description run_load_test.sh 0.13 hook_130g.csv hook
#   ros2 run small_actuator_v2_description run_load_test.sh 0.5 hook_500g.csv hook elbow=1.35
PAYLOAD=$1; OUT=$2; TOOL=${3:-gripper}; shift; shift; shift || true
XA="tool:=$TOOL"; TMAX=(); GAINS=()
for kv in "$@"; do
  XA="$XA ${kv%%=*}_effort:=${kv##*=}"; TMAX+=("$kv")
  # a stronger elbow or wrist carries more load: raise its gains with it
  case ${kv%%=*} in elbow) GAINS+=("elbow=3:6:0.06");; wrist) GAINS+=("wrist=2:4:0.04");; esac
done
ros2 launch small_actuator_v2_description sim.launch.py payload:="$PAYLOAD" xacro_args:="$XA" > /tmp/small_actuator_v2_sim.log 2>&1 &
LAUNCH=$!
for i in $(seq 1 60); do
  ros2 control list_controllers 2>/dev/null | grep -qE "effort_controller.* active" && break; sleep 1
done
ARGS=("$OUT" --tool "$TOOL")
[ ${#TMAX[@]} -gt 0 ] && ARGS+=(--tmax "${TMAX[@]}")
[ ${#GAINS[@]} -gt 0 ] && ARGS+=(--gains "${GAINS[@]}")
timeout 180 ros2 run small_actuator_v2_description load_test.py "${ARGS[@]}"
kill -INT $LAUNCH; sleep 3; pkill -f "gz sim.*empty.sdf"; wait $LAUNCH 2>/dev/null
