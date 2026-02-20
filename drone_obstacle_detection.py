import cv2
import numpy as np

# Pluto Camera Stream URL
url = "http://192.168.4.1:8080/video"

cap = cv2.VideoCapture(url)

if not cap.isOpened():
    print("Error: Cannot connect to camera")
    exit()

print("Camera Connected Successfully!")

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame")
        break

    frame = cv2.resize(frame, (640, 480))
    height, width, _ = frame.shape

    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Blur to reduce noise
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # Edge detection
    edges = cv2.Canny(blur, 50, 150)

    # Find contours
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Draw center dividing lines
    cv2.line(frame, (width//3, 0), (width//3, height), (255, 0, 0), 2)
    cv2.line(frame, (2*width//3, 0), (2*width//3, height), (255, 0, 0), 2)

    obstacle_left = 0
    obstacle_center = 0
    obstacle_right = 0

    for cnt in contours:
        area = cv2.contourArea(cnt)

        if area > 2000:  # filter small noise
            x, y, w, h = cv2.boundingRect(cnt)
            cx = x + w//2

            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

            if cx < width//3:
                obstacle_left += 1
            elif cx < 2*width//3:
                obstacle_center += 1
            else:
                obstacle_right += 1

    decision = "CLEAR"

    if obstacle_center > 0:
        decision = "STOP - OBSTACLE AHEAD"
    elif obstacle_left > obstacle_right:
        decision = "MOVE RIGHT"
    elif obstacle_right > obstacle_left:
        decision = "MOVE LEFT"

    cv2.putText(frame, decision, (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1,
                (0, 0, 255), 3)

    cv2.imshow("Pluto Obstacle Detection", frame)
    cv2.imshow("Edges", edges)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC to exit
        break

cap.release()
cv2.destroyAllWindows()