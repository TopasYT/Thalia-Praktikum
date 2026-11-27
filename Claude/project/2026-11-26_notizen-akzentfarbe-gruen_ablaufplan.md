# Ablaufplan: Grüne Akzentfarbe (dunkelgrün hell, pastellgrün dunkel)

Datum: 2026-11-26
Gehört zu: `2026-11-26_notizen-akzentfarbe-gruen_spezifikation.md`
Status: umgesetzt am 2026-11-26 (Prüfung im Browser durch den Nutzer steht aus)

**Annahme zu den offenen Fragen der Spezifikation:** Ohne andere Angabe gelten die vorgeschlagenen Farbwerte
(`#1b6b3a` hell, `#9ee2b4` dunkel). Feste Farbwerte sind nur in `accent.css` erlaubt.

Pfade relativ zu `Thalia-Praktikum/NotesFrontend/`.

## Ergänzung zur Spezifikation (beim Planen geprüft)

Die Controls von `sap.m` nutzen fast überall `var(--sap…)`. Damit greift das Überschreiben der Variablen.
An **wenigen Stellen** steht das Blau jedoch fest im CSS von `sap.m`. In dieser App betrifft das nur das
**Select** (Typfilter) im gedrückten Zustand: `.sapMSltPressed`, `.sapMInputBaseIconPressed`.
Alle übrigen festen Blau-Stellen gehören zu Controls, die die App nicht nutzt, z. B. Kalender, Switch und
SegmentedButton. Für die zwei betroffenen Stellen kommen in `accent.css` zwei kurze Regeln dazu. Sie verwenden
ebenfalls nur `var(--thaliaAccent…)`.

---

## Schritt 1: Variablen ermitteln (Hilfsskript, nicht im Projekt)

Ein Python-Skript im Scratchpad liest diese Dateien:

- `../SpringbootServer/src/main/resources/static/notes/resources/sap/ui/core/themes/sap_horizon/library.css`
- `…/sap_horizon_dark/library.css`

Pro Theme sammelt es alle `--sap…`-Variablen, deren Wert einer der Blautöne ist:

- hell: `#0070f2`, `#0064d9`, `#0057d2`, `#0032a5`, `#d1efff`, `#ebf8ff`
- dunkel: `#0070f2`, `#0064d9`, `#4db1ff`, `#008fff`, `#9ad3ff`, `#0057d2`, `#d1efff`, `#ebf8ff`

Dazu kommt im dunklen Theme `--sapList_SelectionBackgroundColor` (`#1d2d3e`, Navy).

**Nicht** übernommen werden Variablen dieser Gruppen. Sie sollen blau bleiben bzw. kommen in der App nicht vor:

- `--sapInformation…`, `--sapInformative…`, `--sapIndicationColor…`: Status „Info“
- `--sapAccentColor…`, `--sapAvatar…`, `--sapLegend…`, `--sapChart…`: Farbpaletten
- `--sapContent_Illustrative_Color…`: Illustrationen
- `--sapShell…`: Launchpad-Shell, nicht genutzt

Ausgabe: die Liste der Variablen mit ihrem alten Wert, je Theme.

## Schritt 2: Zuordnung zu den Grundtönen

Jede gefundene Variable bekommt einen Grundton. Grundlage ist der alte Wert. Bei mehrdeutigen Werten entscheidet
der Name der Variablen:

| alter Wert (hell)                                      | → Grundton            |
| ------------------------------------------------------ | --------------------- |
| `#0070f2`                                              | `--thaliaAccent`      |
| `#0064d9`, Name enthält `Hover`/`Active` + `Background` | `--thaliaAccentHover` |
| `#0064d9` sonst (Text, Link, Icon, Rahmen)             | `--thaliaAccentText`  |
| `#0057d2`                                              | `--thaliaAccentHover` |
| `#0032a5`                                              | `--thaliaAccentFocus` |
| `#d1efff`, `#ebf8ff`                                   | `--thaliaAccentSoft`  |

| alter Wert (dunkel)                         | → Grundton            |
| ------------------------------------------- | --------------------- |
| `#0070f2`                                   | `--thaliaAccent`      |
| `#0064d9`, `#0057d2`                        | `--thaliaAccentHover` |
| `#4db1ff`, `#008fff`                        | `--thaliaAccentText`  |
| `#9ad3ff`                                   | `--thaliaAccentFocus` |
| `#d1efff`, `#ebf8ff`, `#1d2d3e` (Selection) | `--thaliaAccentSoft`  |

**Schrift auf Akzent:** Für jede Variable `…_Background`, die auf `--thaliaAccent` oder `--thaliaAccentHover`
umgestellt wird, wird die passende `…_TextColor` gesucht, z. B. `--sapButton_Emphasized_TextColor`. Sie bekommt
`--thaliaOnAccent`. Im hellen Theme ist das Weiß wie bisher, im dunklen ein dunkles Grün.

Das Ergebnis der Zuordnung prüfe ich von Hand. Auffällige Variablen bekommen einen Kommentar.

## Schritt 3: `webapp/css/accent.css` anlegen

Aufbau:

