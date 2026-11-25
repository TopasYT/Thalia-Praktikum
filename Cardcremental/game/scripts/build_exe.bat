@echo off
cd /d "%~dp0"
pyinstaller --onefile --windowed --name CardCremental ^
  --icon=..\files\icon.ico ^
  --add-data "..\files;files" ^
  card_cremental.py
echo.
echo Fertig: scripts\dist\CardCremental.exe
pause
