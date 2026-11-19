# Python-Entwicklungsrichtlinien

## Inhaltsverzeichnis

- [Einleitung](#einleitung)
  - [Ziel und Geltungsbereich](#ziel-und-geltungsbereich)
  - [Python-Version und Entwicklungsumgebung](#python-version-und-entwicklungsumgebung)
  - [Code-Stil, PEP 8 und Type Hints](#code-stil-pep-8-und-type-hints)
- [Architektur](#architektur)
  - [Projektstruktur und Module](#projektstruktur-und-module)
  - [Schichten, Schnittstellen und Abhängigkeiten](#schichten-schnittstellen-und-abhaengigkeiten)
  - [Fehlerbehandlung und Logging](#fehlerbehandlung-und-logging)
- [Parametrisierung](#parametrisierung)
  - [Konfiguration und Umgebungsvariablen](#konfiguration-und-umgebungsvariablen)
  - [Funktions- und CLI-Parameter](#funktions--und-cli-parameter)
  - [Sensible Daten und Zugangsdaten](#sensible-daten-und-zugangsdaten)
- [Kommentierung](#kommentierung)
  - [Docstrings und API-Dokumentation](#docstrings-und-api-dokumentation)
  - [Änderungshistorie](#änderungshistorie)
  - [Interne Kommentare](#interne-kommentare)
    <br><br>

---

## Einleitung

### Ziel und Geltungsbereich

Dieses Dokument definiert verbindliche Standards für die Entwicklung von Python-Anwendungen und -Skripten im Team. Ziel ist ein einheitlicher, gut lesbarer, wartbarer und sicherer Quellcode über alle Projekte hinweg.

### Python-Version und Entwicklungsumgebung

- **Python-Version:** Es wird mindestens Python `3.12` verwendet. Ältere, nicht mehr unterstützte Versionen sind nicht zulässig.
- **Virtuelle Umgebungen:** Jedes Projekt nutzt eine eigene isolierte Umgebung (z. B. `venv`, `uv` oder `poetry`). Globale Paketinstallationen sind zu vermeiden.
- **Abhängigkeiten:** Alle benötigten Pakete und deren Versionen werden sauber in der `pyproject.toml` bzw. `requirements.txt` festgehalten.

### Code-Stil, PEP 8 und Type Hints

- **PEP 8:** Der Code folgt dem offiziellen Python-Styleguide (PEP 8). Einrückungen erfolgen ausschließlich mit 4 Leerzeichen; die maximale Zeilenlänge beträgt 88 Zeichen (kompatibel mit _Ruff_ / _Black_).
- **Benennung:**
  - Variablen, Funktionen und Module: `snake_case`
  - Klassen: `PascalCase`
  - Konstanten: `UPPER_SNAKE_CASE`

---

## Architektur

### Projektstruktur und Module

Projekte folgen einer klaren, vorhersehbaren Verzeichnisstruktur, die Quellcode, Tests und Konfiguration voneinander trennt:

    projektname/
    ├── src/
    │   └── projektname/
    │       ├── __init__.py
    │       ├── main.py
    │       ├── config.py
    │       └── services/
    ├── tests/
    ├── pyproject.toml
    ├── README.md
    └── launcher.py

- Module bleiben übersichtlich und bündeln jeweils genau einen fachlichen oder technischen Verantwortungsbereich (_Single Responsibility Principle_).
- Zirkuläre Importe sind strikt zu vermeiden.

### Schichten, Schnittstellen und Abhängigkeiten

- **Trennung der Belange:** Ein-/Ausgabe (UI, CLI, Web-API), Geschäftslogik und Datenzugriff (Datenbank, Dateien, externe APIs) werden sauber voneinander getrennt.
- **Abhängigkeitsrichtung:** Die Geschäftslogik darf nicht direkt von Details der Benutzeroberfläche oder Datenbank abhängen.
- **Externe Bibliotheken:** Neue Drittanbieter-Pakete werden nur eingebunden, wenn sie aktiv gepflegt sind und einen klaren Mehrwert gegenüber der Python-Standardbibliothek bieten.

### Fehlerbehandlung und Logging

- **Gezielte Exceptions:** Es werden immer spezifische Ausnahmen abgefangen (z. B. `FileNotFoundError`, `ValueError`), niemals ein pauschales `except:` oder `except Exception:` ohne Weiterbehandlung.
- **Eigene Fehlerklassen:** Für fachliche Fehler werden eigene Exception-Klassen definiert, die von `Exception` erben.
- **Logging statt `print()`:** In produktivem Code wird ausschließlich das Standardmodul `logging` mit sinnvollen Log-Leveln (`DEBUG`, `INFO`, `WARNING`, `ERROR`) eingesetzt – kein `print()` zur Fehler- oder Statusausgabe.

---

## Parametrisierung

### Konfiguration und Umgebungsvariablen

- Konfigurationswerte (z. B. Dateipfade, Timeouts, Server-URLs) werden nicht fest im Quellcode verdrahtet (_Hardcoding_), sondern zentral über Konfigurationsdateien (`.env`, `config.toml`) oder Umgebungsvariablen geladen.
- Beim Programmstart wird die Konfiguration auf Vollständigkeit und gültige Datentypen geprüft (z. B. über `pydantic-settings` oder `os.getenv` mit Validierung).

### Funktions- und CLI-Parameter

- **Keine veränderlichen Standardwerte:** Mutable Objekte wie Listen oder Dictionaries dürfen niemals als Default-Argument genutzt werden (statt `def f(items=[])` immer `def f(items: list | None = None)`).
- **Übersichtliche Parameterlisten:** Funktionen sollten nicht mehr als 4–5 Parameter haben; bei mehr Werten wird eine `@dataclass` oder ein Konfigurationsobjekt übergeben.
- **CLI-Argumente:** Kommandozeilen-Skripte nutzen `argparse`, `typer` oder `click` inklusive aussagekräftiger Hilfetexte (`--help`).

### Sensible Daten und Zugangsdaten

- Passwörter, API-Keys, Tokens und Zertifikate dürfen **niemals** im Quellcode oder im Git-Repository gespeichert werden.
- Sensible Werte werden ausschließlich über Umgebungsvariablen oder einen Secret-Manager bereitgestellt.
- Lokale `.env`-Dateien stehen zwingend in der `.gitignore`; im Repository liegt maximal eine `.env.example` mit Platzhaltern.

---

## Kommentierung

### Docstrings und API-Dokumentation

- Alle öffentlichen Module, Klassen, Methoden und Funktionen erhalten einen Docstring im **Google Style** (`"""..."""`).
- Ein Docstring beschreibt knapp den Zweck sowie `Args:`, `Returns:` und bei Bedarf `Raises:`.
- Trivial selbsterklärende Einzeiler oder private Hilfsfunktionen ohne komplexe Logik benötigen keinen ausführlichen Docstring.

### Änderungshistorie

- Die detaillierte Änderungshistorie des Codes wird primär über aussagekräftige **Git-Commit-Nachrichten** und eine zentrale `CHANGELOG.md` gepflegt.
- Größere, fachlich relevante Anpassungen an bestehenden Richtlinien oder Schnittstellen können am Anfang einer Datei oder im Changelog kurz mit Datum, Kürzel und Grund vermerkt werden.

### Interne Kommentare

- `#`-Kommentare erklären das **Warum** (z. B. Workarounds, fachliche Sonderregeln, Performance-Entscheidungen), nicht das **Was**, das bereits aus dem Code ersichtlich ist.
- Kommentare stehen immer in derselben Einrückungsebene über der betreffenden Codezeile und werden auf Deutsch oder einheitlich auf Englisch verfasst.
- Offene Aufgaben werden einheitlich mit `# TODO (<Kürzel>): <Beschreibung>` markiert und vor einem Release bereinigt oder in ein Ticket überführt.
