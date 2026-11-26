# Ablaufplan: Ordner in der Notizen-App anzeigen und öffnen

Datum: 2026-11-26
Gehört zu: `2026-11-26_notizen-ordner_spezifikation.md`
Status: umgesetzt am 2026-11-26 (Prüfung im Browser durch den Nutzer steht aus)

Pfade relativ zu `Thalia-Praktikum/`.

---

## Teil A: Backend

### Schritt A1: `SpringbootServer/src/main/java/com/example/demo/NotesController.java` umbauen

1. **Antworttyp:** In der Klasse einen `record` anlegen:
   ```java
   // Ein Eintrag in der Liste: Datei oder Ordner
   public record NoteEntry(String name, boolean folder) {}
   ```
2. **Hilfsmethode** `resolveInside(String relPath)`:
   - `base = Path.of(notesDir).toAbsolutePath().normalize()`
   - `target = base.resolve(relPath).normalize()`
   - Gibt `null` zurück, wenn `target` nicht mit `base` beginnt. Das blockiert `../` und absolute Pfade.
3. **Liste** `GET /api/notes?path=…`:
   ```java
   @GetMapping
   public ResponseEntity<List<NoteEntry>> listNotes(
       @RequestParam(defaultValue = "") String path) throws IOException
   ```
   - Wenn `resolveInside(path)` gleich `null` ist oder das Ziel kein Ordner ist: `404`.
   - Einträge lesen und alle weglassen, deren Name mit `.` beginnt.
   - Ordner und Dateien werden als `NoteEntry(name, Files.isDirectory(p))` aufgenommen.
   - Sortierung: Ordner zuerst, danach nach Name ohne Groß-/Kleinschreibung.
   - Antwort `200` mit der Liste.
4. **Download** `GET /api/notes/{*path}` statt `/{name}`:
   - Der Wert von `{*path}` beginnt mit `/`. Dieses Zeichen entfernen.
   - Wenn `resolveInside(...)` gleich `null` ist oder das Ziel keine Datei ist: `404`.
   - Im `Content-Disposition`-Header steht nur der Dateiname (`file.getFileName()`), nicht der ganze Pfad.
   - Alles andere bleibt wie bisher: `attachment`, `APPLICATION_OCTET_STREAM`.
5. Die Kommentare werden im bisherigen Stil (Deutsch, für Einsteiger) angepasst bzw. ergänzt. Die Imports werden angepasst
   (`RequestParam`, `Comparator`).

### Schritt A2: Kompilieren

```bash
cd SpringbootServer && mvn -o -q compile
```

`clean` wird bewusst nicht verwendet, damit ein Server, den du gerade laufen hast, keinen leeren `target/`-Ordner bekommt.

---

## Teil B: Frontend (`NotesFrontend/webapp/`)

### Schritt B1: `manifest.json`, Route

```diff
-          "pattern": "",
+          "pattern": ":path*:",
```

`:path*:` ist in UI5 ein optionaler Rest-Parameter. Er passt auf die leere Adresse (Wurzel)
und auf Adressen wie `#/Images/2025`.

### Schritt B2: `service/NotesService.ts`

- Eigene Fehlerklasse `HttpError extends Error` mit dem Feld `status: number`. Damit kann der Controller
  einen 404 erkennen.
- `getEntries(sPath: string): Promise<NoteEntryType[]>` (ersetzt `getNoteNames()`):
  - URL: `{base}`, und wenn `sPath` nicht leer ist: `{base}?path={encodeURIComponent(sPath)}`.
  - Die Antwort wird geprüft: Es muss ein Array sein, und jedes Element braucht `name: string` und `folder: boolean`.
- Private Methode `_encodePath(sPath)`: Jeder Pfadteil wird einzeln mit `encodeURIComponent` kodiert und
  mit `/` verbunden. Ein kodierter Schrägstrich `%2F` würde vom Server abgelehnt.
- `getDownloadUrl(sPath)` gibt `{base}/{_encodePath(sPath)}` zurück. `getNoteText(sPath)` nutzt diese URL.
- Der Kommentar am Dateianfang beschreibt die neue API.

### Schritt B3: Model

