# Ablaufplan: Vorschau für Bilder und Audios

Datum: 2026-11-26
Gehört zu: `2026-11-26_notizen-medien-vorschau_spezifikation.md`
Status: umgesetzt am 2026-11-26 (Prüfung im Browser durch den Nutzer steht aus)

Pfade relativ zu `Thalia-Praktikum/`. Video- und PDF-Vorschau sind **nicht** enthalten
(Vorschlag aus den offenen Fragen der Spezifikation).

---

## Teil A: Backend

### Schritt A1: `SpringbootServer/src/main/java/com/example/demo/NotesController.java`

Die Methode `download` bekommt den optionalen Parameter `inline`:

```java
@GetMapping("/{*path}")
public ResponseEntity<Resource> download(
    @PathVariable String path,
    @RequestParam(defaultValue = "false") boolean inline)
```

- Pfadprüfung und `404` bleiben **unverändert** (`resolveInside`, `Files.isRegularFile`).
- `inline == false`: Die Antwort bleibt **genau wie bisher** (`attachment`, `application/octet-stream`).
- `inline == true`:
  - Dateityp: `MediaTypeFactory.getMediaType(dateiname).orElse(MediaType.APPLICATION_OCTET_STREAM)`.
  - `Content-Disposition: inline; filename="…"` (`ContentDisposition.inline()`).
  - Zusätzliche Header:
    - `X-Content-Type-Options: nosniff`
    - `Content-Security-Policy: sandbox; default-src 'none'; img-src 'self'; media-src 'self'; style-src 'unsafe-inline'`
- Den gemeinsamen Teil (Dateiname, Ressource) nicht doppelt schreiben, sondern nur Typ, Disposition und Header verzweigen.
- Kommentare im bisherigen Stil (Deutsch, für Einsteiger), dazu der Import `MediaTypeFactory`.
- `Range`-Anfragen (Spulen bei Audio) beantwortet Spring für `ResponseEntity<Resource>` selbst. Dafür ist kein Code nötig.

### Schritt A2: Kompilieren

```bash
cd SpringbootServer && mvn -o -q compile
```

---

## Teil B: Frontend (`NotesFrontend/webapp/`)

### Schritt B1: `model/NoteType.ts`

```ts
/** Art der Vorschau: Text, Bild, Audio oder keine ("") */
export type PreviewType = "text" | "image" | "audio" | "";
```

`NoteType` bekommt das Feld `previewType: PreviewType`. `previewable` bleibt, damit die View sich
nicht ändern muss: `previewable = previewType !== ""`.

### Schritt B2: `model/models.ts`

- Neue Listen:
  - `A_IMAGE_EXTENSIONS = ["png","jpg","jpeg","gif","webp","bmp","svg"]`
  - `A_AUDIO_EXTENSIONS = ["mp3","wav","ogg","m4a","aac","flac"]`
- Neue Hilfsfunktion `getPreviewType(sExtension)` liefert `"text"`, `"image"`, `"audio"` oder `""`.
- `toNote` setzt `previewType` und `previewable`. Ordner bekommen `previewType: ""`.

### Schritt B3: `service/NotesService.ts`

```ts
/** URL zum Anzeigen im Browser (Bild/Audio): richtiger Dateityp, kein Download */
public getInlineUrl(sPath: string): string {
  return `${this.getDownloadUrl(sPath)}?inline=true`;
}
```

Der Kommentar am Dateianfang bekommt die Zeile `GET {base}/{pfad}?inline=true`.

### Schritt B4: `controller/FormatterController.ts`

Neu ist `formatAudioHtml(sUrl: string): string`:

- Bei leerer `sUrl` liefert sie `""`. Dann ist kein Player da, und es läuft nichts.
- Sonst liefert sie `<audio class="thaliaNotesPreviewAudio" controls preload="metadata" src="…"></audio>`.
  Die URL wird mit `encodeXML` aus `sap/base/security/encodeXML` maskiert.
- Ohne `autoplay`.

### Schritt B5: `controller/Main.controller.ts`

- Das ViewModel `preview` wird zu `{ name, path, type, text, url, error, busy }`.
- `_openPreview(oNote)`:
  - Setzt `preview` mit `type = oNote.previewType` und `error = ""`.
  - Bei Bild oder Audio: `url = getInlineUrl(oNote.path)` und `busy = false`. Danach den Dialog öffnen, fertig.
  - Bei Text: wie bisher `busy = true`, den Dialog öffnen und den Inhalt über `getNoteText` laden.
- Neu: `onPreviewMediaError()` setzt `preview/error` auf den i18n-Text `message.previewUnsupported`.
- Neu: `onPreviewAudioRendered(oEvent)`, für das Event `afterRendering` des HTML-Controls:
  - Das `<audio>`-Element über `getDomRef()` holen (falls vorhanden).
  - Am Element `addEventListener("error", …)` registrieren. Der Listener ruft `onPreviewMediaError` auf.
- Neu: `onPreviewAfterClose()`, für das Event `afterClose` des Dialogs: Setzt `preview/url` auf `""`.
  Dadurch verschwinden `<audio>` und `<img>` aus der Seite, und die Wiedergabe stoppt. Das gilt auch beim Schließen
  mit Esc, das nicht über den Knopf „Schließen“ läuft.
- `onNotePress`: Das bestehende `previewable` reicht, hier ändert sich nichts.

### Schritt B6: `view/fragment/dialog/PreviewDialog.fragment.xml`

- Am `Dialog`:
  - `afterClose="onPreviewAfterClose"`
  - Namensraum `xmlns:core` ist schon vorhanden.
