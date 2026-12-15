"""
STEP 4 - Kick the ball!

Goal:      when you touch the ball, launch it upwards - away from the side you hit it.
New ideas: np.nonzero to find *where* the motion is, a cooldown so one wave = one kick

Run:   python workshop/step4_kick.py
Keys:  q = quit, space = drop a new ball
"""
import random
import sys

import cv2
import numpy as np

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "0"
SOURCE = int(SOURCE) if SOURCE.isdigit() else SOURCE
WIDTH = 960
GRAVITY = 0.7
BALL_R = 38
MOTION_THRESHOLD = 25
HIT_RATIO = 0.12
KICK_SPEED = -19    # negative = upwards (y grows downwards in images!)
COOLDOWN = 8        # frames to wait before the ball can be kicked again

cap = cv2.VideoCapture(SOURCE)
if not cap.isOpened():
    raise SystemExit("Could not open the webcam (see step 1 for fixes).")


def new_ball():
    return WIDTH / 2, 60.0, random.uniform(-4, 4), 0.0


ball_x, ball_y, vel_x, vel_y = new_ball()
prev_gray = None
cooldown = 0
kicks = 0

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    frame = cv2.resize(frame, (WIDTH, int(frame.shape[0] * WIDTH / frame.shape[1])))
    h, w = frame.shape[:2]

    gray = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (21, 21), 0)
    if prev_gray is None:
        prev_gray = gray
    diff = cv2.absdiff(prev_gray, gray)
    prev_gray = gray
    _, motion = cv2.threshold(diff, MOTION_THRESHOLD, 255, cv2.THRESH_BINARY)
    motion = cv2.dilate(motion, None, iterations=2)

    vel_y += GRAVITY
    ball_x += vel_x
    ball_y += vel_y
    if ball_x < BALL_R or ball_x > w - BALL_R:
        vel_x = -vel_x
        ball_x = min(max(ball_x, BALL_R), w - BALL_R)
    if ball_y - BALL_R > h:
        ball_x, ball_y, vel_x, vel_y = new_ball()
        kicks = 0

    # --- kick detection ---
    cooldown = max(cooldown - 1, 0)
    x0, y0 = max(int(ball_x - BALL_R), 0), max(int(ball_y - BALL_R), 0)
    x1, y1 = min(int(ball_x + BALL_R), w), min(int(ball_y + BALL_R), h)
    region = motion[y0:y1, x0:x1]
    if region.size and cooldown == 0 and vel_y > -5:
        if cv2.countNonZero(region) / region.size > HIT_RATIO:
            ys, xs = np.nonzero(region)
            hit_x = xs.mean() + x0                  # where on the ball we were hit
            vel_x = (ball_x - hit_x) * 0.25 + random.uniform(-2, 2)  # hit the left side -> fly right
            vel_y = KICK_SPEED
            cooldown = COOLDOWN
            kicks += 1

    center = (int(ball_x), int(ball_y))
    cv2.circle(frame, center, BALL_R, (255, 255, 255), -1)
    cv2.circle(frame, center, BALL_R, (30, 30, 30), 3)
    cv2.putText(frame, f"Kicks: {kicks}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 255, 255), 3)

    cv2.imshow("Step 4 - Kick", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == ord(" "):
        ball_x, ball_y, vel_x, vel_y = new_ball()
        kicks = 0

cap.release()
cv2.destroyAllWindows()
