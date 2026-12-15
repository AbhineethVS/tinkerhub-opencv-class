"""
STEP 2 - Add a ball with gravity

Goal:      draw a ball on top of the video and make it fall like a real one.
New ideas: cv2.resize, cv2.circle, velocity + gravity (a tiny physics engine)

Run:   python workshop/step2_ball.py
Keys:  q = quit, space = drop a new ball
"""
import random
import sys

import cv2

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "0"
SOURCE = int(SOURCE) if SOURCE.isdigit() else SOURCE
WIDTH = 960       # every frame is resized to this width so the physics feels the same on every laptop
GRAVITY = 0.7     # added to the downward speed every frame
BALL_R = 38       # ball radius in pixels

cap = cv2.VideoCapture(SOURCE)
if not cap.isOpened():
    raise SystemExit("Could not open the webcam (see step 1 for fixes).")


def new_ball():
    return WIDTH / 2, 60.0, random.uniform(-4, 4), 0.0  # x, y, speed_x, speed_y


ball_x, ball_y, vel_x, vel_y = new_ball()

while True:
    ok, frame = cap.read()
    if not ok:
        break
    frame = cv2.flip(frame, 1)
    frame = cv2.resize(frame, (WIDTH, int(frame.shape[0] * WIDTH / frame.shape[1])))
    h, w = frame.shape[:2]

    # --- physics: speed changes position, gravity changes speed ---
    vel_y += GRAVITY
    ball_x += vel_x
    ball_y += vel_y

    # bounce off the left / right edges
    if ball_x < BALL_R or ball_x > w - BALL_R:
        vel_x = -vel_x
        ball_x = min(max(ball_x, BALL_R), w - BALL_R)

    # fell off the bottom -> start again
    if ball_y - BALL_R > h:
        ball_x, ball_y, vel_x, vel_y = new_ball()

    # --- drawing ---
    center = (int(ball_x), int(ball_y))
    cv2.circle(frame, center, BALL_R, (255, 255, 255), -1)  # -1 thickness = filled
    cv2.circle(frame, center, BALL_R, (30, 30, 30), 3)

    cv2.imshow("Step 2 - Ball", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == ord(" "):
        ball_x, ball_y, vel_x, vel_y = new_ball()

cap.release()
cv2.destroyAllWindows()
