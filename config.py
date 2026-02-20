import cv2

# --- Network Configuration ---
DRONE_IP = "192.168.4.1"  # Default IP for Pluto X
DRONE_PORT = 23           # Port for MSP commands
CAMERA_URL = "http://192.168.4.1:8080/video"

# --- Control Configuration ---
# Standard MSP command codes
MSP_SET_RAW_RC = 200
MSP_ARM = 201       # Sometimes separate, often just specific RC values
MSP_DISARM = 202    # Sometimes separate, often just specific RC values
MSP_ACC_CALIBRATION = 205

# RC Channel Limits
RC_MIN = 1000
RC_MID = 1500
RC_MAX = 2000

# Flight Speeds (PWM values relative to 1500)
# Adjust these based on testing. Higher = faster.
SPEED_LOW = 200   # Gentle movement
SPEED_HIGH = 400  # Avoiding obstacles quickly

# Safe Distances (Pixel thresholds)
# Frame usually 640x480 or similar
OBSTACLE_THRESHOLD_AREA = 5000  # Minimum contour area to be considered an obstacle
CLOSE_DISTANCE_THRESHOLD = 15000 # Area size that triggers "STOP"

# --- Vision Configuration ---
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
# ROI (Region of Interest) for detection
ROI_TOP = 100
ROI_BOTTOM = 380

# Color for overlays (B, G, R)
COLOR_RED = (0, 0, 255)
COLOR_GREEN = (0, 255, 0)
COLOR_YELLOW = (0, 255, 255)
