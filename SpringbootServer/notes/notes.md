# SAP-Transporte, Mittwochs-Transport & Überholerprüfung

## 1. Was sind Transporte?

Im SAP-Umfeld ist ein **Transportauftrag** ein Paket, mit dem Änderungen an Entwicklungsobjekten oder Systemeinstellungen von einem System in das nächste übertragen werden – typischerweise vom **Entwicklungssystem (DEV)** über ein **Test-/Vorproduktivsystem (QAS / PRE)** bis hin zum **Produktivsystem (PRD)**.

Jeder Transportauftrag besteht aus einem Kopf und einer Liste von **Transportobjekten** (genau die konkreten Artefakte, die bewegt werden). Man unterscheidet im Wesentlichen zwischen **Workbench-Aufträgen** und **Customizing-Aufträgen**:

### Workbench-Aufträge

Workbench-Aufträge bündeln **repository-bezogene Entwicklungs- und Strukturänderungen** (mandantenunabhängig, meist mit Bezug auf Entwicklerarbeiten):

- **Programme & Klassen / Methoden:** ABAP-Reports, Funktionsbausteine, Klassen und Methoden.
- **ABAP Dictionary:** Tabellen-Definitionen (`DDIC`), Strukturen, Datenelemente, Domänen, Views oder Suchhilfen.
- **Weitere Repository-Objekte:** z. B. Interfaces, Berechtigungsobjekte oder Oberflächen-/Dynpro-Elemente.

### Customizing-Aufträge

Customizing-Aufträge bündeln **Konfigurationen und Systemeinstellungen** (in SAP typischerweise mandantenabhängig), mit denen das Systemverhalten an fachliche Prozesse angepasst wird:

- **Tabelleneinträge:** Einträge in Customizing- oder Steuertabellen (oft über Pflegeansichten/`SM30` gepflegt).
- **Parameter & Schwellwerte:** Technische oder fachliche Steuerparameter (wie z. B. Parameter- oder Konfigurationszeilen).
- **Prozess- und Systemeinstellungen:** Buchungskreis-, Werk-, Lager-, Beleg- oder Workflow-Konfigurationen.

> **Wichtig für die Praxis:** Transportaufträge müssen oft in einer **sinnvollen Reihenfolge** importiert werden – zum Beispiel erst neue Dictionary-Objekte oder Tabellenstrukturen, danach darauf aufbauende Programme/Methoden oder passende Customizing-Einträge.

---

## 2. Warum wird in der Regel immer mittwochs transportiert?

Ein fester Transporttermin – wie hier **mittwochs zu einer abgestimmten Uhrzeit** – dient vor allem der **Planbarkeit, Koordination und Risikominimierung** im laufenden Betrieb:

- **Abstimmung mit allen Standorten / Lägern:** Besonders im Handel und in der Logistik hängen Warenannahme, Kommissionierung, Versand, Etikettendruck oder Lagerbuchungen direkt an den Systemen. Ein fester Termin ist mit allen Lägern und Fachbereichen abgestimmt, damit alle Bescheid wissen.
- **Vermeidung von Betriebskollisionen:** Zu bestimmten Zeiten herrscht Hochbetrieb – etwa morgens beim Schichtstart/Warenausgang, bei Monats-/Jahresabschlüssen, Inventurphasen, Aktionen oder Spitzenzeiten. Durch das feste Zeitfenster kollidiert der Transport nicht mit zeitkritischen Prozessen.
- **Puffer und Kontrolle:** Liegt der Transport mitten in der Woche (wie mittwochs), bleibt bei unerwarteten Effekten noch Zeit für Analyse, Nachsteuerung oder Korrekturen vor dem Wochenende – und das Team ist regulär erreichbar.
- **Saubere Vorbereitung:** Ein fixer Termin gibt den Entwicklern und Administratoren einen klaren Rhythmus vor, bis wann Änderungen fertiggestellt, geprüft und freigegeben sein müssen.

---

## 3. Prüfen, Vorproduktivsystem und Generalprobe am Dienstagnachmittag

