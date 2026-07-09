"""
config.py
---------
Central place for every tunable constant used in the Virtual Mouse project.

Why this file exists:
    Instead of hardcoding numbers (like "if distance < 30") deep inside
    gesture logic, every threshold lives here. When you test the app and
    something feels "too sensitive" or "too slow", you only need to tweak
    values in THIS file — no need to touch the actual logic files.
"""

# ---------------------------------------------------------------------------
# CAMERA SETTINGS
# ---------------------------------------------------------------------------
CAM_WIDTH = 640
CAM_HEIGHT = 480
CAM_INDEX = 0          # change to 1/2 if you have multiple webcams

# ---------------------------------------------------------------------------
# MEDIAPIPE HAND DETECTION SETTINGS
# ---------------------------------------------------------------------------
MAX_NUM_HANDS = 1
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.7

# ---------------------------------------------------------------------------
# MOVE ZONE (frame reduction)
# ---------------------------------------------------------------------------
# The "Move Zone" is an inner rectangle inside the webcam frame.
# Only index-finger positions inside this rectangle map to the screen.
# This makes it possible to reach every screen corner without stretching
# your hand to the physical edge of the camera view.
FRAME_REDUCTION = 100   # pixels of margin on each side of the frame

# ---------------------------------------------------------------------------
# CURSOR SMOOTHENING
# ---------------------------------------------------------------------------
# Higher value = smoother but slightly laggier cursor movement.
# Lower value = snappier but shakier movement.
SMOOTHENING = 5

# ---------------------------------------------------------------------------
# GESTURE THRESHOLDS (in pixels, measured in camera-frame space)
# ---------------------------------------------------------------------------
CLICK_PINCH_THRESHOLD = 35        # thumb-index distance to count as "pinched"
RIGHT_CLICK_PINCH_THRESHOLD = 35  # thumb-middle distance to count as "pinched"
SCROLL_PINCH_THRESHOLD = 40       # index-middle distance to count as "together"

# ---------------------------------------------------------------------------
# STABILITY / ANTI-JITTER SETTINGS
# ---------------------------------------------------------------------------
# A click only registers if the fingertip hasn't moved more than this many
# pixels (in camera-frame space) over the last STABILITY_FRAMES frames.
# This is the main defense against accidental clicks from natural hand shake.
STABILITY_PIXEL_TOLERANCE = 15
STABILITY_FRAMES = 5

# Minimum time (seconds) between two consecutive left/right clicks,
# so a single pinch doesn't fire multiple clicks in rapid succession.
CLICK_COOLDOWN = 0.6

# ---------------------------------------------------------------------------
# SCROLL SETTINGS
# ---------------------------------------------------------------------------
SCROLL_SENSITIVITY = 2       # multiplier for how much each frame scrolls
SCROLL_MIN_MOVEMENT = 5      # minimum vertical pixel movement to trigger scroll

# ---------------------------------------------------------------------------
# DWELL CLICK (hover-to-click) SETTINGS
# ---------------------------------------------------------------------------
DWELL_TIME = 1.5             # seconds the cursor must stay still to trigger a click
DWELL_RADIUS = 20            # pixels — cursor must stay within this radius
ENABLE_DWELL_CLICK = True    # toggle this feature on/off easily

# ---------------------------------------------------------------------------
# OVERLAY / UI SETTINGS (colors are in BGR since we use OpenCV)
# ---------------------------------------------------------------------------
COLOR_MOVE_ZONE = (255, 0, 255)      # magenta rectangle for move zone
COLOR_INDEX_TIP = (255, 0, 255)      # magenta dot
COLOR_THUMB_TIP = (255, 0, 0)        # blue dot
COLOR_MIDDLE_TIP = (0, 255, 255)     # yellow dot
COLOR_TEXT = (0, 255, 0)             # green text for FPS/status
COLOR_DWELL_PROGRESS = (0, 165, 255) # orange dwell progress ring

FONT = 0            # cv2.FONT_HERSHEY_SIMPLEX (kept as int to avoid importing cv2 here)
FONT_SCALE = 0.8
FONT_THICKNESS = 2

# ---------------------------------------------------------------------------
# APP SETTINGS
# ---------------------------------------------------------------------------
QUIT_KEY = 'q'        # press this key to close the app window