- Inhalt mit drei Bereichen und einer Meldung, jeweils über `visible` gesteuert:
  ```xml
  <MessageStrip text="{ViewModel>/preview/error}" type="Warning" showIcon="true"
      visible="{= !!${ViewModel>/preview/error} }" class="sapUiSmallMargin" />
  <Text ... visible="{= ${ViewModel>/preview/type} === 'text' }" />          <!-- wie bisher -->
  <Image src="{ViewModel>/preview/url}" densityAware="false" error="onPreviewMediaError"
      class="thaliaNotesPreviewImage"
      visible="{= ${ViewModel>/preview/type} === 'image' &amp;&amp; !${ViewModel>/preview/error} }" />
  <core:HTML content="{ path: 'ViewModel>/preview/url', formatter: '.formatAudioHtml' }"
      afterRendering="onPreviewAudioRendered"
      visible="{= ${ViewModel>/preview/type} === 'audio' &amp;&amp; !${ViewModel>/preview/error} }" />
  ```
- Die Knöpfe Download und Schließen bleiben unverändert.

### Schritt B7: `css/style.css`

```css
/* Vorschau: Bild passt in den Dialog, wird nie vergrößert */
.thaliaNotesPreviewImage {
  display: block;
  max-width: 100%;
  max-height: 100%;
  margin: 0 auto;
  object-fit: contain;
}

/* Vorschau: Audio-Player über die ganze Breite */
.thaliaNotesPreviewAudio {
  display: block;
  width: calc(100% - 2rem);
  margin: 1rem;
}
```

Keine Farben. Die Bedienelemente des Players kommen vom Browser und folgen über das vorhandene
`<meta name="color-scheme">` automatisch dem hellen bzw. dunklen Modus.

### Schritt B8: `i18n/i18n.properties`

```properties
message.previewUnsupported=Die Datei kann nicht angezeigt werden.
```

### Schritt B9: `NotesFrontend/README.md`

- „Funktionen“: Die Vorschau gilt jetzt für Text, Bilder und Audio. Die Dateiendungen werden aufgezählt.
- API-Tabelle: neue Zeile `GET /api/notes/{pfad}?inline=true` mit Hinweis auf die Sicherheits-Header.

### Schritt B10: Code prüfen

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

### Schritt C2: Testordner anlegen (außerhalb von `notes/`)

`$TMPDIR/notes-test/` (temporärer Ordner der Sandbox, **nicht** im Projekt):

- `Images/Weekly.png`: Kopie aus `SpringbootServer/notes/Images/`. Das Original wird nur gelesen.
- `test.mp3`: Dummy-Datei mit 1000 Bytes. Für die Header-Prüfung muss sie nicht abspielbar sein.
- `test.svg`: kleines SVG mit `<script>`, um den Sicherheits-Header zu prüfen.

### Schritt C3: Test-Server starten und mit curl prüfen

In **einem** Befehl:
`mvn -o spring-boot:run -Dspring-boot.run.arguments="--server.port=18081 --notes.dir=$TMPDIR/notes-test"`

| Prüfung                                            | Erwartung                                                              |
| -------------------------------------------------- | ---------------------------------------------------------------------- |
| `GET /api/notes/Images/Weekly.png`                 | 200, `application/octet-stream`, `attachment` (wie bisher)             |
| `GET /api/notes/Images/Weekly.png?inline=true`     | 200, `image/png`, `inline`, `nosniff`, CSP-Header                      |
| `GET /api/notes/test.mp3?inline=true`              | 200, `audio/mpeg`                                                      |
| `GET /api/notes/test.mp3?inline=true` mit `Range: bytes=0-99` | 206, `Content-Range: bytes 0-99/1000`                       |
| `GET /api/notes/test.svg?inline=true`              | 200, `image/svg+xml`, CSP-Header mit `sandbox`                          |
| `GET /api/notes/../pom.xml?inline=true`            | 404                                                                    |
| `GET /api/notes?path=Images`                       | 200, Liste unverändert                                                 |
| `GET /notes/controller/FormatterController.js`     | enthält `formatAudioHtml`                                              |
| `GET /minesweeper.html`                            | 200                                                                    |

Danach wird der Server beendet und `$TMPDIR/notes-test` gelöscht.

### Schritt C4: Ergebnis melden

- Ergebnis der Prüfungen an dich.
- Spezifikation und Ablaufplan bekommen den Status „umgesetzt“.
- Du startest `./start.sh` neu, drückst Strg+F5 im Browser und prüfst:
  - `Images/` öffnen und eine PNG anklicken: Das Bild erscheint.
  - Eine eigene `.mp3` in `notes/Audios/` legen, anklicken, abspielen, spulen und mit Esc schließen. Die Wiedergabe muss stoppen.
  - Die Text-Vorschau und der Download funktionieren wie bisher, im hellen und im dunklen Modus.

## Risiken

- **Audioformate:** Welche Formate abspielbar sind, entscheidet der Browser. `ogg` geht in Safari nicht, `flac` nur in
  neueren Browsern. Dann erscheint der Hinweis „kann nicht angezeigt werden“, und der Download bleibt möglich.
- **Darstellung im Browser** (Größe von Bild und Player im Dialog) kann ich ohne Browser nicht prüfen. Kleine
  Anpassungen am CSS sind danach eventuell nötig.

## Nicht Teil des Plans

- Video- und PDF-Vorschau.
- Keine Änderungen an `WebConfig.java`, `pom.xml`, den Skripten, Minesweeper und am Inhalt von `notes/`.
- Kein Commit.
