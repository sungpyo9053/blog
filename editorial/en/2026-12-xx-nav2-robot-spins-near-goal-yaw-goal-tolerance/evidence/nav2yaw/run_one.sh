#!/bin/bash
# usage: run_one.sh TOL N   (on host, inside ~/nav2yaw)
set -u
TOL=$1; N=$2; cd ~/nav2yaw
GX=-0.55; GY=-0.55; GYAW=1.5708; XYTOL=0.25; TMO=120
sed "s/^      yaw_goal_tolerance: 0.25$/      yaw_goal_tolerance: $TOL/" nav2_params_default.yaml > params/nav2_params_yaw_$TOL.yaml
grep -n "yaw_goal_tolerance" params/nav2_params_yaw_$TOL.yaml
L=run_${TOL}_${N}
: > $L.log
echo "# $(TZ=Asia/Seoul date -Is) tol=$TOL n=$N goal=($GX,$GY,$GYAW)" >> $L.log
docker rm -f nav2yaw_sim >/dev/null 2>&1
docker run -d --name nav2yaw_sim --memory=3g -v ~/nav2yaw:/w -e TURTLEBOT3_MODEL=waffle nav2yaw:humble bash -c "
  source /opt/ros/humble/setup.bash; source /usr/share/gazebo/setup.sh; export GAZEBO_MODEL_PATH=\$GAZEBO_MODEL_PATH:/opt/ros/humble/share/turtlebot3_gazebo/models GAZEBO_MODEL_DATABASE_URI=
  ros2 launch nav2_bringup tb3_simulation_launch.py headless:=True use_rviz:=False params_file:=/w/params/nav2_params_yaw_$TOL.yaml > /w/launch_${TOL}_${N}.log 2>&1 &
  sleep 5; (timeout 900 gz stats -p > /w/gzstats_${TOL}_${N}.txt 2>&1 &)
  timeout 900 python3 /w/probe.py /w/$L $GX $GY $GYAW $XYTOL $TMO > /dev/null 2>> /w/$L.log
  echo PROBE_EXIT=\$? >> /w/$L.log"
docker wait nav2yaw_sim >/dev/null
docker rm -f nav2yaw_sim >/dev/null
tail -6 $L.log
