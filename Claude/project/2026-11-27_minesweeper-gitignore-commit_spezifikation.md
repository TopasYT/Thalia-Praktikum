# Spezifikation: Minesweeper in die Notizen, `.gitignore` aufräumen, alles committen

Datum: 2026-11-27

## 1. Minesweeper in die Notizen verschieben

**Ist:** `SpringbootServer/src/main/resources/static/minesweeper.{html,css,js}`, spielbar unter
`http://localhost:8080/minesweeper.html`.

**Soll:** Die drei Dateien liegen in `SpringbootServer/notes/Minesweeper/` (per `git mv`, damit
die Historie erhalten bleibt) und erscheinen damit in der Notizen-App als Ordner „Minesweeper“.

**Wichtige Folge:** Über die neue Iframe-Vorschau ist das Spiel dort **nicht spielbar**:

- Das Iframe hat `sandbox` ohne Skripte, das Backend schickt eine `sandbox`-CSP.
- `minesweeper.css`/`.js` werden über `/api/notes/Minesweeper/...` als Download
  (`application/octet-stream` + `nosniff`) ausgeliefert, der Browser lädt sie so nicht als
  Stylesheet/Skript.
- Die Vorschau von `minesweeper.html` zeigt also nur das statische Grundgerüst (Überschrift,
  Button), `.js` und `.css` als Quelltext.

Spielbar machen ginge nur mit mehreren Lockerungen (Skripte im Iframe, eigene CSP für HTML,
richtige Dateitypen für nachgeladene Dateien, `Cross-Origin-Resource-Policy` für den
abgeschotteten Origin). Das wäre ein eigenes Thema mit Sicherheitsabwägung.

**Weitere Änderungen dazu:**

- Link `← zurück zu den Notizen` (`href="/"`) in `minesweeper.html` bleibt, ist im Iframe
  aber ohne Funktion (keine Navigation in der Sandbox).
- Kommentare/Doku, die Minesweeper unter `static/` erwähnen, anpassen: `WebConfig.java`,
  `SecurityHeadersFilter.java`, `README.md`, `NotesFrontend/README.md`, Skripte
  `build`/`start` (Kommentar „Minesweeper bleibt unangetastet“).

## 2. `.gitignore` und Dateien, die nicht ins Repo gehören

Ergänzen in `.gitignore` (Repo-Root):

| Eintrag                       | Grund                                                              |
| ----------------------------- | ------------------------------------------------------------------ |
| `.claude/`, `.mcp.json`       | Lokale Claude-Code-Konfiguration, ggf. mit Zugangsdaten           |
| `SpringbootServer/builds/`    | Gebautes JAR (19 MB), lässt sich jederzeit mit `build.sh` erzeugen |
| `*.log`, `.idea/`, `.vscode/`, `.DS_Store`, `Thumbs.db` | Übliche lokale Dateien von IDE/OS          |

Aus dem Repo nehmen (`git rm --cached`, Dateien bleiben lokal liegen):

- `SpringbootServer/builds/demo-server-1.0.0.jar` (19 MB)
- `SpringbootServer/target/classes/.../DemoApplication.class`, `HelloController.class`
  (alter Build-Output, `target/` ist schon ignoriert, die beiden wurden früher committet)

Hinweis: Aus der **Historie** verschwinden die Dateien damit nicht, nur aus dem aktuellen Stand.

## 3. Testdateien

`SpringbootServer/notes/iframe-test.{html,js,css}` vor dem Commit löschen. Als Beispiel für
die Iframe-Vorschau dient künftig der Minesweeper-Ordner.

## 4. Commit

Lokal auf `main` (wie die bisherigen Commits, lineare Historie). **Kein Push.**
Ein Commit mit sprechender Nachricht, z. B.:

```
Notizen-App: Iframe-Vorschau, Sicherheits-Header, grüner Akzent, shx entfernt

- HTML/JS/CSS werden in einem abgeschotteten Iframe angezeigt
- SecurityHeadersFilter setzt Sicherheits-Header für alle Antworten
- Grüne Akzentfarbe statt Horizon-Blau (accent.css)
- shx entfernt, Kopierschritt direkt in start/build (.sh/.bat)
- Minesweeper liegt jetzt in notes/Minesweeper/
- .gitignore ergänzt, Build-Artefakte (JAR, .class) aus dem Repo genommen
- Spezifikationen und Ablaufpläne vom 2026-11-27
```

Alternative: mehrere Commits je Thema (sauberere Historie, etwas mehr Aufwand, weil die
READMEs Änderungen aus mehreren Themen enthalten).

## Offene Fragen

1. Minesweeper verschieben, obwohl es dann **nicht mehr spielbar** ist? Oder soll es spielbar
   bleiben (dann am alten Ort lassen, oder spielbar machen als eigenes Thema)?
2. `builds/demo-server-1.0.0.jar` aus dem Repo nehmen?
3. Ein Commit auf `main` oder mehrere / eigener Branch?
