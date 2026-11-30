#!/bin/bash
source /opt/ros/$ROS_DISTRO/setup.bash
echo "distro=$ROS_DISTRO launch=$(dpkg-query -W -f='${Version}' ros-$ROS_DISTRO-launch 2>/dev/null) launch_xml=$(dpkg-query -W -f='${Version}' ros-$ROS_DISTRO-launch-xml 2>/dev/null)"
for c in A B C D E F; do echo "== case $c"; timeout 20 ros2 launch /w/$c/parent.launch.xml 2>&1 | grep -v -E "All log files|logging verbosity|process started|process has finished"; echo "exit=${PIPESTATUS[0]}"; done
