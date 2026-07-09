"""
modules/overlay.py
--------------------
Everything drawn on screen for user feedback lives here — FPS counter,
gesture status text, move-zone rectangle, fingertip markers, and the
dwell-click progress ring.

Usage:
    main.py calls these functions once per frame, after gesture detection,
    to draw visual feedback on top of the webcam frame before displaying it.

    Why this is separate:
        - Keeps main.py's loop readable (no cv2.putText/circle/rectangle
          clutter mixed into control-flow logic).
        - Makes restyling the UI (colors, fonts, layout) a one-file change.
"""

import cv2
import time

import config


class Overlay:
    def __init__(self):
        self.prev_time = time.time()
        self.fps = 0

    # -----------------------------------------------------------------
    # FPS Counter
    # -----------------------------------------------------------------
    def draw_fps(self, frame):
        """
        Calculates and draws the current frames-per-second in the
        top-left corner of the frame. Call this once per frame.
        """
        current_time = time.time()
        elapsed = current_time - self.prev_time
        self.fps = 1 / elapsed if elapsed > 0 else 0
        self.prev_time = current_time

        cv2.putText(
            frame, f"FPS: {int(self.fps)}", (20, 40),
            config.FONT, config.FONT_SCALE, config.COLOR_TEXT,
            config.FONT_THICKNESS
        )
        return frame

    # -----------------------------------------------------------------
    # Move Zone rectangle — shows the boundary that maps to full screen
    # -----------------------------------------------------------------
    def draw_move_zone(self, frame):
        fr = config.FRAME_REDUCTION
        cv2.rectangle(
            frame,
            (fr, fr),
            (config.CAM_WIDTH - fr, config.CAM_HEIGHT - fr),
            config.COLOR_MOVE_ZONE,
            2
        )
        return frame

    # -----------------------------------------------------------------
    # Gesture status text — shows current state (MOVE/CLICK/etc.)
    # -----------------------------------------------------------------
    def draw_gesture_status(self, frame, state):
        cv2.putText(
            frame, f"Gesture: {state}", (20, 80),
            config.FONT, config.FONT_SCALE, config.COLOR_TEXT,
            config.FONT_THICKNESS
        )
        return frame

    # -----------------------------------------------------------------
    # Fingertip markers — draws colored dots on thumb/index/middle tips
    # -----------------------------------------------------------------
    def draw_fingertips(self, frame, gesture_result):
        if gesture_result.get("index_tip"):
            cv2.circle(frame, gesture_result["index_tip"], 10,
                       config.COLOR_INDEX_TIP, cv2.FILLED)
        if gesture_result.get("thumb_tip"):
            cv2.circle(frame, gesture_result["thumb_tip"], 10,
                       config.COLOR_THUMB_TIP, cv2.FILLED)
        if gesture_result.get("middle_tip"):
            cv2.circle(frame, gesture_result["middle_tip"], 10,
                       config.COLOR_MIDDLE_TIP, cv2.FILLED)
        return frame

    # -----------------------------------------------------------------
    # Dwell-click progress ring — fills up as hover-click charges
    # -----------------------------------------------------------------
    def draw_dwell_progress(self, frame, dwell_result):
        """
        Draws a partial circle ("progress ring") around the anchor point
        while a dwell-click is charging up. Fully closes the ring right
        as the click fires.
        """
        anchor = dwell_result.get("anchor_point")
        progress = dwell_result.get("progress", 0.0)

        if anchor is None or progress <= 0.0:
            return frame

        # cv2.ellipse draws an arc from startAngle to endAngle (degrees).
        # We sweep from 0 to 360*progress to visualize how "charged" it is.
        end_angle = int(360 * progress)
        cv2.ellipse(
            frame, anchor, (25, 25), 0, 0, end_angle,
            config.COLOR_DWELL_PROGRESS, 4
        )
        return frame

    # -----------------------------------------------------------------
    # Convenience: draw everything in one call
    # -----------------------------------------------------------------
    def draw_all(self, frame, gesture_result, dwell_result=None):
        """
        Convenience method so main.py can draw the whole overlay with
        a single call each frame, instead of calling each method separately.
        """
        frame = self.draw_move_zone(frame)
        frame = self.draw_fingertips(frame, gesture_result)
        frame = self.draw_gesture_status(frame, gesture_result["state"])
        frame = self.draw_fps(frame)

        if dwell_result and config.ENABLE_DWELL_CLICK:
            frame = self.draw_dwell_progress(frame, dwell_result)

        return frame
