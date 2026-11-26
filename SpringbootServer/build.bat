@echo off
rem Baut Frontend (..\NotesFrontend) und Backend zu einem ausfuehrbaren JAR: target\demo-server-1.0.0.jar
rem Voraussetzungen: Node.js/npm, Maven, Java im PATH
setlocal

set "BACKEND_DIR=%~dp0"
set "FRONTEND_DIR=%~dp0..\NotesFrontend"

echo === Frontend bauen und nach static\notes kopieren ===
cd /d "%FRONTEND_DIR%" || goto :error
call npm install --no-audit --no-fund || goto :error
call npm run build:deploy || goto :error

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