```css
/* Eigene Akzentfarbe statt Horizon-Blau.
   Einzige Datei mit festen Farbwerten (Ausnahme, siehe README).
   UI5 setzt am <html> die Klasse sapUiTheme-<theme> und tauscht sie beim Umschalten,
   dadurch greifen die Farben live. "html.klasse" ist spezifischer als ":root" der Themes. */

/* ---------- Hell: Dunkelgrün ---------- */
html.sapUiTheme-sap_horizon {
  /* Grundtöne (nur hier feste Farben) */
  --thaliaAccent: #1b6b3a;
  --thaliaAccentHover: #155a30;
  --thaliaAccentText: #1b6b3a;
  --thaliaAccentFocus: #0f4223;
  --thaliaAccentSoft: #e6f4ea;
  --thaliaOnAccent: #ffffff;

  /* Horizon-Variablen → Grundtöne (Liste aus Schritt 1/2) */
  --sapBrandColor: var(--thaliaAccent);
  --sapButton_Emphasized_Background: var(--thaliaAccent);
  /* … */
}

/* ---------- Dunkel: Pastellgrün ---------- */
html.sapUiTheme-sap_horizon_dark {
  --thaliaAccent: #9ee2b4;
  /* … */
}

/* Stellen, an denen sap.m das Blau fest im CSS hat (nur Select gedrückt) */
html.sapUiTheme-sap_horizon .sapMSltPressed …,
html.sapUiTheme-sap_horizon_dark .sapMSltPressed … { …: var(--thaliaAccent…); }
```

- Die Variablen sind nach Gruppen sortiert (Button, Link, List, Field, Content usw.), jede Gruppe hat einen kurzen Kommentar.
- Die genauen Selektoren und Eigenschaften der Select-Regeln übernehme ich aus der `library.css` von `sap.m`.

## Schritt 4: `webapp/manifest.json`

Unter `sap.ui5/resources/css` wird die Datei **nach** `style.css` eingetragen:

```diff
         {
           "uri": "css/style.css"
-        }
+        },
+        {
+          "uri": "css/accent.css"
+        }
```

## Schritt 5: `README.md`

- Abschnitt „Hell-/Dunkelmodus“: Akzentfarbe beschreiben (welche Farbe in welchem Theme, wo sie steht, wie man sie ändert:
  nur die 6 Grundtöne anpassen).
- Tabelle „Abweichungen von der Vorlage“: eine Zeile „Feste Farbwerte nur in `css/accent.css`“ mit Begründung.
- Den Satz in der Tabelle „Aufbau von `webapp/`“ zu `css/style.css` lassen und `css/accent.css` ergänzen.

## Schritt 6: Prüfen

```bash
npm run check-all
```

Danach ein Prüfskript im Scratchpad gegen `webapp/css/accent.css` und die Theme-Dateien:

1. Jede überschriebene `--sap…`-Variable existiert im jeweiligen Theme. Damit sind Tippfehler ausgeschlossen.
2. Keiner der alten Blautöne steht in `accent.css`.
3. Jede in Schritt 1 gefundene Variable ist in `accent.css` enthalten, außer den ausgeschlossenen Gruppen.
4. Kontrast nach WCAG, berechnet aus den Hex-Werten:
   - `--thaliaOnAccent` auf `--thaliaAccent` und auf `--thaliaAccentHover`: mindestens 4,5:1
   - `--thaliaAccentText` auf `--sapBackgroundColor`, `--sapList_Background` und `--thaliaAccentSoft`: mindestens 4,5:1
   - `--thaliaAccentFocus` gegen `--sapBackgroundColor`: mindestens 3:1 (Fokusrahmen)

   Fällt ein Wert durch, wird der Grundton etwas angepasst (heller oder dunkler, gleicher Farbton). Ich melde es dir.

## Schritt 7: Bauen und einspielen

```bash
export UI5_DATA_DIR=$TMPDIR/ui5-data   # nur in der Claude-Sandbox nötig
npm run build:deploy
```

## Schritt 8: Mit curl prüfen

Den Test-Server wie bisher auf Port 18081 mit `mvn -o spring-boot:run` starten:

| Prüfung                                   | Erwartung                                                     |
| ----------------------------------------- | ------------------------------------------------------------- |
| `GET /notes/css/accent.css`               | 200, enthält `sapUiTheme-sap_horizon` und `sapUiTheme-sap_horizon_dark` |
| `GET /notes/manifest.json`                | enthält `css/accent.css`                                      |
| `GET /notes/`, `GET /api/notes`, `GET /minesweeper.html` | 200                                            |

Danach wird der Server beendet.

## Schritt 9: Ergebnis melden

- Ergebnis der Prüfungen an dich, inklusive der Kontrastwerte und der Zahl der umgestellten Variablen.
- Spezifikation und Ablaufplan bekommen den Status „umgesetzt“.
- Du startest `./start.sh` neu, drückst Strg+F5 und prüfst in beiden Modi:
  - Knöpfe, Links in den Breadcrumbs, Auswahl und Hover in der Tabelle sowie Fokus in der Suche sind grün.
  - Die Schrift auf grünen Knöpfen ist gut lesbar.
  - Beim Umschalten des Systems wechselt die Farbe ohne Neuladen.
  - Siehst du irgendwo noch Blau, sag mir die Stelle. Ich ergänze dann die Variable.

## Risiken

- **Übersehene Stellen:** Ohne Browser kann ich nicht sehen, ob irgendwo doch noch Blau auftaucht, etwa bei einem
  Fokusrahmen in einem Sonderfall. Das wäre ein kleiner Nachtrag in `accent.css`.
- **UI5-Update:** Bei einer neuen OpenUI5-Version können Variablen dazukommen oder sich umbenennen.
  Das Prüfskript aus Schritt 6 lässt sich dann erneut verwenden.

## Nicht Teil des Plans

- Kein eigenes UI5-Theme, keine Änderung an `index.html` und `ThemeHandler.ts`.
- Statusfarben (Erfolg, Warnung, Fehler, Info) bleiben unverändert.
- Backend und Minesweeper bleiben unverändert.
- Kein Commit.
