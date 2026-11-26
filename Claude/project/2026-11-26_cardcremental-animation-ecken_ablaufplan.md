# Ablaufplan: Card Cremental – Ecken der Animation wie bei der normalen Matte

Datum: 2026-11-26
Gehört zu: `2026-11-26_cardcremental-animation-ecken_spezifikation.md`
Status: Schritte 1–5 und 7 umgesetzt am 2026-11-26 (Commit `03a3410` auf Branch `cardcremental-animation-ecken`), Schritt 6 (Prüfung im Spiel) durch den Nutzer steht aus

Arbeitsdatei: `Thalia-Praktikum/Cardcremental/game/scripts/card_cremental.py`

## Schritt 1: Helfer `tk_round_poly()` anlegen

Ersetzt `_pil_rounded_rect()`. Er liefert den Umriss genau wie `rounded()` auf dem Canvas als Punktliste für Pillow:

- Ecke = `r / 2` als quadratische Kurve: über das vorhandene `rr_outline()`, mit 16 statt 8 Punkten pro Ecke für glattere Bilder
- `grow` vergrößert den Umriss gleichmäßig, ein negativer Wert verkleinert ihn. Die Ecke wächst dabei mit `1.17 * grow` mit,
  damit der Abstand zur Original-Kurve überall gleich bleibt.
- `ox` und `oy` verschieben den Umriss in die Koordinaten des Bildausschnitts.

```python
def tk_round_poly(x0, y0, x1, y1, r, grow=0.0, ox=0.0, oy=0.0, step=1.5):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    d = max(0.5, r / 2 + 1.17 * grow)
    rect = (x0 - grow - ox, y0 - grow - oy, x1 + grow - ox, y1 + grow - oy, d)
    return rr_outline(rect, n=16, step=step)
```

## Schritt 2: Maske des Rebirth-Flashs (`draw_mat_flash_overlay`)

```diff
-        _pil_rounded_rect(ImageDraw.Draw(mask), …, 26 * s + grow, fill=255)
+        ImageDraw.Draw(mask).polygon(tk_round_poly(<Matte>, MAT_RADIUS * s, grow=grow, ox=x0, oy=y0), fill=255)
```

## Schritt 3: Bild der alten Matte im Wirbel (`_old_mat_image`)

- Fläche und Rand: Statt `rounded_rectangle` werden zwei Polygone gezeichnet, so wie Tk den 4-px-Rand mittig auf die Kante legt:
  - außen `grow = +bw/2` in Randfarbe
  - innen `grow = -bw/2` in Mattenfarbe
- Naht: `tk_round_poly(L + k, T + k, R - k, B - k, 18 * s)` mit `k = STITCH_INSET * s`, wie die Naht in `draw_mat`.
  Den Pfad mit dem ersten Punkt schließen. Die Strichelung (6 an, 6 aus) bleibt unverändert.

## Schritt 4: Maske des Wirbels (`draw_mat_swirl_overlay`)

```diff
-        _pil_rounded_rect(ImageDraw.Draw(mask), …, 26 * s + edge, fill=255)
+        ImageDraw.Draw(mask).polygon(tk_round_poly(<Matte>, MAT_RADIUS * s, grow=edge, ox=x0, oy=y0), fill=255)
```

## Schritt 5: Aufräumen und prüfen (ohne Spiel)

- `_rounded_rect_path()` löschen, sie wird nicht mehr genutzt.
- `grep` nach `_pil_rounded_rect`, `_rounded_rect_path` und `rounded_rectangle`: Es darf keinen Treffer mehr geben.
- `python3 -m py_compile card_cremental.py`
- Rechnerischer Vergleich ohne Pillow bei `s = 0.7 / 1.0 / 1.6`:
  - Die neue Ecke weicht höchstens 0,25 px von der Canvas-Kurve ab. ✔
  - Bei vergrößertem Umriss ist der Abstand an jeder Stelle gleich `grow` (± 0,3 px). ✔

## Schritt 6: Prüfung im Spiel (Nutzer, Start aus PyCharm)

- Tree mehrmals wechseln: Die Ecken bleiben während des Wirbels gleich, und die Naht liegt deckungsgleich.
- Rebirth auslösen: Der Leuchtrand sitzt an den Ecken passend.
- Fenstergröße ändern und dasselbe noch einmal prüfen.

## Schritt 7: Commit (nach Freigabe)

- Nur `Cardcremental/game/scripts/card_cremental.py` committen, auf einem eigenen Branch wie bisher.
- Merge in `main` und `push` übernimmt der Nutzer bzw. erfolgen nur auf Anweisung.
