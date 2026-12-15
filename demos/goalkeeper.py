"""
DEMO - GOALKEEPER: penalty shootout

You are the keeper. Five penalties fly at you - wave a hand (or dive!) into the
ball before it crosses the line to save it. Shots get faster each round.

Same motion-detection trick as the workshop game, plus fake 3D: the ball starts
small (far away) and grows as it "flies" towards the camera.

Run:   python demos/goalkeeper.py
Keys:  space = start / new shootout, q = quit
"""
import random
import sys
import time

import cv2
import numpy as np

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "0"
SOURCE = int(SOURCE) if SOURCE.isdigit() else SOURCE
WIDTH = 960
SHOTS = 5
MOTION_THRESHOLD = 25
SAVE_RATIO = 0.15
START_R, END_R = 10, 75

YELLOW = (0, 230, 255)
WHITE = (255, 255, 255)
GREEN = (80, 220, 80)
RED = (70, 70, 255)
DARK = (30, 30, 30)


def label(img, text, org, scale=1.0, color=WHITE, thickness=2):
    (tw, th), base = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)
    x, y = org
    cv2.rectangle(img, (x - 8, y - th - 10), (x + tw + 8, y + base + 6), DARK, -1)
    cv2.putText(img, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness, cv2.LINE_AA)


def centered_label(img, text, y, scale=1.0, color=WHITE, thickness=2):
    tw = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)[0][0]
    label(img, text, ((img.shape[1] - tw) // 2, y), scale, color, thickness)


def draw_goal(img):
    h, w = img.shape[:2]
    left, right, top, bottom = int(w * 0.08), int(w * 0.92), int(h * 0.12), h - 5
    net = img.copy()
    for x in range(left, right, 40):
        cv2.line(net, (x, top), (x, bottom), WHITE, 1)
    for y in range(top, bottom, 40):
        cv2.line(net, (left, y), (right, y), WHITE, 1)
    cv2.addWeighted(net, 0.25, img, 0.75, 0, img)
    cv2.line(img, (left, bottom), (left, top), WHITE, 10)
    cv2.line(img, (left, top), (right, top), WHITE, 10)
    cv2.line(img, (right, top), (right, bottom), WHITE, 10)
    return left, right, top, bottom


def main():
    cap = cv2.VideoCapture(SOURCE)
    if not cap.isOpened():
        raise SystemExit("Could not open the webcam.")

    state = "ready"   # ready -> shot -> result -> shot ... -> over
    results = []      # True = saved, False = goal
    shot_start = shot_time = result_until = 0.0
    start = target = (0, 0)
    prev_gray = None

    def new_shot(w, h, goal):
        left, right, top, bottom = goal
        duration = max(1.5 - 0.12 * len(results), 0.85)
        tgt = (random.randint(left + 60, right - 60), random.randint(top + 60, bottom - 60))
        return time.time(), duration, (w // 2 + random.randint(-40, 40), int(h * 0.45)), tgt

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
        _, motion = cv2.threshold(cv2.absdiff(prev_gray, gray), MOTION_THRESHOLD, 255, cv2.THRESH_BINARY)
        motion = cv2.dilate(motion, None, iterations=2)
        prev_gray = gray

        goal = draw_goal(frame)

        if state == "shot":
            t = (time.time() - shot_start) / shot_time
            ease = t * t  # accelerates towards you
            bx = int(start[0] + (target[0] - start[0]) * ease)
            by = int(start[1] + (target[1] - start[1]) * ease)
            r = int(START_R + (END_R - START_R) * ease)

            saved = False
            if t > 0.45:  # only once the ball is close enough to reach
                region = motion[max(by - r, 0):by + r, max(bx - r, 0):bx + r]
                saved = region.size > 0 and cv2.countNonZero(region) / region.size > SAVE_RATIO

            if saved or t >= 1.0:
                results.append(saved)
                state, result_until = "result", time.time() + 1.3
            else:
                shadow = frame.copy()
                cv2.circle(shadow, (bx + r // 3, by + r // 3), r, DARK, -1)
                cv2.addWeighted(shadow, 0.35, frame, 0.65, 0, frame)
                cv2.circle(frame, (bx, by), r, WHITE, -1, cv2.LINE_AA)
                cv2.circle(frame, (bx, by), r, DARK, 2, cv2.LINE_AA)
                cv2.circle(frame, (bx, by), max(r // 3, 2), DARK, -1, cv2.LINE_AA)

        elif state == "result":
            if results[-1]:
                centered_label(frame, "SAVED!", h // 2, 2.4, GREEN, 5)
            else:
                centered_label(frame, "GOAL...", h // 2, 2.4, RED, 5)
            if time.time() > result_until:
                if len(results) >= SHOTS:
                    state = "over"
                else:
                    shot_start, shot_time, start, target = new_shot(w, h, goal)
                    state = "shot"

        elif state == "ready":
            centered_label(frame, "GOALKEEPER", h // 2 - 40, 1.8, YELLOW, 4)
            centered_label(frame, "Stand in the goal. Block the ball with your hands.", h // 2 + 20, 0.75)
            centered_label(frame, "Press SPACE to face 5 penalties", h // 2 + 70, 0.9, YELLOW)

        elif state == "over":
            saves = sum(results)
            centered_label(frame, f"You saved {saves} / {SHOTS}", h // 2 - 20, 1.6, YELLOW, 4)
            verdict = ["Ouch.", "Keep training.", "Not bad!", "Solid keeper!", "World class!", "Legend!"][saves]
            centered_label(frame, verdict, h // 2 + 40, 1.0)
            centered_label(frame, "SPACE = new shootout    Q = quit", h // 2 + 90, 0.8, YELLOW)

        # shootout scoreboard, like on TV
        for i in range(SHOTS):
            c = (w // 2 - (SHOTS - 1) * 22 + i * 44, 40)
            cv2.circle(frame, c, 16, DARK, -1)
            if i < len(results):
                cv2.circle(frame, c, 13, GREEN if results[i] else RED, -1)
            else:
                cv2.circle(frame, c, 13, WHITE, 2)

        cv2.imshow("Goalkeeper - OpenCV Sports Edition", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord(" ") and state in ("ready", "over"):
            results = []
            shot_start, shot_time, start, target = new_shot(w, h, goal)
            state = "shot"

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