- `model/NoteType.ts`: Neue Felder:
  - `path: string`: relativer Pfad, z. B. `"Images/a.png"`, bzw. bei einem Ordner `"Images"`.
  - `folder: boolean`.
- Neue Datei `model/NoteEntryType.ts`: `{ name: string; folder: boolean }`, entspricht der Backend-Antwort.
- `model/models.ts`: `toNote(sName)` wird zu `toNote(oEntry: NoteEntryType, sFolderPath: string)`:
  - `path`: `sFolderPath ? sFolderPath + "/" + name : name`.
  - Bei Ordnern sind `extension = ""` und `previewable = false`, und `title` ist der Ordnername.

### Schritt B4: `controller/FormatterController.ts`

- `formatNoteIcon(sExtension, bFolder)` liefert bei einem Ordner `sap-icon://folder-blank`.
- `formatExtension(sExtension, bFolder)` liefert bei einem Ordner den i18n-Text „Ordner“.
- Neu: `formatItemType(bFolder)` liefert `"Navigation"` bei einem Ordner, sonst `"Active"`.

### Schritt B5: `controller/Main.controller.ts`

- Im ViewModel kommen hinzu:
  - `path` (aktueller Ordner, `""` = Wurzel)
  - `breadcrumbs` (Liste `{ text, path }` der übergeordneten Ordner)
  - `currentFolder` (Text des aktuellen Ordners, also des letzten Pfadteils bzw. „Notizen“ in der Wurzel)
  - `preview/path`
- `_onPatternMatched(oEvent)`:
  - Pfad aus den Argumenten `"path*"` lesen. Ist keiner da, gilt `""`.
  - `/path`, `/breadcrumbs` und `/currentFolder` setzen.
  - Suche und Typfilter zurücksetzen, weil ein neuer Ordner geöffnet wurde.
  - `_loadNotes()` aufrufen.
- `_loadNotes()`:
  - Ruft `getEntries(path)` auf und wandelt die Einträge mit `toNote(entry, path)` um.
  - Bei einem `HttpError` mit `status === 404` wird die Meldung `message.folderNotFound` angezeigt, sonst wie bisher `message.loadError`.
- `_buildExtensionItems`: Es werden nur Dateien berücksichtigt (die Ordner haben ohnehin eine leere Endung, was bereits gefiltert wird).
- `_applyFilters`: Der Typfilter wird zu `OR(folder == true, extension == X)`. Ordner bleiben also sichtbar.
  Die Suche bleibt auf `name`, sie gilt also auch für Ordner.
- `onNotePress`:
  - Ordner: `getRouter().navTo("Main", { "path*": oNote.path })`.
  - Datei: wie bisher (Vorschau oder Download), aber mit `oNote.path`.
- `onPreviewPress`, `onDownloadPress` und `onPreviewDownloadPress` arbeiten mit `path` statt `name`.
  Der Dialogtitel zeigt weiter `name`.
- Neu: `onBreadcrumbPress(oEvent)` liest den `path` des angeklickten Links und ruft `navTo("Main", { "path*": path })` auf.
  Bei leerem Pfad wird `{}` übergeben, damit die Adresse ohne `#/` bleibt.

### Schritt B6: `view/Main.view.xml`

- In `f:DynamicPageTitle` die Aggregation `<f:breadcrumbs>` mit `sap.m.Breadcrumbs` ergänzen:
  - `links` sind an `ViewModel>/breadcrumbs` gebunden, als `sap.m.Link` mit `press="onBreadcrumbPress"`.
  - `currentLocationText` ist `{ViewModel>/currentFolder}`.
- Die Breadcrumbs werden nur angezeigt, wenn `path` nicht leer ist. In der Wurzel genügt der Titel.
- `Table`, Sortierer: `sorter: [{ path: 'folder', descending: true }, { path: 'name' }]`. Damit stehen die Ordner oben.
- `ColumnListItem`: `type` über `formatItemType(folder)`.
- Formatter-Bindings für Icon und Typ bekommen zusätzlich `folder`: Sie werden zu `parts: [...]`.
- Die Knöpfe Vorschau und Download sind bei Ordnern unsichtbar: `visible="{= !${ViewModel>folder} }"` am
  Download-Knopf. Der Vorschau-Knopf ist bei Ordnern schon durch `previewable = false` unsichtbar.

