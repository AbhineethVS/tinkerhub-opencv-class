# Session plan: Build A Game Using OpenCV (Sports Edition)

**Wed, Dec 16 · 4:30 PM · A324 · TinkerHub CET**
Planned for **2 hours** (4:30–6:30). If you only get 90 minutes, see "If you're short on time" at the bottom.

**What people leave with:** a working Keepy Uppy game they built themselves, plus an understanding of the two core tricks behind webcam games: *motion detection* and *colour tracking*.

---

## Tonight (Dec 15): checklist

- [ ] **Message the participants** (text below) so they install everything at home. Lab Wi-Fi with 40 people running `pip install` at once is the #1 way to lose the first 20 minutes.
- [ ] **Rehearse all three demos** on the laptop that will be connected to the projector, in a room lit like A324.
- [ ] **Bring a yellow/green tennis ball** for Hawk-Eye Lite (any bright single-colour ball works; tune the sliders).
- [ ] **Backup webcam** (USB) in case the presenting laptop's camera fails, plus an HDMI adapter.
- [ ] **Print `CHEATSHEET.md`** (one per pair) or share it as a PDF in the group.
- [ ] **Pendrive** with this repo and the `opencv-python` + `numpy` installers, for people with no internet.
- [ ] **Brief the mentors** (2–3 people walking around during the build). They should have filled in every `practice/` file once, so they know where people get stuck.
- [ ] Decide on a small prize for the Keepy Uppy high score (even just a shout-out on the TinkerHub page).

### Message to send participants

> Hey! For tomorrow's **Build A Game Using OpenCV** session (4:30 PM, A324), please bring your laptop **charged** and do this before you come:
> 1. Install Python 3.9+ (python.org; on Windows tick "Add Python to PATH"). New to Python? Install **Thonny** (thonny.org) instead, which has Python built in.
> 2. Run: `pip install opencv-python numpy` (in Thonny: Tools > Manage packages > `opencv-python`)
> 3. Download the session code: *[repo link]* and run `python check_setup.py`
> 4. If you see your face and "You're ready!", you're set.
> No webcam? No problem, you'll pair up with someone. No AI tools or paid subscriptions needed. See you there!

---

## How attendees code (no AI subscription needed)

**Editor:** anything that runs Python works. Thonny is easiest for beginners (Python built in, one-click package install). VS Code + the Python extension is fine for everyone else. It must run locally: Colab and Replit can't open the webcam with OpenCV.

**Practice format: "explain → fill the blanks → reveal"**, repeated for steps 2, 3 and 4:

1. **Explain (2–3 min):** on the projector, explain the one new idea and run the finished step so everyone sees the goal.
2. **Fill the blanks (7–10 min):** everyone opens `practice/stepN_..._todo.py` and fills in the TODOs. Each TODO says what to do and gives a hint, and `CHEATSHEET.md` has every function. Mentors walk around. Pair people up: one types, one reads the hints.
3. **Reveal (2 min):** fill in the blanks live on the projector, or open the answer in `workshop/`. Anyone who didn't finish copies the answer file and moves on. **Nobody gets left behind for more than one step.**

**AI policy for the session:** AI off during steps 2–4. Typing the code yourself is the "Learn By Building" part, and the blanks are small enough that you don't need AI. AI is welcome during "make it yours", for ideas and decoding error messages. Nobody needs a paid plan for that:

