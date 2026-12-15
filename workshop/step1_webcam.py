"""
STEP 1 - Open the webcam

Goal:      get a live, mirrored video feed on screen.
New ideas: cv2.VideoCapture, cap.read(), cv2.flip, cv2.putText, cv2.imshow, cv2.waitKey

Run:   python workshop/step1_webcam.py
Keys:  q = quit
"""
import sys

import cv2

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "0"  # "0" = default webcam, "1" = second camera, or a video file
SOURCE = int(SOURCE) if SOURCE.isdigit() else SOURCE

cap = cv2.VideoCapture(SOURCE)
if not cap.isOpened():
    raise SystemExit(
        "Could not open the webcam.\n"
        "- Close Zoom / Meet / any other app using the camera\n"
        "- On macOS, allow camera access for your terminal in System Settings > Privacy\n"
        "- Try the second camera: python workshop/step1_webcam.py 1"
    )

while True:
    ok, frame = cap.read()  # frame is just a NumPy array: height x width x 3 (Blue, Green, Red)
    if not ok:
        break

    frame = cv2.flip(frame, 1)  # mirror it, so moving your hand right moves it right on screen

    h, w = frame.shape[:2]
    cv2.putText(frame, "Hello, OpenCV!", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
    cv2.putText(frame, f"{w} x {h} pixels", (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

    cv2.imshow("Step 1 - Webcam", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
