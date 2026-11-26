# Ablaufplan: Fehler „Die Notizen konnten nicht geladen werden (HTTP 404)“ beheben

Datum: 2026-11-26
Gehört zu: `2026-11-26_notizen-404-fix_spezifikation.md`
Status: umgesetzt am 2026-11-26 (Prüfung im Browser durch den Nutzer steht aus)

Arbeitsordner: `Thalia-Praktikum/NotesFrontend/` (sofern nicht anders angegeben)

## Schritt 1: Adresse in `webapp/manifest.json` ändern

In `sap.app/dataSources/notesApi`:

```diff
-        "uri": "../api/notes/",
+        "uri": "../api/notes",
```

`Component.ts` bleibt unverändert. Es liest die Adresse weiter über `resolveUri(...)` aus dem Manifest.
Die relative Adresse ergibt so:

- auf dem Server (App unter `/notes/`): `/api/notes`
- auf dem Dev-Server (App unter `/`): ebenfalls `/api/notes`

## Schritt 2: `webapp/service/NotesService.ts` anpassen

Konstruktor: Die Basis-URL wird **ohne** Schrägstrich am Ende gespeichert.

```diff
   /**
-   * @param sBaseUrl Basis-URL der Notizen-API (mit abschließendem "/")
+   * @param sBaseUrl Basis-URL der Notizen-API, z. B. "/api/notes" (ein "/" am Ende wird entfernt)
    */
   constructor(sBaseUrl: string) {
-    this._sBaseUrl = sBaseUrl.endsWith("/") ? sBaseUrl : `${sBaseUrl}/`;
+    // Ohne "/" am Ende: Spring unterscheidet "/api/notes" und "/api/notes/" (Letzteres = 404)
+    this._sBaseUrl = sBaseUrl.replace(/\/+$/, "");
   }
```

Download-URL: Der Schrägstrich wird beim Anhängen des Dateinamens eingefügt.

```diff
   public getDownloadUrl(sName: string): string {
-    return this._sBaseUrl + encodeURIComponent(sName);
+    return `${this._sBaseUrl}/${encodeURIComponent(sName)}`;
   }
```

`getNoteNames()` bleibt unverändert, ruft jetzt aber `/api/notes` auf.
`getNoteText()` bleibt unverändert, weil es `getDownloadUrl()` nutzt.

Kommentar am Dateianfang anpassen:

```diff
- * GET {base}         -> Liste aller Dateinamen, z. B. ["a.md","b.abap"]
- * GET {base}{name}   -> Inhalt der Datei (wird als Download ausgeliefert)
+ * GET {base}          -> Liste aller Dateinamen, z. B. ["a.md","b.abap"]
+ * GET {base}/{name}   -> Inhalt der Datei (wird als Download ausgeliefert)
```

## Schritt 3: Code prüfen

```bash
npm run check-all      # ESLint, Prettier, TypeScript
```

Erwartung: keine Fehler. Bei Fehlern von Prettier werden nur die beiden geänderten Dateien
formatiert und danach erneut geprüft.

## Schritt 4: Frontend bauen und ins Backend kopieren

```bash
export UI5_DATA_DIR=$TMPDIR/ui5-data   # nur in der Claude-Sandbox nötig
npm run build:deploy
```

Ergebnis: neuer Inhalt in `SpringbootServer/src/main/resources/static/notes/`.
Prüfen, dass die ausgelieferte Datei die neue Adresse enthält:

```bash
grep '"uri": "../api/notes"' ../SpringbootServer/src/main/resources/static/notes/manifest.json
```

## Schritt 5: Mit dem Server testen (so, wie `start.sh` startet)

In **einem** Befehl, wegen der Sandbox; Port 18081, damit ein laufender Server des Nutzers nicht stört:

1. In `SpringbootServer/` den Befehl `mvn -o spring-boot:run -Dspring-boot.run.arguments=--server.port=18081` im Hintergrund starten.
2. Warten, bis der Server antwortet.
3. Prüfen:
   - `/api/notes` gibt 200 zurück und liefert die Liste.
   - `/api/notes/ABAP.md` gibt 200 zurück.
   - `/notes/manifest.json` enthält `../api/notes` ohne Schrägstrich am Ende.
   - `/notes/service/NotesService.js` enthält `replace(` und **nicht** mehr `endsWith("/")`.
   - `/minesweeper.html` gibt 200 zurück (Minesweeper unberührt).
4. Server beenden.

## Schritt 6: Ergebnis melden

- Ergebnis der Prüfungen an den Nutzer.
- Der Nutzer startet danach `./start.sh` neu und prüft im Browser die Liste, die Vorschau und den Download.
- Die Spezifikation bekommt den Status „umgesetzt“.

## Nicht Teil des Plans

- Keine Änderung am Backend (`NotesController.java`, `WebConfig.java`, `pom.xml`).
- Keine Änderung an den Skripten oder an Minesweeper.
- Kein Commit.
