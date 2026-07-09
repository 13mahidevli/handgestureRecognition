"""
modules/mouse_controller.py
-----------------------------
The only file in the project that touches the actual operating system mouse.

Usage:
    Receives a gesture state (from gesture_detector.py) along with the
    index-fingertip's camera-frame coordinates, and:
        - Maps those coordinates to real screen coordinates
        - Smoothens cursor movement (reduces shake)
        - Executes the correct pyautogui action: move / click / right-click / scroll

    Why this is separate:
        - gesture_detector.py only decides WHAT gesture is happening.
        - mouse_controller.py decides HOW to translate that into an
          actual OS-level mouse action.
        - If you ever switch libraries (pyautogui -> pynput) or add
          platform-specific tweaks, this is the only file you touch.
"""

import pyautogui
import config

# Safety feature: moving mouse to a screen corner won't abort the script.
# (Disable this only if you understand the risk — it's a pyautogui failsafe.)
pyautogui.FAILSAFE = True

# Small pause pyautogui adds after every call by default (we override to 0
# for responsiveness — our own smoothening handles stability instead).
pyautogui.PAUSE = 0


class MouseController:
    def __init__(self):
        self.screen_w, self.screen_h = pyautogui.size()

        # Used for smoothening cursor movement across frames
        self.prev_x, self.prev_y = 0, 0

    # -----------------------------------------------------------------
    # Convert a camera-frame coordinate into a screen coordinate,
    # respecting the "move zone" frame reduction margin from config.
    # -----------------------------------------------------------------
    def _map_to_screen(self, cam_x, cam_y):
        fr = config.FRAME_REDUCTION

        # Clamp coordinates so they don't go outside the move-zone box
        cam_x = max(fr, min(config.CAM_WIDTH - fr, cam_x))
        cam_y = max(fr, min(config.CAM_HEIGHT - fr, cam_y))

        screen_x = int(
            self.screen_w / (config.CAM_WIDTH - 2 * fr) * (cam_x - fr)
        )
        screen_y = int(
            self.screen_h / (config.CAM_HEIGHT - 2 * fr) * (cam_y - fr)
        )
        return screen_x, screen_y

    # -----------------------------------------------------------------
    # Smoothen movement so the cursor doesn't jump abruptly frame to frame
    # -----------------------------------------------------------------
    def _smoothen(self, target_x, target_y):
        curr_x = self.prev_x + (target_x - self.prev_x) / config.SMOOTHENING
        curr_y = self.prev_y + (target_y - self.prev_y) / config.SMOOTHENING
        self.prev_x, self.prev_y = curr_x, curr_y
        return curr_x, curr_y

    # -----------------------------------------------------------------
    # Public method: move the cursor to follow the index fingertip
    # -----------------------------------------------------------------
    def move(self, cam_x, cam_y):
        target_x, target_y = self._map_to_screen(cam_x, cam_y)
        smooth_x, smooth_y = self._smoothen(target_x, target_y)
        pyautogui.moveTo(smooth_x, smooth_y)

    # -----------------------------------------------------------------
    # Public method: left click
    # -----------------------------------------------------------------
    def click(self):
        pyautogui.click()

    # -----------------------------------------------------------------
    # Public method: right click
    # -----------------------------------------------------------------
    def right_click(self):
        pyautogui.rightClick()

    # -----------------------------------------------------------------
    # Public method: scroll (positive = up, negative = down)
    # -----------------------------------------------------------------
    def scroll(self, amount):
        pyautogui.scroll(amount)

    # -----------------------------------------------------------------
    # Master dispatch method — main.py calls ONLY this, each frame.
    # -----------------------------------------------------------------
    def execute(self, gesture_result):
        """
        Args:
            gesture_result: the dict returned by GestureDetector.detect()

        This single method is what main.py will call every frame —
        it reads gesture_result["state"] and performs the matching action.
        """
        state = gesture_result["state"]
        index_tip = gesture_result["index_tip"]

        if state == "MOVE" and index_tip:
            self.move(index_tip[0], index_tip[1])

        elif state == "CLICK":
            self.click()

        elif state == "RIGHT_CLICK":
            self.right_click()

        elif state == "SCROLL":
            self.scroll(gesture_result["scroll_delta"])

        # state == "NONE" -> do nothing this frame
