# Spezifikation: Grüne Akzentfarbe (dunkelgrün hell, pastellgrün dunkel)

Datum: 2026-11-26
Status: umgesetzt am 2026-11-26 (Prüfung im Browser durch den Nutzer steht aus)

## Ziel

Die Akzentfarbe der Notizen-App ist heute das Horizon-Blau. Sie wird ersetzt:

| Theme                         | Akzentfarbe heute | neu             |
| ----------------------------- | ----------------- | --------------- |
| hell (`sap_horizon`)          | Blau `#0070f2`    | **Dunkelgrün**  |
| dunkel (`sap_horizon_dark`)   | Hellblau `#4db1ff`| **Pastellgrün** |

„Akzentfarbe“ meint alles, was heute blau ist:

- hervorgehobene Knöpfe (z. B. „Schließen“ in der Vorschau)
- Links (Breadcrumbs)
- Auswahl und Hover-Markierung in Tabelle und Select
- Fokusrahmen, Rahmen beim Fokus in Eingabefeldern (Suche)
- aktive Icons, Ladeanzeige (Busy-Indicator)

Alles andere bleibt, wie es ist: Hintergründe, Text, Rahmen sowie die Statusfarben Rot, Orange, Grün und Info.
Das automatische Umschalten zwischen Hell und Dunkel funktioniert weiter wie bisher, auch zur Laufzeit.

## Heutiger Stand (geprüft)

- Die Farben kommen als CSS-Variablen aus den Horizon-Themes, z. B. `--sapBrandColor`, `--sapHighlightColor`,
  `--sapLinkColor` und `--sapButton_Emphasized_Background`.
- In den Themes sind diese Werte **fest ausgerechnet**. Ändert man nur `--sapBrandColor`, ändert sich fast nichts.
  Es hängen pro Theme etwa **90 Variablen** an den Blautönen:
  - hell: z. B. `#0070f2` (23×), `#0064d9` (54×), `#0032a5`, `#0057d2`, `#d1efff`, `#ebf8ff`
  - dunkel: z. B. `#4db1ff` (57×), `#008fff`, `#9ad3ff`, `#0070f2`
- UI5 setzt am `<html>`-Element die Klasse `sapUiTheme-sap_horizon` bzw. `sapUiTheme-sap_horizon_dark`
  und tauscht sie beim Umschalten aus. Daran lassen sich die Farben je Theme festmachen.

## Lösung (Empfehlung): Theme-Variablen überschreiben

Eine neue Datei `NotesFrontend/webapp/css/accent.css`, die zusätzlich zu `style.css` im Manifest eingebunden wird:

1. **Farben stehen genau einmal da:** pro Theme 5 Grundtöne als eigene Variablen:
   - `--thaliaAccent`: Hauptfarbe
   - `--thaliaAccentHover`: dunkler bzw. heller beim Hovern
   - `--thaliaAccentText`: Akzent als Schrift- bzw. Linkfarbe, gut lesbar auf dem Hintergrund
   - `--thaliaAccentFocus`: Fokusrahmen
   - `--thaliaAccentSoft`: zarter Hintergrund für Auswahl und Hover
   - Dazu im dunklen Theme `--thaliaOnAccent`: Schrift **auf** Pastellgrün, nämlich dunkel, weil Weiß auf Pastell kaum lesbar ist
2. **Alle betroffenen `--sap…`-Variablen** zeigen dann auf diese Grundtöne, z. B.:
   ```css
   html.sapUiTheme-sap_horizon_dark {
     --thaliaAccent: #9ee2b4;
     …
     --sapButton_Emphasized_Background: var(--thaliaAccent);
     --sapLinkColor: var(--thaliaAccentText);
     …
   }
   ```
   Der Selektor `html.sapUiTheme-…` ist spezifischer als das `:root` der Themes. Die Werte greifen also
   unabhängig von der Ladereihenfolge und schalten mit dem Theme live um.
3. Welche Variablen das genau sind, wird automatisch aus den Theme-Dateien ermittelt: alle Variablen mit einem
   der Blautöne. Die Liste steht dann von Hand gepflegt und kommentiert in `accent.css`.

**Vorgeschlagene Farbwerte** (Kontrast nach WCAG mindestens 4,5:1 für Text, wird beim Umsetzen nachgerechnet):

