FROM ros:humble-ros-base
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends     ros-humble-navigation2 ros-humble-nav2-bringup ros-humble-turtlebot3-gazebo ros-humble-turtlebot3     ros-humble-gazebo-ros-pkgs python3-yaml && rm -rf /var/lib/apt/lists/*
ENV TURTLEBOT3_MODEL=waffle
