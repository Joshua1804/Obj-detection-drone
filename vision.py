import cv2
import numpy as np
import config

class FrameProcessor:
    def __init__(self):
        self.prev_frame = None

    def process_frame(self, frame):
        """
        Process the frame to detect obstacles.
        Returns:
            processed_frame: Image with overlays
            detection_info: Dictionary with 'action', 'position', 'area'
        """
        if frame is None:
            return None, None

        # Resize for performance consistency
        frame_resized = cv2.resize(frame, (config.FRAME_WIDTH, config.FRAME_HEIGHT))
        gray = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2GRAY)
        
        # 1. Motion Detection (Frame Differencing)
        if self.prev_frame is None:
            self.prev_frame = gray
            return frame_resized, {'action': 'STOP', 'position': None, 'area': 0} # Default safe state

        frame_diff = cv2.absdiff(self.prev_frame, gray)
        _, motion_thresh = cv2.threshold(frame_diff, 25, 255, cv2.THRESH_BINARY)
        motion_thresh = cv2.dilate(motion_thresh, None, iterations=2)
        
        self.prev_frame = gray # Update previous frame

        # 2. Edge Detection (Canny) - Optional, but good for structure
        edges = cv2.Canny(gray, 100, 200)

        # 3. Object Detection (Contours on Motion)
        # Using motion contours is often more robust for moving drones against static background
        # Or color based if we were tracking specific object. Here we track *changes* (obstacles approaching)
        contours, _ = cv2.findContours(motion_thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        max_area = 0
        best_cnt = None
        
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area > config.OBSTACLE_THRESHOLD_AREA:
                if area > max_area:
                    max_area = area
                    best_cnt = cnt

        action = "HOVER"
        position = "NONE"
        color = config.COLOR_GREEN

        if best_cnt is not None:
            # We found a significant obstacle
            x, y, w, h = cv2.boundingRect(best_cnt)
            cx = x + w // 2
            
            # Draw bounding box
            cv2.rectangle(frame_resized, (x, y), (x+w, y+h), config.COLOR_RED, 2)
            
            # Determine Zone
            left_boundary = config.FRAME_WIDTH // 3
            right_boundary = 2 * (config.FRAME_WIDTH // 3)

            if cx < left_boundary:
                position = "LEFT"
                action = "MOVE_RIGHT"
            elif cx > right_boundary:
                position = "RIGHT"
                action = "MOVE_LEFT"
            else:
                position = "CENTER"
                if max_area > config.CLOSE_DISTANCE_THRESHOLD:
                    action = "STOP_AND_HOVER" # Too close!
                    color = config.COLOR_RED
                else:
                    action = "MOVE_BACK" # Caution/Maintain distance
                    color = config.COLOR_YELLOW

            # Draw Centroid
            cv2.circle(frame_resized, (cx, y + h // 2), 5, config.COLOR_RED, -1)

        # Overlays
        self._draw_overlays(frame_resized, action, position, max_area, color)
        
        return frame_resized, {'action': action, 'position': position, 'area': max_area}

    def _draw_overlays(self, frame, action, position, area, color):
        # Zones
        h, w = frame.shape[:2]
        cv2.line(frame, (w//3, 0), (w//3, h), (255, 255, 0), 1)
        cv2.line(frame, (2*w//3, 0), (2*w//3, h), (255, 255, 0), 1)
        
        # Text Info
        cv2.putText(frame, f"Action: {action}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        cv2.putText(frame, f"Pos: {position} | Area: {int(area)}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        
        # Zone Labels
        cv2.putText(frame, "LEFT", (20, h-20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        cv2.putText(frame, "CENTER", (w//2 - 20, h-20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        cv2.putText(frame, "RIGHT", (w - 60, h-20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
