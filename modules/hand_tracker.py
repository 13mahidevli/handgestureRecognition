"""
modules/hand_tracker.py
------------------------
A thin wrapper around MediaPipe's Hands solution.

Usage:
    This module's ONLY job is to take a raw webcam frame and return hand
    landmark coordinates. It knows nothing about gestures, clicking, or
    the mouse — that separation means:
        - You can reuse this tracker in any other CV project.
        - You can unit-test/debug detection issues without worrying about
          gesture or mouse logic getting in the way.

    Other modules (gesture_detector.py, overlay.py) will call into this
    class to get landmark positions, then decide what to do with them.
"""

import cv2
import mediapipe as mp
import config


class HandTracker:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=config.MAX_NUM_HANDS,
            min_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.results = None

    def find_hands(self, frame, draw=True):
        """
        Processes a BGR frame from OpenCV, detects hand(s), and optionally
        draws the landmark skeleton on the frame for visual debugging.

        Args:
            frame: BGR image (numpy array) from cv2.VideoCapture
            draw: if True, draws hand landmarks + connections on the frame

        Returns:
            frame: the same frame, possibly with landmarks drawn on it
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(rgb_frame)

        if self.results.multi_hand_landmarks:
            for hand_landmarks in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(
                        frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS
                    )
        return frame

    def get_landmark_list(self, frame, hand_index=0):
        """
        Extracts pixel-coordinate landmarks for a single detected hand.

        Args:
            frame: BGR image, used only to get width/height for pixel conversion
            hand_index: which detected hand to use (0 = first hand found)

        Returns:
            A list of 21 (x, y) pixel-coordinate tuples, one per hand landmark,
            ordered by MediaPipe's landmark index (0 = wrist, 4 = thumb tip,
            8 = index tip, 12 = middle tip, etc.)
            Returns an empty list if no hand is detected.
        """
        landmark_list = []

        if self.results and self.results.multi_hand_landmarks:
            if hand_index < len(self.results.multi_hand_landmarks):
                hand = self.results.multi_hand_landmarks[hand_index]
                h, w, _ = frame.shape
                for lm in hand.landmark:
                    px, py = int(lm.x * w), int(lm.y * h)
                    landmark_list.append((px, py))

        return landmark_list

    def hand_detected(self):
        """Quick boolean check — is any hand currently visible in the frame?"""
        return bool(self.results and self.results.multi_hand_landmarks)
