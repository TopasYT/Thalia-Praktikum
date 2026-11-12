# Server-URLs

Der Server läuft auf Port 8080. Alle URLs funktionieren nur, solange er gestartet ist.

## Webseite

```
http://localhost:8080/
http://localhost:8080/style.css
http://localhost:8080/app.js
```

## Notizen (REST)

```
http://localhost:8080/api/notes
http://localhost:8080/api/notes/test.md
```

`test.md` durch den Namen einer Datei im Ordner `notes` ersetzen. Der Name muss exakt stimmen, inklusive Endung und Groß-/Kleinschreibung.

## Hello

```
http://localhost:8080/hello
http://localhost:8080/hello?name=Marc
http://localhost:8080/hello?name=
```

Bei `?name=Marc` den eigenen Namen einsetzen, ohne Klammern.

## Fehlertest

```
http://localhost:8080/api/notes/gibtesnicht.md
```

Liefert einen 404-Fehler, weil die Datei nicht existiert.

## Übersicht

| URL                 | Ergebnis                                             |
| ------------------- | ---------------------------------------------------- |
| `/`                 | Seite mit anklickbarer Liste aller Notizen           |
| `/style.css`        | CSS-Datei, im Browser als Text sichtbar              |
| `/app.js`           | JavaScript-Datei, im Browser als Text sichtbar       |
| `/api/notes`        | JSON-Liste der Dateinamen, z. B. `["test.md"]`       |
| `/api/notes/{name}` | Download der Datei                                   |
| `/hello`            | "Hallo Welt! ..."                                    |
| `/hello?name=Marc`  | "Hallo Marc! ..."                                    |
| `/hello?name=`      | "Hallo Welt! ..." (leerer Wert, Standardwert greift) |

## Hinweis zu Leerzeichen

Dateien mit Leerzeichen im Namen, z. B. `meine notiz.md`, erscheinen in der URL als `meine%20notiz.md`. Das übernimmt `encodeURIComponent` in `app.js` automatisch, wenn man über die Seite klickt.

# CSS-Eigenschaften erklärt

Jede Regel in CSS besteht aus einem **Selektor** (wer wird gestaltet?) und **Eigenschaften** (wie?):

```css
a {
  /* Selektor: alle Links */
  color: #0b5ed7; /* Eigenschaft: Wert; */
}
```

Links vom Doppelpunkt steht die Eigenschaft, rechts der Wert, am Ende ein Semikolon.

## Text

| Eigenschaft       | Bedeutung                                                                                                                      | Beispiel                   |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------ | -------------------------- |
| `font-family`     | Schriftart. Mehrere Angaben sind Ersatzschriften, falls die erste fehlt. `sans-serif` heißt "irgendeine Schrift ohne Serifen". | `font-family: sans-serif;` |
| `color`           | **Textfarbe** (nicht der Hintergrund). Angabe als Name (`red`) oder Hex-Code (`#0b5ed7`).                                      | `color: #0b5ed7;`          |
| `text-decoration` | Unterstreichung. `none` entfernt die Standard-Unterstreichung von Links.                                                       | `text-decoration: none;`   |

## Abstände (Box-Modell)

Jedes Element ist eine Box. Von innen nach außen:

```
┌──────────── margin (Abstand nach außen) ────────────┐
│  ┌──────────── border (Rahmen) ───────────────────┐ │
│  │  ┌──────── padding (Abstand nach innen) ─────┐ │ │
│  │  │            Inhalt (Text)                  │ │ │
│  │  └───────────────────────────────────────────┘ │ │
│  └────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────┘
```

| Eigenschaft     | Bedeutung                                                                                                    | Beispiel                  |
| --------------- | ------------------------------------------------------------------------------------------------------------ | ------------------------- |
| `margin`        | **Außenabstand**: Abstand zu anderen Elementen. `auto` links/rechts zentriert ein Element mit fester Breite. | `margin: 2rem auto;`      |
| `padding`       | **Innenabstand**: Abstand zwischen Inhalt und Rahmen.                                                        | `padding: 0.6rem 1rem;`   |
| `border`        | **Rahmen**: Dicke, Linienart, Farbe.                                                                         | `border: 1px solid #ccc;` |
| `border-radius` | **Abgerundete Ecken**. Je größer der Wert, desto runder.                                                     | `border-radius: 6px;`     |

