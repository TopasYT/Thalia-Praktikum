# Spezifikation: `shx` aus NotesFrontend entfernen

Datum: 2026-11-27

## Ziel

Das Kopieren des Frontend-Builds nach `SpringbootServer/src/main/resources/static/notes/`
erledigen die Skripte `build.sh`/`build.bat` und `start.sh`/`start.bat` selbst, mit
Bordmitteln des jeweiligen Systems. Die Dev-Dependency `shx` (und damit `shelljs`) fällt weg.

## Begründung

- `shx` dient nur dazu, `rm`/`mkdir`/`cp` plattformunabhängig zu machen.
- Es gibt aber ohnehin je ein `.sh`- und ein `.bat`-Skript, die getrennt gepflegt werden.
  Dort kann der Kopierschritt nativ stehen (`rm`/`cp` bzw. `rmdir`/`xcopy`).
- Weniger Abhängigkeiten heißt weniger Angriffsfläche in der Lieferkette. `shx` 0.4.0 bringt
  `shelljs` 0.9.2 mit und wird kaum noch gepflegt.

## Umfang

**`NotesFrontend/package.json`**

- Skripte `deploy` und `build:deploy` entfernen.
- `shx` aus `devDependencies` entfernen.

**`NotesFrontend/package-lock.json`**

- Einträge für `shx` und `shelljs` entfernen (über `npm uninstall shx`, also mit Änderung an
  `node_modules`).

**`SpringbootServer/build.sh` und `start.sh`**

- `npm run build:deploy` ersetzen durch `npm run build` und danach:
  `static/notes` löschen, neu anlegen, `dist/.` hineinkopieren (`rm -rf`, `mkdir -p`, `cp -r`).

**`SpringbootServer/build.bat` und `start.bat`**

- Wie oben, mit `rmdir /s /q` und `xcopy /e /i /q /y`. Fehler führen wie bisher zu `:error`.

**Doku**

- `NotesFrontend/README.md`: Abschnitt „Nur das Frontend bauen und einspielen“
  (`npm run build:deploy`, Erwähnung von `shx`) und Tabellenzeile „Skripte `deploy` und
  `build:deploy` (mit `shx`)“ anpassen.
- `README.md` im Repo-Root: Satz „…über `npm run build:deploy` in `NotesFrontend/`“ anpassen.

## Bleibt unverändert

- Verhalten: Es wird nur `static/notes/` geleert, Minesweeper-Dateien bleiben unangetastet.
- `pom.xml`, `ui5*.yaml`, alle übrigen npm-Skripte.

## Folge

- `npm run build:deploy` gibt es nicht mehr. Wer nur das Frontend neu einspielen will, nutzt
  `start`/`build` oder kopiert `dist/` von Hand.
  Alternative, falls das gebraucht wird: ein kleines Skriptpaar
  `SpringbootServer/deploy-frontend.sh`/`.bat`, das `start` und `build` aufrufen. Das
  vermeidet auch, dass der Kopierschritt viermal dasteht. Standard ist erst mal ohne.
