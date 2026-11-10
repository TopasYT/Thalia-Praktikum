# Vorgehensmodelle

## Wasserfallmodell

- Lineares, sequentielles Modell
- Phasen: Analyse → Entwurf → Implementierung → Test → Betrieb/Wartung
- Gut geeignet bei stabilen, klaren Anforderungen
- Nachteile: Änderungen später kaum möglich

## V‑Modell / V‑Modell XT

- Lineares Modell mit erweitertem Fokus auf Qualitätssicherung und Testen
- Phasen: Anforderungsanalyse → Systementwurf → Modulentwurf → Codierung → Modultest → Systemtest → Abnahmetest
- Gut geeignet für sicherheitskritische oder behördliche Projekte
- Nachteile: Änderungen später schwer möglich, hoher Dokumentationsaufwand
- Wie die V-Form entsteht:
  - Links (runter): Planen, was gebaut wird (von Idee bis Detail)
  - Spitze (unten): Code programmieren
  - Rechts (hoch): Testen, ob alles funktioniert (vom Teil zum Ganzen)
  - Warum V-Form? Gegenüberliegende Phasen gehören zusammen (z. B. Idee <-> Abnahmetest, Detail-Entwurf <-> Modultest)

## Spiralmodell

- Iteratives Modell mit Fokus auf Risikominimierung
- Zyklen durchlaufen 4 Quadranten: Ziele bestimmen → Risikoanalyse → Entwicklung & Test → Evaluation/Planung
- Die Spirale wächst kontinuierlich nach außen: Mit jeder Schleife steigen Kosten, Detaillierungsgrad und der Umfang des fertigen Produkts
- Gut geeignet für große, komplexe und risikoreiche Projekte
- Nachteile: Hoher Managementaufwand, stark abhängig von der Risikoanalyse

## Scrum

- Agiles, iteratives Modell mit Entwicklung in kurzen Sprints (2–4 Wochen)
- Rollen und ihre Aufgaben:
  - Product Owner: Verwalter des Product Backlogs, vertritt die Kundeninteressen und priorisiert die Anforderungen
  - Scrum Master: Prozessbegleiter, beseitigt Hindernisse (Impediments) und sorgt für das Einhalten der Scrum-Regeln
  - Entwicklungsteam: Selbstorganisierte Gruppe, die die Backlog-Einträge im Sprint eigenverantwortlich umsetzt und testet
- Gut geeignet bei unklaren oder sich verändernden Anforderungen
- Nachteile: Schwer planbares Gesamtbudget/Enddatum, erfordert hohe Selbstorganisation

## Kanban

- Agiles Modell zur Visualisierung des kontinuierlichen Workflows
- Sieht optisch wie eine Tabelle aus: Aufgaben werden auf einem Board in Spalten dargestellt (z. B. To Do | In Progress | Done)
- Prinzipien: Board-Spalten für den Zustand der Aufgaben, WIP-Limits (Work in Progress), Continuous Flow statt fester Sprints
- Gut geeignet für Support-, Wartungs- und Betriebsteams mit unvorhersehbaren Aufgaben
- Nachteile: Kein fester Zeitrahmen für Releases, weniger geeignet für komplexe Neuplanungen
