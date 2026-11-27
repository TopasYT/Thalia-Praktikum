# Spezifikation: HTML, JS und CSS als Iframe-Vorschau

Datum: 2026-11-27

## Ziel

Dateien mit der Endung `.html`, `.js` oder `.css` im Notizen-Ordner werden

1. in der Liste **nur mit ihrem vollständigen Namen** angezeigt (z. B. `index.html`), nicht
   wie bisher aufgeteilt in Titel ohne Endung (`index`) und darunter den Namen, und
2. in der **Vorschau in einem `<iframe>`** angezeigt statt als Text.

Im Iframe rendert der Browser HTML als Seite. JS und CSS zeigt der Browser als Quelltext an.

## Ist-Zustand

- `html`, `css`, `js` stehen in `A_TEXT_EXTENSIONS` (`model/models.ts`) und werden als Text
  (`<Text>` mit Festbreitenschrift) in der Vorschau gezeigt.
- Die Liste zeigt pro Datei `ObjectIdentifier` mit `title` = Name ohne Endung und `text` =
  vollständiger Name.

## Umfang

**Frontend (`NotesFrontend/webapp/`)**

- `model/NoteType.ts`: neuer Vorschau-Typ `"frame"`.
- `model/models.ts`: neue Liste `A_FRAME_EXTENSIONS = ["html", "htm", "js", "css"]`,
  diese Endungen aus `A_TEXT_EXTENSIONS` entfernen. Für diese Dateien ist `title` der
  vollständige Name.
- `view/Main.view.xml`: Die zweite Zeile im `ObjectIdentifier` (`text`) entfällt, wenn sie
  gleich dem Titel ist. Nebeneffekt: Bei Ordnern steht der Name heute auch doppelt da, das
  fällt damit ebenfalls weg.
- `view/fragment/dialog/PreviewDialog.fragment.xml`: neues `core:HTML` mit dem Iframe, sichtbar
  bei Typ `"frame"` (Muster wie beim Audio-Player).
- `controller/FormatterController.ts`: neuer Formatter `formatFrameHtml(url)` → erzeugt
  `<iframe sandbox src="…">` (URL maskiert, leere URL → kein Iframe, damit beim Schließen
  nichts weiterläuft).
- `controller/Main.controller.ts`: `_openPreview` behandelt `"frame"` wie Bild/Audio (nur URL
  setzen, nichts per Fetch laden).
- `css/style.css`: Klasse `.thaliaNotesPreviewFrame` füllt den Dialog (Breite 100 %, Höhe des
  Inhalts, kein Rahmen).

**Backend (`SpringbootServer/`)**

- `NotesController.java`: Bei der Inline-Auslieferung von Texttypen (`text/*`,
  JavaScript) `charset=UTF-8` mitsenden. Sonst zeigt der Browser Umlaute im Iframe evtl.
  falsch an. Die bestehende `sandbox`-CSP bleibt.

**Doku**

- `NotesFrontend/README.md`, Abschnitt „Funktionen“: Vorschau-Art „Iframe“ ergänzen.

## Sicherheit

Eine HTML-Datei im Iframe liegt auf demselben Server wie die App. Ohne Schutz könnte ein
Skript darin auf die App und die API zugreifen. Deshalb doppelt abgesichert:

- **Iframe:** Attribut `sandbox` (leer) → keine Skripte, keine Formulare, keine Popups,
  fremder („undurchsichtiger“) Origin.
- **Backend:** Die bestehende CSP `sandbox; default-src 'none'; …` für Inline-Dateien gilt
  weiter, auch wenn jemand die Datei direkt aufruft.

Folge: HTML wird **statisch** angezeigt. Skripte darin laufen nicht, und verlinkte
CSS-/JS-/Bilddateien werden nicht nachgeladen (nur Inline-Styles und Bilder vom selben Server).
Die neuen Sicherheits-Header (`X-Frame-Options: SAMEORIGIN`, CORP) erlauben das Iframe, da es
vom selben Server kommt.

## Offene Fragen

1. **„Nur der Name ohne Änderung“:** Verstanden als: in der Liste der vollständige Dateiname
   in einer Zeile, ohne abgeschnittene Endung. Richtig so?
2. **Skripte in HTML-Dateien:** Empfehlung: aus (siehe oben). Alternative: im Iframe mit
   `sandbox="allow-scripts"` (ohne `allow-same-origin`) laufen lassen. Die Seite bleibt dann
   von der App getrennt, die CSP im Backend müsste dafür aber für Skripte gelockert werden.

## Nicht im Umfang

- Syntax-Hervorhebung für JS/CSS.
- Iframe-Inhalt an den Dunkelmodus anpassen (der Browser zeigt die Datei mit seinen
  Standardfarben, also meist weißer Hintergrund).

## Prüfung

- `npm run check-all` und `ui5 build` fehlerfrei, `mvn package` fehlerfrei.
- `curl -I` auf eine `.html`/`.js`/`.css` mit `?inline=true`: richtiger Typ mit
  `charset=UTF-8`, `sandbox`-CSP vorhanden.
- Klicktest im Browser (durch dich), dafür lege ich drei kleine Testdateien in
  `SpringbootServer/notes/` an (nach dem Test wieder löschen oder behalten, wie du willst).
