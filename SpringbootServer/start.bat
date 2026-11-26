@echo off
rem Baut das Frontend (..\NotesFrontend), kopiert es nach static\notes und startet das Backend.
rem Danach: http://localhost:8080/  (Beenden mit Strg+C)
rem Voraussetzungen: Node.js/npm, Maven, Java im PATH
setlocal

set "BACKEND_DIR=%~dp0"
set "FRONTEND_DIR=%~dp0..\NotesFrontend"

echo === Frontend bauen und nach static\notes kopieren ===
cd /d "%FRONTEND_DIR%" || goto :error
call npm install --no-audit --no-fund || goto :error
call npm run build:deploy || goto :error

echo === Backend starten: http://localhost:8080/ ===
cd /d "%BACKEND_DIR%" || goto :error
call mvn spring-boot:run || goto :error
exit /b 0

:error
echo.
echo FEHLER, siehe Ausgabe oben.
pause
exit /b 1
