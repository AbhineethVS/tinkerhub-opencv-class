# OpenCV cheat sheet (Sports Edition)

Every function used in this workshop, on one page. `import cv2` and `import numpy as np` first.

## Camera and windows

| Code | What it does |
|---|---|
| `cap = cv2.VideoCapture(0)` | Open webcam 0 (try `1` for a second camera, or pass a video file path) |
| `ok, frame = cap.read()` | Grab one frame. `ok` is `False` if it failed |
| `cv2.imshow("name", frame)` | Show an image in a window called "name" |
| `key = cv2.waitKey(1) & 0xFF` | Wait 1 ms for a key. **Must be in the loop** or the window freezes |
| `key == ord("q")` | Was the key `q`? |
| `cap.release(); cv2.destroyAllWindows()` | Clean up at the end |

## An image is a NumPy array

| Code | What it does |
|---|---|
| `h, w = frame.shape[:2]` | Height and width in pixels |
| `frame[y, x]` | One pixel's colour as `[B, G, R]`. **Row (y) first, then column (x)** |
| `frame[y0:y1, x0:x1]` | Cut out a rectangle (a "region") |
| `cv2.flip(frame, 1)` | Mirror left-right |
| `cv2.resize(frame, (new_w, new_h))` | Resize (note: width first here!) |

Coordinates: `(0, 0)` is the **top-left**. x grows to the right, y grows **downwards**. Colours are **(Blue, Green, Red)**, each 0–255.

## Drawing

| Code | What it does |
|---|---|
| `cv2.circle(img, (x, y), r, (B, G, R), thickness)` | Circle. `thickness=-1` fills it |
| `cv2.rectangle(img, (x0, y0), (x1, y1), colour, thickness)` | Rectangle from top-left to bottom-right corner |
| `cv2.line(img, (x0, y0), (x1, y1), colour, thickness)` | Line |
| `cv2.putText(img, "text", (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, colour, thickness)` | Text. `(x, y)` is the bottom-left of the text |
| `cv2.addWeighted(a, 0.6, b, 0.4, 0)` | Blend two images (for see-through effects) |

All positions must be whole numbers: wrap them in `int(...)`.

## Motion detection (frame differencing)

```python
gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)         # colour -> grey
gray = cv2.GaussianBlur(gray, (21, 21), 0)             # smooth out noise
diff = cv2.absdiff(prev_gray, gray)                    # how much each pixel changed
_, motion = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)  # changed a lot -> white
motion = cv2.dilate(motion, None, iterations=2)        # fill small holes
prev_gray = gray                                       # remember for next frame
```

| Code | What it does |
|---|---|
| `cv2.countNonZero(region)` | How many white pixels in a region |
| `region.size` | Total pixels in the region |
| `ys, xs = np.nonzero(region)` | Positions of every white pixel |

## Colour tracking (used in Hawk-Eye Lite)

```python
hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)                 # Hue, Saturation, Value
mask = cv2.inRange(hsv, (25, 80, 80), (45, 255, 255))        # keep only yellow-green
contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
biggest = max(contours, key=cv2.contourArea)                 # the largest blob
(x, y), r = cv2.minEnclosingCircle(biggest)                  # circle around it
```

Hue ranges (0–179): red ≈ 0–10 and 170–179, orange ≈ 10–25, yellow ≈ 25–35, green ≈ 35–85, blue ≈ 90–130.

## Common errors

| Error | Usually means |
|---|---|
| `ModuleNotFoundError: No module named 'cv2'` | Run `python -m pip install opencv-python` |
| `(-215:Assertion failed) !_src.empty()` | The frame is empty: the camera didn't open or `cap.read()` failed |
| `TypeError: ... integer argument expected` | You passed a decimal position to a drawing function. Use `int()` |
| Window is grey / frozen | `cv2.waitKey(1)` is missing from the loop |
