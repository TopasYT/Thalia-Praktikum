# Spezifikation: Ordner in der Notizen-App anzeigen und öffnen

Datum: 2026-11-26
Status: umgesetzt am 2026-11-26 (Prüfung im Browser durch den Nutzer steht aus)

## Ziel

Liegen in `SpringbootServer/notes/` Unterordner (heute `Audios/` und `Images/`), zeigt die
Notizen-App sie in der Liste an. Ein Klick auf einen Ordner öffnet eine eigene Seite mit dessen
Inhalt. Das geht beliebig tief.

## Heutiger Stand

- **Backend:** `GET /api/notes` liefert nur die Dateinamen direkt im Ordner `notes`, Unterordner werden
  herausgefiltert (`Files::isRegularFile`). `GET /api/notes/{name}` liefert nur Dateien direkt im
  Ordner `notes`. Für Dateien in Unterordnern gibt es keinen Weg.
- **Frontend:** eine Seite (Route `Main`, Pattern `""`) mit einer flachen Tabelle.

Ohne Änderung am Backend geht es also nicht.

## Verhalten aus Sicht des Nutzers

1. **Ordner in der Liste**
   - Ordner stehen **oben**, darunter die Dateien. Beide Gruppen sind alphabetisch sortiert.
   - Ordner haben ein Ordner-Symbol, als Typ steht „Ordner“, und rechts ist ein Pfeil (`Navigation`).
   - Ordner haben keine Knöpfe für Vorschau oder Download.
2. **Ordner öffnen:** Ein Klick auf einen Ordner zeigt dessen Inhalt in derselben Ansicht. Die Adresse im Browser
   ändert sich, z. B. `…/notes/#/Audios` oder `…/notes/#/Images/2025`. Dadurch gilt:
   - Der **Zurück-Knopf des Browsers** führt zurück in den übergeordneten Ordner.
   - Ein Ordner lässt sich **als Lesezeichen speichern** oder per Link weitergeben.
   - Neu laden (F5) bleibt im aktuellen Ordner.
3. **Orientierung:** Über der Tabelle steht ein Pfad-Navigator (Breadcrumbs), z. B. `Notizen > Images > 2025`.
   Jeder Teil davon ist anklickbar.
4. **Dateien in Unterordnern:** Vorschau und Download funktionieren wie im Hauptordner.
5. **Suche und Typfilter** wirken nur auf den **aktuell geöffneten Ordner**. Ordner bleiben bei aktivem
   Typfilter sichtbar, damit man weiter navigieren kann. Die Suche gilt auch für Ordnernamen.
6. **Leerer Ordner:** Die Tabelle zeigt den bekannten Text „keine Einträge“.
7. **Ordner existiert nicht** (z. B. falscher Link): Es erscheint die Fehlermeldung „Ordner nicht gefunden“.
   Über die Breadcrumbs kommt man zurück zu „Notizen“.
8. **Versteckte Einträge**, deren Name mit `.` beginnt (z. B. `.DS_Store`, `.git`), werden nicht angezeigt.
   **Hinweis:** In `Audios/` liegt eine Datei namens `gitkeep` **ohne** Punkt. Sie wird deshalb angezeigt.
   Das ist bestehendes Verhalten und gehört nicht zu dieser Aufgabe.

## Schnittstelle (Backend), Änderung in `NotesController.java`

| Aufruf                                | Antwort                                                    |
| ------------------------------------- | ---------------------------------------------------------- |
| `GET /api/notes`                      | Inhalt des Ordners `notes`, **neues Format** (siehe unten) |
| `GET /api/notes?path=Images/2025`     | Inhalt des Unterordners `Images/2025`                      |
| `GET /api/notes/ABAP.md`              | Datei als Download (wie bisher)                            |
| `GET /api/notes/Images/2025/bild.png` | **neu:** Datei aus einem Unterordner als Download          |

Neues Antwortformat für die Liste:

```json
[
  { "name": "Audios", "folder": true },
  { "name": "ABAP.md", "folder": false }
]
```

Umsetzung:

- Die Liste bekommt einen optionalen Query-Parameter `path`. Ohne Angabe wird der Ordner `notes` selbst gelistet.
  Für das Antwortformat gibt es einen kleinen Java-`record` `NoteEntry(String name, boolean folder)`.
- Der Download nutzt statt `/{name}` das Muster `/{*path}`. Damit sind auch Pfade mit `/` möglich.
  `GET /api/notes` ohne weiteren Pfad trifft weiter die Liste, weil Spring die genauere Zuordnung bevorzugt.
