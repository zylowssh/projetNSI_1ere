@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYGAME_HIDE_SUPPORT_PROMPT=1"
set "GAME_PYTHON=runtime\python.exe"
if not exist "%GAME_PYTHON%" set "GAME_PYTHON=python"
set "START_LEVEL="
if /i "%~1"=="--jardin" set "START_LEVEL=--jardin"
"%GAME_PYTHON%" -B "src\main.py" %START_LEVEL% > "game.log" 2>&1
if not errorlevel 1 exit /b 0
echo.
echo Impossible de lancer Echoes of the Hollow.
echo Journal de demarrage - "%~dp0game.log"
pause
exit /b 1
