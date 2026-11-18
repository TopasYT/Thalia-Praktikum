# ABAP: Überblick, Sprach-Features und Vergleich

## 1. Was ist ABAP?

- **Akronym:** **A**dvanced **B**usiness **A**pplication **P**rogramming
- **Art der Programmiersprache:** Eine proprietäre, hochentwickelte Programmiersprache, die von SAP entwickelt wurde. Sie läuft auf dem SAP-Anwendungsserver (NetWeaver / ABAP Platform) und ist tief in die SAP-Datenbank- und Geschäftsprozessarchitektur integriert. Ursprünglich stark prozedural (Report-Programmierung), unterstützt moderner ABAP auch mächtige objektorientierte und funktionale Paradigmen.

---

## 2. Wichtigste Befehle, Anweisungen und Sprach-Features (mit genauer Funktionserklärung)

- **Daten- und Typendeklaration:**
  - `DATA`: Ich deklariere eine Variable.
  - `TYPES`: Erstellt einen reinen Bauplan (eine Typdefinition) im System, **ohne** selbst Speicherplatz zu belegen. Damit definiert man komplexe Strukturen (z. B. eine Adresse mit Straße, PLZ und Ort), die anschließend im Programm mehrfach als Vorlage genutzt werden können.
  - `CONSTANTS`: Definiert schreibgeschützte Festwerte, die während der gesamten Programmausführung **niemals** verändert werden dürfen, um versehentliche Datenüberschreibungen zu verhindern.
  - _Moderne Inline-Deklaration (`DATA(lv_variable) = ...`):_ Ein modernes Feature (ab ABAP 7.4), bei dem Variablen nicht mehr vorab im Kopf des Programms deklariert werden müssen. Der Compiler erkennt den Datentyp der rechten Seite zur Laufzeit bzw. beim Kompilieren automatisch und erzeugt die Variable direkt bei der Zuweisung.

- **Interne Tabellen:**
  - Das absolute Herzstück von ABAP für die temporäre Datenverarbeitung im Arbeitsspeicher.
  - `LOOP AT ... INTO ...`: Eine Schleife, die zeilenweise durch eine interne Tabelle iteriert. Bei jedem Durchlauf wird der Inhalt der aktuellen Zeile in einen Arbeitsbereich kopiert, damit man die Daten im Schleifenblock lesen oder verarbeiten kann.
  - `APPEND`: Fügt einen neuen Datensatz direkt am **Ende** einer internen Tabelle hinzu.
  - `INSERT`: Fügt einen Datensatz an einer ganz bestimmten Position (Index) oder sortiert nach einem definierten Schlüssel in die interne Tabelle ein.
  - `MODIFY`: Aktualisiert bestehende Datensätze in einer internen Tabelle (z. B. wenn man den Status oder Werte von bestimmten Zeilen ändert).
  - `DELETE`: Entfernt Datensätze aus einer internen Tabelle – entweder sequenziell innerhalb einer Schleife oder gesammelt über eine Bedingung (z. B. `DELETE it_tab WHERE betrag < 0.`).
  - `SORT`: Bringt die Zeilen einer internen Tabelle in eine definierte alphabetische oder numerische Reihenfolge (auf- oder absteigend anhand bestimmter Spalten).
  - _Moderne Tabellenausdrücke (`it_tab[ id = 1 ]`):_ Erlauben den direkten, schleifenfreien Zugriff auf eine exakte Tabellenzeile über eckige Klammern und eine Suchbedingung (ähnlich wie ein Dictionary- oder Key-Lookup in anderen modernen Programmiersprachen).

- **Open SQL (Datenbankzugriffe):**
  - Integrierte SQL-Schnittstelle in der ABAP-Syntax: `SELECT * FROM sflight INTO TABLE @DATA(lt_flights) WHERE carrid = 'LH'.`
  - _Was es tut:_ Sendet optimierte SQL-Befehle direkt an das zugrundeliegende Datenbanksystem (z. B. SAP HANA). Die Daten werden direkt auf der Datenbank gefiltert (`WHERE`), und das Ergebnis wird in einem Rutsch in eine interne Tabelle geschrieben. Das `@`-Zeichen kennzeichnet dabei sogenannte Host-Variablen (ABAP-Variablen innerhalb des SQL-Befehls).

