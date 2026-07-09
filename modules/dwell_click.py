"""
modules/dwell_click.py
------------------------
Implements "dwell click" — clicking by hovering the cursor still over one
spot for a set duration, instead of pinching fingers together.

Usage:
    This is an ALTERNATIVE click method to the pinch-click in
    gesture_detector.py. Some users find pinching fiddly or unstable;
    dwell click solves that by triggering a click automatically once the
    fingertip has stayed within a small radius for DWELL_TIME seconds.

    main.py will call `update()` every frame with the current index-tip
    position. This class tracks its own internal timer state and tells
    main.py/overlay.py:
        - whether a click should fire this frame
        - how much dwell progress has accumulated (0.0 to 1.0),
          so overlay.py can draw a filling progress ring for feedback.

    This feature can be turned off entirely via config.ENABLE_DWELL_CLICK,
    in which case main.py simply won't call this module.
"""

import time
import math

import config


class DwellClickDetector:
    def __init__(self):
        self.anchor_point = None      # the point the cursor is "hovering" near
        self.dwell_start_time = None  # when the hover at this anchor began
        self.last_trigger_time = 0    # to avoid immediately re-triggering

    @staticmethod
    def _distance(p1, p2):
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

    def update(self, current_point):
        """
        Call this once per frame with the current index-fingertip position.

        Args:
            current_point: (x, y) tuple — current fingertip position

        Returns:
            dict:
                "should_click": bool -> True exactly once when dwell completes
                "progress": float 0.0-1.0 -> how far along the current dwell is
                "anchor_point": (x, y) or None -> point being hovered, for overlay drawing
        """
        result = {"should_click": False, "progress": 0.0, "anchor_point": None}

        if current_point is None:
            self._reset()
            return result

        now = time.time()

        # Start a new dwell anchor if we don't have one yet
        if self.anchor_point is None:
            self.anchor_point = current_point
            self.dwell_start_time = now
            result["anchor_point"] = self.anchor_point
            return result

        # Check whether the fingertip has drifted outside the dwell radius
        drift = self._distance(self.anchor_point, current_point)
        if drift > config.DWELL_RADIUS:
            # Moved too far — reset dwell timer to this new position
            self.anchor_point = current_point
            self.dwell_start_time = now
            result["anchor_point"] = self.anchor_point
            return result

        # Still within radius — calculate dwell progress
        elapsed = now - self.dwell_start_time
        progress = min(elapsed / config.DWELL_TIME, 1.0)
        result["progress"] = progress
        result["anchor_point"] = self.anchor_point

        if progress >= 1.0:
            result["should_click"] = True
            # Reset so we don't fire repeated clicks while still hovering
            self.anchor_point = None
            self.dwell_start_time = None

        return result

    def _reset(self):
        self.anchor_point = None
        self.dwell_start_time = None
