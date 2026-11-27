# Thalia-Praktikum

| Ordner              | Inhalt                                                                              |
| ------------------- | ----------------------------------------------------------------------------------- |
| `SpringbootServer/` | Spring-Boot-Backend (Maven): Notizen-API, Minesweeper, Auslieferung der Notizen-App |
| `NotesFrontend/`    | OpenUI5-Oberfläche der Notizen-App, eigenständiges npm-Projekt                      |
| `Cardcremental/`    | Kartenspiel (Python/tkinter)                                                        |
| `ADHS-Apps/`        | Weitere Apps                                                                        |

## Notizen-App: Frontend neben dem Backend

```
Thalia-Praktikum/
├── SpringbootServer/
│   └── src/main/resources/static/
│       ├── minesweeper.*      ← Minesweeper (unabhängig)
│       └── notes/             ← Build-Output von NotesFrontend (nicht im Git)
└── NotesFrontend/             ← UI5-Quellcode, package.json, ui5.yaml
```

Das UI5-Projekt liegt bewusst **neben** dem Backend und nicht darin. Ins Backend
gelangt nur der fertige Build (`NotesFrontend/dist/`), den die Skripte in `SpringbootServer/`
nach `static/notes/` kopieren.

Der Build-Output (`static/notes/`) ist nicht im Git. Die Skripte in `SpringbootServer/`
bauen deshalb immer zuerst das Frontend und danach das Backend:

| Linux / macOS               | Windows                      | Was passiert                                                              |
| --------------------------- | ---------------------------- | ------------------------------------------------------------------------- |
| `SpringbootServer/start.sh` | `SpringbootServer\start.bat` | Frontend bauen und einspielen, Backend starten → http://localhost:8080/   |
| `SpringbootServer/build.sh` | `SpringbootServer\build.bat` | Frontend bauen und einspielen, JAR bauen → `target/demo-server-1.0.0.jar` |

Voraussetzungen: Node.js/npm, Maven und Java im PATH.

Frontend-Entwicklung mit Dev-Server: siehe [NotesFrontend/README.md](NotesFrontend/README.md).

## Sicherheits-Header

Der Server setzt bei jeder Antwort (API, Notizen-App, Minesweeper, Fehlerseiten) eine Reihe
von Sicherheits-Headern, z. B. `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`
und `Cross-Origin-*`. Die Liste mit Erklärung steht in
[`SecurityHeadersFilter.java`](SpringbootServer/src/main/java/com/example/demo/SecurityHeadersFilter.java).

Bewusst nicht gesetzt:

- `Access-Control-Allow-Origin`: App und API laufen auf demselben Server, CORS wird nicht gebraucht.
- Eine `Content-Security-Policy` für die ganze App: OpenUI5 braucht dafür Ausnahmen. Nur
  Medien-Dateien aus `/api/notes/...?inline=true` bekommen eine eigene, strenge CSP.
