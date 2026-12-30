@echo off
title Spotify Live Lyrics Wallpaper - Setup
echo Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH.
    echo Please install Python 3.10+ from https://www.python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b
)

echo.
echo Installing required packages...
pip install -r "%~dp0requirements.txt"

echo.
echo Creating silent autostart shortcut...
set "SCRIPT_PATH=%~dp0bridge.py"
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\SpotifyLyricsBridge.lnk"

powershell -NoProfile -Command ^
  "$ws = New-Object -ComObject WScript.Shell; " ^
  "$s = $ws.CreateShortcut('%STARTUP%'); " ^
  "$s.TargetPath = 'pythonw.exe'; " ^
  "$s.Arguments = '\"%SCRIPT_PATH%\"'; " ^
  "$s.WorkingDirectory = '%~dp0'; " ^
  "$s.Save()"

echo.
echo Starting bridge in the background...
start "" pythonw.exe "%SCRIPT_PATH%"

echo.
echo Done! Open index.html in Wallpaper Engine or your browser.
pause