Bevor Änderungen in Produktion gehen, werden sie **geprüft** und im **Vorproduktivsystem** getestet. Der **Dienstagnachmittag** fungiert dabei als **Generalprobe** für den eigentlichen Transport am Mittwoch:

### Prüfen vor dem Transport

Vor dem Einspielen wird kontrolliert, ob die Transporte vollständig und konsistent sind:

- Sind alle benötigten Objekte im Auftrag enthalten (keine vergessenen Dictionary-Änderungen oder Abhängigkeiten)?
- Stimmt die **Importreihenfolge** mehrerer Transporte?
- Gab es bei der Syntax-, Aktivierungs- oder Transportprüfung Warnungen oder Fehler?
- Sind die Änderungen fachlich und technisch freigegeben?

### Das Vorproduktivsystem (und warum es „fast keine Daten“ hat)

Ein Vorproduktiv- bzw. Testsystem ist als **Prüf- und Simulationsumgebung** gedacht, nicht als volles operatives Archiv:

- **Warum „fast keine Daten“?** Produktivdaten sind oft riesig, enthalten sensible Informationen (z. B. Kunden-, Mitarbeiter- oder Finanzdaten) und würden den Betrieb der Testumgebung unnötig aufblähen oder Datenschutz-/Compliance-Fragen aufwerfen. Stattdessen nutzt man gezielte Testdaten oder reduzierte/anonymisierte Auszüge.
- **Was „aber …“ bedeutet:** Ganz ohne Daten funktioniert ein realistischer Test oft nicht – man braucht zumindest **ausreichend repräsentative Stammdaten und Testbewegungsdaten** (z. B. Testartikel, Testlager, Testbelege oder Schnittstellen-Mocks), damit Prozesse wie Belegfluss, Buchungen oder Ausgaben überhaupt durchlaufen können.

### Generalprobe am Dienstagnachmittag

Das **Fahren der Transporte ins Vorproduktivsystem am Dienstagnachmittag** ist wie eine Generalprobe vor der Premiere:

- Es wird getestet, ob sich die Transporte **fehlerfrei importieren** lassen und keine Abhängigkeiten fehlen.
- Abläufe und Funktionen werden unter möglichst realistischen Bedingungen durchgespielt.
- Treten dabei Fehler oder unerwartete Nebeneffekte auf, lassen sie sich **vor** dem Produktivtransport am Mittwoch beheben – statt erst im Live-Betrieb.

---

## 4. Überholerprüfung

Die **Überholerprüfung** prüft vor dem Transport oder Merge gezielt, ob eine Änderung **neuere Änderungen einer anderen Person unbeabsichtigt überschreibt** („überholt“).

- **Was ist ein Überholer:** Zwei Personen arbeiten auf Basis derselben Version parallel am selben Code oder Objekt, und die später eingespielte Änderung enthält nicht die inzwischen entstandenen Änderungen der anderen Person – sodass deren Arbeit still verloren geht.
- **Warum sie bei Transporten besonders wichtig ist:** Wenn mehrere Entwickler an denselben Objekten arbeiten oder Transporte in unterschiedlicher Reihenfolge bzw. auf Basis älterer Stände gebaut wurden, kann ein Transport einen neueren Stand überschreiben oder unvollständig machen.
- **Was bei der Prüfung passiert:** Man vergleicht Stände/Versionen und Diffs (was wird hinzugefügt, geändert oder gelöscht?), prüft parallele Bearbeitungen an denselben Objekten/Tabellen und stellt sicher, dass alle relevanten Änderungen zusammengeführt sind, bevor der Transport weiterwandert.

---

## 5. Ergebnis der Prüfung & Generalprobe

- **Keine Probleme:** Der Import der Transporte ins Vorproduktivsystem am Dienstagnachmittag sowie die anschließenden Prüfungen liefen ohne Fehler oder Auffälligkeiten durch.
- **Keine Überholer:** Bei der Überholerprüfung wurden keine Konflikte oder unbeabsichtigten Überschreibungen festgestellt – alle Transporte sind konsistent und bereit für den regulären Produktivtransport am Mittwoch.
