@echo off
rem Baut Frontend (..\NotesFrontend) und Backend zu einem ausfuehrbaren JAR: target\demo-server-1.0.0.jar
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

echo === Backend bauen ===
cd /d "%BACKEND_DIR%" || goto :error
call mvn clean package -DskipTests || goto :error

echo.
echo Fertig: %BACKEND_DIR%target\demo-server-1.0.0.jar
echo Starten mit: java -jar target\demo-server-1.0.0.jar
pause
exit /b 0

:error
echo.
echo FEHLER beim Bauen, siehe Ausgabe oben.
pause
exit /b 1
