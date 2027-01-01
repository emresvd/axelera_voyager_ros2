import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import json

# Axelera Voyager SDK import (can be adapted depending on the system)
try:
    from axelera.voyager import create_inference_stream
except ImportError:
    create_inference_stream = None
    print("Warning: Axelera Voyager SDK not found. Continuing in simulation mode.")

class AxeleraDetectionPublisher(Node):
    """
    ROS 2 node that publishes object detection outputs from the
    Axelera Voyager SDK in JSON format.
    """
    def __init__(self):
        super().__init__('axelera_detection_publisher')
        
        # ROS 2 Publisher definition: String type is used for JSON format
        # Custom message types such as vision_msgs can also be added if desired.
        self.publisher_ = self.create_publisher(String, '/axelera/detections', 10)
        
        self.stream = None
        self.stream_iterator = None
        
        # Start the Inference Stream if the SDK is active (Headless Mode)
        if create_inference_stream:
            try:
                self.stream = create_inference_stream(
                    network="yolov8m-coco",
                    sources=["video.mp4"],
                    # render=False, # Can be enabled depending on the SDK parameter to prevent drawing on screen (Headless mode)
                )
                self.stream_iterator = iter(self.stream)
                self.get_logger().info("Axelera Inference Stream started (Headless Mode).")
            except Exception as e:
                self.get_logger().error(f"Error starting stream: {e}")
        
        # A timer to periodically read from the stream
        # Read ~30 frames per second (30 Hz)
        self.timer = self.create_timer(1.0 / 30.0, self.timer_callback)
        self.get_logger().info("Axelera Detection Publisher Node is ready.")

    def timer_callback(self):
        """Periodically fetches and publishes results from each frame using the timer."""
        if not self.stream_iterator:
            return

        try:
            # Get the next frame (FrameResult) from the stream
            frame_result = next(self.stream_iterator)
            
            # Get the detections inside the incoming frame
            detections = getattr(frame_result, 'detections', [])
            
            detection_list = []
            for det in detections:
                # Extract the fields (track_id, label, score, bbox) from the detection
                track_id = getattr(det, 'track_id', -1)
                label_name = getattr(det, 'label_name', 'unknown')
                confidence_score = getattr(det, 'confidence_score', 0.0)
                bbox = getattr(det, 'bbox', [0, 0, 0, 0])  # Example format: [x1, y1, x2, y2]
                
                # Create a clean dictionary
                detection_data = {
                    "track_id": track_id,
                    "label": label_name,
                    "score": round(float(confidence_score), 2),
                    "bbox": bbox
                }
                detection_list.append(detection_data)
            
            # If there are detections, convert to a JSON string and publish to the ROS 2 topic
            if detection_list:
                json_msg = String()
                json_msg.data = json.dumps(detection_list)
                
                self.publisher_.publish(json_msg)
                self.get_logger().debug(f"Published: {json_msg.data}")
                
        except StopIteration:
            self.get_logger().info("Reached the end of the video source.")
            self.timer.cancel()  # Stop the timer
        except Exception as e:
            self.get_logger().error(f"Unexpected error while processing data: {e}")

    def cleanup(self):
        """Ensures resources are cleaned up when the node shuts down."""
        self.get_logger().info("Safely cleaning up resources...")
        if self.stream:
            try:
                # Call stop() if the SDK provides a specific stop() method to stop the stream.
                if hasattr(self.stream, 'stop'):
                    self.stream.stop()
            except Exception as e:
                self.get_logger().error(f"Error cleaning up stream: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = None
    
    try:
        node = AxeleraDetectionPublisher()
        # Start the ROS 2 spin loop
        rclpy.spin(node)
    except KeyboardInterrupt:
        print("Stopped by user via keyboard (Ctrl+C).")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        # Ensure safe shutdown of resources with try/except/finally blocks
        if node is not None:
            node.cleanup()
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
