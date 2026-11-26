# NotesFrontend – OpenUI5-Oberfläche der Notizen-App

Oberfläche der Notizen-Anwendung, gebaut mit **OpenUI5 1.154.0** und TypeScript.
Das Backend ist die Spring-Boot-Anwendung im Nachbarordner `../SpringbootServer`.

## Projektstruktur (Sibling-Layout)

```
Thalia-Praktikum/                       ← Repo-Root
├── SpringbootServer/                   ← Backend (Maven), bleibt eigenständig
│   └── src/main/resources/static/
│       ├── minesweeper.*               ← Minesweeper (unverändert)
│       └── notes/                      ← NUR Build-Output dieses Projekts (npm run build:deploy), nicht im Git
│
└── NotesFrontend/                      ← dieses Projekt, direkt neben dem Backend
    ├── webapp/                         ← Quellcode der App
    ├── package.json, ui5.yaml, ui5-build.yaml
    ├── node_modules/, dist/            ← nur lokal, nicht im Git
```

Das UI5-Projekt liegt **neben** dem Backend und nicht darin. Es gibt nur zwei
Verbindungen zum Backend:

1. Der Kopierschritt `npm run deploy` schreibt `dist/` nach
   `../SpringbootServer/src/main/resources/static/notes/`.
2. Der Dev-Server leitet `/api/**` an das laufende Backend weiter.

### Aufbau von `webapp/`

| Datei / Ordner                                    | Aufgabe                                                                           |
| ------------------------------------------------- | --------------------------------------------------------------------------------- |
| `index.html`                                      | Einstieg: wählt das Theme (hell/dunkel) **vor** dem UI5-Bootstrap und startet UI5 |
| `manifest.json`                                   | App-Beschreibung: Bibliotheken, Routing, i18n, Datenquelle `notesApi`             |
| `Component.ts`                                    | Startet die App: Models, Service-Schicht, Theme-Listener, Router                  |
| `service/NotesService.ts`                         | Zentrale Service-Schicht für die REST-API (`fetch`)                               |
| `util/ThemeHandler.ts`                            | Schaltet bei Änderung der System-Einstellung live zwischen den Themes um          |
| `controller/BaseController.ts`                    | Hilfsfunktionen für alle Controller (Models, i18n, Router, Dialoge)               |
| `controller/FormatterController.ts`               | Formatter (Dateityp, Icon, Anzahl)                                                |
| `controller/Main.controller.ts`                   | Logik der Hauptseite: Laden, Ordner-Navigation, Suche, Filter, Vorschau, Download |
| `view/Main.view.xml`                              | Hauptseite (`sap.f.DynamicPage` mit Tabelle)                                      |
| `view/fragment/dialog/PreviewDialog.fragment.xml` | Vorschau-Dialog für Text, Bilder und Audio                                        |
| `model/`                                          | Model-Fabrik (`models.ts`) und Typen                                              |
| `i18n/i18n.properties`                            | Alle Texte (Deutsch)                                                              |
| `css/style.css`                                   | Wenig eigenes CSS, nur mit Theming-Variablen (`var(--sap…)`), keine festen Farben |

## Funktionen

- Liste aller Dateien und Ordner im Notizen-Ordner. Ordner stehen oben.
- Ordner öffnen, beliebig tief. Der Ordner steht in der Adresse (z. B. `…/notes/#/Images/2025`), dadurch
  funktionieren der Zurück-Knopf des Browsers, Lesezeichen und F5.
