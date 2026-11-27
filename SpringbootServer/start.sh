#!/usr/bin/env bash
# Baut das Frontend (../NotesFrontend), kopiert es nach static/notes und startet das Backend.
# Danach: http://localhost:8080/  (Beenden mit Strg+C)
# Voraussetzungen: Node.js/npm, Maven, Java im PATH
set -euo pipefail

BACKEND_DIR="$(cd "$(dirname "$0")" && pwd)"
FRONTEND_DIR="$BACKEND_DIR/../NotesFrontend"
STATIC_NOTES="$BACKEND_DIR/src/main/resources/static/notes"

echo "=== Frontend bauen und nach static/notes kopieren ==="
cd "$FRONTEND_DIR"
npm install --no-audit --no-fund
npm run build
# Nur static/notes leeren, Minesweeper-Dateien in static/ bleiben unangetastet
rm -rf "$STATIC_NOTES"
mkdir -p "$STATIC_NOTES"
cp -r "$FRONTEND_DIR/dist/." "$STATIC_NOTES/"

echo "=== Backend starten: http://localhost:8080/ ==="
cd "$BACKEND_DIR"
mvn spring-boot:run
