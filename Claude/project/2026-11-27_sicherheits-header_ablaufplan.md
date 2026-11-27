# Ablaufplan: Sicherheits-Header im Spring-Boot-Server

Datum: 2026-11-27 · Spezifikation: `2026-11-27_sicherheits-header_spezifikation.md`

## 1. Filter-Klasse anlegen

Neue Datei `SpringbootServer/src/main/java/com/example/demo/SecurityHeadersFilter.java`:

- `@Component`, erbt von `OncePerRequestFilter` (Spring registriert ihn damit automatisch
  für alle Anfragen, auch für Fehlerseiten).
- Die Header stehen als feste `Map` (in fester Reihenfolge) in der Klasse, mit je einem
  kurzen Kommentar, wofür der Header gut ist (Stil wie im übrigen Code: Deutsch, für
  Einsteiger lesbar).
- In `doFilterInternal`: alle Header mit `response.setHeader(...)` setzen, danach
  `filterChain.doFilter(request, response)`.
- Kopfkommentar: Herkunft (Go-Vorlage), warum kein `Access-Control-Allow-Origin` und warum
  keine globale CSP.

## 2. `NotesController` anpassen

- Zeile `.header("X-Content-Type-Options", "nosniff")` (Z. 114) entfernen.
- Kommentar darüber (Z. 107–110) anpassen: `nosniff` kommt jetzt aus dem
  `SecurityHeadersFilter`, hier bleibt nur die `sandbox`-CSP.

## 3. Bauen

- `mvn -q package -DskipTests` in `SpringbootServer/` → muss fehlerfrei durchlaufen.
- Vorher prüfen, ob `static/notes/` noch vom letzten Build da ist (sonst 404 bei `/notes/`,
  das ist kein Fehler des Filters).

## 4. Header prüfen (in einem Befehl, wegen Sandbox)

Server im Hintergrund starten (`java -jar target/demo-server-1.0.0.jar`), warten bis Port
8080 antwortet, dann `curl -sI` auf:

| URL                                          | Erwartung                                                        |
| -------------------------------------------- | ---------------------------------------------------------------- |
| `/notes/`                                    | 200, alle 10 Header                                              |
| `/minesweeper.html`                          | 200, alle 10 Header                                              |
| `/api/notes`                                 | 200, alle 10 Header, **kein** `Access-Control-Allow-Origin`      |
| `/api/notes/Images/<Bild>?inline=true`       | 200, alle 10 Header, `nosniff` genau **einmal**, `sandbox`-CSP   |
| `/gibt-es-nicht`                             | 404, alle 10 Header (Fehlerseite)                                |
| `/`                                          | 302 nach `/notes/`, alle 10 Header                               |

Danach Server beenden.

## 5. Doku

- `README.md` (Repo-Root): kurzer Absatz „Sicherheits-Header“ mit Verweis auf
  `SecurityHeadersFilter.java` und den beiden bewussten Abweichungen (kein CORS-Header,
  keine globale CSP).

## 6. Abschluss

- Ergebnis der Prüfung berichten (Header-Ausgabe zu einer URL als Beispiel).
- Offener Punkt für dich: Klicktest im Browser (Notizen inkl. Bild-/Audio-Vorschau,
  Minesweeper). Kein Commit.