Bei zwei Werten (`0.6rem 1rem`) gilt: der erste ist oben/unten, der zweite links/rechts.
`rem` ist eine Größeneinheit relativ zur Standardschriftgröße (1rem entspricht meist 16px).

## Größe

| Eigenschaft | Bedeutung                                                                                                                               | Beispiel            |
| ----------- | --------------------------------------------------------------------------------------------------------------------------------------- | ------------------- |
| `height`    | **Höhe** eines Elements. Ohne Angabe richtet sich die Höhe nach dem Inhalt.                                                             | `height: 40px;`     |
| `max-width` | **Maximale Breite**. Das Element darf schmaler, aber nicht breiter werden. Gut, damit Text auf großen Bildschirmen nicht zu breit wird. | `max-width: 600px;` |

## Darstellung und Layout

| Eigenschaft  | Bedeutung                                                                                                                                                         | Beispiel               |
| ------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- |
| `display`    | Wie sich ein Element ins Layout einfügt. `block` = nimmt die volle Breite und beginnt eine neue Zeile. `inline` = fließt im Text mit. `none` = wird ausgeblendet. | `display: block;`      |
| `list-style` | Aufzählungszeichen von Listen. `none` entfernt die Punkte.                                                                                                        | `list-style: none;`    |
| `background` | **Hintergrund** eines Elements, meist eine Farbe.                                                                                                                 | `background: #eef4ff;` |

Warum `display: block` bei den Links? Ein Link ist normalerweise `inline` (nur so groß wie sein Text). Mit `block` wird er zu einer breiten Fläche, auf die Rahmen und Innenabstand sauber wirken und die sich leichter anklicken lässt.

## Animation

| Eigenschaft           | Bedeutung                                                                                                 | Beispiel                       |
| --------------------- | --------------------------------------------------------------------------------------------------------- | ------------------------------ |
| `transition`          | Änderungen werden **weich überblendet** statt sofort umgeschaltet. Angabe: welche Eigenschaft, wie lange. | `transition: background 0.2s;` |
| `transition-duration` | Nur die **Dauer** der Überblendung (`0.2s` = 0,2 Sekunden, `200ms` ist dasselbe).                         | `transition-duration: 0.2s;`   |

`transition` ist die Kurzschreibweise, `transition-duration` eine einzelne Teil-Eigenschaft davon. Diese beiden Zeilen bedeuten dasselbe:

```css
transition: background 0.2s;

transition-property: background;
transition-duration: 0.2s;
```

## Beispiel: Hover-Effekt weich machen

In deiner `style.css` wechselt die Hintergrundfarbe beim Drüberfahren mit der Maus sofort. Mit `transition` wird es sanft:

```css
a {
  display: block;
  padding: 0.6rem 1rem;
  border: 1px solid #ccc;
  border-radius: 6px;
  color: #0b5ed7;
  text-decoration: none;
  transition: background 0.2s; /* NEU: weicher Übergang */
}

a:hover {
  background: #eef4ff; /* gilt nur, solange die Maus darüber ist */
}
```

`:hover` ist eine **Pseudo-Klasse**: Die Regel gilt nur in einem bestimmten Zustand, hier "Maus ist über dem Element".

## Wo kommt was in deiner style.css vor?

| Regel     | Eigenschaften                                                               |
| --------- | --------------------------------------------------------------------------- |
| `body`    | `font-family`, `max-width`, `margin`, `padding`                             |
| `ul`      | `list-style`, `padding`                                                     |
| `li`      | `margin`                                                                    |
| `a`       | `display`, `padding`, `border`, `border-radius`, `color`, `text-decoration` |
| `a:hover` | `background`                                                                |

# JavaScript in app.js erklärt

Grobe Übersicht aller Begriffe, die in `app.js` vorkommen, in der Reihenfolge, in der man sie braucht.

## Variablen

