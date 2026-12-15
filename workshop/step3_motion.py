"""
STEP 3 - Teach the computer to "see" movement

Goal:      build a motion sensor. Compare each frame with the previous one;
           pixels that changed a lot are where something moved.
New ideas: grayscale, GaussianBlur, absdiff, threshold, dilate, countNonZero,
           slicing a NumPy array to look at just one region (the ball)

Run:   python workshop/step3_motion.py
Keys:  q = quit, space = drop a new ball
Try:   wave at the ball - it turns green when enough of it is "touched".
"""
import random
import sys

import cv2

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "0"
SOURCE = int(SOURCE) if SOURCE.isdigit() else SOURCE
WIDTH = 960
GRAVITY = 0.7
BALL_R = 38
MOTION_THRESHOLD = 25  # how much a pixel must change (0-255) to count as movement
HIT_RATIO = 0.12       # fraction of the ball's area that must be moving to count as a touch

cap = cv2.VideoCapture(SOURCE)
if not cap.isOpened():
    raise SystemExit("Could not open the webcam (see step 1 for fixes).")


def new_ball():
    return WIDTH / 2, 60.0, random.uniform(-4, 4), 0.0


ball_x, ball_y, vel_x, vel_y = new_ball()
prev_gray = None

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    frame = cv2.resize(frame, (WIDTH, int(frame.shape[0] * WIDTH / frame.shape[1])))
    h, w = frame.shape[:2]

    # --- motion detection (the heart of the game) ---
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)   # colour is not needed to detect change
    gray = cv2.GaussianBlur(gray, (21, 21), 0)       # blur away camera noise
    if prev_gray is None:
        prev_gray = gray
    diff = cv2.absdiff(prev_gray, gray)              # how much each pixel changed
    prev_gray = gray
    _, motion = cv2.threshold(diff, MOTION_THRESHOLD, 255, cv2.THRESH_BINARY)  # changed = white
    motion = cv2.dilate(motion, None, iterations=2)  # fill small holes

    # --- physics ---
    vel_y += GRAVITY
    ball_x += vel_x
    ball_y += vel_y
    if ball_x < BALL_R or ball_x > w - BALL_R:
        vel_x = -vel_x
        ball_x = min(max(ball_x, BALL_R), w - BALL_R)
    if ball_y - BALL_R > h:
        ball_x, ball_y, vel_x, vel_y = new_ball()

    # --- how much of the ball's square is moving? ---
    x0, y0 = max(int(ball_x - BALL_R), 0), max(int(ball_y - BALL_R), 0)
    x1, y1 = min(int(ball_x + BALL_R), w), min(int(ball_y + BALL_R), h)
    region = motion[y0:y1, x0:x1]
    ratio = cv2.countNonZero(region) / region.size if region.size else 0.0
    touched = ratio > HIT_RATIO

    # --- drawing ---
    center = (int(ball_x), int(ball_y))
    cv2.circle(frame, center, BALL_R, (0, 220, 0) if touched else (255, 255, 255), -1)
    cv2.circle(frame, center, BALL_R, (30, 30, 30), 3)
    cv2.putText(frame, f"motion on ball: {ratio:.0%}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)

    cv2.imshow("Step 3 - Game", frame)
    cv2.imshow("Step 3 - What the computer sees", motion)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == ord(" "):
        ball_x, ball_y, vel_x, vel_y = new_ball()

cap.release()
cv2.destroyAllWindows()
