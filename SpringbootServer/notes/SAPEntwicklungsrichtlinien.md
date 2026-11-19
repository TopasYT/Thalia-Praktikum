# Entwicklungsrichtlinien

Entwicklungsrichtlinien sind **festgelegte Standards und Empfehlungen**, die den Prozess der Softwareentwicklung strukturieren und Qualitätssicherung ermöglichen. Sie definen, was Entwickler in bestimmten Situationen tun müssen (Richtlinien) und was sie grundsätzlich beachten sollten (Leitlinien). **Richtlinien** sind verbindlich, **Leitlinien** eher empfehlenswert, können aber bei berechtigten Gründen abgewichen werden.

**Ziel** ist es, **Wiederholbarkeit**, **Qualität** und **Sicherheit** zu sichern, indem technische Normen, Codierungs- und Designkonventionen, Sicherheitsmaßnahmen sowie Dokumentationspflichten verbindlich festgelegt werden

## Die wichtigsten 5 Punkte

### 1. Architektur

Eine klare Architektur macht Software wartbar, verständlich und wiederverwendbar.

- **Modularisierung:** Funktionen in überschaubare Klassen und Methoden aufteilen, vorhandene Bausteine wiederverwenden und Fachlogik von der Oberfläche trennen.
- **Ergonomie:** Oberflächen übersichtlich gestalten und die Bedienung durch Suchhilfen, sinnvolle Vorbelegungen und verständliche Fehlermeldungen erleichtern.

### 2. Coding-Standards

Einheitliche Regeln sorgen für lesbaren, zuverlässigen und performanten Code.

- **Logische Sperren:** Daten vor konkurrierenden Änderungen schützen. Erst sperren, dann die aktuellen Daten lesen und die Sperre erst nach `COMMIT WORK` freigeben.
- **Formatierung:** Den Pretty Printer spätestens vor dem Review verwenden. Klare Einrückungen, großgeschriebene Schlüsselwörter und nur eine Anweisung pro Zeile verbessern die Lesbarkeit.

### 3. Namenskonventionen

Aussagekräftige Namen und einheitliche Präfixe machen Zweck, Typ und Gültigkeitsbereich erkennbar. Entwicklungsobjekte folgen festgelegten Namensschemata. Parameter werden beispielsweise mit `pi_` für Eingaben und `pe_` für Ausgaben gekennzeichnet.

### 4. Kommentierung

Kommentare erklären den fachlichen Hintergrund und Zweck, statt den Code zu wiederholen. Änderungen und komplexe Abläufe nachvollziehbar dokumentieren. Nicht mehr benötigten, auskommentierten Code entfernen.

### 5. Parametrisierung

Steuerungswerte nicht fest im Code hinterlegen, sondern über Parametertabellen verwalten. `Z01AL_PAR` wird direkt im jeweiligen System gepflegt, `Z01AL_PARC` wird transportiert. Der Zugriff erfolgt über `ZCL_01AL_PARAMETER`; fehlende Parameter müssen ausdrücklich behandelt werden.

Quelle: [SAP-Entwicklungsrichtlinien](https://thaliamayersche.atlassian.net/wiki/spaces/ITCOREDEV/pages/625967257/SAP-Entwicklungsrichtlinien)

## Beispiel welches den Richtlinien Folgt

```
************************************************************************
* Mindestbestand eines Artikels je Betrieb ändern
*-----------------------------------------------------------------------
* DATUM     NAME                         ENTW.PR.  TRANSPORT
* <Datum>   <Name>                       <Projekt> <Transport>
*           JIRA <Ticket>
*           Initiale Version
************************************************************************

SELECTION-SCREEN BEGIN OF BLOCK b_input WITH FRAME TITLE TEXT-b01.
  PARAMETERS:
    p_werks TYPE werks_d    MEMORY ID wrk OBLIGATORY,
    p_matnr TYPE matnr      OBLIGATORY,
    p_minbe TYPE marc-minbe OBLIGATORY.
SELECTION-SCREEN END OF BLOCK b_input.

START-OF-SELECTION.
  TRY.
      DATA(g_o_minbestand) = NEW zcl_01mm_modl_minbest( ).

      " Fachliche Prüfungen und Speicherung bleiben im Modell.
      g_o_minbestand->save_minimum_stock(
        pi_werks = p_werks
        pi_matnr = p_matnr
        pi_minbe = p_minbe ).

    CATCH zcx_01mm_minbest INTO DATA(g_o_fehler).
      MESSAGE g_o_fehler TYPE 'S' INTO DATA(g_meldung).
      MESSAGE g_meldung TYPE 'S' DISPLAY LIKE 'E'.
  ENDTRY.
```
