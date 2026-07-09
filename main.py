"""
main.py
--------
Entry point for the Virtual Mouse (Hand Gesture Recognition) project.

Usage:
    Run this file directly:  python main.py

    This file is intentionally "thin" — it doesn't contain gesture logic,
    mouse logic, or drawing logic itself. It just wires together the
    modules we built, in this order, once per frame:

        1. Capture a frame from the webcam            (cv2)
        2. Detect hand landmarks                       (hand_tracker.py)
        3. Classify the gesture (move/click/etc.)       (gesture_detector.py)
        4. Execute the corresponding mouse action        (mouse_controller.py)
        5. Check dwell-click progress (optional feature)  (dwell_click.py)
        6. Draw all visual feedback on the frame          (overlay.py)
        7. Display the frame, check for quit key

    Press 'q' to quit (configurable via config.QUIT_KEY).
"""

import cv2

import config
from modules.hand_tracker import HandTracker
from modules.gesture_detector import GestureDetector
from modules.mouse_controller import MouseController
from modules.dwell_click import DwellClickDetector
from modules.overlay import Overlay


def main():
    # ---------------------------------------------------------------
    # Initialize webcam
    # ---------------------------------------------------------------
    cap = cv2.VideoCapture(config.CAM_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAM_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAM_HEIGHT)

    # ---------------------------------------------------------------
    # Initialize all modules (each one is self-contained and reusable)
    # ---------------------------------------------------------------
    tracker = HandTracker()
    gesture_detector = GestureDetector()
    mouse_controller = MouseController()
    dwell_detector = DwellClickDetector()
    overlay = Overlay()

    print("Virtual Mouse started. Press 'q' in the window to quit.")

    while True:
        success, frame = cap.read()
        if not success:
            print("Failed to read from webcam. Exiting.")
            break

        # Mirror the frame so movement feels natural (like a real mirror)
        frame = cv2.flip(frame, 1)

        # -----------------------------------------------------------
        # Step 1: Detect hand + draw skeleton (draw=True for debugging;
        # set to False later if you want a cleaner final video look)
        # -----------------------------------------------------------
        frame = tracker.find_hands(frame, draw=True)
        landmarks = tracker.get_landmark_list(frame)

        # -----------------------------------------------------------
        # Step 2: Classify gesture from landmarks
        # -----------------------------------------------------------
        gesture_result = gesture_detector.detect(landmarks)

        # -----------------------------------------------------------
        # Step 3: Execute the corresponding mouse action
        # -----------------------------------------------------------
        mouse_controller.execute(gesture_result)

        # -----------------------------------------------------------
        # Step 4: Dwell-click check (only runs if a hand is detected
        # and the gesture isn't already triggering a pinch-click, to
        # avoid double-clicking from two systems at once)
        # -----------------------------------------------------------
        dwell_result = None
        if config.ENABLE_DWELL_CLICK and gesture_result["index_tip"]:
            dwell_result = dwell_detector.update(gesture_result["index_tip"])
            if dwell_result["should_click"]:
                mouse_controller.click()

        # -----------------------------------------------------------
        # Step 5: Draw all overlay UI (zones, FPS, status, dwell ring)
        # -----------------------------------------------------------
        frame = overlay.draw_all(frame, gesture_result, dwell_result)

        # -----------------------------------------------------------
        # Step 6: Display the frame
        # -----------------------------------------------------------
        cv2.imshow("Virtual Mouse - AI Hand Gesture Control", frame)

        # Quit on configured key press
        if cv2.waitKey(1) & 0xFF == ord(config.QUIT_KEY):
            print("Quit key pressed. Closing application.")
            break

    # ---------------------------------------------------------------
    # Cleanup
    # ---------------------------------------------------------------
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
