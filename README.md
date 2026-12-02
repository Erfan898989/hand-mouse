# Hand Mouse

Gesture-controlled mouse for Windows — move the cursor with your hand, click with gestures. Built with Python, MediaPipe, OpenCV and PyAutoGUI.

## Gestures

- **Open hand:** move the cursor (tracked with the wrist landmark)
- **Thumb + index pinch:** hold the left mouse button and drag
- **Hold the pinch ~1.5s:** right click
- **Index + middle fingers up:** scroll like a trackpad (cursor stays put)
- **No hand / unrecognized pose:** no mouse action

A small settings panel lets you change the camera, resolution, smoothing and more.

## Setup

- Windows 11, Python 3.10+
- Camera: Samsung Galaxy S26 Ultra connected to the laptop via Microsoft Phone Link (Link to Windows), mounted vertically above the hand — or any webcam
- Install dependencies:

```bash
pip install mediapipe opencv-python pyautogui pillow
```

-put camera a bit far an then: ##Run
## Run

```bash
python hand_mouse_wrist_point.py
```

Press Q or Esc to quit. PyAutoGUI failsafe is on: moving the mouse to a screen corner stops the program.

## Versions

Only the latest version is kept in this repo — each new version replaces the previous one.
