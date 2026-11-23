# Debugging

**Debugging** (Fehlersuche und Programmverfolgung) bedeutet, ein laufendes Programm Schritt für Schritt anzuhalten, um den genauen Ablauf zu prüfen, Variablenwerte einzusehen und Fehlerursachen wie falsche Berechnungen, fehlendes Customizing oder Laufzeitfehler zu finden. In SAP hilft der **ABAP Debugger** sowohl Entwicklern als auch Fachberatern dabei, Prozesse nachzuvollziehen und Probleme einzugrenzen.

---

## Wo und wie Sie das Debugging in SAP starten

Es gibt mehrere Wege, den Debugger je nach Situation und Entwicklungsumgebung zu öffnen:

### 1. Über das Befehlsfeld in der SAP GUI (`/h`)

- **Vorgehen:** Geben Sie im Transaktionsfeld (oben links) `/h` ein und drücken Sie **Enter**. Unten erscheint die Meldung _„Debugging eingeschaltet“_.
- **Auslösung:** Führen Sie danach die gewünschte Aktion in der Transaktion aus (z. B. Button klicken oder Enter drücken) – der Debugger öffnet sich automatisch.
- **Wann sinnvoll:** Ideal, wenn Sie das aktuelle Verhalten einer beliebigen Transaktion live untersuchen möchten, ohne vorher den Quellcode zu kennen.

### 2. Über Breakpoints im Quellcode (`SE38`, `SE80`, `SE24`, `SE37`)

- **Vorgehen:** Öffnen Sie ein Programm, eine Klasse oder einen Funktionsbaustein im ABAP Editor und klicken Sie links neben die gewünschte Codezeile (oder nutzen Sie die Breakpoint-Schaltflächen).
- **Arten:**
  - **Session-Breakpoint:** Gilt nur für die aktuelle SAP-GUI-Sitzung.
  - **Externer Breakpoint:** Gilt sitzungsübergreifend für Ihren Benutzer und greift auch bei RFC- oder HTTP-Aufrufen.
- **Wann sinnvoll:** Wenn Sie bereits wissen, an welcher Stelle im Programm der Ablauf geprüft werden soll.

### 3. Direkt aus dem Editor starten

- **Vorgehen:** In Transaktion `SE38` über **Programm → Ausführen → Debugging** oder in `SE80` per Rechtsklick auf das Objekt und **Ausführen → Debugging**.

### 4. In Eclipse mit ABAP Development Tools (ADT)

- **Vorgehen:** Setzen Sie im Quellcode-Editor per Doppelklick oder Rechtsklick am linken Rand einen Breakpoint und starten Sie das Programm oder den Dienst.
- **Ansicht:** Eclipse wechselt automatisch in die **Debug-Perspektive** mit Sichten für Quellcode, Variablen, Aufrufhierarchie und Breakpoints.

---

## Wichtige Funktionen im Debugger

- **Steuerungstasten:**
  - **F5 (Einzelschritt):** Führt die nächste Zeile aus und springt in aufgerufene Bausteine, Methoden oder Unterprogramme hinein.
  - **F6 (Ausführen):** Führt die Zeile bzw. den aufgerufenen Block aus, ohne hineinzugehen.
  - **F7 (Rücksprung):** Läuft bis zum Ende des aktuellen Blocks und kehrt zum Aufrufer zurück.
  - **F8 (Weiter):** Führt das Programm bis zum nächsten Breakpoint/Watchpoint oder bis zum Ende aus.
- **Variablen & Aufrufstack:** Prüfen Sie aktuelle Feldinhalte und interne Tabellen sowie den Call Stack (Aufrufreihenfolge).
- **Watchpoints & dynamische Breakpoints:** Halten Sie an, sobald sich der Wert einer bestimmten Variable ändert (**Watchpoint**) oder eine bestimmte Systemmeldung ausgelöst wird.

> **Hinweis zum Systemkontext:** Arbeiten Sie beim Debuggen bevorzugt in Entwicklungs- oder Qualitätssicherungssystemen. In Produktivsystemen sollten Werte nicht geändert und Haltepunkte mit Bedacht gesetzt werden, um laufende Geschäftsprozesse nicht zu stören.
