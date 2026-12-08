# GTA V Pixel Aim Assist

A Windows Python experiment for **offline GTA V Story Mode only**. While the activation key is held, it samples a small square at the center of the primary display, finds warm-colored pixels, and applies bounded relative mouse movement toward their weighted center. Matching colors can come from the HUD or scenery as well as a target.

## Requirements

- Windows and 64-bit Python 3.10 or newer.
- A GTA V installation for offline Story Mode.
- A window on the primary monitor, centered on the display. Borderless windowed mode is a good starting point for desktop capture.

## Install and run

1. Use **Code → Download ZIP** and unzip it, or clone the repository and open the project directory in PowerShell.
2. Create a local virtual environment and install the dependencies:

   ```powershell
   py -3 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Open offline **Story Mode** on the primary monitor. From PowerShell, start the script:

   ```powershell
   .\.venv\Scripts\python.exe main_fast.py
   ```

4. Return focus to the game and use the controls below. Press **End** before switching to another app or mode.

| Key | Action |
| --- | --- |
| Hold **Left Alt** | Activate color tracking and relative mouse movement while held. |
| **Right Alt** | Toggle pause or resume. An audible tone indicates the change. |
| **End** | Exit and restore the process timer setting. |

## How it works

- `mss` captures a 70×70 pixel region centered on the primary display while tracking is active.
- NumPy filters pixels by their RGB values and computes a weighted mean offset. Pixels near the center have greater weight.
- Windows mouse input applies a proportional correction with a per-axis step limit, a dead zone, and a brief pause after movement.
- Screen pixels and key states are the only inputs. The script does not read or modify game memory, inject code, send network requests, or fire automatically.

## Troubleshooting

- **No movement:** Confirm Story Mode is on the primary display, try borderless windowed mode, and check the console for the paused state.
- **Tracking the HUD or bright scenery:** Color thresholding can select other warm-colored objects. Release **Left Alt** or pause with **Right Alt**.
- **Key conflict:** The virtual-key settings are at the top of `main_fast.py`. Left Alt may overlap an existing binding.
- **Installation errors:** Confirm that `py -3 --version` reports Python 3 and run pip using the virtual environment’s executable shown above.

## Scope and responsibility

Use this project only in offline GTA V Story Mode. GTA Online and multiplayer use are outside its intended scope. Anyone who uses it online does so independently and accepts responsibility for their use and any resulting account or platform consequences. This independent project is unaffiliated with Rockstar Games.

The [MIT License](LICENSE) applies to the source code. GTA V and Rockstar Games are referenced for context.
