"""
Run this FIRST, before the session:   python check_setup.py

It checks that OpenCV and NumPy are installed and that your webcam works.
A window with your camera feed and "You're ready!" means you are good to go.
"""
import sys
import time

print(f"Python {sys.version.split()[0]}")
try:
    import cv2
    import numpy as np
except ImportError as e:
    raise SystemExit(f"Missing package: {e.name}\nFix: pip install opencv-python numpy")
print(f"OpenCV {cv2.__version__}, NumPy {np.__version__}")

source = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else (sys.argv[1] if len(sys.argv) > 1 else 0)
cap = cv2.VideoCapture(source)
if not cap.isOpened():
    raise SystemExit(
        "Could not open the webcam.\n"
        "- Close Zoom / Meet / any other app using the camera\n"
        "- macOS: System Settings > Privacy & Security > Camera > allow your terminal / VS Code\n"
        "- Windows: Settings > Privacy > Camera > allow desktop apps\n"
        "- Try another camera index: python check_setup.py 1"
    )

frames, start = 0, time.time()
print("Camera opened. Press q to close the window.")
while True:
    ok, frame = cap.read()
    if not ok:
        raise SystemExit("The camera opened but returned no image. Try another index: python check_setup.py 1")
    frames += 1
    fps = frames / max(time.time() - start, 1e-3)
    frame = cv2.flip(frame, 1)
    cv2.putText(frame, "You're ready!", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (0, 230, 255), 4)
    cv2.putText(frame, f"{fps:.0f} FPS - press q to close", (20, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.imshow("Setup check", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
print(f"All good ({fps:.0f} FPS). See you at the session!")
