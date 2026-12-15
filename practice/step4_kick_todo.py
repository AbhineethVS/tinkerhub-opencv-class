"""
PRACTICE - Step 4: kick the ball

Motion sensor and physics are done. Now make a touch launch the ball upwards,
away from the side you hit it, and count the kicks.

Fill in every TODO, then run:  python practice/step4_kick_todo.py
Stuck? The full answer is workshop/step4_kick.py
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

    # TODO 1: count the cooldown down by 1 every frame, but never below 0.
    #         hint: max(cooldown - 1, 0)
    ...

    x0, y0 = max(int(ball_x - BALL_R), 0), max(int(ball_y - BALL_R), 0)
    x1, y1 = min(int(ball_x + BALL_R), w), min(int(ball_y + BALL_R), h)
    region = motion[y0:y1, x0:x1]

    # TODO 2: only allow a kick if ALL of these are true:
    #           - region.size is not 0
    #           - cooldown is 0
    #           - vel_y > -5   (the ball isn't already flying up fast)
    #           - the moving fraction of region is more than HIT_RATIO (like step 3)
    if ...:
        # TODO 3: find WHERE on the ball we were hit.
        #         ys, xs = np.nonzero(region) gives the row/column of every white pixel.
        #         hit_x = the average of xs, plus x0 (to convert back to screen position)
        ...

        # TODO 4: launch the ball.
        #         vel_x = (ball_x - hit_x) * 0.25 + random.uniform(-2, 2)   <- hit its left side, it flies right
        #         vel_y = KICK_SPEED
        ...

        # TODO 5: start the cooldown (set it to COOLDOWN) and add 1 to kicks.
        ...

    center = (int(ball_x), int(ball_y))
    cv2.circle(frame, center, BALL_R, (255, 255, 255), -1)
    cv2.circle(frame, center, BALL_R, (30, 30, 30), 3)

    # TODO 6: show the score. cv2.putText(frame, text, (x, y), font, scale, colour, thickness)
    #         hint: cv2.putText(frame, f"Kicks: {kicks}", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (0, 255, 255), 3)
    ...

    cv2.imshow("Practice - Step 4", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == ord(" "):
        ball_x, ball_y, vel_x, vel_y = new_ball()
        kicks = 0

cap.release()
cv2.destroyAllWindows()
