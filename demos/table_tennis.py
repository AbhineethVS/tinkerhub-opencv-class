"""
DEMO - AIR TABLE TENNIS: 2 players, no controllers

Two people stand side by side in front of one laptop. The left player moves a
hand up and down in the left strip of the screen, the right player in the right
strip. First to 5 wins.

How it works: motion detection again, but instead of asking "did something
touch the ball?" we ask "where is the movement in my strip?" and move the
paddle to the middle of it.

Run:   python demos/table_tennis.py
Keys:  space = serve / new match, q = quit
"""
import random
import sys

import cv2
import numpy as np

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "0"
SOURCE = int(SOURCE) if SOURCE.isdigit() else SOURCE
WIDTH = 960
WIN_SCORE = 5
MOTION_THRESHOLD = 25
STRIP = 0.28          # each player's control zone, as a fraction of the screen width
PADDLE_H, PADDLE_W = 130, 18
BALL_R = 14
START_SPEED = 9

YELLOW = (0, 230, 255)
WHITE = (255, 255, 255)
BLUE = (255, 160, 60)
ORANGE = (40, 140, 255)
DARK = (30, 30, 30)


def label(img, text, org, scale=1.0, color=WHITE, thickness=2):
    (tw, th), base = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)
    x, y = org
    cv2.rectangle(img, (x - 8, y - th - 10), (x + tw + 8, y + base + 6), DARK, -1)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness, cv2.LINE_AA)


def centered_label(img, text, y, scale=1.0, color=WHITE, thickness=2):
    tw = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)[0][0]
    label(img, text, ((img.shape[1] - tw) // 2, y), scale, color, thickness)


def motion_center_y(motion_strip, min_pixels=400):
    ys = np.nonzero(motion_strip)[0]
    return float(np.median(ys)) if len(ys) > min_pixels else None


def main():
    cap = cv2.VideoCapture(SOURCE)
    if not cap.isOpened():
        raise SystemExit("Could not open the webcam.")

    prev_gray = None
    left_y = right_y = None
    score = [0, 0]
    state = "serve"   # serve -> playing -> serve ... -> over
    bx = by = vx = vy = 0.0
    serve_dir = random.choice([-1, 1])

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (WIDTH, int(frame.shape[0] * WIDTH / frame.shape[1])))
        h, w = frame.shape[:2]
        if left_y is None:
            left_y = right_y = h / 2
            bx, by = w / 2, h / 2

        gray = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (21, 21), 0)
        if prev_gray is None:
            prev_gray = gray
        _, motion = cv2.threshold(cv2.absdiff(prev_gray, gray), MOTION_THRESHOLD, 255, cv2.THRESH_BINARY)
        prev_gray = gray

        strip_w = int(w * STRIP)
        target = motion_center_y(motion[:, :strip_w])
        if target is not None:
            left_y += (target - left_y) * 0.35   # smooth it so the paddle doesn't jitter
        target = motion_center_y(motion[:, w - strip_w:])
        if target is not None:
            right_y += (target - right_y) * 0.35
        left_y = min(max(left_y, PADDLE_H / 2), h - PADDLE_H / 2)
        right_y = min(max(right_y, PADDLE_H / 2), h - PADDLE_H / 2)

        # dim the video a little so the game pops
        frame = cv2.addWeighted(frame, 0.6, np.zeros_like(frame), 0.4, 0)
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (strip_w, h), BLUE, -1)
        cv2.rectangle(overlay, (w - strip_w, 0), (w, h), ORANGE, -1)
        cv2.addWeighted(overlay, 0.12, frame, 0.88, 0, frame)
        for y in range(0, h, 30):
            cv2.line(frame, (w // 2, y), (w // 2, y + 15), WHITE, 2)

        lx, rx = 40, w - 40
        if state == "playing":
            bx += vx
            by += vy
            if by < BALL_R or by > h - BALL_R:
                vy = -vy
                by = min(max(by, BALL_R), h - BALL_R)
            if vx < 0 and lx - PADDLE_W <= bx - BALL_R <= lx + PADDLE_W and abs(by - left_y) < PADDLE_H / 2 + BALL_R:
                vx = -vx * 1.07
                vy += (by - left_y) * 0.12   # hit near the edge -> sharper angle
            if vx > 0 and rx - PADDLE_W <= bx + BALL_R <= rx + PADDLE_W and abs(by - right_y) < PADDLE_H / 2 + BALL_R:
                vx = -vx * 1.07
                vy += (by - right_y) * 0.12
            if bx < 0 or bx > w:
                winner = 1 if bx < 0 else 0
                score[winner] += 1
                serve_dir = -1 if winner == 0 else 1
                bx, by = w / 2, h / 2
                state = "over" if score[winner] >= WIN_SCORE else "serve"

        cv2.rectangle(frame, (lx - PADDLE_W // 2, int(left_y - PADDLE_H / 2)), (lx + PADDLE_W // 2, int(left_y + PADDLE_H / 2)), BLUE, -1)
        cv2.rectangle(frame, (rx - PADDLE_W // 2, int(right_y - PADDLE_H / 2)), (rx + PADDLE_W // 2, int(right_y + PADDLE_H / 2)), ORANGE, -1)
        if state != "over":
            cv2.circle(frame, (int(bx), int(by)), BALL_R, YELLOW, -1, cv2.LINE_AA)

        label(frame, str(score[0]), (w // 2 - 80, 60), 1.6, BLUE, 4)
        label(frame, str(score[1]), (w // 2 + 50, 60), 1.6, ORANGE, 4)

        if state == "serve":
            centered_label(frame, "AIR TABLE TENNIS", h // 2 - 50, 1.4, YELLOW, 3)
            centered_label(frame, "Move your hand up/down inside your coloured strip", h // 2 + 10, 0.7)
            centered_label(frame, "Press SPACE to serve", h // 2 + 60, 0.9, YELLOW)
        elif state == "over":
            winner = "LEFT" if score[0] > score[1] else "RIGHT"
            centered_label(frame, f"{winner} PLAYER WINS!", h // 2 - 20, 1.6, YELLOW, 4)
            centered_label(frame, "SPACE = rematch    Q = quit", h // 2 + 40, 0.8)

        cv2.imshow("Air Table Tennis - OpenCV Sports Edition", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord(" "):
            if state == "over":
                score = [0, 0]
                state = "serve"
            elif state == "serve":
                vx = START_SPEED * serve_dir
                vy = random.uniform(-4, 4)
                state = "playing"

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