| Grundton              | hell (Dunkelgrün) | dunkel (Pastellgrün) |
| --------------------- | ----------------- | -------------------- |
| `--thaliaAccent`      | `#1b6b3a`         | `#9ee2b4`            |
| `--thaliaAccentHover` | `#155a30`         | `#b6ebc7`            |
| `--thaliaAccentText`  | `#1b6b3a`         | `#9ee2b4`            |
| `--thaliaAccentFocus` | `#0f4223`         | `#c8f2d5`            |
| `--thaliaAccentSoft`  | `#e6f4ea`         | `#1f3327`            |
| `--thaliaOnAccent`    | `#ffffff`         | `#0e2416`            |

### Verworfene Alternative: eigenes UI5-Theme

Ein eigenes Theme (z. B. `thalia_horizon` und `thalia_horizon_dark`) auf Basis von Horizon, gebaut aus LESS, wäre der
„offizielle“ Weg. Dafür bräuchte es aber ein zusätzliches Theme-Bibliotheksprojekt, neue Theme-Namen in `index.html`
und im `ThemeHandler` sowie einen längeren Build. Für eine Akzentfarbe ist das zu viel Aufwand.

## Abweichung von einer früheren Vorgabe

Beim Umbau auf OpenUI5 hieß es: **„kein CSS mit festen Farben“**. Eine eigene Akzentfarbe geht nicht ohne
feste Farbwerte. Die Ausnahme bleibt deshalb eng begrenzt:

- Feste Farbwerte stehen **nur** in `accent.css`, pro Theme 6 Grundtöne an einer Stelle.
- Alles andere (`style.css`, Views) nutzt weiter nur `var(--sap…)`.
- Die Abweichung wird im README in der Tabelle „Abweichungen“ vermerkt.

## Betroffene Dateien

| Datei                                | Änderung                                                    |
| ------------------------------------ | ----------------------------------------------------------- |
| `NotesFrontend/webapp/css/accent.css` | **neu**: Grundtöne und Zuordnung der `--sap…`-Variablen je Theme |
| `NotesFrontend/webapp/manifest.json` | `accent.css` unter `sap.ui5/resources/css` eintragen         |
| `NotesFrontend/README.md`            | Abschnitt Hell-/Dunkelmodus ergänzen, Abweichung vermerken   |

Nicht geändert: Backend, Minesweeper (eigene Seite, eigenes CSS), `index.html`, `ThemeHandler.ts` und die
Statusfarben (Erfolg, Warnung, Fehler, Info).

## Hinweis

Die Erfolgsfarbe von Horizon hell ist schon ein Dunkelgrün (`#256f3a`), also sehr nah am neuen Akzent.
In der App kommt sie heute kaum vor, sie kann aber in Meldungen auftauchen. Ich lasse sie unverändert.

## Prüfung (Abnahme)

- `npm run check-all` läuft ohne Fehler, ebenso `npm run build:deploy`.
- Ein kleines Skript prüft automatisch:
  - In der gebauten `accent.css` steht kein einziger der alten Blautöne mehr als Wert.
  - Jede überschriebene `--sap…`-Variable gibt es im jeweiligen Theme wirklich (keine Tippfehler).
  - Der Kontrast der Paare Text/Hintergrund ist mindestens 4,5:1, zum Beispiel Button-Text auf Akzent und Link auf Seitenhintergrund.
- Mit curl: `/notes/css/accent.css` wird mit Status 200 ausgeliefert, und das Manifest enthält die Datei.
- Im Browser (prüft der Nutzer):
  - Hell: Knöpfe, Links, Auswahl und Fokus sind dunkelgrün.
  - Dunkel: dieselben Stellen sind pastellgrün, und die Schrift auf grünen Knöpfen ist gut lesbar.
  - Beim Umschalten des Systems wechselt die Farbe ohne Neuladen.
  - Irgendwo noch Blau? Wenn ja: Stelle melden, die Variable wird dann ergänzt.

## Offene Fragen

1. **Farbtöne:** Passen die vorgeschlagenen Werte (`#1b6b3a` hell, `#9ee2b4` dunkel)? Oder hast du konkrete
   Wunschfarben, zum Beispiel aus dem Thalia-Design?
2. **Ausnahme „feste Farben“** nur in `accent.css`: Ist das so in Ordnung?
