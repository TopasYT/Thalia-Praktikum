# Spezifikation: Vorschau für Bilder und Audios

Datum: 2026-11-26
Status: umgesetzt am 2026-11-26 (Prüfung im Browser durch den Nutzer steht aus)

## Ziel

Bilder und Audiodateien sollen sich in der Notizen-App direkt ansehen bzw. anhören lassen.
Heute geht das nur über einen Download. Die Vorschau soll genauso funktionieren wie die bestehende
Vorschau für Textdateien: Ein Klick auf die Zeile oder auf das Auge-Symbol öffnet einen Dialog.

## Heutiger Stand

- **Frontend:**
  - Eine Vorschau gibt es nur für Textdateien (`previewable = true`, Liste `A_TEXT_EXTENSIONS` in `model/models.ts`).
  - Der Dialog `PreviewDialog.fragment.xml` zeigt immer ein `Text`-Control.
  - Alle anderen Dateien werden bei einem Klick heruntergeladen.
- **Backend:**
  - `GET /api/notes/{*path}` sendet jede Datei als `application/octet-stream` mit `Content-Disposition: attachment`.
  - Der Browser lädt die Datei dadurch immer herunter. Bilder und Audios zeigt er von dieser Adresse aus
    nicht zuverlässig an. Bei Audio ist der Dateityp nötig, damit Abspielen und Spulen verlässlich funktionieren.

Ohne eine kleine Änderung am Backend geht es also nicht sauber.

## Verhalten aus Sicht des Nutzers

1. **Welche Dateien bekommen eine Vorschau?**
   - **Bilder:** `png`, `jpg`, `jpeg`, `gif`, `webp`, `bmp`, `svg`
   - **Audio:** `mp3`, `wav`, `ogg`, `m4a`, `aac`, `flac`
   - **Text** wie bisher, z. B. `md`, `abap`, `txt`
   - Diese Dateien bekommen das Auge-Symbol. Ein Klick auf die Zeile öffnet die Vorschau statt des Downloads.
2. **Bild-Vorschau:**
   - Das Bild erscheint im Dialog und wird auf die Dialoggröße verkleinert, das Seitenverhältnis bleibt erhalten.
   - Kleine Bilder werden nicht vergrößert.
3. **Audio-Vorschau:**
   - Im Dialog erscheint der Audio-Player des Browsers mit Play/Pause, Zeitleiste, Lautstärke und Spulen.
   - Die Wiedergabe startet **nicht** automatisch.
   - Beim Schließen des Dialogs stoppt die Wiedergabe.
4. **Text-Vorschau:** unverändert.
5. Der **Download-Knopf** im Dialog bleibt für alle drei Arten erhalten. Er lädt weiterhin herunter und zeigt die Datei nicht an.
6. **Fehler:** Kann das Bild oder Audio nicht geladen werden (z. B. defekte Datei oder ein Format, das der Browser
   nicht kennt), erscheint im Dialog der Hinweis „Die Datei kann nicht angezeigt werden.“. Der Download bleibt möglich.
7. **Hell-/Dunkelmodus:** Der Dialog nutzt weiter nur Theme-Variablen, es gibt keine festen Farben.

## Schnittstelle (Backend), Änderung in `NotesController.java`

Der Download-Aufruf bekommt einen optionalen Parameter `inline`:

| Aufruf                                          | Antwort                                                                                  |
| ----------------------------------------------- | ---------------------------------------------------------------------------------------- |
| `GET /api/notes/Images/Weekly.png`              | wie bisher: `application/octet-stream`, `attachment` (Download)                          |
| `GET /api/notes/Images/Weekly.png?inline=true`  | **neu:** richtiger Dateityp (z. B. `image/png`, `audio/mpeg`), `Content-Disposition: inline` |

- Spring ermittelt den Dateityp aus der Dateiendung (`MediaTypeFactory`). Ist er unbekannt, bleibt es bei
  `application/octet-stream`.
- **Sicherheit:** Bei `inline=true` setzt das Backend zusätzlich diese Header:
  - `X-Content-Type-Options: nosniff`: Der Browser rät den Typ nicht selbst.
  - `Content-Security-Policy: sandbox; default-src 'none'; img-src 'self'; media-src 'self'; style-src 'unsafe-inline'`:
    Ruft jemand eine HTML- oder SVG-Datei direkt mit `?inline=true` auf, läuft darin **kein Skript**.
    Ein SVG-Bild darf also keinen Code auf unserer Seite ausführen.
  - Die bestehende Prüfung gegen `../` bleibt unverändert.
