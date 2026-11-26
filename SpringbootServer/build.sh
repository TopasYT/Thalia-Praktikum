#!/usr/bin/env bash
# Baut Frontend (../NotesFrontend) und Backend zu einem ausführbaren JAR: target/demo-server-1.0.0.jar
# Voraussetzungen: Node.js/npm, Maven, Java im PATH
set -euo pipefail

BACKEND_DIR="$(cd "$(dirname "$0")" && pwd)"
FRONTEND_DIR="$BACKEND_DIR/../NotesFrontend"

echo "=== Frontend bauen und nach static/notes kopieren ==="
cd "$FRONTEND_DIR"
npm install --no-audit --no-fund
npm run build:deploy

echo "=== Backend bauen ==="
cd "$BACKEND_DIR"
mvn clean package -DskipTests

echo
echo "Fertig: $BACKEND_DIR/target/demo-server-1.0.0.jar"
echo "Starten mit: java -jar target/demo-server-1.0.0.jar"
