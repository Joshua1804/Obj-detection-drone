import sys

try:
    import cv2
    import numpy as np
except ImportError as e:
    print(f"Error: Missing required module '{e.name}'.")
    print("Please run the setup script to install dependencies:")
    print("  ./setup.sh")
    print("And run the project using the virtual environment:")
    print("  ./venv/bin/python main.py")
    sys.exit(1)

import threading
import time
import config
from drone_control import PlutoConnection
from vision import FrameProcessor

def main():
    print("Initializing Pluto X Obstacle Detection System...")
    
    # 1. Initialize Drone Connection
    drone = PlutoConnection()
    # Note: Connect might fail if drone is off, but we continue for testing vision
    connected = drone.connect()
    
    if not connected:
        print("WARNING: Drone not detected. Running in SIMULATION/VISION ONLY mode.")
    
    # 2. Initialize Vision
    vision = FrameProcessor()
    
    # 3. Start Video Stream
    print(f"Opening camera stream: {config.CAMERA_URL}")
    # Use 0 for webcam if drone stream fails/for testing
    cap = cv2.VideoCapture(config.CAMERA_URL) 
    
    if not cap.isOpened():
        print(f"Failed to open stream {config.CAMERA_URL}. Trying default webcam (0)...")
        cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Error: Could not open any video source.")
        return

    # 4. Main Loop
    last_command_time = time.time()
    
    try:
        while True:
            # A. Capture Frame
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame.")
                break

            # B. Process Frame
            processed_frame, detection = vision.process_frame(frame)
            
            # C. Drone Control Logic
            current_time = time.time()
            if current_time - last_command_time > 0.1: # Limit command frequency (10Hz)
                if connected and detection:
                    action = detection['action']
                    
                    # Basic autonomous logic
                    # Reset roll/pitch to neutral before applying new command
                    drone.hover()
                    
                    if action == "MOVE_RIGHT":
                        drone.move_right()
                    elif action == "MOVE_LEFT":
                        drone.move_left()
                    elif action == "MOVE_BACK":
                         drone.move_backward()
                    elif action == "STOP_AND_HOVER":
                        drone.hover()
                        # specific avoidance stop logic if needed
                    
                    last_command_time = current_time

            # D. Display
            cv2.imshow("Pluto X Vision", processed_frame)
            
            # E. Manual Override / Input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'): # Quit
                break
            elif key == ord('t'): # Takeoff
                if connected: drone.takeoff()
            elif key == ord('l'): # Land
                if connected: drone.land()
            elif key == 32: # Spacebar - EMERGENCY STOP
                print("EMERGENCY STOP!")
                if connected: 
                    drone.disarm()
            elif key == ord('w'): # Manual Forward
                if connected: drone.move_forward()
            elif key == ord('s'): # Manual Backward
                if connected: drone.move_backward()
            elif key == ord('a'): # Manual Left
                if connected: drone.move_left()
            elif key == ord('d'): # Manual Right
                if connected: drone.move_right()

    except KeyboardInterrupt:
        print("Interrupted by user.")
    
    finally:
        # Cleanup
        print("Shutting down...")
        cap.release()
        cv2.destroyAllWindows()
        drone.disconnect()

if __name__ == "__main__":
    main()
