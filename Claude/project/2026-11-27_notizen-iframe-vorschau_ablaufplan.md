# Ablaufplan: HTML, JS und CSS als Iframe-Vorschau

Datum: 2026-11-27 · Spezifikation: `2026-11-27_notizen-iframe-vorschau_spezifikation.md`

Annahmen für die offenen Fragen (bis zur Antwort): voller Dateiname in einer Zeile;
Skripte in HTML **aus**.

## 1. Typen und Modell

- `webapp/model/NoteType.ts`: `PreviewType` um `"frame"` erweitern, Kommentare anpassen
  („Text, Bild, Audio, Iframe“).
- `webapp/model/models.ts`:
  - `html`, `css`, `js` aus `A_TEXT_EXTENSIONS` entfernen.
  - neue Konstante `A_FRAME_EXTENSIONS = ["html", "htm", "js", "css"]` mit Kommentar.
  - `getPreviewType`: `"frame"` vor den anderen prüfen.
  - `toNote`: bei `"frame"` ist `title` der volle Name (`sName`).

## 2. Liste (`webapp/view/Main.view.xml`)

- `ObjectIdentifier`: `text` per Ausdruck nur setzen, wenn er sich vom Titel unterscheidet:
  `text="{= ${ViewModel>title} === ${ViewModel>name} ? '' : ${ViewModel>name} }"`.
  Wirkt auch bei Ordnern (doppelter Name entfällt).

## 3. Vorschau

- `webapp/controller/FormatterController.ts`: `formatFrameHtml(sUrl)`
  - leere URL → `""`
  - sonst `<iframe class="thaliaNotesPreviewFrame" sandbox src="…" title="Vorschau">`
    mit `encodeXML` für die URL (wie `formatAudioHtml`).
- `webapp/view/fragment/dialog/PreviewDialog.fragment.xml`: zweites `core:HTML` mit
  `formatFrameHtml`, sichtbar bei `type === 'frame'`. `preferDOM="false"`, damit das Iframe
  bei neuer URL neu gerendert wird.
- `webapp/controller/Main.controller.ts`, `_openPreview`: Kommentar ergänzen; Logik bleibt
  (alles außer `"text"` setzt nur die URL). Prüfen, dass `onPreviewAfterClose` (URL leeren)
  das Iframe entfernt.
- `webapp/css/style.css`: `.thaliaNotesPreviewFrame { display:block; width:100%;
  height:100%; border:0; }`. Dialog-Inhalt hat `contentHeight="70vh"`, ggf. dem `core:HTML`
  bzw. Container volle Höhe geben (im Test prüfen, sonst `height: calc(70vh - …)`).

## 4. Backend (`NotesController.java`)

- Im Inline-Zweig: ist der ermittelte Typ `text/*` oder `application/javascript`/
  `text/javascript`, dann `new MediaType(mediaType, StandardCharsets.UTF_8)`.
  Kurzer Kommentar warum (Umlaute im Iframe).
- CSP und Download-Zweig bleiben unverändert.

## 5. Doku

- `NotesFrontend/README.md`, „Funktionen“ → Vorschau: neuer Punkt
  „HTML, JS, CSS (`.html`, `.htm`, `.js`, `.css`) im Iframe. HTML statisch, ohne Skripte.“
  und `.js`/`.css`/`.html` aus der Aufzählung bei Text nehmen, falls dort genannt.

## 6. Testdateien

In `SpringbootServer/notes/` anlegen (Hinweis an dich, ob sie bleiben sollen):

- `iframe-test.html`: Überschrift mit Umlauten, Inline-Style, ein `<script>alert(1)</script>`
  (darf **nicht** laufen).
- `iframe-test.js`, `iframe-test.css`: ein paar Zeilen mit Umlauten.

## 7. Prüfen

- `NotesFrontend/`: `npm run check-all` (ESLint, Prettier, TypeScript).
- `SpringbootServer/start.sh` ohne Start, d. h. Frontend bauen + kopieren, dann
  `mvn -q package -DskipTests`.
- Server im Hintergrund starten (ein Befehl, Sandbox) und `curl -sI` auf die drei
  Testdateien mit `?inline=true`: `Content-Type` mit `charset=UTF-8`, `sandbox`-CSP,
  `X-Frame-Options: SAMEORIGIN`. Außerdem `/api/notes` → Testdateien in der Liste.
- Klicktest im Browser (durch dich): Liste zeigt `iframe-test.html` usw. einzeilig, Vorschau
  zeigt HTML gerendert ohne Alert, JS/CSS als Quelltext, Umlaute korrekt, Dialog schließen
  entfernt das Iframe; Text-, Bild- und Audio-Vorschau funktionieren weiter.

## 8. Abschluss

Ergebnis berichten. Kein Commit.