`PreviewDialog.fragment.xml` bleibt unverändert.

### Schritt B7: `i18n/i18n.properties`

Neu bzw. geändert:

```properties
notes.count=Einträge ({0})
notes.noData=Keine Einträge gefunden.
notes.rootFolder=Notizen
notes.folder=Ordner
message.folderNotFound=Ordner nicht gefunden.
```

### Schritt B8: `NotesFrontend/README.md`

- Abschnitt „Funktionen“: Ordner ergänzen (anzeigen, öffnen, Breadcrumbs, Zurück-Knopf).
- Die Beschreibung der API an die neuen Aufrufe anpassen (`?path=`, Download mit Unterpfad, neues JSON-Format).
- Den Satz „das Backend sollte nicht verändert werden“ korrigieren.

### Schritt B9: Code prüfen

```bash
cd NotesFrontend && npm run check-all
```

Bei Fehlern von Prettier werden nur die geänderten Dateien formatiert, danach wird erneut geprüft.

---

## Teil C: Bauen und testen

### Schritt C1: Frontend bauen und einspielen

```bash
cd NotesFrontend
export UI5_DATA_DIR=$TMPDIR/ui5-data   # nur in der Claude-Sandbox nötig
npm run build:deploy
```

### Schritt C2: Server wie mit `start.sh` starten und mit curl prüfen

Alles in **einem** Befehl, mit Port 18081, damit dein Server auf 8080 nicht stört:
`mvn -o spring-boot:run -Dspring-boot.run.arguments=--server.port=18081`

| Prüfung | Erwartung |
| --- | --- |
| `GET /api/notes` | 200, enthält `{"name":"Audios","folder":true}`, `{"name":"Images","folder":true}`, die Ordner stehen vorn, danach z. B. `{"name":"ABAP.md","folder":false}` |
| `GET /api/notes?path=Audios` | 200, enthält `{"name":"gitkeep","folder":false}` |
| `GET /api/notes?path=gibtsnicht` | 404 |
| `GET /api/notes?path=../` | 404 |
| `GET /api/notes?path=/etc` | 404 |
| `GET /api/notes/ABAP.md` | 200 |
| `GET /api/notes/Audios/gitkeep` | 200, Header `filename="gitkeep"` |
| `GET /api/notes/Audios` | 404 (Ordner, keine Datei) |
| `GET /notes/manifest.json` | enthält `":path*:"` |
| `GET /minesweeper.html` | 200 |

Danach wird der Server beendet.

### Schritt C3: Ergebnis melden

- Ergebnis der Prüfungen an dich.
- Spezifikation und Ablaufplan bekommen den Status „umgesetzt“.
- Du startest `./start.sh` neu, drückst Strg+F5 im Browser und prüfst:
  - Ordner sind sichtbar und lassen sich öffnen.
  - Die Breadcrumbs stimmen.
  - Der Zurück-Knopf des Browsers funktioniert.
  - Vorschau und Download funktionieren in einem Unterordner.
  - Ordnernamen mit Leerzeichen funktionieren, falls vorhanden.

## Risiken

- **Kodierung von Ordnernamen** mit Leerzeichen oder Umlauten in der Browser-Adresse (`#/Mein Ordner`): Der UI5-Router
  kodiert und dekodiert selbst. Das lässt sich hier ohne Browser nicht testen. Falls es Probleme gibt, ist es
  ein kleiner Nachtrag in `_onPatternMatched`.
- **Läuft dein Server während Schritt A2/C2**, werden dessen Klassen in `target/classes` überschrieben. Er läuft
  weiter, zeigt die Änderungen aber erst nach einem Neustart.

## Nicht Teil des Plans

- Keine Änderungen an `WebConfig.java`, `pom.xml`, den Skripten, Minesweeper und am Inhalt von `notes/`.
- Kein Download ganzer Ordner (ZIP) und keine Suche über Unterordner hinweg.
- Kein Commit.
