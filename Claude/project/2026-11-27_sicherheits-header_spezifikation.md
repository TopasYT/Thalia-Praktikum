# Spezifikation: Sicherheits-Header im Spring-Boot-Server

Datum: 2026-11-27

## Ziel

Der Spring-Boot-Server setzt bei **jeder** Antwort (REST-API, Notizen-App, Minesweeper,
Fehlerseiten) dieselben Sicherheits-Header wie die Go-Funktion `setDefaultResponseHeaders`.
Wo die Go-Vorlage nicht zu diesem Server passt, weicht die Umsetzung bewusst ab (siehe unten).

## Umsetzung

- Neue Klasse `SpringbootServer/src/main/java/com/example/demo/SecurityHeadersFilter.java`:
  ein Servlet-Filter (`OncePerRequestFilter`, als `@Component` registriert), der die Header
  setzt, bevor die Anfrage weiterläuft.
- **Kein** Spring Security: Das würde eine neue Abhängigkeit und standardmäßig eine
  Login-Seite für alles mitbringen. Der Filter kommt mit `spring-boot-starter-web` aus,
  die `pom.xml` bleibt unverändert.

## Header

| Header                              | Wert          | Bemerkung                                                          |
| ----------------------------------- | ------------- | ------------------------------------------------------------------ |
| `Cross-Origin-Opener-Policy`        | `same-origin` | wie Go                                                             |
| `Cross-Origin-Resource-Policy`      | `same-origin` | wie Go. Bilder/Audio kommen vom selben Server, passt.              |
| `Origin-Agent-Cluster`              | `?1`          | wie Go                                                             |
| `Referrer-Policy`                   | `no-referrer` | wie Go                                                             |
| `X-DNS-Prefetch-Control`            | `off`         | wie Go                                                             |
| `X-Download-Options`                | `noopen`      | wie Go                                                             |
| `X-Frame-Options`                   | `SAMEORIGIN`  | wie Go                                                             |
| `X-Permitted-Cross-Domain-Policies` | `none`        | wie Go                                                             |
| `X-XSS-Protection`                  | `0`           | wie Go (alter XSS-Filter der Browser absichtlich aus)              |
| `X-Content-Type-Options`            | `nosniff`     | **neu**, fehlt in der Go-Vorlage, ist aber Standard bei Helmet & Co |

## Bewusste Abweichungen von der Go-Vorlage

- **`Access-Control-Allow-Origin` entfällt.** App und API liegen auf demselben Origin
  (`localhost:8080`). Im Dev-Modus leitet der UI5-Server `/api` per Proxy weiter, der Browser
  sieht also auch dort keinen fremden Origin. CORS wird nicht gebraucht. Ohne den Header ist
  es strenger, und es muss kein Host/Port im Code stehen.
- **`X-Content-Type-Options` im `NotesController` entfällt**, weil der Filter ihn für alle
  Antworten setzt (sonst stünde er bei Medien doppelt in der Antwort). Die dortige
  `Content-Security-Policy` mit `sandbox` für Medien bleibt.

## Nicht im Umfang

- **Globale `Content-Security-Policy`:** OpenUI5 braucht je nach Modul Ausnahmen
  (z. B. `unsafe-eval`, Inline-Styles). Das wäre ein eigenes Thema mit Test aller Ansichten.
- **`Strict-Transport-Security`:** Der Server läuft nur über HTTP auf localhost. HSTS wirkt
  nur bei HTTPS.

## Prüfung

- `mvn package` baut fehlerfrei.
- Server im Hintergrund starten und mit `curl -I` prüfen, dass die Header kommen bei:
  `/notes/`, `/minesweeper.html`, `/api/...` (eine Liste) und einer Medien-Datei (dort genau
  ein `X-Content-Type-Options` plus die `sandbox`-CSP).
- Kurztest im Browser (durch dich): Notizen-App inkl. Medien-Vorschau und Minesweeper laufen.

## Betroffene Dateien

- neu: `SpringbootServer/src/main/java/com/example/demo/SecurityHeadersFilter.java`
- geändert: `SpringbootServer/src/main/java/com/example/demo/NotesController.java` (eine Zeile)
- ggf. kurzer Absatz in `README.md` (Repo-Root)
