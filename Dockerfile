FROM osrf/ros:humble-desktop

# Base dependencies
RUN apt-get update && apt-get install -y \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Axelera Voyager SDK installation (This is a placeholder command; replace it with the custom .whl or pip package available on your system)
# Example: RUN pip3 install axelera-voyager
RUN pip3 install setuptools==58.2.0

WORKDIR /ros2_ws
COPY ./src /ros2_ws/src

# Build the ROS 2 package
RUN /bin/bash -c "source /opt/ros/humble/setup.bash && colcon build"

# Default command: Load the ROS 2 environment and start the Node when the container runs
CMD ["/bin/bash", "-c", "source /opt/ros/humble/setup.bash && source install/setup.bash && ros2 run axelera_ros2_pkg detection_publisher"]
