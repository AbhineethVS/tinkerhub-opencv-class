"""
DEMO - HAWK-EYE LITE: real ball tracking + line calls

Grab any brightly coloured ball (a tennis ball is perfect) and bounce or throw
it in front of the camera. OpenCV finds it by colour, draws its flight path,
measures its speed and - like Hawk-Eye in tennis and cricket - calls every
bounce IN or OUT of the court box.

How it works: convert to HSV colour space, keep only pixels in a colour range
(cv2.inRange), find the biggest blob (cv2.findContours), and follow it frame
to frame. A bounce is when the ball stops going down and starts going up.

Run:   python demos/hawk_eye_lite.py
Keys:  m = show colour mask, c = clear trail, q = quit
Tune:  drag the sliders in the "Colour picker" window until only your ball is
       white in the mask. Defaults are for a yellow-green tennis ball.
"""
import sys
import time
from collections import deque

import cv2
import numpy as np

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "0"
SOURCE = int(SOURCE) if SOURCE.isdigit() else SOURCE
WIDTH = 960
TRAIL = 40
DEFAULTS = {"H min": 25, "H max": 45, "S min": 80, "S max": 255, "V min": 80, "V max": 255}

WHITE = (255, 255, 255)
YELLOW = (0, 230, 255)
GREEN = (80, 220, 80)
RED = (70, 70, 255)
DARK = (30, 30, 30)


def label(img, text, org, scale=1.0, color=WHITE, thickness=2):
    (tw, th), base = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)
    x, y = org
    cv2.rectangle(img, (x - 8, y - th - 10), (x + tw + 8, y + base + 6), DARK, -1)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness, cv2.LINE_AA)


def main():
    cap = cv2.VideoCapture(SOURCE)
    if not cap.isOpened():
        raise SystemExit("Could not open the webcam.")

    cv2.namedWindow("Colour picker")
    for name, value in DEFAULTS.items():
        cv2.createTrackbar(name, "Colour picker", value, 179 if name.startswith("H") else 255, lambda _: None)

    trail = deque(maxlen=TRAIL)
    calls = []            # (x, y, is_in, time)
    last_t = time.time()
    prev_vy = 0.0
    speed = 0.0
    show_mask = False

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (WIDTH, int(frame.shape[0] * WIDTH / frame.shape[1])))
        h, w = frame.shape[:2]
        now = time.time()
        dt = max(now - last_t, 1e-3)
        last_t = now

        v = {name: cv2.getTrackbarPos(name, "Colour picker") for name in DEFAULTS}
        hsv = cv2.cvtColor(cv2.GaussianBlur(frame, (11, 11), 0), cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, (v["H min"], v["S min"], v["V min"]), (v["H max"], v["S max"], v["V max"]))
        mask = cv2.erode(mask, None, iterations=2)
        mask = cv2.dilate(mask, None, iterations=2)

        court = (int(w * 0.15), int(h * 0.45), int(w * 0.85), h - 10)
        cv2.rectangle(frame, court[:2], court[2:], WHITE, 3)
        label(frame, "COURT", (court[0] + 10, court[1] + 35), 0.7)

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        ball = None
        if contours:
            biggest = max(contours, key=cv2.contourArea)
            if cv2.contourArea(biggest) > 150:
                (x, y), r = cv2.minEnclosingCircle(biggest)
                ball = (int(x), int(y), int(r))

        if ball:
            x, y, r = ball
            if trail and trail[-1] is not None:
                px, py = trail[-1]
                speed = 0.8 * speed + 0.2 * (np.hypot(x - px, y - py) / dt)
                vy = (y - py) / dt
                if prev_vy > 150 and vy < -150:  # was falling, now rising -> bounce
                    is_in = court[0] <= px <= court[2] and court[1] <= py <= court[3]
                    calls.append((px, py, is_in, now))
                prev_vy = vy
            trail.append((x, y))
            cv2.circle(frame, (x, y), r, YELLOW, 3, cv2.LINE_AA)
        else:
            trail.append(None)

        points = list(trail)
        for i in range(1, len(points)):
            if points[i - 1] is None or points[i] is None:
                continue
            thickness = int(1 + 8 * i / len(points))
            cv2.line(frame, points[i - 1], points[i], YELLOW, thickness, cv2.LINE_AA)

        calls = [c for c in calls if now - c[3] < 3.0]
        for cx, cy, is_in, _ in calls:
            color = GREEN if is_in else RED
            cv2.ellipse(frame, (cx, cy), (22, 10), 0, 0, 360, color, -1, cv2.LINE_AA)
            label(frame, "IN" if is_in else "OUT", (cx - 25, cy - 25), 1.0, color, 3)

        label(frame, "HAWK-EYE LITE", (20, 45), 1.0, YELLOW, 3)
        label(frame, f"Ball speed: {speed:5.0f} px/s" if ball else "Show me a coloured ball...", (20, 95), 0.7)

        cv2.imshow("Hawk-Eye Lite - OpenCV Sports Edition", frame)
        if show_mask:
            cv2.imshow("Colour mask", mask)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("c"):
            trail.clear()
            calls.clear()
        if key == ord("m"):
            show_mask = not show_mask
            if not show_mask:
                cv2.destroyWindow("Colour mask")

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
