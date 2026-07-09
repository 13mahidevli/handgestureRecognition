"""
modules/gesture_detector.py
----------------------------
The "brain" of the Virtual Mouse.

Usage:
    Takes the 21 hand landmarks (produced by hand_tracker.py) and converts
    them into a single, clean gesture decision — e.g. "MOVE", "CLICK",
    "RIGHT_CLICK", "SCROLL", or "NONE".

    Why this is a separate file:
        - All pixel-distance math and jitter-filtering logic lives here,
          not scattered across main.py or mouse_controller.py.
        - You can test/tune gesture recognition (e.g. print distances,
          adjust thresholds) without touching MediaPipe or PyAutoGUI code.
        - main.py stays simple: it just asks "what gesture is happening?"
          and hands the answer to mouse_controller.py.

Landmark index reference (MediaPipe Hands):
    4  = Thumb tip
    8  = Index finger tip
    12 = Middle finger tip
"""

import math
import time
from collections import deque

import config


class GestureDetector:
    def __init__(self):
        # Rolling history of the index-tip position, used to check
        # whether the hand is "stable" (not jittering) before allowing a click.
        self.position_history = deque(maxlen=config.STABILITY_FRAMES)

        # Timestamps of the last left-click and right-click,
        # used to enforce a cooldown so one pinch doesn't fire many clicks.
        self.last_click_time = 0
        self.last_right_click_time = 0

        # Used by the scroll gesture to measure vertical movement
        # between consecutive frames.
        self.prev_scroll_y = None

    # -----------------------------------------------------------------
    # Helper: Euclidean distance between two (x, y) points
    # -----------------------------------------------------------------
    @staticmethod
    def _distance(p1, p2):
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

    # -----------------------------------------------------------------
    # Helper: is the index fingertip "stable" (not jittering)?
    # -----------------------------------------------------------------
    def _is_stable(self, index_tip):
        self.position_history.append(index_tip)

        # Need a full window of history before we can judge stability
        if len(self.position_history) < config.STABILITY_FRAMES:
            return False

        # Check the max spread between any point in history and the latest point
        latest = self.position_history[-1]
        for point in self.position_history:
            if self._distance(point, latest) > config.STABILITY_PIXEL_TOLERANCE:
                return False
        return True

    # -----------------------------------------------------------------
    # Main entry point: classify the current frame's gesture
    # -----------------------------------------------------------------
    def detect(self, landmarks):
        """
        Args:
            landmarks: list of 21 (x, y) tuples from hand_tracker.get_landmark_list()

        Returns:
            A dict describing the current gesture state, e.g.:
            {
                "state": "MOVE" | "CLICK" | "RIGHT_CLICK" | "SCROLL" | "NONE",
                "index_tip": (x, y),
                "thumb_tip": (x, y),
                "middle_tip": (x, y),
                "is_stable": bool,
                "scroll_delta": int   # only meaningful when state == "SCROLL"
            }
        """
        result = {
            "state": "NONE",
            "index_tip": None,
            "thumb_tip": None,
            "middle_tip": None,
            "is_stable": False,
            "scroll_delta": 0
        }

        if not landmarks or len(landmarks) < 21:
            return result

        index_tip = landmarks[8]
        thumb_tip = landmarks[4]
        middle_tip = landmarks[12]

        result["index_tip"] = index_tip
        result["thumb_tip"] = thumb_tip
        result["middle_tip"] = middle_tip

        is_stable = self._is_stable(index_tip)
        result["is_stable"] = is_stable

        # ---------------------------------------------------------
        # Distances used to detect pinches
        # ---------------------------------------------------------
        thumb_index_dist = self._distance(thumb_tip, index_tip)
        thumb_middle_dist = self._distance(thumb_tip, middle_tip)
        index_middle_dist = self._distance(index_tip, middle_tip)

        now = time.time()

        # ---------------------------------------------------------
        # Priority order matters: check click gestures before "MOVE"
        # so a pinch doesn't get misread as plain movement.
        # ---------------------------------------------------------

        # 1) LEFT CLICK — thumb + index pinch, hand must be stable,
        #    and cooldown must have passed since the last click.
        if thumb_index_dist < config.CLICK_PINCH_THRESHOLD:
            if is_stable and (now - self.last_click_time) > config.CLICK_COOLDOWN:
                result["state"] = "CLICK"
                self.last_click_time = now
                return result
            else:
                # Pinching but not yet stable/cooled down — treat as a
                # "pending click" (no movement, no action) to avoid the
                # cursor jumping while the user is trying to click.
                result["state"] = "NONE"
                return result

        # 2) RIGHT CLICK — thumb + middle pinch
        if thumb_middle_dist < config.RIGHT_CLICK_PINCH_THRESHOLD:
            if is_stable and (now - self.last_right_click_time) > config.CLICK_COOLDOWN:
                result["state"] = "RIGHT_CLICK"
                self.last_right_click_time = now
                return result
            else:
                result["state"] = "NONE"
                return result

        # 3) SCROLL — index + middle fingers held together, moving vertically
        if index_middle_dist < config.SCROLL_PINCH_THRESHOLD:
            current_y = index_tip[1]
            if self.prev_scroll_y is not None:
                delta_y = current_y - self.prev_scroll_y
                if abs(delta_y) > config.SCROLL_MIN_MOVEMENT:
                    result["state"] = "SCROLL"
                    # Positive delta_y (moving down) should scroll down,
                    # so we invert the sign for natural scroll direction.
                    result["scroll_delta"] = int(-delta_y * config.SCROLL_SENSITIVITY)
            self.prev_scroll_y = current_y
            return result
        else:
            self.prev_scroll_y = None

        # 4) Default — no pinch detected at all → plain cursor movement
        result["state"] = "MOVE"
        return result