| Begriff | Bedeutung                                                                             | Beispiel              |
| ------- | ------------------------------------------------------------------------------------- | --------------------- |
| `const` | Variable, die nach dem Setzen **nicht neu zugewiesen** werden kann. Standardwahl.     | `const listEl = ...;` |
| `let`   | Variable, die später **neu zugewiesen** werden darf. Kommt in deiner Datei nicht vor. | `let zaehler = 0;`    |
| `//`    | **Kommentar**: Text für Menschen, wird ignoriert.                                     | `// Elemente suchen`  |

## Die Seite (DOM) ansprechen

Der Browser baut aus dem HTML einen Baum aus Elementen: das **DOM**. Mit JavaScript kann man diesen Baum lesen und verändern.

| Begriff                      | Bedeutung                                                                                        | Beispiel                            |
| ---------------------------- | ------------------------------------------------------------------------------------------------ | ----------------------------------- |
| `document`                   | Die gesamte Seite. Einstiegspunkt für alles.                                                     | `document.getElementById(...)`      |
| `getElementById("x")`        | Sucht das Element mit `id="x"` im HTML.                                                          | `document.getElementById("status")` |
| `createElement("li")`        | Erzeugt ein neues, noch **unsichtbares** Element im Speicher.                                    | `document.createElement("a")`       |
| `appendChild(x)`             | Hängt `x` als Kind in ein Element. Erst dadurch wird es sichtbar.                                | `li.appendChild(a)`                 |
| `textContent`                | Der **reine Text** in einem Element. Lesen und setzen möglich. HTML darin wird nicht ausgeführt. | `statusEl.textContent = "Fehler"`   |
| `href`                       | Ziel eines Links.                                                                                | `a.href = "/api/notes/test.md"`     |
| `setAttribute("name", wert)` | Setzt ein beliebiges HTML-Attribut.                                                              | `a.setAttribute("download", name)`  |

Reihenfolge beim Bauen eines Listeneintrags:

```
createElement("li")   →  leeres <li>
createElement("a")    →  leerer <a>
a.href, a.textContent →  Link bekommt Ziel und Text
li.appendChild(a)     →  Link steckt im <li>
listEl.appendChild(li)→  <li> steckt in der Liste, jetzt sichtbar
```

## Funktionen

| Begriff               | Bedeutung                                                                        | Beispiel                       |
| --------------------- | -------------------------------------------------------------------------------- | ------------------------------ |
| `function name() { }` | Ein **benannter Codeblock**, der erst beim Aufruf läuft.                         | `function loadNotes() { ... }` |
| `loadNotes()`         | **Aufruf**: führt die Funktion aus. Ohne Klammern passiert nichts.               | `loadNotes();`                 |
| `async`               | Markiert die Funktion als "darf pausieren und auf etwas warten".                 | `async function loadNotes()`   |
| `await`               | Wartet auf ein Ergebnis, ohne die Seite einzufrieren. Nur in `async`-Funktionen. | `await fetch(...)`             |

## Server fragen: fetch und response

| Begriff           | Bedeutung                                                                                                      | Beispiel                      |
| ----------------- | -------------------------------------------------------------------------------------------------------------- | ----------------------------- |
| `fetch(url)`      | Schickt eine **Anfrage an den Server** (Standard: GET). Liefert ein Promise, das mit `await` zur Antwort wird. | `await fetch("/api/notes")`   |
| `response`        | Das **Antwortobjekt** des Servers. Enthält Status, Header und Inhalt.                                          | `const response = ...`        |
| `response.ok`     | `true`, wenn der Status zwischen 200 und 299 liegt, sonst `false`.                                             | `if (!response.ok)`           |
| `response.status` | Die Statuszahl: `200` ok, `404` nicht gefunden, `500` Serverfehler.                                            | `"Status " + response.status` |
| `response.json()` | Liest den Inhalt und wandelt **JSON-Text in JavaScript-Daten** um. Dauert, daher `await`.                      | `await response.json()`       |

Wichtige Statuscodes:

| Code  | Bedeutung                                     |
| ----- | --------------------------------------------- |
| `200` | Alles gut                                     |
| `404` | Nicht gefunden                                |
| `500` | Fehler im Server (z. B. Ordner `notes` fehlt) |

