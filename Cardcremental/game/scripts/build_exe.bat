@echo off
setlocal
cd /d "%~dp0"

rem PyInstaller ueber python -m aufrufen, dann muss es nicht im PATH sein
python -m PyInstaller --version >nul 2>&1
if errorlevel 1 (
    echo PyInstaller nicht gefunden, wird installiert ...
    python -m pip install --upgrade pyinstaller
    if errorlevel 1 goto :fehler
)

rem Pillow wird fuer den Wirbel beim Tree-Wechsel gebraucht und landet mit in der exe.
rem Ohne Pillow wuerde die exe still auf den alten Flash zurueckfallen - daher hier pruefen.
python -c "import PIL" >nul 2>&1
if errorlevel 1 (
    echo Pillow nicht gefunden, wird installiert ...
    python -m pip install --upgrade pillow
    if errorlevel 1 goto :fehler
)
python -c "from PIL import ImageTk" >nul 2>&1
if errorlevel 1 (
    echo FEHLER: Pillow ist installiert, aber ImageTk laesst sich nicht laden.
    goto :fehler
)

python -m PyInstaller --noconfirm --clean --onefile --windowed --name CardCremental ^
  --icon "..\files\icon.ico" ^
  --add-data "..\files;files" ^
  card_cremental.py
if errorlevel 1 goto :fehler

echo.
echo Fertig: %~dp0dist\CardCremental.exe
pause
exit /b 0

:fehler
echo.
echo FEHLER beim Bauen - siehe Meldungen oben.
pause
exit /b 1
