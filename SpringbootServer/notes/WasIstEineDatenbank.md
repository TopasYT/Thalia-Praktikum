### 1. Was ist eine Datenbank?

Eine **Datenbank** (kurz: DB) ist ein elektronisches System, das große Mengen an Daten strukturiert, sicher und dauerhaft speichert, damit Menschen und Programme schnell darauf zugreifen können. Man kann sie sich wie einen extrem schnellen, digitalen Karteikasten oder ein hochmodernes Archiv vorstellen. Im Gegensatz zu einfachen Dateien oder Excel-Tabellen ist eine Datenbank darauf ausgelegt, dass Hunderte oder Tausende Benutzer und Programme **gleichzeitig** und fehlerfrei auf dieselben Informationen zugreifen, sie lesen oder ändern können.

Technisch gesehen besteht ein vollständiges Datenbanksystem aus zwei zentralen Teilen:

- **Die Datenbasis (Die eigentlichen Daten):** Das ist die reine Sammlung der gespeicherten Informationen (z. B. Kundennamen, Bestellungen, Artikelnummern, Bilder oder Texte), die nach festen Regeln und Strukturen abgelegt sind.
- **Das DBMS (Datenbankmanagementsystem):** Das ist die Verwaltungssoftware im Hintergrund (z. B. _MySQL, Oracle_ oder _SAP HANA_). Sie bildet das „Gehirn“ der Datenbank, nimmt Anfragen entgegen, sucht die Daten heraus, regelt Zugriffsrechte, verhindert Datenverlust bei Abstürzen und sorgt dafür, dass sich gleichzeitige Änderungen nicht gegenseitig überschreiben.

**Wichtige Merkmale einer Datenbank:**

- **Dauerhaftigkeit (Persistenz):** Daten bleiben auch nach dem Ausschalten des Computers oder einem Stromausfall sicher erhalten.
- **Datenintegrität & Sicherheit:** Durch feste Regeln (z. B. „Ein Kundenname darf nicht leer sein“) und Backups bleibt die Qualität der Daten gewahrt.
- **Abgrenzung zum Server:** Eine Datenbank selbst ist nur die Software und der Datenspeicher. Läuft sie auf einem speziellen Computer im Netzwerk, um anderen Programmen Daten bereitzustellen, nennt man das Gesamtsystem oft einen **Datenbankserver**.

### 2. Welche Arten von Datenbanken gibt es?

Je nach Einsatzzweck unterscheidet man vor allem folgende Typen:

- **Relationale Datenbanken (RDBMS):** Speichern Daten klassisch in verknüpften Tabellen mit Zeilen und Spalten (z. B. _MySQL, PostgreSQL, Oracle_).
- **NoSQL-Datenbanken:** Arbeiten ohne feste Tabellenstruktur, etwa als Dokumente oder Schlüssel-Wert-Paare, und sind sehr flexibel für Web-Anwendungen (z. B. _MongoDB, Redis_).
- **In-Memory-Datenbanken:** Halten die Daten direkt im schnellen Arbeitsspeicher statt auf langsamen Festplatten, was Analysen in Echtzeit ermöglicht (z. B. _SAP HANA_).
- **Objektorientierte & Graphen-Datenbanken:** Speichern komplexe Objekte oder Netzwerke und Beziehungen (z. B. für soziale Netzwerke oder Empfehlungsalgorithmen wie _Neo4j_).

### 3. Welche Datenbanken werden/wurden in SAP benutzt?

SAP hat seine Strategie über die Jahrzehnte stark verändert:

- **Früher (AnyDB):** Lange Zeit war SAP datenbankunabhängig. Kunden konnten klassische relationale Datenbanken von Drittanbietern nutzen, vor allem **Oracle, Microsoft SQL Server, IBM Db2** oder **SAP MaxDB**.
- **Heute (SAP HANA):** Mit der Einführung von _SAP S/4HANA_ setzt SAP fast ausschließlich auf die eigene In-Memory-Datenbank **SAP HANA**. Sie speichert Daten spaltenorientiert im Arbeitsspeicher und kombiniert klassische Transaktionen mit extrem schnellen Auswertungen.

### 4. Was ist SQL?

**SQL (Structured Query Language)** ist die weltweite Standardsprache, um mit relationalen Datenbanken zu kommunizieren. Mit SQL legst du Tabellen an, fügst Daten ein, änderst sie oder fragst gezielt Informationen ab.

### 5. Was sind die wichtigsten/grundlegenden Anweisungen im Bereich SQL?

Die vier grundlegenden Befehle (oft als **CRUD** für _Create, Read, Update, Delete_ zusammengefasst) sind:

- **SELECT:** Liest Daten aus einer oder mehreren Tabellen aus.
- **INSERT:** Fügt neue Datensätze (Zeilen) in eine Tabelle ein.
- **UPDATE:** Ändert bestehende Werte in einer Tabelle.
- **DELETE:** Löscht bestimmte Datensätze aus einer Tabelle.

### 6. Was ist OpenSQL?

**OpenSQL** (in neueren SAP-Versionen auch **ABAP SQL** genannt) ist eine spezielle, von SAP definierte Teilmenge von SQL. Sie ist direkt in die SAP-Programmiersprache **ABAP** integriert und bildet eine einheitliche Schnittstelle zwischen dem SAP-Programm und der darunterliegenden Datenbank.

### 7. Welche Unterschiede zu „normalem“ SQL gibt es?

Jeder Datenbankhersteller hat seinen eigenen SQL-Dialekt (z. B. T-SQL bei Microsoft oder PL/SQL bei Oracle). OpenSQL löst dieses Problem:

- **Datenbankunabhängigkeit:** Ein OpenSQL-Befehl funktioniert auf jeder von SAP unterstützten Datenbank exakt gleich. Die SAP-Schnittstelle übersetzt den Befehl im Hintergrund automatisch in den jeweiligen Dialekt der Datenbank.
- **Integrierter Tabellenpuffer:** OpenSQL nutzt den Puffer des SAP-Applikationsservers. Häufig gelesene Daten werden zwischengespeichert, sodass die Datenbank gar nicht erst gefragt werden muss.
- **Automatische Mandantentrennung:** SAP-Systeme trennen Daten nach Mandanten (Feld `MANDT`). OpenSQL filtert automatisch nur die Daten des aktuell angemeldeten Mandanten heraus, ohne dass man dies extra programmieren muss.
- **Eingeschränkter Umfang:** Bestimmte Befehle zur Strukturänderung von Tabellen (wie `CREATE TABLE` oder `DROP`) existieren in OpenSQL nicht, da dies im SAP-System zentral über das _ABAP Dictionary_ gesteuert wird.

### 8. Wie sieht eine OpenSQL-Anweisung aus, mit der man lesen kann?

In ABAP unterscheidet man beim Lesen danach, ob man **mehrere Datensätze** (als Tabelle) oder **genau einen Datensatz** (als einzelne Struktur) auslesen möchte.

#### Variante A: Mehrere Datensätze lesen (`INTO TABLE`)

Diese Variante nutzt man, wenn die Abfrage mehrere Treffer liefern kann (z. B. alle Flüge einer Fluggesellschaft).

```abap
SELECT carrid, connid, fldate, price
  FROM sflight
  WHERE carrid = 'LH'
  INTO TABLE @DATA(lt_fluege).
```

**Erklärung:**

- **SELECT:** Bestimmt die gewünschten Spalten (Fluggesellschaft, Verbindungsnummer, Datum, Preis).
- **FROM:** Gibt die Datenbanktabelle an (`sflight`).
- **WHERE:** Filtert die Ergebnisse (hier alle Flüge der Lufthansa `'LH'`).
- **INTO TABLE:** Schreibt alle gefundenen Zeilen gemeinsam in eine **interne Tabelle** (`lt_fluege`) zur weiteren Verarbeitung (z. B. in einer Schleife).

#### Variante B: Genau einen Datensatz lesen (`SELECT SINGLE ... INTO`)

Diese Variante nutzt man, wenn man gezielt nach einer einzigen Zeile sucht. Sobald die Datenbank den ersten Treffer findet, bricht sie die Suche sofort ab.

```abap
SELECT SINGLE carrid, connid, fldate, price
  FROM sflight
  WHERE carrid = 'LH'
    AND connid = '0400'
    AND fldate = '20261116'
  INTO @DATA(ls_flug).
```

**Erklärung:**

- **SELECT SINGLE:** Weist die Datenbank an, maximal einen einzigen Datensatz zu suchen.
- **WHERE:** Hier sollte im Idealfall der komplette **Primärschlüssel** der Tabelle (`carrid`, `connid`, `fldate`) angegeben werden, damit der Treffer eindeutig ist.
- **INTO:** Schreibt die eine gefundene Zeile in eine **einzelne Struktur** (`ls_flug`) statt in eine Tabelle (daher fehlt hier das Wort `TABLE`).

#### Zusammenfassung der Unterschiede

- **`INTO TABLE`:** Liefert **0 bis unendlich viele Zeilen** und speichert sie in einer internen Tabelle (`lt_...` = _Local Table_).
- **`SELECT SINGLE ... INTO`:** Liefert **maximal 1 Zeile**, speichert sie in einer einzelnen Struktur (`ls_...` = _Local Structure_) und ist bei Einzelsuchen schneller.