## Daten und Schleifen

| Begriff                     | Bedeutung                                                                          | Beispiel                  |
| --------------------------- | ---------------------------------------------------------------------------------- | ------------------------- |
| `names`                     | Hier ein **Array** (Liste): `["a.md", "b.pdf"]`                                    | `const names = ...`       |
| `names.length`              | Anzahl der Einträge. `0` = leer.                                                   | `if (names.length === 0)` |
| `for (const name of names)` | **Schleife**: Der Block läuft einmal pro Eintrag, `name` ist jeweils der aktuelle. | siehe app.js              |
| `===`                       | **Streng gleich**: gleicher Wert und gleicher Typ. Immer statt `==` verwenden.     | `x === 0`                 |
| `!`                         | **Nicht**: dreht `true`/`false` um.                                                | `!response.ok`            |
| `+` bei Text                | Klebt Textstücke zusammen.                                                         | `"/api/notes/" + name`    |
| `return`                    | Beendet die Funktion sofort.                                                       | `return;`                 |

## Fehlerbehandlung

| Begriff                   | Bedeutung                                                         |
| ------------------------- | ----------------------------------------------------------------- |
| `try { }`                 | Ablauf, bei dem etwas schiefgehen kann.                           |
| `throw new Error("Text")` | Löst absichtlich einen Fehler aus und springt sofort zum `catch`. |
| `catch (error) { }`       | Fängt den Fehler auf. `error.message` enthält den Text.           |

## Sonstiges

| Begriff                 | Bedeutung                                                            | Beispiel                                    |
| ----------------------- | -------------------------------------------------------------------- | ------------------------------------------- |
| `encodeURIComponent(x)` | Macht Text URL-tauglich. Leerzeichen wird zu `%20`, `ä` zu `%C3%A4`. | `encodeURIComponent("a b.md")` → `a%20b.md` |

# HTML in index.html erklärt

HTML beschreibt die **Struktur** einer Seite: Was ist eine Überschrift, was ein Absatz, was eine Liste? Das Aussehen (CSS) und das Verhalten (JavaScript) kommen aus anderen Dateien.

## Aufbau: Tags und Attribute

```html
<a href="seite.html">Klick mich</a>
```

| Teil                | Bedeutung                                                            |
| ------------------- | -------------------------------------------------------------------- |
| `<a>`               | **Öffnender Tag**: Hier beginnt ein Element                          |
| `</a>`              | **Schließender Tag**: Hier endet es (mit `/`)                        |
| `Klick mich`        | **Inhalt** des Elements                                              |
| `href="seite.html"` | **Attribut**: Zusatzinfo im öffnenden Tag, in der Form `name="wert"` |

Ein ganzes Stück (öffnender Tag, Inhalt, schließender Tag) heißt **Element**. Elemente können ineinander stecken, das ergibt die Baumstruktur (das DOM, das JavaScript später ansprechen kann).

Manche Tags haben keinen Inhalt und brauchen keinen schließenden Tag, z. B. `<meta>` und `<link>`.

## Grundgerüst

| Code               | Bedeutung                                                                                                           |
| ------------------ | ------------------------------------------------------------------------------------------------------------------- |
| `<!DOCTYPE html>`  | Sagt dem Browser: "Das ist modernes HTML." Muss ganz oben stehen.                                                   |
| `<html lang="de">` | Wurzel, umschließt alles. `lang="de"` verrät, dass die Seite deutsch ist (wichtig für Screenreader und Übersetzer). |
| `<head>`           | **Kopfbereich**: Infos über die Seite, wird selbst **nicht angezeigt**.                                             |
| `<body>`           | **Sichtbarer Bereich**: Alles, was man auf der Seite sieht.                                                         |

## Im head

| Code                                       | Bedeutung                                                                                         |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| `<meta charset="UTF-8">`                   | Zeichensatz. Ohne ihn werden `ä`, `ö`, `ü` oft falsch dargestellt.                                |
| `<title>Meine Notizen</title>`             | Text im **Browser-Tab**.                                                                          |
| `<link rel="stylesheet" href="style.css">` | Bindet die CSS-Datei ein. `rel="stylesheet"` sagt, was für eine Verknüpfung es ist, `href` wohin. |
| `<script src="app.js" defer></script>`     | Bindet die JavaScript-Datei ein. `src` ist der Dateipfad.                                         |

