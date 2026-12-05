# HandRecognitionColor

Real-time hand tracking and gesture-based RGB/hardware control system built with OpenCV and MediaPipe.

## Features
- **Modular Computer Vision Pipeline:** Separates landmark detection/geometry (`HandDetector.py`) from state machine and UI/hardware output (`main.py`).
- **Gesture Mapping (0–5 fingers):** Maps finger counts to discrete color states and serial byte commands (`b"0\n"` – `b"5\n"`).
- **Frame Debouncing:** Requires consecutive frame confirmation (`REQUIRED_FRAMES`) to eliminate signal flickering during transitions.
- **Hardware-Ready Architecture:** Includes a virtual lamp preview window and a pre-wired integration point for `pyserial` (UART) and external analog capture cards (EasyCAP).

## Gesture Map
| Fingers | State / Color | Serial Command |
| :--- | :--- | :--- |
| `0` (Fist) | OFF / Red | `0\n` |
| `1` | Blue | `1\n` |
| `2` | Green | `2\n` |
| `3` | Yellow | `3\n` |
| `4` | Purple | `4\n` |
| `5` (Open Palm) | White (Full) | `5\n` |

## Setup & Run
```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows Git Bash
pip install -r requirements.txt
python main.py
