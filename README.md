# BanzaiBuddy

A **100% harmless** 1999-era cursed meme parody of BonziBUDDY as a portable Windows desktop pet.

## Harmless Comedy Guarantee
- **Zero spyware, adware, telemetry, or network calls.**
- **Zero persistence, autostart, or Windows Registry edits.**
- **Zero file writes or system locks.**
- **Instant Quit in 3 places:**
  1. Right-click BanzaiBuddy -> **Quit BanzaiBuddy**
  2. System tray icon -> **Quit BanzaiBuddy**
  3. Press **Escape** or **Ctrl+Q** while focused

## Features
- **Frameless transparent desktop pet:** Always-on-top floating 1999-era purple gorilla you can click-and-drag anywhere on screen, with toggleable autonomous wandering & hopping.
- **5 cursed procedural expressions:** `stare`, `smug`, `vibrating_chaos`, `banana`, and `sunglasses`, complete with animated speaking mouth and independent googly/twitchy eyes.
- **Retro robotic Windows SAPI TTS:** Uses Windows built-in `SAPI.SpVoice` with configurable pitch/speed presets (*Classic Bonzi*, *Chipmunk*, *Demon*, *Slow Robot*) and a classic yellow Comic Sans speech bubble.
- **Right-click menu:**
  - Tell a cursed joke
  - Terrible life advice
  - Sing a bad song (with live pitch shifts)
  - Say custom text (with pitch, speed & expression controls)
  - Chaos level (*Chill* / *Unhinged* / *Full Cursed*)
  - Mute & Freeze wandering toggles
  - Quit BanzaiBuddy

## Running Locally (Windows)
```bash
pip install -r requirements.txt
python main.py
```

## Building Portable `BanzaiBuddy.exe`
GitHub Actions (`.github/workflows/build-windows.yml`) automatically runs unit tests and builds a single-file portable `BanzaiBuddy.exe` on `windows-latest`, uploaded as the **`BanzaiBuddy-Windows-x64`** workflow artifact.

To build locally on Windows:
```bash
pip install -r requirements.txt pyinstaller
python -c "from banzaibuddy.mascot import save_ico; save_ico('banzaibuddy.ico')"
pyinstaller --onefile --windowed --name BanzaiBuddy --icon banzaibuddy.ico --hidden-import pystray._win32 --hidden-import PIL._tkinter_finder main.py
```

## Running Tests
```bash
python -m unittest discover -s tests -v
```
