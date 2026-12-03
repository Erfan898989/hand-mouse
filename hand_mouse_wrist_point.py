"""
Finger Mouse
------------
Gesture-controlled mouse with a small Windows-style settings panel.

Gestures:
  - Open hand: move the cursor using only the wrist landmark (landmark 0).
  - Thumb + index pinch: hold left mouse button; move the wrist to drag.
  - Keep the pinch held: after RIGHT_CLICK_HOLD seconds, convert the gesture
    into one right click. Releasing the pinch ends the gesture.
  - Right hand controls the mouse, scrolling, and volume.
  - Right hand: index + middle raised = scroll; index + middle + ring = volume.
  - Left middle-thumb pinch holds Alt; right middle-thumb pinch presses Tab.
  - No hand / unrecognized pose: no mouse action.

Run from the project's virtual environment:
    python hand_mouse_wrist_point.py

Dependencies:
    pip install mediapipe opencv-python pyautogui pillow
"""

import time
import tkinter as tk
from tkinter import ttk, messagebox

import cv2
import mediapipe as mp
import pyautogui
from PIL import Image, ImageTk


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------

CAMERA_INDEX = 0
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720

# Pinch distance is measured in normalized image coordinates.
PINCH_THRESHOLD = 0.045
RIGHT_CLICK_HOLD = 1.5        # Seconds
CURSOR_SMOOTHING = 0.22       # Lower = more responsive
# Scroll/volume are controlled by how far the right wrist is held from the
# starting point of the gesture. Distances are normalized camera coordinates.
# A is farther than B; speed C is faster than speed D.
SCROLL_DISTANCE_A = 0.5
SCROLL_DISTANCE_B = 0.05
SCROLL_SPEED_C = 3000       # scroll wheel units per second at/above distance A
SCROLL_SPEED_D = 000    # scroll wheel units per second at distance B

VOLUME_DISTANCE_A = 0.18
VOLUME_DISTANCE_B = 0.06
VOLUME_SPEED_C = 5.0       # volume steps per second at/above distance A
VOLUME_SPEED_D = 1.5       # volume steps per second at distance B

GESTURE_DEAD_ZONE = 0.012
PREVIEW_WIDTH = 800
PREVIEW_HEIGHT = 450
UPDATE_INTERVAL_MS = 10
RELATIVE_CURSOR_SPEED = 2.4
CURSOR_DEAD_ZONE = 0.0018
PROCESSING_WIDTH = 640

RESOLUTIONS = {
    "640 × 480": (640, 480),
    "800 × 600": (800, 600),
    "1280 × 720": (1280, 720),
    "1920 × 1080": (1920, 1080),
}

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0


# ---------------------------------------------------------------------------
# Camera helpers
# ---------------------------------------------------------------------------

def open_camera(index, width, height):
    """Open a camera and return it, or None if it cannot be opened."""
    backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]

    for backend in backends:
        cap = cv2.VideoCapture(index, backend)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            ok, _ = cap.read()
            if ok:
                return cap
        cap.release()

    return None


def find_cameras(max_index=8):
    """Return camera indices that can actually deliver a frame."""
    found = []
    for index in range(max_index):
        cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        if not cap.isOpened():
            cap.release()
            cap = cv2.VideoCapture(index)
        if cap.isOpened():
            ok, _ = cap.read()
            if ok:
                found.append(index)
        cap.release()
    return found or [0]


# ---------------------------------------------------------------------------
# Gesture helpers
# ---------------------------------------------------------------------------

def finger_up(landmarks, tip, pip):
    return landmarks[tip].y < landmarks[pip].y


def distance(a, b):
    dx = a.x - b.x
    dy = a.y - b.y
    return (dx * dx + dy * dy) ** 0.5


def classify_gesture(landmarks):
    """
    Return one of: 'pinch', 'scroll', 'open', 'none'.

    Pinch is checked first so it takes priority over other finger poses.
    """
    thumb_tip = landmarks[4]
    index_tip = landmarks[8]

    if distance(thumb_tip, index_tip) < PINCH_THRESHOLD:
        return "pinch"

    index = finger_up(landmarks, 8, 6)
    middle = finger_up(landmarks, 12, 10)
    ring = finger_up(landmarks, 16, 14)
    pinky = finger_up(landmarks, 20, 18)

    # Three raised fingers (index, middle, ring): volume control.
    if index and middle and ring and not pinky:
        return "volume"

    if index and middle and not ring and not pinky:
        return "scroll"

    # Open palm: all four long fingers raised.
    if index and middle and ring and pinky:
        return "open"

    return "none"


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------

class FingerMouseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Finger Mouse — Settings")
        self.root.minsize(760, 560)

        self.screen_w, self.screen_h = pyautogui.size()
        self.cap = None
        self.hands = None
        self.running = True
        self.photo = None

        self.camera_var = tk.StringVar(value=str(CAMERA_INDEX))
        self.resolution_var = tk.StringVar(value="1280 × 720")
        self.status_var = tk.StringVar(value="Starting camera…")
        self.gesture_var = tk.StringVar(value="Gesture: —")

        self.cursor_x = None
        self.cursor_y = None
        self.previous_hand_x = None
        self.previous_hand_y = None
        self.active_pointer_gesture = None

        # Pinch state
        self.pinch_started_at = None
        self.pinch_is_right_click = False
        self.left_button_down = False

        # Scroll / volume position-hold states
        self.scroll_anchor_y = None
        self.scroll_last_time = None
        self.scroll_accumulator = 0.0
        self.volume_anchor_y = None
        self.volume_last_time = None
        self.volume_accumulator = 0.0

        # Two-hand Alt+Tab chord state
        self.alt_held = False
        self.right_alt_pinch_was_active = False

        self._build_ui()
        self._start_mediapipe()
        self._refresh_camera_list()
        self._change_camera()

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.after(UPDATE_INTERVAL_MS, self.update_frame)

    def _build_ui(self):
        outer = ttk.Frame(self.root, padding=12)
        outer.pack(fill="both", expand=True)

        settings = ttk.LabelFrame(outer, text="Camera settings", padding=10)
        settings.pack(fill="x", pady=(0, 10))

        ttk.Label(settings, text="Camera:").grid(row=0, column=0, sticky="w")
        self.camera_combo = ttk.Combobox(
            settings, textvariable=self.camera_var, state="readonly", width=16
        )
        self.camera_combo.grid(row=0, column=1, padx=(8, 18), sticky="w")
        self.camera_combo.bind("<<ComboboxSelected>>", self._change_camera)

        ttk.Button(
            settings, text="Refresh cameras", command=self._refresh_camera_list
        ).grid(row=0, column=2, padx=(0, 18))

        ttk.Label(settings, text="Resolution:").grid(row=0, column=3, sticky="w")
        self.resolution_combo = ttk.Combobox(
            settings,
            textvariable=self.resolution_var,
            values=list(RESOLUTIONS.keys()),
            state="readonly",
            width=16,
        )
        self.resolution_combo.grid(row=0, column=4, padx=8, sticky="w")
        self.resolution_combo.bind("<<ComboboxSelected>>", self._change_resolution)

        preview_frame = ttk.LabelFrame(outer, text="Live camera preview", padding=8)
        preview_frame.pack(fill="both", expand=True)

        self.preview = ttk.Label(
            preview_frame,
            text="Waiting for camera…",
            anchor="center",
        )
        self.preview.pack(fill="both", expand=True)

        footer = ttk.Frame(outer)
        footer.pack(fill="x", pady=(10, 0))
        ttk.Label(footer, textvariable=self.gesture_var).pack(side="left")
        ttk.Label(footer, textvariable=self.status_var).pack(side="right")

        help_text = (
            "Open hand: move  |  Pinch: drag / hold for right-click  |  "
            "Right hand: open=move, pinch=drag, 2 fingers=scroll, 3 fingers=volume  |  "
            "Left middle+thumb pinch + right middle+thumb pinch: Alt+Tab"
        )
        ttk.Label(outer, text=help_text, wraplength=900).pack(
            anchor="w", pady=(8, 0)
        )

    def _start_mediapipe(self):
        if not hasattr(mp, "solutions"):
            raise RuntimeError(
                "This MediaPipe version does not include mp.solutions. "
                "Try: pip install mediapipe==0.10.14"
            )

        self.mp_hands = mp.solutions.hands
        self.mp_draw = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            model_complexity=0,
            min_detection_confidence=0.65,
            min_tracking_confidence=0.60,
        )

    def _refresh_camera_list(self):
        self.status_var.set("Searching for cameras…")
        self.root.update_idletasks()
        cameras = find_cameras()
        values = [str(i) for i in cameras]
        self.camera_combo["values"] = values

        current = self.camera_var.get()
        if current not in values:
            self.camera_var.set(values[0])

        self.status_var.set(f"{len(cameras)} camera(s) found")

    def _release_camera(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None

    def _reset_gestures(self):
        if self.left_button_down:
            try:
                pyautogui.mouseUp(button="left")
            except pyautogui.FailSafeException:
                pass
        self.left_button_down = False
        self.pinch_started_at = None
        self.pinch_is_right_click = False
        self.scroll_anchor_y = None
        self.scroll_last_time = None
        self.scroll_accumulator = 0.0
        self.volume_anchor_y = None
        self.volume_last_time = None
        self.volume_accumulator = 0.0
        self._release_alt()
        self.right_alt_pinch_was_active = False
        self.cursor_x = None
        self.cursor_y = None
        self.previous_hand_x = None
        self.previous_hand_y = None
        self.active_pointer_gesture = None

    def _change_camera(self, _event=None):
        self._release_camera()
        self._reset_gestures()

        try:
            index = int(self.camera_var.get())
        except ValueError:
            index = 0

        width, height = RESOLUTIONS[self.resolution_var.get()]
        self.status_var.set(f"Opening camera {index}…")
        self.root.update_idletasks()

        self.cap = open_camera(index, width, height)
        if self.cap is None:
            self.status_var.set(f"Camera {index} could not be opened")
            self.preview.configure(image="", text="Camera unavailable")
            return

        self.status_var.set(f"Camera {index} ready — {width}×{height}")

    def _change_resolution(self, _event=None):
        # Reopen the camera to make sure the new resolution is applied.
        self._change_camera()

    def _move_cursor_relative(self, x, y, gesture):
        """
        Trackpad-style relative movement.

        The hand position is an input delta, not an absolute screen position.
        Repositioning the hand after it disappears re-anchors without moving
        the cursor, so touching a camera-frame corner never jumps the pointer
        to that screen corner.
        """
        if self.active_pointer_gesture != gesture or self.previous_hand_x is None:
            self.previous_hand_x = x
            self.previous_hand_y = y
            self.active_pointer_gesture = gesture
            self.cursor_x, self.cursor_y = pyautogui.position()
            return

        dx = x - self.previous_hand_x
        dy = y - self.previous_hand_y
        self.previous_hand_x = x
        self.previous_hand_y = y

        # Ignore tiny landmark fluctuations to prevent pointer jitter.
        if abs(dx) < CURSOR_DEAD_ZONE:
            dx = 0.0
        if abs(dy) < CURSOR_DEAD_ZONE:
            dy = 0.0
        if dx == 0.0 and dy == 0.0:
            return

        # Scale normalized camera movement into screen-pixel movement.
        target_x = self.cursor_x + dx * self.screen_w * RELATIVE_CURSOR_SPEED
        target_y = self.cursor_y + dy * self.screen_h * RELATIVE_CURSOR_SPEED

        target_x = max(3, min(self.screen_w - 4, target_x))
        target_y = max(3, min(self.screen_h - 4, target_y))

        alpha = 1.0 - CURSOR_SMOOTHING
        self.cursor_x += alpha * (target_x - self.cursor_x)
        self.cursor_y += alpha * (target_y - self.cursor_y)

        pyautogui.moveTo(int(self.cursor_x), int(self.cursor_y), _pause=False)

    def _handle_pinch(self, landmarks, now):
        # Cursor movement is controlled ONLY by landmark 0 (the wrist).
        # Thumb and index landmarks are used only to recognize the pinch.
        x = landmarks[0].x
        y = landmarks[0].y

        if self.pinch_started_at is None:
            self.pinch_started_at = now
            self.pinch_is_right_click = False
            pyautogui.mouseDown(button="left", _pause=False)
            self.left_button_down = True

        # Once the long-hold right click has fired, keep the pointer still
        # until the pinch is released (like a trackpad secondary-click).
        if self.pinch_is_right_click:
            return

        self._move_cursor_relative(x, y, "pinch")

        held_for = now - self.pinch_started_at
        if held_for >= RIGHT_CLICK_HOLD and not self.pinch_is_right_click:
            # Convert the held pinch into one right-click, not a left drag.
            if self.left_button_down:
                pyautogui.mouseUp(button="left", _pause=False)
                self.left_button_down = False
            pyautogui.click(button="right", _pause=False)
            self.pinch_is_right_click = True

    def _end_pinch(self):
        if self.left_button_down:
            pyautogui.mouseUp(button="left", _pause=False)
        self.left_button_down = False
        self.pinch_started_at = None
        self.pinch_is_right_click = False
        if self.active_pointer_gesture == "pinch":
            self.previous_hand_x = None
            self.previous_hand_y = None
            self.active_pointer_gesture = None

    @staticmethod
    def _speed_from_distance(distance_from_anchor, distance_b, distance_a,
                             speed_d, speed_c):
        """Map wrist displacement to a speed: B -> D and A -> C."""
        amount = abs(distance_from_anchor)
        if amount <= 0:
            return 0.0
        if amount <= distance_b:
            return speed_d
        if amount >= distance_a:
            return speed_c
        ratio = (amount - distance_b) / (distance_a - distance_b)
        return speed_d + ratio * (speed_c - speed_d)

    def _handle_scroll(self, landmarks, now):
        # Hold the wrist at a vertical offset from the gesture's start point.
        # More displacement means faster scrolling; no repeated waving needed.
        y = landmarks[0].y
        if self.scroll_anchor_y is None:
            self.scroll_anchor_y = y
            self.scroll_last_time = now
            self.scroll_accumulator = 0.0
            return

        dt = min(max(now - self.scroll_last_time, 0.0), 0.1)
        self.scroll_last_time = now
        offset = self.scroll_anchor_y - y  # positive = hand raised = scroll up
        if abs(offset) < GESTURE_DEAD_ZONE:
            return

        speed = self._speed_from_distance(
            offset, SCROLL_DISTANCE_B, SCROLL_DISTANCE_A,
            SCROLL_SPEED_D, SCROLL_SPEED_C
        )
        self.scroll_accumulator += (1 if offset > 0 else -1) * speed * dt

        whole_steps = int(self.scroll_accumulator)
        if whole_steps:
            pyautogui.scroll(whole_steps, _pause=False)
            self.scroll_accumulator -= whole_steps

    def _handle_volume(self, landmarks, now):
        # Same position-to-speed behavior as scrolling, using Windows media keys.
        y = landmarks[0].y
        if self.volume_anchor_y is None:
            self.volume_anchor_y = y
            self.volume_last_time = now
            self.volume_accumulator = 0.0
            return

        dt = min(max(now - self.volume_last_time, 0.0), 0.1)
        self.volume_last_time = now
        offset = self.volume_anchor_y - y  # raised = volume up
        if abs(offset) < GESTURE_DEAD_ZONE:
            return

        speed = self._speed_from_distance(
            offset, VOLUME_DISTANCE_B, VOLUME_DISTANCE_A,
            VOLUME_SPEED_D, VOLUME_SPEED_C
        )
        self.volume_accumulator += (1 if offset > 0 else -1) * speed * dt

        whole_steps = int(self.volume_accumulator)
        if whole_steps:
            key = "volumeup" if whole_steps > 0 else "volumedown"
            for _ in range(abs(whole_steps)):
                pyautogui.press(key, _pause=False)
            self.volume_accumulator -= whole_steps

    def _release_alt(self):
        if self.alt_held:
            try:
                pyautogui.keyUp("alt", _pause=False)
            except Exception:
                pass
        self.alt_held = False

    def _update_alt_tab(self, left_landmarks, right_landmarks):
        # Left middle+thumb pinch holds Alt. A fresh right middle+thumb pinch
        # while Alt is held taps Tab once. Alt remains down until left release.
        left_active = (
            left_landmarks is not None
            and distance(left_landmarks[4], left_landmarks[12]) < PINCH_THRESHOLD
        )
        right_active = (
            right_landmarks is not None
            and distance(right_landmarks[4], right_landmarks[12]) < PINCH_THRESHOLD
        )

        if left_active and not self.alt_held:
            pyautogui.keyDown("alt", _pause=False)
            self.alt_held = True

        if self.alt_held and right_active and not self.right_alt_pinch_was_active:
            pyautogui.press("tab", _pause=False)

        if not left_active:
            self._release_alt()
        self.right_alt_pinch_was_active = right_active

    def _draw_overlay(self, frame, gesture):
        labels = {
            "open": "OPEN HAND  |  MOVE WITH WRIST POINT",
            "pinch": "PINCH  |  WRIST MOVES / DRAG",
            "scroll": "RIGHT HAND: TWO FINGERS  |  SCROLL",
            "volume": "RIGHT HAND: THREE FINGERS  |  VOLUME",
            "none": "SHOW A GESTURE",
        }
        cv2.rectangle(frame, (0, 0), (frame.shape[1], 42), (25, 25, 25), -1)
        cv2.putText(
            frame,
            labels.get(gesture, "SHOW A GESTURE"),
            (12, 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (80, 240, 120),
            2,
            cv2.LINE_AA,
        )

    def update_frame(self):
        if not self.running:
            return

        try:
            if self.cap is None or not self.cap.isOpened():
                self.root.after(UPDATE_INTERVAL_MS, self.update_frame)
                return

            ok, frame = self.cap.read()
            if not ok:
                self.status_var.set("Could not read camera frame")
                self.root.after(UPDATE_INTERVAL_MS, self.update_frame)
                return

            # Mirror the preview so hand movement feels natural.
            frame = cv2.flip(frame, 1)
            # Run hand detection on a smaller frame to reduce latency/stutter.
            original_h, original_w = frame.shape[:2]
            process_h = max(1, int(original_h * PROCESSING_WIDTH / original_w))
            small_frame = cv2.resize(
                frame, (PROCESSING_WIDTH, process_h),
                interpolation=cv2.INTER_AREA
            )
            rgb = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb)

            gesture = "none"
            now = time.time()

            right_landmarks = None
            left_landmarks = None

            if results.multi_hand_landmarks:
                for hand_index, hand in enumerate(results.multi_hand_landmarks):
                    label = "Right"
                    if results.multi_handedness and hand_index < len(results.multi_handedness):
                        label = results.multi_handedness[hand_index].classification[0].label

                    self.mp_draw.draw_landmarks(
                        frame, hand, self.mp_hands.HAND_CONNECTIONS
                    )
                    landmarks = hand.landmark

                    # Mark the wrist landmark (0), the only cursor-control point.
                    wrist_px = int(landmarks[0].x * frame.shape[1])
                    wrist_py = int(landmarks[0].y * frame.shape[0])
                    marker_color = (0, 0, 255) if label == "Right" else (255, 180, 0)
                    cv2.circle(frame, (wrist_px, wrist_py), 10, marker_color, -1)
                    cv2.circle(frame, (wrist_px, wrist_py), 15, (255, 255, 255), 2)

                    if label == "Right":
                        right_landmarks = landmarks
                    elif label == "Left":
                        left_landmarks = landmarks

            # Two-hand shortcut is evaluated independently of the right-hand
            # mouse gesture so the left hand never moves the pointer.
            self._update_alt_tab(left_landmarks, right_landmarks)

            if right_landmarks is not None:
                gesture = classify_gesture(right_landmarks)

                if gesture == "pinch":
                    self.scroll_anchor_y = None
                    self.volume_anchor_y = None
                    self._handle_pinch(right_landmarks, now)

                elif gesture == "open":
                    self._end_pinch()
                    self.scroll_anchor_y = None
                    self.volume_anchor_y = None
                    self._move_cursor_relative(
                        right_landmarks[0].x,
                        right_landmarks[0].y,
                        "open",
                    )

                elif gesture == "scroll":
                    self._end_pinch()
                    self.previous_hand_x = None
                    self.previous_hand_y = None
                    self.active_pointer_gesture = None
                    self.volume_anchor_y = None
                    self._handle_scroll(right_landmarks, now)

                elif gesture == "volume":
                    self._end_pinch()
                    self.previous_hand_x = None
                    self.previous_hand_y = None
                    self.active_pointer_gesture = None
                    self.scroll_anchor_y = None
                    self._handle_volume(right_landmarks, now)

                else:
                    self._end_pinch()
                    self.scroll_anchor_y = None
                    self.volume_anchor_y = None
                    self.previous_hand_x = None
                    self.previous_hand_y = None
                    self.active_pointer_gesture = None
            else:
                self._end_pinch()
                self.scroll_anchor_y = None
                self.scroll_last_time = None
                self.scroll_accumulator = 0.0
                self.volume_anchor_y = None
                self.volume_last_time = None
                self.volume_accumulator = 0.0
                self.cursor_x = None
                self.cursor_y = None
                self.previous_hand_x = None
                self.previous_hand_y = None
                self.active_pointer_gesture = None

            self._draw_overlay(frame, gesture)
            self.gesture_var.set(f"Gesture: {gesture.upper()}")

            # Fit preview into the available area while preserving aspect ratio.
            h, w = frame.shape[:2]
            scale = min(PREVIEW_WIDTH / w, PREVIEW_HEIGHT / h)
            display = cv2.resize(
                frame, (int(w * scale), int(h * scale))
            )
            display = cv2.cvtColor(display, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(display)
            self.photo = ImageTk.PhotoImage(image=image)
            self.preview.configure(image=self.photo, text="")

        except pyautogui.FailSafeException:
            self.status_var.set("PyAutoGUI safety stop triggered")
            self.close()
            return
        except Exception as exc:
            self.status_var.set(f"Error: {exc}")

        self.root.after(UPDATE_INTERVAL_MS, self.update_frame)

    def close(self):
        if not self.running:
            return
        self.running = False

        try:
            self._reset_gestures()
        except Exception:
            pass
        self._release_alt()

        self._release_camera()
        if self.hands is not None:
            self.hands.close()
        self.root.destroy()


def main():
    root = tk.Tk()
    try:
        FingerMouseApp(root)
    except Exception as exc:
        messagebox.showerror("Finger Mouse", str(exc))
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
