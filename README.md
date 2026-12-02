# Finger Mouse

Control your computer's mouse with hand gestures using a webcam.

Finger Mouse uses **only the wrist landmark (MediaPipe hand landmark 0)** to control cursor movement. The thumb and index finger are used for pinch detection, not for positioning the cursor.

## Features

- **Move cursor:** Raise your open hand and move your wrist. Cursor movement is relative, like a trackpad; moving your wrist to a corner of the camera image does not make the cursor jump to that screen corner.
- **Left click / drag:** Pinch your thumb and index finger together. The left mouse button is held while the pinch is active, so you can drag by moving your wrist.
- **Right click:** Keep the pinch held for 1.5 seconds. The app releases the left button and performs one right click.
- **Scroll:** Raise your index and middle fingers while keeping your ring and pinky fingers down. Move your hand vertically to scroll. The cursor stays still in this mode.
- **Camera settings:** Choose an available camera and select its resolution in the settings window.
- **Live preview:** The webcam preview shows the detected hand. The red marker highlights landmark 0, the wrist point used for cursor movement.

## Requirements

- Windows 10 or Windows 11
- Python 3.10–3.12 (64-bit recommended)
- A webcam
- The Python packages listed in [`requirements.txt`](requirements.txt)

`tkinter` is used for the settings window and is normally included with the standard Windows Python installer.

## Installation

Open PowerShell in the project folder.

1. Create a virtual environment:

   ```powershell
   py -3.11 -m venv env
   ```

2. Activate it:

   ```powershell
   .\env\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, you can use Command Prompt instead:

   ```bat
   env\Scripts\activate.bat
   ```

3. Upgrade pip and install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

## Run

Place `hand_mouse_wrist_point.py` in the project folder, then run:

```powershell
python hand_mouse_wrist_point.py
```

The settings window will open and attempt to find your webcam.

## Gesture reference

| Gesture | Action |
|---|---|
| Open hand (four fingers raised) | Move cursor using the wrist point |
| Thumb + index finger pinch | Hold left mouse button |
| Hold pinch for 1.5 seconds | Perform one right click |
| Index + middle fingers raised (ring and pinky down) | Scroll vertically |
| No recognized gesture | No mouse action |

## Configuration

You can adjust the constants near the top of `hand_mouse.py`:

| Setting | Purpose |
|---|---|
| `RIGHT_CLICK_HOLD` | Seconds the pinch must be held before a right click |
| `RELATIVE_CURSOR_SPEED` | Cursor movement sensitivity |
| `CURSOR_SMOOTHING` | Cursor smoothing; lower values respond more quickly |
| `CURSOR_DEAD_ZONE` | Filters tiny wrist movements to reduce jitter |
| `SCROLL_SENSITIVITY` | Scroll speed |
| `PINCH_THRESHOLD` | Distance threshold used to detect a pinch |
| `PROCESSING_WIDTH` | Width used for hand-detection processing; lower values can reduce CPU load |

After changing a setting, close and restart the application.

## Safety

- Move your hand away from the camera or close the application if gesture detection behaves unexpectedly.
- PyAutoGUI's fail-safe is enabled. Moving the mouse to the top-left corner of the screen triggers its safety stop.
- Do not use this application where accidental mouse input could cause harm or loss of work.

## Troubleshooting

**The camera is not detected**
- Check that the webcam is connected and not being used exclusively by another application.
- Use **Refresh cameras** in the app.
- Try another camera index if multiple cameras are connected.

**MediaPipe reports that `mp.solutions` is unavailable**
- Use the pinned version in `requirements.txt` and reinstall dependencies:

  ```powershell
  pip uninstall mediapipe -y
  pip install -r requirements.txt
  ```

**The cursor feels too slow or too fast**
- Adjust `RELATIVE_CURSOR_SPEED` in `hand_mouse.py`.

**The cursor jitters**
- Increase `CURSOR_DEAD_ZONE` slightly or adjust `CURSOR_SMOOTHING`.

## Dependencies

See [`requirements.txt`](requirements.txt).

## License

Choose and add a license before publishing this project if you want others to have explicit permission to reuse, modify, and distribute it.
