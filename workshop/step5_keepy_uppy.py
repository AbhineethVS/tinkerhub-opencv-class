"""
STEP 5 - KEEPY UPPY: the finished game

Keep the football in the air with your hands, head or feet. Every touch is a
point; let it drop and it's game over. Gravity gets stronger as you score.

New ideas: game states (countdown / playing / game over), drawing a football
           with cv2.fillPoly + cv2.line, a picture-in-picture motion preview

Run:   python workshop/step5_keepy_uppy.py
Keys:  space = start / play again, m = toggle motion preview, q = quit
"""
import math
import random
import sys
import time

import cv2
import numpy as np

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "0"
SOURCE = int(SOURCE) if SOURCE.isdigit() else SOURCE
WIDTH = 960
GRAVITY = 0.7
MAX_GRAVITY = 1.3
BALL_R = 38
MOTION_THRESHOLD = 25
HIT_RATIO = 0.12
KICK_SPEED = -19
COOLDOWN = 8

YELLOW = (0, 230, 255)
WHITE = (255, 255, 255)
DARK = (30, 30, 30)


def label(img, text, org, scale=1.0, color=WHITE, thickness=2):
    """Text with a dark box behind it, so it is readable on any background."""
    (tw, th), base = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)
    x, y = org
    cv2.rectangle(img, (x - 8, y - th - 10), (x + tw + 8, y + base + 6), DARK, -1)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness, cv2.LINE_AA)


def centered_label(img, text, y, scale=1.0, color=WHITE, thickness=2):
    tw = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)[0][0]
    label(img, text, ((img.shape[1] - tw) // 2, y), scale, color, thickness)


def draw_football(img, x, y, r, angle):
    cv2.circle(img, (x, y), r, WHITE, -1, cv2.LINE_AA)
    inner, outer = [], []
    for i in range(5):
        a = angle + i * 2 * math.pi / 5
        inner.append((x + 0.38 * r * math.cos(a), y + 0.38 * r * math.sin(a)))
        outer.append((x + 0.98 * r * math.cos(a), y + 0.98 * r * math.sin(a)))
    for (ix, iy), (ox, oy) in zip(inner, outer):
        cv2.line(img, (int(ix), int(iy)), (int(ox), int(oy)), DARK, 2, cv2.LINE_AA)
    cv2.fillPoly(img, [np.array(inner, dtype=np.int32)], DARK, cv2.LINE_AA)
    cv2.circle(img, (x, y), r, DARK, 3, cv2.LINE_AA)


def main():
    cap = cv2.VideoCapture(SOURCE)
    if not cap.isOpened():
        raise SystemExit("Could not open the webcam (see step 1 for fixes).")

    state = "ready"          # ready -> countdown -> playing -> over -> countdown ...
    countdown_end = 0.0
    ball_x = ball_y = vel_x = vel_y = spin = 0.0
    prev_gray = None
    cooldown = 0
    kicks = best = 0
    show_motion = True

    def reset_ball():
        return WIDTH / 2, 90.0, random.uniform(-3, 3), 0.0

    ball_x, ball_y, vel_x, vel_y = reset_ball()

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

        if state == "countdown" and time.time() >= countdown_end:
            state = "playing"

        if state == "playing":
            gravity = min(GRAVITY + kicks * 0.02, MAX_GRAVITY)
            vel_y += gravity
            ball_x += vel_x
            ball_y += vel_y
            spin += vel_x * 0.03
            if ball_x < BALL_R or ball_x > w - BALL_R:
                vel_x = -vel_x * 0.9
                ball_x = min(max(ball_x, BALL_R), w - BALL_R)
            if ball_y < BALL_R:  # don't let it fly off the top
                ball_y, vel_y = BALL_R, abs(vel_y) * 0.5

            cooldown = max(cooldown - 1, 0)
            x0, y0 = max(int(ball_x - BALL_R), 0), max(int(ball_y - BALL_R), 0)
            x1, y1 = min(int(ball_x + BALL_R), w), min(int(ball_y + BALL_R), h)
            region = motion[y0:y1, x0:x1]
            if region.size and cooldown == 0 and vel_y > -5:
                if cv2.countNonZero(region) / region.size > HIT_RATIO:
                    ys, xs = np.nonzero(region)
                    hit_x = xs.mean() + x0
                    vel_x = (ball_x - hit_x) * 0.25 + random.uniform(-2, 2)
                    vel_y = KICK_SPEED
                    cooldown = COOLDOWN
                    kicks += 1
                    best = max(best, kicks)

            if ball_y - BALL_R > h:
                state = "over"

        # --- drawing ---
        if state != "over":
            draw_football(frame, int(ball_x), int(ball_y), BALL_R, spin)

        label(frame, f"Kicks: {kicks}", (20, 50), 1.3, YELLOW, 3)
        label(frame, f"Best: {best}", (20, 100), 0.8)

        if state == "ready":
            centered_label(frame, "KEEPY UPPY", h // 2 - 40, 1.8, YELLOW, 4)
            centered_label(frame, "Keep the ball up with your hands or head", h // 2 + 20, 0.8)
            centered_label(frame, "Press SPACE to start", h // 2 + 70, 0.9, YELLOW)
        elif state == "countdown":
            n = math.ceil(countdown_end - time.time())
            centered_label(frame, str(max(n, 1)), h // 2, 3.0, YELLOW, 6)
        elif state == "over":
            frame = cv2.addWeighted(frame, 0.5, np.zeros_like(frame), 0.5, 0)
            centered_label(frame, "GAME OVER", h // 2 - 40, 2.0, (60, 60, 255), 4)
            centered_label(frame, f"You kept it up {kicks} times", h // 2 + 20, 1.0)
            centered_label(frame, "SPACE = play again    Q = quit", h // 2 + 70, 0.8, YELLOW)

        if show_motion:
            small = cv2.resize(motion, (w // 4, h // 4))
            frame[h - small.shape[0] - 10:h - 10, w - small.shape[1] - 10:w - 10] = cv2.cvtColor(small, cv2.COLOR_GRAY2BGR)
            cv2.putText(frame, "motion", (w - small.shape[1] - 4, h - small.shape[0]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, YELLOW, 1)

        cv2.imshow("Keepy Uppy - OpenCV Sports Edition", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("m"):
            show_motion = not show_motion
        if key == ord(" ") and state in ("ready", "over"):
            ball_x, ball_y, vel_x, vel_y = reset_ball()
            kicks, cooldown = 0, 0
            countdown_end = time.time() + 3
            state = "countdown"

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
