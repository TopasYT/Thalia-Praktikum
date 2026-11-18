# Ausführliche Erklärung zu Datenbanken, Schlüsseln und dem Inner Join

## 1. Datenbanken als strukturierte Informationslisten

- **Das Grundprinzip:** Eine Datenbank ist im Kern eine hochentwickelte, strukturierte Sammlung oder Liste von Informationen. Anstatt Daten ungeordnet abzulegen, werden sie in logische Tabellen mit Zeilen (Datensätzen) und Spalten (Attributen) unterteilt, um sie effizient verwalten zu können.

## 2. Schlüssel (Keys) und die Eindeutigkeit

- **Die Rolle der Keys:** Jede Datenbank bzw. jede Tabelle enthält sogenannte Schlüssel (Keys), die als eindeutige Kennung für die Datensätze dienen.
- **Die Regel der Eindeutigkeit:** Eine fundamentale Eigenschaft von Schlüsseln ist, dass **jede exakte Kombination von Keys in einer Tabelle nur ein einziges Mal existieren kann**. Das verhindert doppelte Einträge und Datenchaos, da das System jeden einzelnen Datensatz absolut unverkennbar auseinanderhalten muss.

## 3. Der Inner Join (Sehr detailliert)

- **Die Definition:** Wie du völlig richtig beschrieben hast, gibt ein **Inner Join** ausschließlich jene Informationen aus, deren Schlüssel in **beiden** beteiligten Tabellen gleichermaßen vorhanden sind. Er bildet somit die exakte Schnittmenge.
- **Wie es in der Praxis abläuft:**
  - Du hast zwei Tabellen (z. B. Tabelle A für Kunden und Tabelle B für Bestellungen), die über einen gemeinsamen Schlüssel (die Kunden-ID) miteinander verknüpft sind.
  - Das Datenbanksystem gleicht die Schlüssel beider Tabellen zeilenweise ab und sucht exakt nach Übereinstimmungen.
  - **Der Fall mit Übereinstimmung (Match):** Wenn die Kunden-ID `7` sowohl in der Kundentabelle als auch in der Bestelltabelle vorkommt, erkennt das System die Schnittmenge und gibt die kombinierten Daten dieser Zeile aus.
  - **Der Fall ohne Übereinstimmung (Aussortierung):** Hat sich ein Kunde zwar registriert (Schlüssel existiert in Tabelle A), aber nie etwas bestellt (Schlüssel fehlt in Tabelle B), fällt dieser Kunde komplett durch das Raster und wird im Ergebnis **nicht** angezeigt. Genauso verhält es sich umgekehrt mit verwaisten Bestellungen, deren zugehörige Kunden-ID in der Kundentabelle nicht existiert – auch diese fliegen raus. Es überleben im Ergebnis also _nur_ die Datensätze, bei denen der Schlüssel auf beiden Seiten lückenlos und deckungsgleich vorhanden ist.

## 4. Hinweis auf andere Join-Typen

- Neben dem Inner Join existieren in der relationalen Datenbankwelt zwar auch **noch andere Join-Typen** (wie Left Joins, Right Joins, Full Joins oder Cross Joins), auf deren genaue Funktionsweise oder Details wird an dieser Stelle jedoch nicht weiter eingegangen.