- **Modularisierung und Objektorientierung:**
  - `CLASS ... DEFINITION` & `METHODS`: Ermöglichen die objektorientierte Programmierung (OOP) mit Klassen, Methoden, Vererbung und Schnittstellen zur sauberen Kapselung von Geschäftslogik.
  - `FUNCTION`: Globale Funktionsbausteine im SAP-System mit fest definierten Ein- und Ausgangsschnittstellen (Import-/Export-Parameter), die von überall im System aufgerufen werden können.
  - `FORM`: Klassische, lokale Unterprogramme (Subroutinen), die vor allem in älteren Programmen (Reports) zur Programmstrukturierung genutzt wurden.

- **Moderne Kontroll- und Konstruktor-Operatoren (ABAP 7.4+):**
  - `VALUE #( ... )`: Ein Konstruktor-Operator, mit dem man komplexe Strukturen oder interne Tabellen kompakt und lesbar in einer einzigen Anweisung mit Startwerten befüllen kann.
  - `COND #( WHEN ... THEN ... )`: Ein inline-fähiger Bedingungsoperator (fungiert wie ein kompakter `if-else`-Ausdruck, der direkt einen Wert zurückgibt).
  - `SWITCH #( ... )`: Eine Fallunterscheidung (ähnlich einem `switch-case` in anderen Programmiersprachen), die basierend auf einem Prüfwert den passenden Zweig auswählt.
  - `REDUCE #( ... )`: Ein funktionaler Operator (bekannt als _Reduce_ oder _Fold_), der eine Liste von Elementen (z. B. alle Positionen einer Tabelle) nach einer Rechenregel zu einem einzigen Gesamtergebnis (z. B. einer Summe) zusammenfasst.

---

## 3. Vergleich mit anderen Sprachen (z. B. Python, Java) und vermisste Features

Beim Vergleich mit modernen Allgemeinzwecksprachen (General-Purpose Languages) fallen einige typische Einschränkungen und Besonderheiten auf:

### A. Was vermisst man oft?

1. **Unabhängige Ausführbarkeit (Standalone Runtime):**

- _Vergleich:_ Python- oder Java-Code kann man lokal auf jedem Rechner oder Server (via `python script.py` oder `java Main`) ausführen. ABAP läuft **niemals** standalone; es benötigt zwingend einen aktiven SAP-Anwendungsserver und den SAP-Kernel.
- _KI-Alternative / Lösung:_ **SAP BTP ABAP Environment (Steampunk)** oder lokale SAP-Entwicklersysteme (Developer Editions). Eine echte "Offline-Ausführung" auf einem herkömmlichen Linux-Server gibt es jedoch nicht, da der SAP-Datenbank- und Laufzeitkontext zwingend erforderlich ist.

2. **Ökosystem und Paketmanagement (wie pip oder Maven/Gradle):**

- _Vergleich:_ In Python (`pip install`) oder Java (`Maven/Gradle`) kann man mit einem Befehl tausende Open-Source-Bibliotheken einbinden. ABAP war historisch extrem gekapselt.
- _KI-Alternative / Lösung:_ **abapGit**. Es ist der De-facto-Standard in der ABAP-Welt geworden, um Open-Source-Projekte, Bibliotheken und Versionskontrolle (via GitHub/GitLab) direkt in SAP-Systeme zu integrieren.

3. **Flexible, dynamische Datenstrukturen (wie JSON-native Dictionaries in Python):**

- _Vergleich:_ Während Python fließend mit verschachtelten Dicts und Listen ohne starres Schema arbeitet, basiert ABAP historisch auf streng typisierten Strukturen des SAP Data Dictionary (DDIC).
- _KI-Alternative / Lösung:_ **S/4HANA und JSON-Serialisierung**. Modernes ABAP bietet mächtige Klassen wie `/UI2/CL_JSON` oder integrierte Transformationen (`CALL TRANSFORMATION`), um JSON-Daten direkt in Strukturen/Tabellen zu mappen, allerdings bleibt die Typprüfung im Kern starr.

_[Hinweis zur KI-Bewertung]_: Die Alternativen wie `abapGit` und `SAP BTP Cloud` schließen viele Lücken gut, bleiben aber fest im SAP-Kosmos verankert.