- **Spulen bei Audio:** Spring beantwortet `Range`-Anfragen bei Datei-Antworten selbst (`206 Partial Content`).
  Dafür ist nichts weiter nötig, es wird aber geprüft.
- Ohne `inline` ändert sich nichts. Der bestehende Download und die Text-Vorschau bleiben, wie sie sind.

## Frontend, betroffene Dateien in `NotesFrontend/webapp/`

| Datei                                             | Änderung                                                                                                                                         |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| `model/NoteType.ts`                               | Neues Feld `previewType`: `"text" \| "image" \| "audio" \| ""`. `previewable` bleibt bestehen und ist `true`, wenn `previewType` nicht leer ist.  |
| `model/models.ts`                                 | Neue Listen `A_IMAGE_EXTENSIONS` und `A_AUDIO_EXTENSIONS`. `toNote` setzt `previewType`.                                                        |
| `service/NotesService.ts`                         | Neu: `getInlineUrl(sPath)` liefert die Download-URL mit `?inline=true`.                                                                          |
| `controller/Main.controller.ts`                   | `_openPreview` unterscheidet nach Typ. Text: wie bisher Inhalt laden. Bild/Audio: nur die URL ins ViewModel. Beim Schließen wird das Audio gestoppt. Fehlerbehandlung. |
| `view/fragment/dialog/PreviewDialog.fragment.xml` | Drei Bereiche, je nach `previewType` sichtbar: `Text` (wie bisher), `sap.m.Image` für Bilder, ein `<audio controls>`-Element für Audio.           |
| `css/style.css`                                   | Zwei kleine Klassen (`thalia…`), damit Bild und Player in den Dialog passen. Nur Größen und Abstände, Farben ausschließlich über `var(--sap…)`. |
| `i18n/i18n.properties`                            | Neuer Text „Die Datei kann nicht angezeigt werden.“                                                                                              |
| `NotesFrontend/README.md`                         | Funktionen und API-Tabelle ergänzen (`?inline=true`).                                                                                            |

Für Audio gibt es in OpenUI5 kein eigenes Control. Der Player wird deshalb als HTML-`<audio>`-Element in einem
`sap.ui.core.HTML`-Control eingebunden. Die URL darin wird für HTML maskiert, damit Sonderzeichen im
Dateinamen nichts kaputt machen.

## Nicht geändert

Minesweeper, `WebConfig.java`, `pom.xml`, Skripte, Ordner-Navigation und der Inhalt von `notes/`.
Zum Testen lege ich **keine** Dateien in `notes/` an. Testdateien kommen in einen temporären Ordner, auf den
der Test-Server per `NOTES_DIR` zeigt.

## Prüfung (Abnahme)

- `npm run check-all` und die Kompilierung des Backends laufen ohne Fehler.
- Mit curl gegen einen Test-Server:
  - `GET /api/notes/Images/Weekly.png` liefert wie bisher `application/octet-stream` und `attachment`.
  - `GET /api/notes/Images/Weekly.png?inline=true` liefert `image/png`, `inline`, `nosniff` und den CSP-Header.
  - Eine Testdatei `.mp3` mit `?inline=true` liefert `audio/mpeg`. Mit `Range: bytes=0-99` kommt `206`.
  - Eine Testdatei `.svg` mit `?inline=true` liefert `image/svg+xml` und den CSP-Header mit `sandbox`.
  - `../` mit `?inline=true` liefert `404`.
- Im Browser (prüft der Nutzer):
  - Bilder in `Images/` erscheinen in der Vorschau.
  - Eine eigene `.mp3` lässt sich abspielen und spulen, und beim Schließen stoppt sie.
  - Die Text-Vorschau und der Download funktionieren wie bisher, in hellem und dunklem Theme.

## Offene Fragen

1. **Video** (`mp4`, `webm`) mit aufnehmen? Das ginge mit dem gleichen Aufwand wie Audio über ein `<video>`-Element.
   Mein Vorschlag: **erstmal nicht**, weil es nicht gefragt war.
2. **PDF-Vorschau**? Das bräuchte ein `<iframe>` und mehr Sicherheitsüberlegungen. Mein Vorschlag: **nicht Teil dieser Aufgabe**.