- Pfad-Navigator (Breadcrumbs) über der Tabelle, z. B. `Notizen > Images > 2025`
- Suche im Namen und Filter nach Dateityp, jeweils im geöffneten Ordner. Ordner bleiben beim Typfilter sichtbar.
- Vorschau im Dialog:
  - Text (`.md`, `.abap`, `.txt`, …)
  - Bilder (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.bmp`, `.svg`), verkleinert auf die Dialoggröße
  - Audio (`.mp3`, `.wav`, `.ogg`, `.m4a`, `.aac`, `.flac`) mit dem Player des Browsers, ohne Autoplay,
    stoppt beim Schließen. Welche Formate abspielbar sind, hängt vom Browser ab.
- Download jeder Datei, auch aus Unterordnern
- Folgt automatisch dem Hell-/Dunkelmodus von Browser bzw. Betriebssystem, auch beim Umschalten zur Laufzeit
- Responsiv für Desktop und Mobilgeräte

Anlegen, Bearbeiten und Löschen gibt es nicht, weil die REST-API dafür keine Endpunkte bietet.

### REST-API des Backends (`NotesController.java`)

| Aufruf                                       | Antwort                                                                    |
| -------------------------------------------- | -------------------------------------------------------------------------- |
| `GET /api/notes`                             | Inhalt des Notizen-Ordners, z. B. `[{"name":"Audios","folder":true},…]`    |
| `GET /api/notes?path=Images/2025`            | Inhalt eines Unterordners                                                  |
| `GET /api/notes/ABAP.md`                     | Datei als Download                                                         |
| `GET /api/notes/Images/2025/bild.png`        | Datei aus einem Unterordner als Download                                   |
| `GET /api/notes/Images/bild.png?inline=true` | Datei zum Anzeigen (Vorschau): richtiger Dateityp, `inline` statt Download |

Ordner stehen in der Liste zuerst. Einträge, die mit `.` beginnen, werden ausgeblendet. Pfade außerhalb
des Notizen-Ordners (`../`, absolute Pfade) und nicht vorhandene Ordner bzw. Dateien ergeben `404`.
Bei `?inline=true` sendet das Backend zusätzlich `X-Content-Type-Options: nosniff` und eine
`Content-Security-Policy` mit `sandbox`. Dadurch laufen keine Skripte aus SVG- oder HTML-Dateien.

## Setup

Voraussetzung: Node.js und npm.

```bash
cd NotesFrontend
npm install
```

## Lokale Entwicklung (Dev-Server mit Backend-Proxy)

1. Backend starten (Port 8080):
   ```bash
   cd SpringbootServer
   mvn spring-boot:run
   ```
2. Dev-Server starten:
   ```bash
   cd NotesFrontend
   npm start
   ```
   Die App läuft auf http://localhost:8081 (oder dem Port, den `ui5 serve` anzeigt).
   Aufrufe von `/api/**` leitet `ui5-middleware-simpleproxy` an
   `http://localhost:8080/api` weiter. Der Browser sieht nur einen Origin, also gibt es
   keine CORS-Probleme. Das Backend-Ziel steht in `ui5.yaml`.

## Build und Deployment

**Am einfachsten:** die Skripte im Backend-Ordner nutzen. Sie bauen das Frontend, spielen
es ein und bauen bzw. starten danach das Backend:

| Linux / macOS                  | Windows                         | Ergebnis                             |
| ------------------------------ | ------------------------------- | ------------------------------------ |
| `../SpringbootServer/start.sh` | `..\SpringbootServer\start.bat` | App läuft auf http://localhost:8080/ |
| `../SpringbootServer/build.sh` | `..\SpringbootServer\build.bat` | `target/demo-server-1.0.0.jar`       |

Nur das Frontend bauen und einspielen:

```bash
npm run build:deploy
```

Das Skript führt nacheinander aus:

1. `npm run build`: `ui5 build --all` erzeugt `dist/` mit App und OpenUI5-Laufzeit.
2. `npm run deploy`: leert **nur** `../SpringbootServer/src/main/resources/static/notes/`
   und kopiert `dist/*` hinein. Dafür wird `shx` verwendet, das unter Windows, macOS und
   Linux gleich funktioniert. Minesweeper-Dateien werden weder gelöscht noch überschrieben.

Danach das Backend neu bauen bzw. starten. Die App ist erreichbar unter:

- http://localhost:8080/ (leitet auf `/notes/` weiter)
- http://localhost:8080/notes/
- Minesweeper weiterhin unter http://localhost:8080/minesweeper.html

**Warum Skripte statt Maven-Integration?** Shell- und BAT-Skripte sind einfach zu lesen
und brauchen keine zusätzlichen Maven-Plugins. Die `pom.xml` bleibt unverändert. Node.js
wird für das Frontend ohnehin gebraucht.

**Der Build-Output ist nicht im Git.** `static/notes/` steht in der `.gitignore` im
Repo-Root. Wer das Backend direkt mit `mvn` startet, ohne vorher `start`/`build` oder
`npm run build:deploy` auszuführen, bekommt unter `/notes/` einen 404.

**Größe:** `dist/` ist etwa 190 MB groß, mit über 10.000 Dateien. Das kommt daher,
dass die komplette OpenUI5-Laufzeit samt beiden Themes mitgeliefert wird. Dadurch läuft
die App ohne Internetzugang.

### Prüfungen

```bash
npm run check-all   # ESLint, Prettier und TypeScript
```

## Hell-/Dunkelmodus

- **Beim Start** liest ein kleines Skript in `index.html` vor dem UI5-Bootstrap
  `matchMedia("(prefers-color-scheme: dark)")` aus und setzt `window["sap-ui-config"].theme`
  auf `sap_horizon` oder `sap_horizon_dark`. So lädt UI5 sofort das richtige Theme. Ein
  `<meta name="color-scheme">` und der Hintergrund `Canvas` verhindern zusätzlich ein
  helles Aufblitzen vor dem Laden des Themes.
- **Zur Laufzeit** reagiert `util/ThemeHandler.ts` auf das `change`-Event der Media-Query
  und schaltet mit `Theming.setTheme(...)` um, ohne Neuladen der Seite.

## Abweichungen von der Vorlage `ui5_example`

| Abweichung                                                                                                                    | Grund                                                                                                                                            |
| ----------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| **OpenUI5** statt SAPUI5, Version 1.154.0, Themes `sap_horizon`/`sap_horizon_dark` statt `sap_fiori_3`                        | Vorgabe der Aufgabe (OpenUI5, Hell-/Dunkelmodus über Horizon)                                                                                    |
| Kein `thalia.session`/`thalia.utility`, kein `sap.ushell`, kein Launchpad-Sandbox, kein `PlantVM`, keine Cross-App-Navigation | Die App läuft nicht im SAP-System/Launchpad, sondern in Spring Boot                                                                              |
| Proxy `ui5-middleware-simpleproxy` statt `ui5-middleware-route-proxy`                                                         | Das Backend braucht keine SAP-Anmeldung. `route-proxy` setzt einen `auth`-Block voraus.                                                          |
| Theme-Skript in `index.html` und `util/ThemeHandler.ts`                                                                       | Automatischer Hell-/Dunkelmodus ohne Aufblitzen                                                                                                  |
| Auslieferung unter `/notes/` und `WebConfig.java` im Backend                                                                  | Keine Kollision mit Minesweeper und keine gemeinsame `index.html` in `static/`. Spring liefert `index.html` nur im Wurzelordner automatisch aus. |
| Skripte `deploy` und `build:deploy` (mit `shx`)                                                                               | Kopierschritt ins Backend, plattformunabhängig                                                                                                   |
| Service-Schicht `service/NotesService.ts`                                                                                     | Kapselt die REST-API an einer Stelle                                                                                                             |
| `BaseController` gekürzt (nur Dialoge, keine Popover und keine Launchpad-Navigation) und ohne eigenes `byId`                  | Nicht benötigt. Das `byId` der Vorlage ruft sich selbst auf (Endlosschleife).                                                                    |
| Lint ohne `ui5plugin-linter` und `eslint-plugin-feryrardacon-ui5`, dafür `check-ts`                                           | Beide sind auf SAPUI5 ausgerichtet. Der TypeScript-Check ersetzt die Typprüfung.                                                                 |
| Keine QUnit-/OPA-Tests                                                                                                        | Für den Praktikumsumfang erstmal weggelassen                                                                                                     |
| Nur Deutsch in `i18n.properties`                                                                                              | Übersetzungen werden vorerst nicht benötigt                                                                                                      |
