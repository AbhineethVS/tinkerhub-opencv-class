"""
PRACTICE - Step 3: build the motion sensor

The ball code from step 2 is already done for you. Your job is the "eyes":
compare each frame with the previous one to find where something moved.

Fill in every TODO, then run:  python practice/step3_motion_todo.py
Stuck? The full answer is workshop/step3_motion.py

You should see a second black window where your moving hand shows up white,
and the ball should turn green when you wave at it.
"""
import random
import sys

import cv2

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "0"
SOURCE = int(SOURCE) if SOURCE.isdigit() else SOURCE
WIDTH = 960
GRAVITY = 0.7
BALL_R = 38
MOTION_THRESHOLD = 25
HIT_RATIO = 0.12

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

    # TODO 1: turn the frame grey - we only care about brightness changes, not colour.
    #         hint: cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = ...

    # TODO 2: blur it so tiny camera noise doesn't count as movement.
    #         hint: cv2.GaussianBlur(gray, (21, 21), 0)
    gray = ...

    if prev_gray is None:
        prev_gray = gray

    # TODO 3: how different is this frame from the last one, pixel by pixel?
    #         hint: cv2.absdiff(prev_gray, gray)
    diff = ...
    prev_gray = gray

    # TODO 4: pixels that changed more than MOTION_THRESHOLD become white (255), the rest black.
    #         hint: _, motion = cv2.threshold(diff, MOTION_THRESHOLD, 255, cv2.THRESH_BINARY)
    ...

    # TODO 5: make the white areas a bit fatter to fill small holes.
    #         hint: cv2.dilate(motion, None, iterations=2)
    motion = ...

    if motion is ...:
        raise SystemExit("Finish TODOs 1-5 (the motion sensor) first, then run again.")

    # --- physics (done for you) ---
    vel_y += GRAVITY
    ball_x += vel_x
    ball_y += vel_y
    if ball_x < BALL_R or ball_x > w - BALL_R:
        vel_x = -vel_x
        ball_x = min(max(ball_x, BALL_R), w - BALL_R)
    if ball_y - BALL_R > h:
        ball_x, ball_y, vel_x, vel_y = new_ball()

    # The square around the ball. Images are NumPy arrays, so motion[y0:y1, x0:x1]
    # cuts out just that square (rows first, then columns!).
    x0, y0 = max(int(ball_x - BALL_R), 0), max(int(ball_y - BALL_R), 0)
    x1, y1 = min(int(ball_x + BALL_R), w), min(int(ball_y + BALL_R), h)
    region = motion[y0:y1, x0:x1]

    # TODO 6: what fraction of the region is white (moving)?
    #         hint: cv2.countNonZero(region) / region.size   (but use 0.0 if region.size is 0)
    ratio = ...

    # TODO 7: the ball is touched if ratio is more than HIT_RATIO.
    touched = ...

    if ratio is ... or touched is ...:
        raise SystemExit("Nice, the motion sensor works! Now finish TODOs 6 and 7.")

    center = (int(ball_x), int(ball_y))
    cv2.circle(frame, center, BALL_R, (0, 220, 0) if touched else (255, 255, 255), -1)
    cv2.circle(frame, center, BALL_R, (30, 30, 30), 3)
    cv2.putText(frame, f"motion on ball: {ratio:.0%}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)

    cv2.imshow("Practice - Step 3 - Game", frame)
    cv2.imshow("Practice - Step 3 - What the computer sees", motion)
    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break
    if key == ord(" "):
        ball_x, ball_y, vel_x, vel_y = new_ball()

cap.release()
cv2.destroyAllWindows()