- **Sicherheit (beide Aufrufe):** Der Pfad wird wie bisher aufgelöst und normalisiert. Liegt er nicht
  innerhalb von `notes`, kommt `404`. Pfade wie `../`, absolute Pfade usw. sind damit wirkungslos.
  Bei der Liste muss das Ziel ein Ordner sein, beim Download eine Datei, sonst kommt ebenfalls `404`.
- Der Dateiname im Download-Header ist nur der letzte Teil des Pfads, z. B. `bild.png` statt `Images/2025/bild.png`.

**Bruch der alten Schnittstelle:** `GET /api/notes` liefert danach Objekte statt einfacher Strings.
Der einzige Nutzer ist `NotesFrontend`, und es wird im selben Schritt angepasst. Minesweeper nutzt die API nicht.

## Frontend, betroffene Dateien in `NotesFrontend/webapp/`

| Datei                               | Änderung                                                                                                                                                                                            |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `manifest.json`                     | Route `Main` mit Pattern `:path*:`, damit ein optionaler Ordnerpfad in der URL steht. Weiter nur eine Route und ein View.                                                                           |
| `service/NotesService.ts`           | `getEntries(sPath)` statt `getNoteNames()`. `getDownloadUrl(sPath)` und `getNoteText(sPath)` nehmen den relativen Pfad. Jeder Pfadteil wird einzeln kodiert, weil `%2F` vom Server abgelehnt wird.  |
| `model/NoteType.ts`                 | Neue Felder `path` (relativer Pfad, z. B. `Images/a.png`) und `folder` (boolean).                                                                                                                   |
| `model/models.ts`                   | `toNote(...)` bekommt den Ordnerpfad und `folder`. Ordner haben keine Endung und keine Vorschau.                                                                                                    |
| `controller/Main.controller.ts`     | Pfad aus der Route lesen, Ordner laden, Breadcrumbs-Daten bauen, Klick auf Ordner → `navTo("Main", { "path*": … })`, Filterlogik (Ordner bleiben bei Typfilter sichtbar), Sortierung Ordner zuerst. |
| `controller/FormatterController.ts` | Symbol und Typ-Text für Ordner.                                                                                                                                                                     |
| `view/Main.view.xml`                | `sap.m.Breadcrumbs` unter dem Titel, Zeilentyp `Navigation` bei Ordnern, Knöpfe nur bei Dateien.                                                                                                    |
| `i18n/i18n.properties`              | Neue deutsche Texte: „Ordner“, „Notizen“ (Wurzel der Breadcrumbs), „Ordner nicht gefunden“.                                                                                                         |

Dazu wird `NotesFrontend/README.md` aktualisiert (Funktionen, API-Beschreibung).

## Nicht geändert

Minesweeper, `WebConfig.java`, `pom.xml`, die Skripte, Theme bzw. Dark Mode und der Ordner `notes`
selbst (keine Dateien anlegen oder löschen).

## Prüfung (Abnahme)

- `npm run check-all` läuft ohne Fehler, `mvn -o clean package` (Kompilieren) läuft ohne Fehler.
- Mit curl gegen den laufenden Server, gestartet wie mit `start.sh`:
  - `GET /api/notes` liefert die Ordner `Audios` und `Images` mit `"folder": true` sowie die Dateien.
  - `GET /api/notes?path=Audios` liefert den Inhalt von `Audios`.
  - `GET /api/notes/ABAP.md` gibt 200 zurück. Datei in einem Unterordner, z. B. `GET /api/notes/Audios/gitkeep`: 200.
  - `GET /api/notes?path=../` und `GET /api/notes?path=gibtsnicht` geben 404 zurück.
  - Ein Ordner als Download, z. B. `GET /api/notes/Audios`, gibt 404 zurück.
  - `/minesweeper.html` gibt 200 zurück.
- Im Browser (prüft der Nutzer):
  - Ordner erscheinen, lassen sich öffnen, und die Breadcrumbs stimmen.
  - Der Zurück-Knopf des Browsers funktioniert.
  - Vorschau und Download funktionieren in einem Unterordner.

## Offene Fragen

- Keine. Falls gewünscht, ist später möglich: Ordner als ZIP herunterladen und Unterordner in der Suche mit durchsuchen.
  Beides gehört **nicht** zu dieser Aufgabe.
