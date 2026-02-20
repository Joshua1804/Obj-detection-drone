import socket
import struct
import time
import threading
import config

class PlutoConnection:
    def __init__(self):
        self.ip = config.DRONE_IP
        self.port = config.DRONE_PORT
        self.sock = None
        self.connected = False
        
        # RC Channels: [Roll, Pitch, Throttle, Yaw, AUX1, AUX2, AUX3, AUX4]
        # Roll: Left/Right, Pitch: Forward/Backward, Throttle: Up/Down, Yaw: Rotate
        # AUX1: Arm/Disarm usually
        self.rc_channels = [config.RC_MID, config.RC_MID, 1000, config.RC_MID, 1000, 1000, 1000, 1000]
        
        self.running = False
        self.thread = None

    def connect(self):
        """Establish connection to the drone."""
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(2.0) # 2 second timeout
            self.sock.connect((self.ip, self.port))
            self.connected = True
            self.running = True
            
            # Start the thread to send RC data continuously
            self.thread = threading.Thread(target=self._send_loop)
            self.thread.daemon = True
            self.thread.start()
            
            print(f"Connected to Pluto X at {self.ip}:{self.port}")
            return True
        except Exception as e:
            print(f"Failed to connect: {e}")
            self.connected = False
            return False

    def disconnect(self):
        """Cleanly disconnect."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=1.0)
        
        if self.sock:
            try:
                self.disarm() # Try to disarm before closing
                time.sleep(0.1)
                self.sock.close()
            except:
                pass
        self.connected = False
        print("Disconnected.")

    def _create_msp_packet(self, command, data):
        """Create a MultiWii Serial Protocol (MSP) packet."""
        # Header: $M<
        # Size: Byte (length of data)
        # Type: Byte (command code)
        # Data: Payload
        # Checksum: XOR of size, type, and data bytes
        
        payload_size = len(data)
        checksum = 0
        
        # XOR checksum calculation
        checksum ^= payload_size
        checksum ^= command
        for byte in data:
            checksum ^= byte
            
        header = b'$M<'
        packet = header + struct.pack('<BB', payload_size, command) + data + struct.pack('<B', checksum)
        return packet

    def _send_loop(self):
        """Continuously send RC data to keep the drone alive/responsive."""
        while self.running:
            try:
                 # MSP_SET_RAW_RC = 200
                 # Payload is 16 bytes (8 channels * 2 bytes each, little endian)
                data = b''
                for channel_val in self.rc_channels:
                    data += struct.pack('<H', channel_val) # Unsigned short (2 bytes)
                    
                packet = self._create_msp_packet(config.MSP_SET_RAW_RC, data)
                self.sock.send(packet)
                
                # MSP requires frequent updates (e.g., every 22ms - 50ms)
                time.sleep(0.04) 
                
            except Exception as e:
                print(f"Error in send loop: {e}")
                self.running = False
                self.connected = False
                break

    def set_rc(self, channel_index, value):
        """Set a specific RC channel value."""
        if 0 <= channel_index < len(self.rc_channels):
            self.rc_channels[channel_index] = max(config.RC_MIN, min(config.RC_MAX, value))

    # --- High Level Commands ---

    def arm(self):
        """Arm the drone (Start motors)."""
        print("Arming...")
        # Typically AUX1 or Throttle constraints are used for arming in Pluto
        # Standard Cleanflight/Betaflight arming via AUX1 (Channel 4, 0-indexed)
        self.rc_channels[3] = config.RC_MID # Yaw centered
        self.rc_channels[2] = 1000 # Throttle down
        self.rc_channels[4] = 1500 # AUX1 active (Check your drone config!)
        time.sleep(0.5)

    def disarm(self):
        """Disarm the drone (Stop motors)."""
        print("Disarming...")
        self.rc_channels[4] = 1000 # AUX1 inactive
        self.rc_channels[2] = 1000 # Throttle down

    def takeoff(self):
        """Takeoff sequence."""
        if not self.connected: return
        print("Taking off...")
        self.arm()
        time.sleep(1)
        # Increase throttle to hover
        self.rc_channels[2] = 1500  # Mid throttle might be hover for some, or climb
        # Often better to ramp up used in scripts, but for simple logic:
        # User usually manually controls throttle take off in semi-autonomous modes 
        # unless altitude hold is available. Assuming Altitude Hold logic if available.
        # For safety in this project, we might just arm and let user control throttle manually 
        # via keyboard override, or set a fixed low hover throttle.

    def land(self):
        """Land sequence."""
        print("Landing...")
        self.rc_channels[2] = 1300 # Decrease throttle
        time.sleep(2)
        self.rc_channels[2] = 1000 # Cut throttle
        self.disarm()

    def hover(self):
        """Reset pitch/roll to neutral."""
        self.rc_channels[0] = config.RC_MID # Roll
        self.rc_channels[1] = config.RC_MID # Pitch
        self.rc_channels[3] = config.RC_MID # Yaw

    def move_forward(self):
        self.rc_channels[1] = config.RC_MID + config.SPEED_LOW

    def move_backward(self):
        self.rc_channels[1] = config.RC_MID - config.SPEED_LOW

    def move_left(self):
        self.rc_channels[0] = config.RC_MID - config.SPEED_LOW

    def move_right(self):
        self.rc_channels[0] = config.RC_MID + config.SPEED_LOW
        
    def stop_movement(self):
        """Stop directional movement but keep throttle."""
        self.hover()

    def get_rc_status(self):
        return self.rc_channels