- Free web chat (ChatGPT, Gemini, Claude): paste the error and the code around it.
- **GitHub Student Developer Pack:** verified students get GitHub Copilot free. Worth telling the room about anyway.
- Free in-editor assistants exist (e.g. Copilot's free tier, Gemini Code Assist for individuals). Limits change, so check the current terms before recommending one.

---

## Run of show

| Time | Block | Who |
|---|---|---|
| 4:15 | Room setup: projector, demo laptop, lights ON in front of the demo spot | Organisers |
| 4:30 | **1. The hook: live games** (10 min) | Lead |
| 4:40 | **2. Computer vision is already in the sports you watch** (8 min) | Lead |
| 4:48 | **3. How does a computer see?** (12 min) | Lead |
| 5:00 | **4. Setup check** (5 min) | Mentors |
| 5:05 | **5. Build-along: Keepy Uppy steps 1–4** (45 min) | Lead codes live, mentors help |
| 5:50 | **6. Step 5 + make it yours** (20 min) | Everyone |
| 6:10 | **7. High-score showdown + show & tell** (15 min) | Lead |
| 6:25 | **8. Wrap up** (5 min) | Lead |

### 1. The hook: live games (4:30–4:40)

Don't introduce yourself with slides. Open with the game already running on the projector.

1. **Goalkeeper** (`demos/goalkeeper.py`): pull a volunteer up to face 5 penalties. The crowd will cheer every save. Then let a second volunteer try to beat their score.
2. **Air Table Tennis** (`demos/table_tennis.py`): two volunteers, one laptop, first to 5.
3. Then say: *"No controller, no sensors, no AI model. Just a webcam and ~150 lines of Python. In the next hour and a half, you're going to build one of these yourself."*

> Why live first: a classmate flailing at a virtual football is far more convincing than any YouTube video. It also tells the room "this is achievable", which polished commercial demos don't.

### 2. Computer vision is already in the sports you watch (4:40–4:48)

Quick slides/images, one sentence each. This shows the tool is real-world, not just a toy:

- **Hawk-Eye (tennis, cricket DRS):** several high-speed cameras track the ball and reconstruct its path to make LBW and line calls.
- **Semi-automated offside (FIFA World Cup 2022):** cameras under the stadium roof tracked players' limbs to draw offside lines automatically.
- **HomeCourt (basketball app):** a phone camera tracks every shot you take and charts your shooting.
- **Kinect Sports / camera fitness games:** your whole body becomes the controller.
- **Famous games, hobby remakes:** search YouTube for "OpenCV Subway Surfers" or "hand gesture Hill Climb Racing". Students all over the world control popular games with their body using exactly these tools.

Then run **Hawk-Eye Lite** (`demos/hawk_eye_lite.py`) live: bounce the tennis ball and let it call IN/OUT. *"That's the idea behind DRS, in 150 lines."*

### 3. How does a computer see? (4:48–5:00)

The three ideas everyone needs. Use the whiteboard.

1. **An image is just a grid of numbers.** A 640×480 colour frame = 640×480×3 numbers from 0–255. In Python it's a NumPy array: `frame[100, 200]` gives you one pixel's colour.
2. **Motion = spot the difference.** Show two photos side by side and ask the room what changed. The computer does the same: subtract this frame from the last one, and big differences mean something moved. Run `workshop/step3_motion.py` and show the black-and-white "What the computer sees" window while you wave.
   - Fun point: only the **edges** of a moving object light up. The middle of a plain T-shirt looks the same frame to frame, so it doesn't "move".
3. **Colour tracking.** Hawk-Eye Lite keeps only pixels of one colour (HSV `inRange`) and follows the biggest blob.

(Optional one-liner: "The next level is AI models like MediaPipe that find your hand's joints. Same idea, smarter sensor.")

### 4. Setup check (5:00–5:05)

Everyone runs `python check_setup.py`. Hands up when you see "You're ready!". Mentors fix the rest. Anyone stuck pairs up with a neighbour **immediately**; don't let a broken laptop hold up the room.

### 5. Build-along: Keepy Uppy (5:05–5:50)

Step 1 is a quick type-along (everyone types it with you). Steps 2–4 use the **explain → fill the blanks → reveal** format from "How attendees code" above, with the `practice/` files. Anyone who falls behind copies the answer from `workshop/` and keeps going.

| Step | Time | Format | Say this | Watch out for |
|---|---|---|---|---|
| 1. Webcam | 5 min | Type along with `workshop/step1_webcam.py` | "`cap.read()` gives a NumPy array. `flip` makes it a mirror." | Camera permissions (macOS), camera busy (close Zoom/Meet) |
| 2. Ball + gravity | 12 min | `practice/step2_ball_todo.py` (5 TODOs) | "Gravity just adds a bit to the downward speed each frame. That's a physics engine!" | y grows *downwards* in images, so negative speed = up |
| 3. Motion sensor | 15 min | `practice/step3_motion_todo.py` (7 TODOs) | The core of the whole session. Show the motion window. During the reveal, change `MOTION_THRESHOLD` live to show what it does. | Dim room = no motion detected → lower the threshold |
| 4. Kick | 13 min | `practice/step4_kick_todo.py` (6 TODOs) | "Where on the ball did we hit it? Push it the other way." Then explain the cooldown: one wave = one kick. | Ball kicked multiple times per touch → cooldown missing |

### 6. Step 5 + make it yours (5:50–6:10)

Run `workshop/step5_keepy_uppy.py` (score, countdown, game over, harder over time). Then let people pick a challenge:

- **Easy:** change colours, ball size, gravity; turn it into a cricket ball or basketball.
- **Medium:** headers only (kicks count only in the top third); time attack (most kicks in 30 s); two balls.
- **Spicy:** only a coloured object can hit the ball (borrow the colour tracking from `hawk_eye_lite.py`); add sound effects; save the high score to a file.

### 7. High-score showdown + show & tell (6:10–6:25)

Play Keepy Uppy on the projector, three volunteers, highest kicks wins. Then 2–3 people show their mods (biggest crowd reaction wins).

### 8. Wrap up (6:25–6:30)

- Share the repo link. Everything they built tonight is theirs.
- Next steps: MediaPipe hands/pose, the `cvzone` library, or combining these with Pygame.
- Feedback form + group photo with a game on the screen behind you.

---

## If you're short on time (90-minute version)

Cut block 2 to two examples + Hawk-Eye Lite (−4 min), merge setup check into the intro (−5 min), skip "make it yours" and go straight from step 4 to running step 5 (−15 min), and keep the showdown short (−6 min). If the build-along is still running late, make step 2 a type-along instead of practice and keep the fill-in-the-blanks for step 3 (the motion sensor), which matters most.

## Troubleshooting cheat sheet for mentors

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: cv2` | `pip install opencv-python` (if there are several Pythons: `python -m pip install opencv-python`) |
| Camera won't open | Close other camera apps; macOS privacy settings; try index `1` (`python check_setup.py 1`) |
| Camera very slow to open on Windows | Use `cv2.VideoCapture(0, cv2.CAP_DSHOW)` |
| Window freezes / doesn't respond | Make sure `cv2.waitKey(1)` is inside the loop |
| Ball reacts to nothing | Raise `MOTION_THRESHOLD`; check for flickering lights or a moving background (people walking behind) |
| Hard to hit the ball | Lower `MOTION_THRESHOLD` / `HIT_RATIO`; turn the room lights up |
| Hawk-Eye can't find the ball | Press `m`, then tune the sliders until only the ball is white |
| Laptop has no webcam | Pair up. They can still read and edit the code. |
| `TypeError: 'ellipsis' object ...` in a practice file | A TODO's `...` hasn't been replaced yet. Find the next TODO |
| Practice file runs but nothing happens | Some TODOs are still `...` (that's a "do nothing" line in Python). Fill them in order |
