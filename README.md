# Pluto X Obstacle Detection & Avoidance

This project implements a real-time obstacle detection and avoidance system for the Pluto X drone using Python and OpenCV.

## Features

- **Real-time Video Stream**: Connects to the Pluto X Wi-Fi camera.
- **Obstacle Detection**: Uses Motion Detection (frame differencing) and Contours.
- **Automated Avoidance**:
  - Obstacle LEFT -> Drone moves RIGHT
  - Obstacle RIGHT -> Drone moves LEFT
  - Obstacle CENTER -> Drone STOPS/HOVERS
- **Manual Override**: Take control at any time with keyboard commands.

## Prerequisites

- **Hardware**: Pluto X Nano Drone (Model: Pluto 1.2 / Primus V5)
  - Weight: ~110 g
  - Flight Time: 8–12 min
  - Camera: WiFi FPV
  - Range: ~50 m
  - Sensors: IMU + Barometer
- **OS**: Windows, macOS, or Linux
- **Python**: 3.7+

## Installation

1. **Clone/Download** this project folder.

2. **Install Dependencies**:
   Open a terminal in the project folder and run:
   ```bash
   pip install -r requirements.txt
   ```

## Setup & Connection

1. **Power on the Pluto X Drone**.
2. **Connect your Laptop's Wi-Fi** to the Pluto X access point (e.g., `Pluto_X_...`).
   - _Note: Default password is usually `12345678` or none._
3. **Verify IP Address**:
   - The default drone IP is `192.168.4.1`.
   - If changed, update `DRONE_IP` in `config.py`.

## Running the Project

1. Run the setup script to create the environment and install dependencies:

   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

2. Run the main script using the virtual environment:
   ```bash
   ./venv/bin/python main.py
   ```

- If the drone is connected, it will attempt to handshake.
- If not connected, it will warn you and run in **Simulation Mode** (using webcam or just showing blank/black screen if no camera found).

## Controls

| Key       | Action                      |
| --------- | --------------------------- |
| **Space** | **EMERGENCY STOP (Disarm)** |
| `t`       | Takeoff                     |
| `l`       | Land                        |
| `w`       | Move Forward                |
| `s`       | Move Backward               |
| `a`       | Move Left                   |
| `d`       | Move Right                  |
| `q`       | Quit                        |

## Troubleshooting

- **No Video Feed?**
  - Check if you can access `http://192.168.4.1:8080/video` in your browser.
  - If not, check Wi-Fi connection.

- **Drone Not Responding?**
  - Ensure battery is charged.
  - Ensure no other app (like the phone app) is controlling it.
  - Check firewall settings allowing Python to use network.

## Project Structure

- `main.py`: Main entry point, control loop.
- `vision.py`: Image processing logic (Canny, Motion, Contours).
- `drone_control.py`: MSP Protocol implementation for Pluto X.
- `config.py`: Configuration constants (IP, Thresholds, Colors).
