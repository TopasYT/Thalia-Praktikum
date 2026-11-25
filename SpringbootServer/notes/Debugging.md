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

---

## Ergänzungen aus der Präsentation (nach Gliederung der Präsentation)

### Einleitung (Warum Debugging?)

- **Weitere Einsatzszenarien:** Ablauflogik verstehen, Sonderkonstellationen prüfen, User-Exits/BAdIs finden oder hohen Speicherverbrauch analysieren.

### ABAP Debugger

#### 1. Debugging aktivieren

- **Befehlsfeld (`/h`):** Schneller Einstieg, kann aber viel uninteressanten Code bis zur Zielstelle erfordern.
- **Ohne Befehlsfeld (z. B. Popups):** Verknüpfung vom Typ _Systembefehl_ mit `/h` anlegen und per Drag-and-Drop auf das Fenster ziehen.
- **Web-Dynpro (inkl. THAWIS):** Rechtsklick → _Technische Hilfe..._, Anwendung (z. B. `Z01SD_AUFMON`) in `SE80` suchen und per **Externem Breakpoint** in APPL-/MODL-/Assistance-Klassen (`ZCL_01SD_APPL_AUFMON`, `ZCL_01SD_MODL_AUFMON`, `ZCL_01SD_FEWD_AUFMON`) bzw. Applikationsklassen (`INPUT_PROC_SCREEN_<xx>`) debuggen.
- **Breakpoint-Arten & dynamische Breakpoints:** Session-Breakpoints gelten nur im SAP-GUI-Dialog (unbegrenzt). Externe Breakpoints greifen auch bei Web-Dynpro, RFC, OData und Verbuchungen (für andere User nutzbar, nach ca. 2 Std. deaktiviert). Dynamische Breakpoints gelten erst nur für die Sitzung und werden durch Speichern zum Session- oder externen Breakpoint.
- **OData (inkl. THAWIS):** Über `/IWFND/V4_ADMIN` (TGx) bzw. `/IWBEP/V4_ADMIN` (Backend) zur Serviceimplementierung (MPC/DPC) gehen und in der **DPC** mit **Externem Breakpoint** debuggen (`GET` → `READ_ENTITY(_LIST)`, `POST` → `CREATE_ENTITY(_ADVANCED)`, `PUT`/`PATCH` → `UPDATE_ENTITY(_ADVANCED)`, `DELETE` → `DELETE_ENTITY(_ADVANCED)`). Tests über `/IWFND/GW_CLIENT`.
- **ABAP Workbench:** Über _Debugging_-Button (`SE38`, Testumgebungen) oder Kontextmenü bei parameterlosen Methoden.
- **Laufende Prozesse & Jobs:** In `SM50`/`SM66` über _Administration → Programm → Debugging_ (Halt erst nach laufender DB-Abfrage; Debugger öffnet beim eigenen User). In `SM37` über _Job → Einfangen: aktiver Job_ oder `JDBG` im Befehlsfeld.
- **Mehrere Applikationsserver:** Unten rechts prüfen, in `AL08` User suchen (Web-Dynpro meist ohne T-Code / mit IP in _Terminal_, nach oben zur Serverüberschrift scrollen) und in `SM51` per Doppelklick wechseln.
- **Extraktor-Checker (`RSA3`):** DataSource angeben, _Debugmode_ aktivieren und ausführen.

#### 2. Grundlagen Bedienung

- **Weitere Navigation:** _Debugger → Weiter bis Cursor_ und _Debugger → Zur Anweisung springen_ (vor/zurück im aktuellen Baustein ohne Ausführung übersprungener Zeilen).
- **Variablen:** Anzeige u. a. per Doppelklick oder Tabellen als _ALV-Grid_. Ändern nur, wenn das Programm selbst ändern könnte; bei Importing-Parametern per Referenz im _ABAP Stack_ zum Aufrufer springen.
- **Schrittweite:** Zwischen _Zeilen / Anweisung_ und _Teilbedingung / Anweisung_ umschalten, um bei `F5` Teilbedingungen (z. B. einer `IF`-Bedingung) einzeln zu sehen.

#### 3. Finden bestimmter Stellen

- **Breakpoints bei…:** Bei Anweisungen (z. B. `SELECT`, `MESSAGE`) oder Nachrichten (Klasse/Nummer oder Typ wie `E`, `W`).
- **Breakpoint mit Bedingung:** Über Kontextmenü anlegen (z. B. `SY-TABIX = 10`, gilt nur für laufende Session; bei fehlerhafter Bedingung Halt immer).
- **Watchpoint:** Hält an, _nachdem_ sich der Variablenwert geändert hat (ändernde Zeile liegt davor).
- **Layer-aware Debugging:** Über _Debugger-Layer konfigurieren_ Schichten (z. B. Pakete `Z*`, Klassen, Programme, Interfaces) festlegen und mit _Nächste Objektmenge_ filtern.

### Nachrichtenklassen

- Über `SE91` und _Verwendungsnachweis_ (nicht bei dynamischen Nachrichten ohne `MESSAGE…`) oder in `SE16` in `T100` über `TEXT` suchen; alternativ _Breakpoint bei Anweisung/Nachricht_.

### BAPIs

- RFC-fähige Funktionsbausteine mit festem Umfang, `BAPIRET`-Rückgabe und **ohne** `MESSAGE` oder `COMMIT WORK` / `ROLLBACK WORK` (z. B. `BAPI_PO_GETDETAIL`, `BAPI_PO_CREATE1`, `BAPI_SALESORDER_CHANGE`; Transaktion `BAPI`).

### BAdIs, User-Exits

- **BAdI:** Objektorientiert (`SE18`/`SE19`), Mehrfachinstanzen/Filter möglich (z. B. `Z01SD_BADI_SD_BIL_PRINT01` bei `VF31`), findbar u. a. über Performance Trace.
- **User-/Field-Exits:** Klassisch (`SMOD`/`CMOD`, Z-Includes wie `MV45AFZZ`; Field-Exits wie `MATNR -> EAN`), findbar über `SMOD`/`CMOD`, `SPRO`, `SAT`, `ST_SEARCH_TOOL`, Debugging oder Codesuche nach `Customer`/`Exit`.

### Weitere Analysewerkzeuge

- **Debugger-Skripte:** Unter _Script → Script laden_ (z. B. `Z01AL_DS_STOP_ON_HIT` mit Pattern wie `pr_name1`) laden und starten/fortführen/beenden.
- **UI5 & DevTools (`F12`):** Frontend (JS) vs. Backend (OData/ABAP). In Chrome DevTools _Elements_, _Console_, _Sources_ und _Network_ nutzen (URL zeigt Servicegruppe, Servicename, Entität/Aktion; Status ab `400` = Fehler; bei `$batch` als `POST` stehen Entitäten/Aktionen im _Request Payload_).
- **„Monte-Carlo“-Methode:** In `SM50`/`SM66` wiederholt aktualisieren und _Aktion_ sowie _Tabelle_ bei Langläufern beobachten.
