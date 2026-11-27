@echo off
rem Baut das Frontend (..\NotesFrontend), kopiert es nach static\notes und startet das Backend.
rem Danach: http://localhost:8080/  (Beenden mit Strg+C)
rem Voraussetzungen: Node.js/npm, Maven, Java im PATH
setlocal

set "BACKEND_DIR=%~dp0"
set "FRONTEND_DIR=%~dp0..\NotesFrontend"
set "STATIC_NOTES=%~dp0src\main\resources\static\notes"

echo === Frontend bauen und nach static\notes kopieren ===
cd /d "%FRONTEND_DIR%" || goto :error
call npm install --no-audit --no-fund || goto :error
call npm run build || goto :error
rem Nur static\notes leeren, Minesweeper-Dateien in static\ bleiben unangetastet
if exist "%STATIC_NOTES%" rmdir /s /q "%STATIC_NOTES%" || goto :error
xcopy "%FRONTEND_DIR%\dist" "%STATIC_NOTES%" /e /i /q /y >nul || goto :error

echo === Backend starten: http://localhost:8080/ ===
cd /d "%BACKEND_DIR%" || goto :error
call mvn spring-boot:run || goto :error
exit /b 0

:error
echo.
echo FEHLER, siehe Ausgabe oben.
pause
exit /b 1