### Was bedeutet defer?

Der Browser liest HTML von oben nach unten. Läge das Script ohne `defer` im `head`, würde es starten, **bevor** `<ul id="notes-list">` existiert. `getElementById` fände dann nichts. `defer` heißt: "Lade die Datei sofort, führe sie aber erst aus, wenn die ganze Seite gelesen wurde."

## Im body

| Code             | Bedeutung                                                                                                        |
| ---------------- | ---------------------------------------------------------------------------------------------------------------- |
| `<h1>`           | **Hauptüberschrift**. Es gibt `h1` bis `h6`, absteigend nach Wichtigkeit. Pro Seite normalerweise nur eine `h1`. |
| `<p>`            | **Absatz** (paragraph).                                                                                          |
| `<ul>`           | **Ungeordnete Liste** (unordered list), standardmäßig mit Punkten.                                               |
| `<li>`           | **Listeneintrag** (list item). Gehört in ein `<ul>` oder `<ol>`.                                                 |
| `<a href="...">` | **Link** (anchor). Ziel steht in `href`.                                                                         |

Weitere nützliche Tags, die du bisher nicht brauchst:

| Tag                                       | Bedeutung                                      |
| ----------------------------------------- | ---------------------------------------------- |
| `<ol>`                                    | Nummerierte Liste                              |
| `<div>`                                   | Neutraler Container, um Bereiche zu gruppieren |
| `<span>`                                  | Neutraler Container innerhalb von Text         |
| `<img src="bild.png" alt="Beschreibung">` | Bild                                           |
| `<button>`                                | Knopf                                          |
| `<br>`                                    | Zeilenumbruch                                  |

## Das Attribut id

```html
<p id="status">Lade Notizen ...</p>
<ul id="notes-list"></ul>
```

`id` ist ein **eindeutiger Name** für ein Element. Er darf auf einer Seite nur einmal vorkommen. JavaScript findet das Element darüber:

```javascript
document.getElementById("status");
```

Die Liste ist absichtlich leer. Sie ist ein **Platzhalter**, den `app.js` später mit Links füllt.

## Kommentare

```html
<!-- Dieser Text wird nicht angezeigt -->
```

## Wie HTML, CSS und JS zusammenfinden

```
index.html
   ├─ <link ... href="style.css">   →  lädt das Aussehen
   ├─ <script src="app.js">         →  lädt das Verhalten
   └─ <body>
        ├─ <h1>                      Überschrift
        ├─ <p id="status">           Platzhalter für Meldungen   ← JS schreibt hier hinein
        └─ <ul id="notes-list">      Platzhalter für Links       ← JS füllt die Liste
```

## Übersicht: deine index.html Zeile für Zeile

| Zeile                         | Aufgabe                                        |
| ----------------------------- | ---------------------------------------------- |
| `<!DOCTYPE html>`             | Modernes HTML ankündigen                       |
| `<html lang="de">`            | Wurzel, Sprache Deutsch                        |
| `<meta charset="UTF-8">`      | Umlaute korrekt darstellen                     |
| `<title>`                     | Text im Tab                                    |
| `<link rel="stylesheet" ...>` | CSS laden                                      |
| `<script src="app.js" defer>` | JS laden, erst nach dem Seitenaufbau ausführen |
| `<h1>`                        | Überschrift "Meine Notizen"                    |
| `<p id="status">`             | Statusmeldung, die JS ändert                   |
| `<ul id="notes-list">`        | Leere Liste, die JS mit Links füllt            |

## Kleine Übung

Füge im `body` unter der Überschrift einen eigenen Absatz ein:

```html
<p>Hier liegen meine <strong>wichtigen</strong> Notizen.</p>
```

`<strong>` macht den Text fett und kennzeichnet ihn als wichtig. Lade die Seite neu (`Strg+F5`) und schau, was passiert. Danach kannst du in `style.css` eine Regel `p { color: gray; }` ergänzen und den Effekt sehen.
