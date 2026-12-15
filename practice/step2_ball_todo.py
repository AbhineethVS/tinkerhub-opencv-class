"""
PRACTICE - Step 2: make the ball fall

Fill in every TODO, then run:  python practice/step2_ball_todo.py
Stuck? The full answer is workshop/step2_ball.py - but try for 5 minutes first!

You should end up with a white ball that falls, bounces off the side walls,
and starts again from the top when it drops off the screen.
"""
import random
import sys

import cv2

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "0"
SOURCE = int(SOURCE) if SOURCE.isdigit() else SOURCE
WIDTH = 960
GRAVITY = 0.7
BALL_R = 38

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

    # TODO 1: gravity makes the ball fall faster every frame.
    #         Add GRAVITY to vel_y.
    ...

    # TODO 2: move the ball. Add vel_x to ball_x, and vel_y to ball_y.
    ...

    # TODO 3: bounce off the side walls.
    #         If ball_x is less than BALL_R, or more than w - BALL_R, flip the sign of vel_x.
    #         (Bonus: also clamp ball_x back inside the screen so it can't get stuck.)
    ...

    # TODO 4: if the top of the ball (ball_y - BALL_R) is below the bottom of the screen (h),
    #         start again:  ball_x, ball_y, vel_x, vel_y = new_ball()
    ...

    # TODO 5: draw the ball. cv2.circle(image, (x, y), radius, (B, G, R) colour, thickness)
    #         x and y must be whole numbers - use int(). Thickness -1 means "filled".
    #         Draw a filled white circle, then a dark outline on top with thickness 3.
    ...

    cv2.imshow("Practice - Step 2", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == ord(" "):
        ball_x, ball_y, vel_x, vel_y = new_ball()

cap.release()
cv2.destroyAllWindows()
