# Spotify Live Lyrics Wallpaper

A minimalist live-lyrics wallpaper for **Wallpaper Engine** (or any modern browser). It syncs with Spotify on Windows, shows HD album artwork with a blurred background, and highlights synced lyrics in real time without needing a Spotify API key.
![Preview](LiveLyrics.gif)

## Features
- **No Spotify API key required** | reads playback state directly from Windows Media Controls (SMTC) via a small local Python bridge (`ws://127.0.0.1:8765`).
- **HD album artwork** | fetches 1000×1000 px covers from the iTunes Search API (with a cropped Windows thumbnail fallback that removes the Spotify logo and black bars).
- **Synced lyrics** | powered by [LRCLIB](https://lrclib.net/).
- **Smart layout** | smoothly centers the album cover when no synced lyrics are found, and dims/shrinks the cover immediately when paused.

## Requirements
- Windows 10 or 11
- [Python 3.10+](https://www.python.org/downloads/) (**important:** check *"Add Python to PATH"* during installation)
- [Wallpaper Engine](https://store.steampowered.com/app/431960/Wallpaper_Engine/) (optional—you can also open `index.html` in Edge/Chrome)

## Quick Start (Easy Setup)
1. Click the green **`Code`** button above → **`Download ZIP`**, then extract the folder somewhere permanent (e.g. `Documents\spotify-live-lyrics-wallpaper`).
2. Double-click **`setup.bat`**.  
   It will install the dependencies, add the bridge to Windows Startup (running silently without a console window), and start it right away.
3. Open **Wallpaper Engine** → click **Open Wallpaper** → **Open from File** → select **`index.html`**.
4. Play a song on Spotify.

## Manual Setup (Alternative)
If you prefer not to run `setup.bat`:
1. Open a terminal (PowerShell) inside the extracted folder.
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   
## Auto-start on boot
`setup.bat` handles this for you. If you set it up manually:
1. Press `Win + R`, type `shell:startup`, and hit Enter.
2. Create a shortcut pointing to:
   ```text
   pythonw.exe "C:\path\to\bridge.py"
   
## Change lyric timing (Offset)
If lyrics are slightly off, open index.html in Notepad and find const OFFSET = 0.1;:

Too late? Raise it (e.g. 0.4).

Too early? Lower it (e.g. -0.3).

Save and reload the wallpaper.
