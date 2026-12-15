# Build A Game Using OpenCV: Sports Edition

Code for the TinkerHub CET session "Build A Game Using OpenCV: Sports Edition". Everything is plain Python + OpenCV, with no AI models, no game engine and no special hardware. All you need is a laptop with a webcam.

- **`demos/`**: three finished games to show at the start of the session.
- **`workshop/`**: the game everyone builds together, split into 5 small steps (these are also the answers).
- **`practice/`**: the same steps with the key lines blanked out as TODOs, for you to fill in.
- **`CHEATSHEET.md`**: every OpenCV function used, on one page.
- **`SESSION_PLAN.md`**: the minute-by-minute plan for the people running the session.

## Setup (do this before the session)

You need Python 3.9 or newer and any code editor. No AI assistant or paid tool is needed.

- **Never coded in Python before?** Install [Thonny](https://thonny.org). It comes with Python built in. Add OpenCV via *Tools > Manage packages*, search `opencv-python`, then click Install.
- **Already use VS Code?** That's perfect. Add the Python extension.

The code has to run on your own laptop. Online notebooks like Google Colab or Replit can't open your webcam with OpenCV.

```bash
pip install -r requirements.txt     # or: pip install opencv-python numpy
python check_setup.py               # you should see your camera and "You're ready!"
```

If the camera does not open, close Zoom/Meet/Teams. On macOS, also allow camera access for your terminal or VS Code in *System Settings > Privacy & Security > Camera*. If you have more than one camera, try `python check_setup.py 1`.

## The demos

| Game | Run | How to play | OpenCV idea |
|---|---|---|---|
| Goalkeeper | `python demos/goalkeeper.py` | Five penalties fly at you. Wave or dive into the ball to save it. | Motion detection + fake 3D (the ball grows as it gets closer) |
| Air Table Tennis | `python demos/table_tennis.py` | 2 players, one laptop. Move a hand up/down in your coloured strip. | Motion detection used as a controller |
| Hawk-Eye Lite | `python demos/hawk_eye_lite.py` | Bounce a tennis ball. It traces the flight path and calls IN / OUT. | Colour tracking (HSV), contours, bounce detection |

Keys: `space` starts or restarts, `q` quits. In Hawk-Eye Lite, drag the sliders in the "Colour picker" window until only your ball shows white in the mask (press `m` to see the mask).

## The workshop game: Keepy Uppy

Keep a football in the air with your hands or head. Each step is a complete, runnable file that adds one idea to the previous step:

| Step | File | You add |
|---|---|---|
| 1 | `workshop/step1_webcam.py` | Live mirrored webcam feed |
| 2 | `workshop/step2_ball.py` | A ball with gravity and wall bounces |
| 3 | `workshop/step3_motion.py` | A motion sensor (frame differencing). The ball turns green when touched. |
| 4 | `workshop/step4_kick.py` | Touching the ball kicks it away from your hand |
| 5 | `workshop/step5_keepy_uppy.py` | The full game: countdown, score, best score, game over, rising difficulty |

```bash
python workshop/step5_keepy_uppy.py
```

### Practice mode

For steps 2–4, open the matching file in `practice/` and fill in the `TODO`s. Each TODO says what to do and gives a hint. You can run the file at any point to check your progress. Use `CHEATSHEET.md` to look things up. If you're stuck for more than 5 minutes, peek at the answer in `workshop/`.

| Practice file | Answer |
|---|---|
| `practice/step2_ball_todo.py` | `workshop/step2_ball.py` |
| `practice/step3_motion_todo.py` | `workshop/step3_motion.py` |
| `practice/step4_kick_todo.py` | `workshop/step4_kick.py` |

### How it "sees" you

Each frame is compared with the one before it. Pixels that changed a lot are "motion" (white in the preview). If enough of the ball's area is white, you touched it. That's the whole trick:

```python
gray = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (21, 21), 0)
diff = cv2.absdiff(prev_gray, gray)
_, motion = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
```

### If it doesn't feel right

These constants sit at the top of every file:

- **The ball reacts to nothing / flickers**: raise `MOTION_THRESHOLD` (try 35–40). Usually caused by a noisy camera or flickering lights.
- **You have to wave like crazy to hit it**: lower `MOTION_THRESHOLD` (try 15) or `HIT_RATIO` (try 0.08). Usually caused by a dim room.
- **The game is too hard or too easy**: change `GRAVITY` and `KICK_SPEED`.

Good light on your face and a plain wall behind you help a lot. Don't sit with a bright window behind you.

## Challenge ideas once you finish

- Swap the football for a cricket ball, basketball or shuttlecock (it's just `cv2.circle` calls).
- Headers only: count a kick only when it happens in the top third of the screen.
- Two balls at once, or a time-attack mode (most kicks in 30 seconds).
- Use colour tracking from `hawk_eye_lite.py` so only a coloured "bat" can hit the ball.
- Next level: add [MediaPipe](https://ai.google.dev/edge/mediapipe/solutions/guide) hand or pose tracking for real body-controlled games.
