# Spezifikation: Card Cremental – Ecken der Animation wie bei der normalen Matte

Datum: 2026-11-26
Status: umgesetzt (Freigabe 2026-11-26, Flash mit angepasst)

## Ziel

Während des Wirbels (Tree-Wechsel) und des Flashs (Rebirth) sollen die Ecken der Matte genau so rund aussehen
wie bei der normalen, ruhenden Matte. Heute sind sie in der Animation deutlich runder als sonst.

## Ursache (geprüft)

Die Ecken werden an zwei Stellen auf unterschiedliche Weise gezeichnet:

| Wo                          | Wie                                                       | Sichtbare Ecke                 |
| --------------------------- | --------------------------------------------------------- | ------------------------------ |
| normale Matte (`rounded()`) | Tk-Polygon mit `smooth=True`, Radius-Angabe `26 * s`        | Kurve mit nur **halber** Größe (≈ 13 px), etwas spitzer als ein Kreisbogen |
| Animation (Pillow-Bilder)   | `rounded_rectangle` mit echtem Kreisbogen, Radius `26 * s` | voller Kreisbogen mit **26 px** |

Tk legt die Kurve nur zwischen die Mitten der Polygon-Kanten. Dadurch wird die Ecke effektiv halb so groß, und die
Form ist eine Parabel statt eines Kreisbogens. Im Code ist das schon bekannt: `win_geom()`, `stitch_geom()` und
`rr_outline()` bilden genau diese Tk-Ecke nach (Radius `/ 2`, quadratische Bézier-Kurve). Nur die Pillow-Bilder
der Animation nutzen das noch nicht.

Betroffen sind:

1. **Wirbel – Bild der alten Matte** (`_old_mat_image`): Fläche, Rand **und** die gestrichelte Naht
   (Naht heute Kreisbogen mit `18 * s`, auf dem Canvas effektiv `9 * s`)
2. **Wirbel – Maske**, die das Bild auf die Matte zuschneidet (`draw_mat_swirl_overlay`)
3. **Rebirth-Flash – Maske** (`draw_mat_flash_overlay`): Das ist dasselbe Problem, fällt dort wegen des weichen Rands aber weniger auf

## Lösung

- Ein kleiner Helfer erzeugt die Eckpunkte genau wie `rounded()` auf dem Canvas: Er nutzt das schon vorhandene
  `rr_outline()` mit halbem Radius und quadratischen Ecken.
- Die drei Stellen oben zeichnen statt `rounded_rectangle` ein Pillow-Polygon aus diesen Punkten.
- Der Rand der Matte (4 px, auf dem Canvas mittig auf der Kante) wird als äußeres Polygon in Randfarbe plus inneres
  Polygon in Mattenfarbe gezeichnet, damit die Breite wie auf dem Canvas sitzt.
- Die Naht im Wirbel-Bild nutzt dieselbe Geometrie wie `stitch_geom()`.

Nicht geändert: die normale Matte selbst, die Formen von Wirbel und Flash, Tempo, Farben und Credits.

## Betroffene Dateien

| Datei                                         | Änderung                                                            |
| --------------------------------------------- | ------------------------------------------------------------------- |
| `Cardcremental/game/scripts/card_cremental.py` | neuer Helfer für Tk-gleiche Ecken. Ändern: `_old_mat_image`, Masken in `draw_mat_swirl_overlay` und `draw_mat_flash_overlay`. `_rounded_rect_path` entfällt, falls danach ungenutzt |

## Prüfung (Abnahme)

- `python3 -m py_compile card_cremental.py` läuft ohne Fehler.
- Rechnerische Prüfung ohne Pillow: Die neuen Eckpunkte stimmen mit `rr_outline(win_geom())` überein.
- Im Spiel (prüft der Nutzer, aus PyCharm gestartet):
  - Tree mehrmals wechseln: Die Ecken bleiben während des Wirbels exakt gleich, ohne „Springen“ am Anfang und Ende.
  - Die gestrichelte Naht im Wirbel liegt deckungsgleich auf der Naht der Matte.
  - Beim Rebirth-Flash sitzt der Leuchtrand an den Ecken passend.

## Offene Fragen

1. Soll der Rebirth-Flash (Punkt 3) mit angepasst werden oder nur der Wirbel?
