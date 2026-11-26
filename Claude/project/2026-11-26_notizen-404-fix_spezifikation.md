# Spezifikation: Fehler „Die Notizen konnten nicht geladen werden (HTTP 404)“ beheben

Datum: 2026-11-26
Status: umgesetzt am 2026-11-26 (Prüfung im Browser durch den Nutzer steht aus)

## Problem

Die Notizen-App zeigt beim Start „Die Notizen konnten nicht geladen werden (HTTP 404)“.
Die Liste der Notizen bleibt leer.

## Ursache (geprüft)

Das Frontend ruft die Liste unter **`/api/notes/`** auf, also **mit** einem Schrägstrich am Ende.
Das Backend kennt aber nur **`/api/notes`**, ohne Schrägstrich.

Test gegen das gebaute JAR:

| Aufruf               | Ergebnis |
| -------------------- | -------- |
| `/api/notes`         | 200      |
| `/api/notes/`        | **404**  |
| `/api/notes/ABAP.md` | 200      |

Seit Spring Framework 6 gelten `/x` und `/x/` nicht mehr als dieselbe Adresse. Spring Boot 4.1
verhält sich genauso.

Woher der Schrägstrich kommt:

- In `NotesFrontend/webapp/manifest.json` steht als Adresse `"uri": "../api/notes/"`.
- `NotesFrontend/webapp/service/NotesService.ts` nutzt diese Adresse für die Liste
  (`fetch(this._sBaseUrl)`) und hängt für einzelne Dateien den Dateinamen an.

Der Fehler stammt aus dem Umbau auf OpenUI5. Bei der Prüfung mit curl wurde nur `/api/notes`
ohne Schrägstrich aufgerufen. Deshalb ist er nicht aufgefallen.

## Ziel

- Die Liste wird über `/api/notes` geladen (ohne Schrägstrich) und gibt 200 zurück.
- Vorschau und Download laufen weiter über `/api/notes/{name}`.
- Das funktioniert auf dem Spring-Boot-Server (Port 8080) und auf dem Dev-Server (`npm start`, Proxy).

## Lösung (Empfehlung: nur das Frontend ändern)

**Betroffene Dateien:**

1. `NotesFrontend/webapp/manifest.json`
   - `dataSources.notesApi.uri` von `"../api/notes/"` auf `"../api/notes"` ändern.
2. `NotesFrontend/webapp/service/NotesService.ts`
   - Die Basis-URL **ohne** Schrägstrich am Ende speichern. Ein vorhandener Schrägstrich wird entfernt.
   - Die Liste wird von der Basis-URL geladen: `GET {base}`.
   - Datei-URLs werden so gebildet: `{base}/{name}`.
   - Die Kommentare an den Methoden werden entsprechend angepasst.

Danach wird neu gebaut (`npm run build:deploy` bzw. `start.sh`/`build.sh`) und geprüft.

**Nicht geändert:** das Backend (`NotesController.java`), Minesweeper und die Skripte.

### Verworfene Alternative

Das Backend könnte beide Adressen annehmen, mit `@GetMapping({"", "/"})` in `NotesController`.
Diese Lösung ist verworfen, weil der Fehler im Frontend liegt und das Backend unverändert bleiben soll.

## Prüfung (Abnahme)

- `npm run check-all` läuft ohne Fehler (ESLint, Prettier, TypeScript).
- Gebautes JAR starten und mit curl prüfen:
  - `/api/notes` gibt 200 zurück und liefert die Liste.
  - In der ausgelieferten `notes/manifest.json` steht `../api/notes` ohne Schrägstrich am Ende.
- Im Browser (prüft der Nutzer): Die Liste erscheint, Vorschau und Download funktionieren.

## Offene Fragen

- Keine.
