# Axelera Voyager SDK – ROS 2 Integration

A containerized **ROS 2 Humble** package that bridges the **Axelera AI Voyager SDK** (Metis AIPU) with the ROS 2 ecosystem by streaming real-time object detection and tracking results as JSON messages over a ROS 2 topic.

## Overview

This project demonstrates edge AI inference integration in robotics middleware:

- **Hardware-Accelerated Inference:** Integrates `axelera.voyager.create_inference_stream` (`yolov8m-coco`) in headless mode.
- **ROS 2 Publisher Node:** Runs `AxeleraDetectionPublisher` (`rclpy`) at **30 Hz**, extracting detection metadata (`track_id`, `label`, `score`, `bbox`) and publishing JSON payloads to `/axelera/detections`.
- **Graceful Fallback & Lifecycle Management:** Detects whether the Axelera Voyager SDK is present (falling back with a warning when unavailable) and cleanly stops the inference stream and ROS 2 node on shutdown (`SIGINT` / `StopIteration`).
- **Dockerized Workflow:** Includes a `Dockerfile` and `docker-compose.yml` built on `osrf/ros:humble-desktop` with optional PCIe device passthrough for Metis hardware.

## Architecture

```
Video Source (video.mp4)
        │
        ▼
Axelera Voyager SDK (create_inference_stream, yolov8m-coco)
        │  [30 Hz Timer]
        ▼
AxeleraDetectionPublisher (ROS 2 Humble Node)
        │  std_msgs/msg/String (JSON)
        ▼
Topic: /axelera/detections
```

### Published Message Format

Each message on `/axelera/detections` (`std_msgs/msg/String`) contains a JSON array of detected objects:

```json
[
  {
    "track_id": 1,
    "label": "person",
    "score": 0.92,
    "bbox": [120, 45, 310, 420]
  }
]
```

## Project Structure

```
axelera_voyager_ros2/
├── Dockerfile
├── docker-compose.yml
└── src/
    └── axelera_ros2_pkg/
        ├── package.xml
        ├── setup.cfg
        ├── setup.py
        ├── resource/
        │   └── axelera_ros2_pkg
        └── axelera_ros2_pkg/
            ├── __init__.py
            └── axelera_detection_publisher.py
```

## Prerequisites

- **Docker** and **Docker Compose** (for containerized execution)
- **ROS 2 Humble** (if building and running natively without Docker)
- **Axelera Voyager SDK** (`.whl` or pip package for your target system; see `Dockerfile` to configure installation)
- *(Optional)* **Axelera Metis PCIe card** and an input video file (`video.mp4`)

## Quick Start (Docker)

1. **Configure the SDK & Input Video:**
   - Update `Dockerfile` to install your Axelera Voyager SDK package (e.g., `pip3 install axelera-voyager` or your local `.whl`).
   - In `docker-compose.yml`, uncomment the volume mount for your video file and, if running on Metis hardware, uncomment the PCIe `devices` passthrough:
     ```yaml
     volumes:
       - ./src:/ros2_ws/src
       - ./video.mp4:/ros2_ws/video.mp4
     devices:
       - "/dev/bus/pci:/dev/bus/pci"
     ```

2. **Build and Run:**
   ```bash
   docker compose up --build
   ```

3. **Inspect the Topic (from another terminal on the host or inside the container):**
   ```bash
   ros2 topic echo /axelera/detections
   ```

## Native ROS 2 Build & Run

If you already have ROS 2 Humble and the Axelera Voyager SDK installed locally:

```bash
source /opt/ros/humble/setup.bash
colcon build
source install/setup.bash
ros2 run axelera_ros2_pkg detection_publisher
```

## Tech Stack

- **Middleware:** ROS 2 Humble (`rclpy`, `std_msgs`, `ament_python`, `colcon`)
- **AI / Inference:** Axelera Voyager SDK (`yolov8m-coco`)
- **Language:** Python 3
- **Containerization:** Docker, Docker Compose (`osrf/ros:humble-desktop`)

## License

This project is licensed under the **Apache License 2.0** (see `src/axelera_ros2_pkg/package.xml` and `src/axelera_ros2_pkg/setup.py`).
