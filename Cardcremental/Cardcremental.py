"""
Card Cremental  -  Spielkarte auf Filzmatte und Holztisch (nur tkinter, keine Installation).
Gesperrte Skills verbergen Namen/Preis und vergrößern sich nicht beim Hovern.

Bedienung:
    Startbildschirm: "Spielen" = Speicherslot wählen, "Beenden" = Programm schließen
    Speicherslots:   4 Slots, Klick auf einen Slot = laden bzw. neues Spiel, "✕" = Slot löschen,
                     Rechtsklick auf einen Slot = umbenennen (Enter = übernehmen, Esc = abbrechen)
    Gespeichert wird automatisch (alle 5 Sekunden, bei jedem Kauf, beim Zurückgehen und Beenden)
    Roter Knopf oben rechts         = Pause anhalten / fortsetzen (hält Ziehen, Kaufen und Auto Draw an)
    Button im Pausenmenü            = zurück zum Startbildschirm
    Klick auf grüne Matte           = nächste Karte ziehen / aufdecken
    Rechte Maustaste auf blauer Matte gedrückt halten + ziehen = Skill-Tree verschieben
    Klick auf Skill-Tree            = Skills kaufen / upgraden
    F11                             = Vollbild an/aus
    Esc                             = Vollbild beenden
"""
import json
import math
import os
import random
import time
import tkinter as tk

BASE_W, BASE_H = 880, 560        # Entwurfsgröße
CARD_W, CARD_H = 240, 336        # Kartengröße
MAT_W, MAT_H = 390, 480          # Größe der Filzmatten
FLIP_FRAMES = 8                  # Animation
DELAY = 16
COOLDOWN_MS = 300                # Cooldown nach Deck-Kauf

SUITS = [("♥", "Herz", "#c8102e"), ("♦", "Karo", "#c8102e"),
         ("♠", "Pik", "#111111"), ("♣", "Kreuz", "#111111")]

L, M, R = 0.28, 0.5, 0.72
T, B = 0.17, 0.83
PIPS = {
    "2": [(M, T), (M, B)],
    "3": [(M, T), (M, M), (M, B)],
    "4": [(L, T), (R, T), (L, B), (R, B)],
    "5": [(L, T), (R, T), (M, M), (L, B), (R, B)],
    "6": [(L, T), (R, T), (L, M), (R, M), (L, B), (R, B)],
    "7": [(L, T), (R, T), (M, 0.33), (L, M), (R, M), (L, B), (R, B)],
    "8": [(L, T), (R, T), (M, 0.33), (L, M), (R, M), (M, 0.67), (L, B), (R, B)],
    "9": [(L, T), (R, T), (L, 0.38), (R, 0.38), (M, M), (L, 0.62), (R, 0.62), (L, B), (R, B)],
    "10": [(L, T), (R, T), (M, 0.27), (L, 0.38), (R, 0.38), (L, 0.62), (R, 0.62), (M, 0.73), (L, B), (R, B)],
}

WOOD = ["#8a5a2b", "#7d4f24", "#936233", "#82552a"]
GRAIN = ["#6b4220", "#5e3a1c", "#a1703c", "#71461f"]
CREAM = "#f3e3c3"

deck = []
current = None
money = 10                       # Startkapital: exakt 10 ct
screen = "home"                  # "home" = Startbildschirm, "slots" = Slot-Auswahl, "game" = Spiel
paused = False                   # Pause (Karten ziehen, Kaufen und Auto Draw sind angehalten)
pause_hover = False              # Maus über dem Pause-Knopf?
pause_btn = {"x": -100.0, "y": -100.0, "r": 0.0}   # Lage des Pause-Knopfs
pause_menu_buttons = {}          # Klick-Bereiche im Pausen-Banner
home_hover = None                # Knopf unter der Maus auf dem Startbildschirm
home_buttons = {}                # Knopf-Rechtecke des Startbildschirms
busy = False
cooldown_active = False
deck_unlocked_but_not_drawn = True
resize_job = None
layout = {"s": 1.0, "w": BASE_W, "h": BASE_H, "cx": 230, "bx": 650, "cy": BASE_H / 2}

tree_pan = {"x": 0.0, "y": 0.0}
drag_start = {"x": 0, "y": 0}

# Hover & Animations Status
hovered_skill = None
target_hovered_skill = None
hover_progress = {sid: 0.0 for sid in ["unlock_deck", "val_boost", "combo_mult", "high_cards", "auto_draw", "face_cards", "face_luck", "joker"]}
anim_job = None

hover_timer = None
tooltip_active_skill = None
mouse_pos = {"x": 0, "y": 0}

HIGH_CARD_VALUES = {
    "6": 60, "7": 70, "8": 80, "9": 90, "10": 100
}

# Bildkarten (Bube, Dame, König) und Ass  -  Werte in ct
FACE_CARD_VALUES = {
    "B": 110, "D": 120, "K": 130, "A": 200
}
FACE_CARD_NAMES = {"B": "Bube", "D": "Dame", "K": "König", "A": "Ass"}
JOKER_VALUE = 500                # Wert eines Jokers in ct
JOKERS = [("JK", ("★", "Joker", "#c8102e")), ("JK", ("★", "Joker", "#111111"))]

# --- SKILL TREE DATENSTRUKTUR ---
SKILLS = {
    "unlock_deck": {
        "name": "Deck freischalten", "cost": 10, "icon": "deck", "desc": "Startet das Kartenspiel (1-5)",
        "ox": 0, "oy": 0, "unlocked": False, "repeatable": False, "edges": ["val_boost", "high_cards"]
    },
    "val_boost": {
        "name": "Kartenwert +10%", "base_cost": 20, "cost_scale": 1.4, "icon": "coin_arrow", "desc": "Erhöht den Wert aller gezogenen Karten permanent um +10%.",
        "ox": -110, "oy": 0, "unlocked": False, "repeatable": True, "level": 0, "max_level": 10, "edges": ["combo_mult"]
    },
    "combo_mult": {
        # Kombi-Skill: erst erreichbar, wenn Kartenwert auf Stufe 10 UND Große Zahlen gekauft sind
        "name": "Kombo ×1,25", "base_cost": 2000, "cost_scale": 1.8, "icon": "multiplier",
        "desc": "Alle Erträge ×1,25 pro Stufe. Max. 5 Stufen.",
        "ox": -110, "oy": -110, "unlocked": False, "repeatable": True, "level": 0, "max_level": 5,
        "requires": ["val_boost", "high_cards"], "edges": []
    },
    "face_luck": {
        "name": "Bildglück", "cost": 25000, "icon": "face_luck", "desc": "Bube, Dame und König bringen doppelten Ertrag.",
        "ox": 110, "oy": 0, "unlocked": False, "repeatable": False, "edges": []
    },
    "high_cards": {
        "name": "Große Zahlen (6-10)", "cost": 500, "icon": "gem", "desc": "Fügt die großen Kartenwerte 6 bis 10 zum Deck hinzu.",
        "ox": 0, "oy": -110, "unlocked": False, "repeatable": False, "edges": ["auto_draw", "face_cards", "combo_mult"]
    },
    "auto_draw": {
        "name": "Auto Draw", "cost": 2500, "icon": "autopilot", "desc": "Zieht automatisch alle 2 Sekunden eine neue Karte für dich.",
        "ox": 0, "oy": -200, "unlocked": False, "repeatable": False, "edges": []
    },
    "face_cards": {
        "name": "Bildkarten & Ass", "cost": 10000, "icon": "crown", "desc": "Fügt Bube, Dame, König und Ass zum Deck hinzu.",
        "ox": 110, "oy": -110, "unlocked": False, "repeatable": False, "edges": ["joker", "face_luck"]
    },
    "joker": {
        "name": "Joker", "cost": 10000000, "icon": "joker", "desc": "Fügt zwei Joker zum Deck hinzu (je 5,00 €).",
        "ox": 110, "oy": -200, "unlocked": False, "repeatable": False, "edges": []
    }
}

# ---------------------------------------------------------------- Fenster (FRÜH INITIALISIERT)
root = tk.Tk()
root.title("Card Cremental - Hidden Locked Skills Edition")
root.geometry("980x700")
root.minsize(520, 380)
root.configure(bg="#4a2a12")

canvas = tk.Canvas(root, bg="#4a2a12", highlightthickness=0)
canvas.pack(fill="both", expand=True)


def get_skill_cost(data):
    if data.get("repeatable"):
        return int(data["base_cost"] * (data["cost_scale"] ** data["level"]))
    return data["cost"]


def is_skill_unlocked(sid):
    data = SKILLS[sid]
    if data.get("repeatable"):
        return data["level"] > 0
    return data["unlocked"]


def is_skill_done(sid):
    # Fertig = gekauft bzw. bei wiederholbaren Skills auf der letzten Stufe
    data = SKILLS[sid]
    if data.get("repeatable"):
        return data["level"] >= data.get("max_level", 999)
    return data["unlocked"]


def is_skill_reachable(sid):
    if sid == "unlock_deck" or is_skill_unlocked(sid):
        return True
    requires = SKILLS[sid].get("requires")
    if requires:                          # UND: alle Voraussetzungen müssen fertig sein
        return all(is_skill_done(p) for p in requires)
    return any(is_skill_unlocked(p) for p in SKILLS if sid in SKILLS[p]["edges"])  # ODER


def is_skill_visible(sid):
    # Sichtbar: erreichbare Skills und deren direkte Nachfolger (die werden grau gezeigt)
    if is_skill_reachable(sid):
        return True
    return any(is_skill_reachable(p) and sid in SKILLS[p]["edges"] for p in SKILLS)


# Aufbau-Animation: Fortschritt (0..1) jeder Verbindung. Sie wächst vom Quell-Skill aus,
# sobald dieser erreichbar wird. Der graue Ziel-Skill erst erscheint, wenn die Linie ankommt.
REVEAL_STEP = 0.05
# Zweite Stufe: Wird ein Skill freigeschaltet, "färbt" sich die Linie zu seinen Nachfolgern
# (grau -> rot/grün) vom Skill aus. Erst wenn sie ankommt, wird der Nachfolger farbig.
def color_target(key):
    # Linien zu Kombi-Skills (requires) färben sich erst, wenn der Quell-Skill FERTIG ist
    src, tgt = key
    if SKILLS[tgt].get("requires"):
        return 1.0 if is_skill_done(src) else 0.0
    return 1.0 if is_skill_unlocked(src) else 0.0


color_anim = {(sid, t): color_target((sid, t))
              for sid, d in SKILLS.items() for t in d["edges"]}


def node_reach(sid):
    # 1.0 = Skill ist (graphisch) vollständig erreichbar bzw. gekauft
    if sid == "unlock_deck" or is_skill_unlocked(sid):
        return 1.0
    requires = SKILLS[sid].get("requires")
    if requires:                          # UND: erst farbig, wenn ALLE Linien angekommen sind
        return min(color_anim[(p, sid)] for p in requires)
    best = 0.0
    for p, d in SKILLS.items():
        if sid in d["edges"]:
            best = max(best, color_anim[(p, sid)])
    return best


def edge_target(sid):
    # Linien zu neuen grauen Nachfolgern starten erst, wenn der Quell-Skill fertig gefärbt ist
    return 1.0 if is_skill_reachable(sid) and node_reach(sid) >= 1.0 else 0.0


edge_anim = {(sid, t): edge_target(sid) for sid, d in SKILLS.items() for t in d["edges"]}


def node_appear(sid):
    if is_skill_reachable(sid):
        return 1.0
    best = 0.0
    for p, d in SKILLS.items():
        if sid in d["edges"]:
            best = max(best, edge_anim[(p, sid)])
    return max(0.0, min(1.0, (best - 0.6) / 0.4))


def step_reveal():
    active = False
    for key in color_anim:
        target = color_target(key)
        v = color_anim[key]
        if v != target:
            v = min(target, v + REVEAL_STEP) if target > v else max(target, v - REVEAL_STEP)
            color_anim[key] = v
            if v != target:
                active = True
    for key in edge_anim:
        target = edge_target(key[0])
        v = edge_anim[key]
        if v != target:
            v = min(target, v + REVEAL_STEP) if target > v else max(target, v - REVEAL_STEP)
            edge_anim[key] = v
            if v != target:
                active = True
    return active


def kick_anim():
    global anim_job
    if not anim_job:
        anim_job = root.after(16, update_hover_animation)


def draw_partial_path(c, pts, frac, width, color):
    lens = [((pts[i + 1][0] - pts[i][0]) ** 2 + (pts[i + 1][1] - pts[i][1]) ** 2) ** 0.5 for i in range(len(pts) - 1)]
    remaining = sum(lens) * frac
    for i, ln in enumerate(lens):
        if remaining <= 0:
            break
        (ax, ay), (bx_, by_) = pts[i], pts[i + 1]
        if remaining >= ln or ln == 0:
            c.create_line(ax, ay, bx_, by_, width=width, fill=color, tags="skills")
            remaining -= ln
        else:
            t = remaining / ln
            c.create_line(ax, ay, ax + (bx_ - ax) * t, ay + (by_ - ay) * t, width=width, fill=color, tags="skills")
            break


# Tk kann keine echte Transparenz: das Ausblenden nutzt Raster-Füllungen (stipple) mit abnehmender Dichte.
# macOS (Aqua) ignoriert stipple, dort entfällt das Ausblenden und der Baum endet hart an der Naht.
try:
    STIPPLE_OK = str(root.tk.call("tk", "windowingsystem")) != "aqua"
except Exception:
    STIPPLE_OK = True
MAT_BLUE = "#1f4e8c"
STITCH_INSET = 10                # Abstand der Naht vom Mattenrand (Entwurfspixel)
FADE_BANDS = ["gray75", "gray50", "gray25", "gray12"]    # von der Naht nach innen: dicht -> fast durchsichtig
FADE_BAND_W = 9                  # Breite eines Bands (Entwurfspixel): Ausblend-Strecke = Bänder * Breite


# ---------------------------------------------------------------- Ebenen: Matte hinten, Tisch mit Loch vorn
# Der Skill-Tree liegt zwischen zwei Ebenen: hinten die blaue Matte, vorn der Tisch mit einem Loch in
# Mattenform. Alles, was aus dem Loch herausgeschoben wird, verschwindet unter dem Tisch.
MAT_RADIUS = 26


def win_geom():
    # Fenster = Form der blauen Matte. d = Eckengröße der von Tk geglätteten Form (halber Radius)
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    L, R = bx - MAT_W * s / 2, bx + MAT_W * s / 2
    T, B = cy - MAT_H * s / 2, cy + MAT_H * s / 2
    return L, T, R, B, min(MAT_RADIUS * s, (R - L) / 2, (B - T) / 2) / 2


def in_rr(x, y, rect):
    # Liegt der Punkt in der (von Tk geglätteten) Rechteckform? Ecke: sqrt(p) + sqrt(q) >= 1
    L, T, R, B, d = rect
    if x < L or x > R or y < T or y > B:
        return False
    p = min(x - L, R - x) / d
    q = min(y - T, B - y) / d
    if p >= 1 or q >= 1:
        return True
    return math.sqrt(p) + math.sqrt(q) >= 1


def rr_outline(rect, n=8, step=3.0):
    # Umriss der Form im Uhrzeigersinn, dicht abgetastet
    L, T, R, B, d = rect
    pts = []

    def edge(x0, y0, x1, y1):
        k = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for i in range(k):
            pts.append((x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k))

    def corner(p0, c, p2):
        for i in range(n):
            t = i / n
            pts.append(((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * c[0] + t * t * p2[0],
                        (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * c[1] + t * t * p2[1]))

    edge(L + d, T, R - d, T)
    corner((R - d, T), (R, T), (R, T + d))
    edge(R, T + d, R, B - d)
    corner((R, B - d), (R, B), (R - d, B))
    edge(R - d, B, L + d, B)
    corner((L + d, B), (L, B), (L, B - d))
    edge(L, B - d, L, T + d)
    corner((L, T + d), (L, T), (L + d, T))
    return pts


def stitch_geom(extra=0.0):
    # Form der Naht (gestrichelte Linie), optional um extra Pixel weiter nach innen versetzt
    s = layout["s"]
    L, T, R, B, _ = win_geom()
    k = STITCH_INSET * s + extra
    L, T, R, B = L + k, T + k, R - k, B - k
    return L, T, R, B, min(18 * s, (R - L) / 2, (B - T) / 2) / 2


def ring_points(outer, inner, step=3.0):
    # Fläche zwischen zwei Umrissen als ein Polygon (Nahtlinie verbindet außen und innen)
    o = rr_outline(outer, step=step)
    i = rr_outline(inner, step=step)
    pts = o + [o[0], i[0]] + i[:0:-1] + [i[0]]
    return [v for pt in pts for v in pt]


def shadow_crescent(rect, dx, dy):
    # Schatten der Matte (um dx, dy verschoben) ohne den Teil, der im Fenster liegt
    L, T, R, B, d = rect
    shifted = (L + dx, T + dy, R + dx, B + dy, d)
    run_s = [pt for pt in rr_outline(shifted) if not in_rr(pt[0], pt[1], rect)]
    run_w = [pt for pt in rr_outline(rect) if in_rr(pt[0], pt[1], shifted)]
    return run_s + run_w[::-1]


def new_deck():
    global deck
    ranks = ["1", "2", "3", "4", "5"]
    if is_skill_unlocked("high_cards"):
        ranks += ["6", "7", "8", "9", "10"]
    if is_skill_unlocked("face_cards"):
        ranks += ["B", "D", "K", "A"]
    deck = [(r, s) for s in SUITS for r in ranks]
    if is_skill_unlocked("joker"):
        deck += JOKERS
    random.shuffle(deck)


def draw_from_deck():
    global money, current, deck
    if not deck:
        new_deck()

    card = deck.pop()

    if current is not None:
        insert_pos = random.randint(0, len(deck))
        deck.insert(insert_pos, current)

    rank = card[0]
    if rank == "JK":
        base_value = JOKER_VALUE
    elif rank in FACE_CARD_VALUES:
        base_value = FACE_CARD_VALUES[rank]
    elif rank in HIGH_CARD_VALUES:
        base_value = HIGH_CARD_VALUES[rank]
    else:
        base_value = int(rank)

    val_level = SKILLS["val_boost"]["level"]
    percent_multiplier = 1.0 + (val_level * 0.1)

    # Bildglück: Bube, Dame, König bringen doppelt
    face_multiplier = 2 if rank in ("B", "D", "K") and is_skill_unlocked("face_luck") else 1
    # Kombo: pro Stufe ×1,25 (multiplikativ, max. 5 Stufen => ×3,05)
    combo_multiplier = 1.25 ** SKILLS["combo_mult"]["level"]

    earned = int(base_value * percent_multiplier * face_multiplier * combo_multiplier)
    money += earned
    return card


# ---------------------------------------------------------------- Zeichnen
def font(name, size, bold=False):
    px = max(6, int(size * layout["s"]))
    return (name, px, "bold") if bold else (name, px)


def rounded(c, x1, y1, x2, y2, r, **kw):
    r = min(r, (x2 - x1) / 2, (y2 - y1) / 2)
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return c.create_polygon(pts, smooth=True, **kw)


def compute_layout():
    w, h = canvas.winfo_width(), canvas.winfo_height()
    s = max(0.4, min(w / BASE_W, h / BASE_H))
    layout.update(w=w, h=h, s=s, cx=w / 2 - 220 * s, bx=w / 2 + 220 * s, cy=h / 2 + 14 * s)


def draw_mat(rnd, mx, my, fill, border, specks, stitch, tag, shadow=True, draw_stitch=True, size=None):
    c, s = canvas, layout["s"]
    mw, mh = (size[0] * s, size[1] * s) if size else (MAT_W * s, MAT_H * s)
    x0, y0, x1, y1 = mx - mw / 2, my - mh / 2, mx + mw / 2, my + mh / 2
    if shadow:
        rounded(c, x0 + 8 * s, y0 + 11 * s, x1 + 8 * s, y1 + 11 * s, 26 * s, fill="#3a2210", outline="", tags=tag)
    rounded(c, x0, y0, x1, y1, 26 * s, fill=fill, outline=border, width=max(2, int(4 * s)), tags=tag)
    for _ in range(int(mw * mh / 450)):
        fx = rnd.uniform(x0 + 14 * s, x1 - 14 * s)
        fy = rnd.uniform(y0 + 14 * s, y1 - 14 * s)
        c.create_line(fx, fy, fx + 1, fy + 1, fill=rnd.choice(specks), tags=tag)
    if draw_stitch:
        rounded(c, x0 + 10 * s, y0 + 10 * s, x1 - 10 * s, y1 - 10 * s, 18 * s, fill="", outline=stitch, dash=(6, 6), tags=tag)


def build_wood():
    # Holztisch als Daten (damit er zweimal identisch gezeichnet werden kann: ganz und mit Loch)
    w, h, s = layout["w"], layout["h"], layout["s"]
    rnd = random.Random(7)
    planks = []
    y = 0.0
    while y < h:
        ph = 90 * s * rnd.uniform(0.9, 1.1)
        col = rnd.choice(WOOD)
        grains = []
        for _ in range(int(w / 25) + 12):
            gx = rnd.uniform(-50, w)
            gy = y + rnd.uniform(3 * s, ph - 3 * s)
            ln = rnd.uniform(40, 300) * s
            grains.append((gx, gy, gx + ln, gy + rnd.uniform(-2, 2) * s, rnd.choice(GRAIN)))
        sx = rnd.uniform(0.1, 0.9) * w
        planks.append((y, y + ph, col, grains, sx))
        y += ph
    return rnd, planks


def wood_plank(y0, y1, col, tag, rect):
    c, w = canvas, layout["w"]
    if rect is None or y1 <= rect[1] or y0 >= rect[3]:
        c.create_rectangle(0, y0, w, y1, fill=col, outline="", tags=tag)
        return
    L, T, R, B, d = rect
    if y0 < T:
        c.create_rectangle(0, y0, w, T, fill=col, outline="", tags=tag)
    if y1 > B:
        c.create_rectangle(0, B, w, y1, fill=col, outline="", tags=tag)
    ya, yb = max(y0, T), min(y1, B)
    ys = {ya, yb}
    for zone in (T, B - d):
        for k in range(9):
            y = zone + d * k / 8
            if ya <= y <= yb:
                ys.add(y)
    ys = sorted(ys)

    def xl(y):
        q = min(y - T, B - y) / d
        return L if q >= 1 else L + d * (1 - math.sqrt(max(0.0, q))) ** 2

    left = [0, ya] + [v for y in ys for v in (xl(y), y)] + [0, yb]
    right = [w, ya] + [v for y in ys for v in (L + R - xl(y), y)] + [w, yb]
    c.create_polygon(*left, fill=col, outline="", tags=tag)
    c.create_polygon(*right, fill=col, outline="", tags=tag)


def wood_line(x0, y0, x1, y1, color, width, tag, rect):
    c = canvas
    if rect is not None:
        L, T, R, B, d = rect
        if not (max(x0, x1) < L or min(x0, x1) > R or max(y0, y1) < T or min(y0, y1) > B):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
            run = []
            for i in range(n):
                xa, ya = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
                xb, yb = x0 + (x1 - x0) * (i + 1) / n, y0 + (y1 - y0) * (i + 1) / n
                if in_rr((xa + xb) / 2, (ya + yb) / 2, rect):
                    if len(run) >= 4:
                        c.create_line(*run, fill=color, width=width, tags=tag)
                    run = []
                else:
                    if not run:
                        run = [xa, ya]
                    run += [xb, yb]
            if len(run) >= 4:
                c.create_line(*run, fill=color, width=width, tags=tag)
            return
    c.create_line(x0, y0, x1, y1, fill=color, width=width, tags=tag)


def draw_wood(planks, tag, rect=None):
    w, s = layout["w"], layout["s"]
    for y0, y1, col, grains, sx in planks:
        wood_plank(y0, y1, col, tag, rect)
        for ax, ay, bx_, by_, gc in grains:
            wood_line(ax, ay, bx_, by_, gc, 1, tag, rect)
        wood_line(sx, y0, sx, y1, "#3a2210", max(1, int(2 * s)), tag, rect)
        wood_line(0, y1, w, y1, "#2e1a0c", max(2, int(3 * s)), tag, rect)


def draw_frame(planks):
    # Vordere Ebene: der Tisch mit einem Loch in Form der blauen Matte
    c, s, bx, cy = canvas, layout["s"], layout["bx"], layout["cy"]
    rect = win_geom()
    draw_wood(planks, "frame", rect)
    crescent = shadow_crescent(rect, 8 * s, 11 * s)
    if len(crescent) >= 3:
        c.create_polygon(*[v for pt in crescent for v in pt], fill="#3a2210", outline="", tags="frame")
    L, T, R, B, _ = rect
    # Filzrand bis zur Naht gehört zur vorderen Ebene und liegt über dem Baum
    stitch = stitch_geom()
    c.create_polygon(*ring_points(rect, stitch), fill=MAT_BLUE, outline="", tags="frame")
    rounded(c, L, T, R, B, 26 * s, fill="", outline="#12305a", width=max(2, int(4 * s)), tags="frame")
    sL, sT, sR, sB, _ = stitch
    rounded(c, sL, sT, sR, sB, 18 * s, fill="", outline="#4a82c8", dash=(6, 6), tags="frame")
    # Ab der Naht blendet die vordere Ebene nach innen in die Matte aus (Raster mit abnehmender Dichte)
    if STIPPLE_OK:
        bw = FADE_BAND_W * s
        for i, pattern in enumerate(FADE_BANDS):
            c.create_polygon(*ring_points(stitch_geom(i * bw), stitch_geom((i + 1) * bw), step=4.0),
                             fill=MAT_BLUE, outline="", stipple=pattern, tags="frame")
    c.create_text(bx, cy - 235 * s, text="FÄHIGKEITEN", fill=CREAM, font=font("Arial", 14, True), tags="frame")


def draw_table():
    c = canvas
    cy = layout["cy"]
    c.delete("bg", "mat", "frame", "gmat")

    rnd, planks = build_wood()
    draw_wood(planks, "bg")                                   # ganz hinten: Tisch
    draw_mat(rnd, layout["bx"], cy, "#1f4e8c", "#12305a", ["#245a9e", "#1a4378", "#215192"], "#4a82c8",
             "mat", shadow=False, draw_stitch=False)          # blaue Matte (Rand + Naht liegen in der vorderen Ebene)
    draw_frame(planks)                                        # ganz vorn: Tisch mit Loch (Skill-Tree liegt dazwischen)
    draw_mat(rnd, layout["cx"], cy, "#1f7a3a", "#0f4d22", ["#238540", "#1b6f34", "#228039"], "#2e9e4f",
             "gmat")                                          # grüne Matte liegt über dem Tisch


def draw_skill_icon(c, kind, x, y, u, col, bg):
    # Vektor-Icons im einheitlichen Linienstil. u = Skalierung (Kachel-Halbbreite / 22),
    # die Icons füllen etwa +-13u. Sie wachsen mit der Kachel beim Hovern mit.
    w = max(2, int(1.7 * u))
    tag = "skills"

    def poly(pts, **kw):
        c.create_polygon(*[v for p in pts for v in p], tags=tag, **kw)

    if kind == "deck":
        # Zwei übereinanderliegende Spielkarten, vorne ein Karo
        rounded(c, x - 12 * u, y - 13 * u, x + 2 * u, y + 7 * u, 3 * u, fill=bg, outline=col, width=w, tags=tag)
        rounded(c, x - 3 * u, y - 7 * u, x + 11 * u, y + 13 * u, 3 * u, fill=bg, outline=col, width=w, tags=tag)
        cx_, cy_ = x + 4 * u, y + 3 * u
        poly([(cx_, cy_ - 5 * u), (cx_ + 3.5 * u, cy_), (cx_, cy_ + 5 * u), (cx_ - 3.5 * u, cy_)], fill=col, outline="")
    elif kind == "coin_arrow":
        # Münze mit Aufwärtspfeil
        c.create_oval(x - 12 * u, y - 12 * u, x + 12 * u, y + 12 * u, outline=col, width=w, tags=tag)
        c.create_oval(x - 8.5 * u, y - 8.5 * u, x + 8.5 * u, y + 8.5 * u, outline=col, width=max(1, int(0.8 * u)), tags=tag)
        c.create_line(x, y + 6 * u, x, y - 2 * u, width=w, fill=col, tags=tag)
        poly([(x, y - 8 * u), (x - 5 * u, y - 2 * u), (x + 5 * u, y - 2 * u)], fill=col, outline=col)
    elif kind == "diamond":
        # Karo-Symbol mit Glanzpunkt
        poly([(x, y - 12 * u), (x + 9 * u, y), (x, y + 12 * u), (x - 9 * u, y)], fill=col, outline=col)
        poly([(x, y - 6.5 * u), (x + 4.5 * u, y), (x, y + 6.5 * u), (x - 4.5 * u, y)], fill="", outline=bg, width=max(1, int(0.9 * u)))
        c.create_line(x + 10 * u, y - 13 * u, x + 10 * u, y - 7 * u, fill=col, width=max(1, int(1.2 * u)), tags=tag)
        c.create_line(x + 7 * u, y - 10 * u, x + 13 * u, y - 10 * u, fill=col, width=max(1, int(1.2 * u)), tags=tag)
    elif kind == "gem":
        # Geschliffener Edelstein
        top = y - 8 * u
        girdle = y - 2 * u
        poly([(x - 8 * u, top), (x + 8 * u, top), (x + 13 * u, girdle), (x, y + 12 * u), (x - 13 * u, girdle)],
             fill="", outline=col, width=w)
        c.create_line(x - 13 * u, girdle, x + 13 * u, girdle, fill=col, width=max(1, int(1.2 * u)), tags=tag)
        for sgn in (-1, 1):
            c.create_line(x + sgn * 4 * u, top, x + sgn * 7 * u, girdle, x, y + 12 * u,
                          fill=col, width=max(1, int(1.2 * u)), tags=tag)
    elif kind == "autopilot":
        # Kreispfeil (automatisch wiederholen) mit Uhrzeigern
        r = 11 * u
        c.create_arc(x - r, y - r, x + r, y + r, start=40, extent=280, style="arc", outline=col, width=w, tags=tag)
        ang = math.radians(320)
        px, py = x + r * math.cos(ang), y - r * math.sin(ang)
        dx, dy = -math.sin(ang), -math.cos(ang)
        nx, ny = -dy, dx
        poly([(px + dx * 5 * u, py + dy * 5 * u), (px + nx * 4 * u, py + ny * 4 * u), (px - nx * 4 * u, py - ny * 4 * u)],
             fill=col, outline=col)
        c.create_line(x, y - 6 * u, x, y, x + 4 * u, y, fill=col, width=max(1, int(1.4 * u)), tags=tag)
    elif kind == "joker":
        # Spielkarte mit Stern (Joker)
        rounded(c, x - 10 * u, y - 13 * u, x + 10 * u, y + 13 * u, 3 * u, fill=bg, outline=col, width=w, tags=tag)
        star = []
        for i in range(10):
            r_ = 7.5 * u if i % 2 == 0 else 3.2 * u
            ang = math.radians(-90 + i * 36)
            star += [x + r_ * math.cos(ang), y + 0.5 * u + r_ * math.sin(ang)]
        c.create_polygon(*star, fill=col, outline=col, tags=tag)
    elif kind == "crown":
        # Krone
        poly([(x - 11 * u, y + 9 * u), (x - 11 * u, y - 5 * u), (x - 5.5 * u, y + 1 * u), (x, y - 9 * u),
              (x + 5.5 * u, y + 1 * u), (x + 11 * u, y - 5 * u), (x + 11 * u, y + 9 * u)], fill=col, outline=col)
        c.create_line(x - 11 * u, y + 5 * u, x + 11 * u, y + 5 * u, fill=bg, width=max(1, int(1.2 * u)), tags=tag)
        for tx_, ty_ in ((x - 11 * u, y - 7 * u), (x, y - 11 * u), (x + 11 * u, y - 7 * u)):
            c.create_oval(tx_ - 2 * u, ty_ - 2 * u, tx_ + 2 * u, ty_ + 2 * u, fill=col, outline=col, tags=tag)
    elif kind == "multiplier":
        # Münze mit Malzeichen (Multiplikator)
        c.create_oval(x - 12 * u, y - 12 * u, x + 12 * u, y + 12 * u, outline=col, width=w, tags=tag)
        for sgn in (-1, 1):
            c.create_line(x - 5.5 * u, y - 5.5 * u * sgn, x + 5.5 * u, y + 5.5 * u * sgn,
                          fill=col, width=max(2, int(2.2 * u)), tags=tag)
    elif kind == "face_luck":
        # Spielkarte mit K und Glanzpunkt (Bildglück)
        rounded(c, x - 10 * u, y - 13 * u, x + 10 * u, y + 13 * u, 3 * u, fill=bg, outline=col, width=w, tags=tag)
        c.create_text(x, y + 1 * u, text="K", fill=col, font=("Georgia", max(6, int(15 * u)), "bold"), tags=tag)
        c.create_line(x + 11 * u, y - 14 * u, x + 11 * u, y - 8 * u, fill=col, width=max(1, int(1.2 * u)), tags=tag)
        c.create_line(x + 8 * u, y - 11 * u, x + 14 * u, y - 11 * u, fill=col, width=max(1, int(1.2 * u)), tags=tag)
    else:
        c.create_text(x, y, text=str(kind), fill=col, font=font("Arial", 12, True), tags=tag)


def draw_skill_tree():
    if screen != "game":
        return
    c = canvas
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    c.delete("skills", "tooltip")

    node_w = 22 * s
    px, py = tree_pan["x"] * s, tree_pan["y"] * s

    # 1. Verbindungslinien zeichnen
    for sid, data in SKILLS.items():
        cx_src = bx + data["ox"] * s + px
        cy_src = cy + data["oy"] * s + py
        for target_id in data["edges"]:
            t_data = SKILLS[target_id]
            cx_tgt = bx + t_data["ox"] * s + px
            cy_tgt = cy + t_data["oy"] * s + py

            dx = cx_tgt - cx_src
            dy = cy_tgt - cy_src
            if abs(dx) > abs(dy):
                x1 = cx_src + (node_w if dx > 0 else -node_w)
                y1 = cy_src
                x2 = cx_tgt + (-node_w if dx > 0 else node_w)
                y2 = cy_tgt
            else:
                x1 = cx_src
                y1 = cy_src + (node_w if dy > 0 else -node_w)
                x2 = cx_tgt
                y2 = cy_tgt + (-node_w if dy > 0 else node_w)

            edge_t = edge_anim[(sid, target_id)]
            if edge_t <= 0.001:
                continue
            src_active = is_skill_done(sid) if t_data.get("requires") else is_skill_unlocked(sid)
            tgt_active = is_skill_unlocked(target_id)
            target_cost = get_skill_cost(t_data)
            maxed = t_data.get("repeatable") and t_data["level"] >= t_data.get("max_level", 999)

            if maxed or (tgt_active and not t_data.get("repeatable")):
                color_col = "#3182ce"
            elif money >= target_cost:
                color_col = "#48bb78"
            else:
                color_col = "#742a2a"

            color_t = color_anim[(sid, target_id)]
            mid_y = (y1 + y2) / 2
            path = [(x1, y1), (x1, mid_y), (x2, mid_y), (x2, y2)]

            # Graue Linie wächst vom Quell-Skill (x1, y1) zum Ziel (x2, y2)
            draw_partial_path(c, path, edge_t, max(2, int(4 * s)), "#4a5568")
            # Beim Freischalten des Quell-Skills wächst die farbige Linie auf dieselbe Weise darüber
            if src_active and color_t > 0.001:
                draw_partial_path(c, path, min(edge_t, color_t), max(2, int(4 * s)), color_col)

            num_segments = 1
            current_lvl = 0
            if t_data.get("repeatable"):
                num_segments = t_data.get("max_level", 1)
                current_lvl = t_data.get("level", 0)
            elif tgt_active:
                current_lvl = 1
                num_segments = 1
            else:
                current_lvl = 0

            if current_lvl > 0 and num_segments > 0 and edge_t >= 1.0 and color_t >= 1.0:
                h1 = abs(mid_y - y1)
                w_seg = abs(x2 - x1)
                h2 = abs(y2 - mid_y)
                total_len = h1 + w_seg + h2

                if total_len > 0:
                    seg_len = total_len / num_segments
                    sign_y1 = 1 if mid_y >= y1 else -1
                    sign_x = 1 if x2 >= x1 else -1
                    sign_y2 = 1 if y2 >= mid_y else -1

                    for i in range(current_lvl):
                        d_start = i * seg_len
                        d_end = (i + 1) * seg_len

                        def get_coords(d):
                            if d <= h1:
                                return x1, y1 + sign_y1 * d
                            elif d <= h1 + w_seg:
                                return x1 + sign_x * (d - h1), mid_y
                            else:
                                return x2, mid_y + sign_y2 * (d - h1 - w_seg)

                        sx_p, sy_p = get_coords(d_start)
                        ex_p, ey_p = get_coords(d_end)

                        c.create_line(sx_p, sy_p, ex_p, ey_p, width=max(2, int(4 * s)), fill="#3182ce", tags="skills")

    # 2. Tile-Knoten zeichnen
    for sid, data in SKILLS.items():
        x = bx + data["ox"] * s + px
        y = cy + data["oy"] * s + py

        unlocked = is_skill_unlocked(sid)
        maxed = data.get("repeatable") and data["level"] >= data.get("max_level", 999)
        reachable = is_skill_reachable(sid)
        appear = node_appear(sid)
        if appear <= 0.01:
            continue  # Weiter entfernte Skills werden gar nicht gezeigt

        current_cost = get_skill_cost(data)

        # Solange die farbige Linie noch unterwegs ist, bleibt der Skill grau
        reach = node_reach(sid)
        reach_done = reach >= 1.0
        # Kleiner "Pop", sobald die Linie ankommt und der Skill farbig wird
        pop_x = max(0.0, min(1.0, (reach - 0.8) / 0.2))
        pop = 1.0 + 0.25 * math.sin(math.pi * pop_x)

        # Nur erreichbare Skills vergrößern sich beim Hovern
        p = hover_progress[sid] if (reachable and reach_done) else 0.0
        ease_p = 1.0 - (1.0 - p) * (1.0 - p)
        appear_ease = 1.0 - (1.0 - appear) * (1.0 - appear)
        current_node_w = node_w * (1.0 + 0.2 * ease_p) * appear_ease * pop

        box_x1, box_y1, box_x2, box_y2 = x - current_node_w, y - current_node_w, x + current_node_w, y + current_node_w
        r = 6 * s
        line_w = max(2, int(3 * s))

        if maxed or (unlocked and not data.get("repeatable")):
            bg_col = "#2b6cb0"
            outline_col = "#63b3ed"
            txt_col = "#63b3ed" if maxed else "#f2c75a"
            sub_col = "#63b3ed"
            show_icon = True
        elif reachable and reach_done:
            if money >= current_cost:
                bg_col = "#2f855a"
                outline_col = "#48bb78"
            else:
                bg_col = "#742a2a"
                outline_col = "#9b2c2c"
            txt_col = CREAM
            sub_col = "#cbd5e0"
            show_icon = True
        else:
            bg_col = "#3a414e"
            outline_col = "#4a5568"
            txt_col = "#718096"
            sub_col = "#4a5568"
            show_icon = False  # Versteckt Icon bei gesperrten Skills

        rounded(c, box_x1, box_y1, box_x2, box_y2, r, fill=bg_col, outline="", tags="skills")
        rounded(c, box_x1, box_y1, box_x2, box_y2, r, fill="", outline=outline_col, width=line_w, tags="skills")

        if show_icon:
            draw_skill_icon(c, data["icon"], x, y, current_node_w / 22.0, txt_col, bg_col)

        # Name und Preis nur anzeigen, wenn der Skill erreichbar (freigeschaltet oder Pfad offen) ist
        if reachable and reach_done:
            name_label = data["name"]

            c.create_text(x, y + current_node_w + 9 * s, text=name_label, fill=txt_col, font=font("Arial", 8, True), tags="skills")

            if not maxed and (not unlocked or data.get("repeatable")):
                cost_txt = f"{current_cost / 100:.2f} €".replace(".", ",") if current_cost >= 100 else f"{current_cost} ct"
                if data.get("repeatable"):
                    cost_txt = f"{data['level']}/{data['max_level']} · {cost_txt}"
                c.create_text(x, y + current_node_w + 20 * s, text=cost_txt, fill=sub_col, font=font("Arial", 7), tags="skills")
            elif maxed:
                c.create_text(x, y + current_node_w + 20 * s, text="MAX", fill="#63b3ed", font=font("Arial", 7, True), tags="skills")

    # 3. Tooltip nach 5 Sekunden anzeigen (nur für erreichbare Skills)
    if tooltip_active_skill and tooltip_active_skill in SKILLS and is_skill_reachable(tooltip_active_skill):
        d = SKILLS[tooltip_active_skill]
        tx = mouse_pos["x"] + 15
        ty = mouse_pos["y"] + 15
        desc_text = f"{d['name']}\n{d['desc']}"

        tw, th = 210 * s, 45 * s
        rounded(c, tx, ty, tx + tw, ty + th, 8 * s, fill="#1a202c", outline="#63b3ed", width=max(1, int(2 * s)), tags="tooltip")
        c.create_text(tx + 10 * s, ty + 8 * s, anchor="nw", text=desc_text, fill=CREAM, font=font("Arial", 8), tags="tooltip")

    # Ebenen: Skill-Tree direkt unter die vordere Tischebene schieben, der Tooltip bleibt ganz oben
    try:
        c.tag_lower("skills", "frame")
    except tk.TclError:
        pass
    c.tag_raise("tooltip")


def draw_ui():
    if screen != "game":
        return
    c = canvas
    w, h, s = layout["w"], layout["h"], layout["s"]
    c.delete("ui")

    if current and is_skill_unlocked("unlock_deck") and not deck_unlocked_but_not_drawn:
        rank, (_, name, _) = current
        rank_label = FACE_CARD_NAMES.get(rank, rank)
        title = "Joker" if rank == "JK" else f"{name} {rank_label}"
        c.create_text(layout["cx"] + 1.5 * s, 43.5 * s, text=title, fill="#2e1a0c", font=font("Arial", 16, True), tags="ui")
        c.create_text(layout["cx"], 42 * s, text=title, fill=CREAM, font=font("Arial", 16, True), tags="ui")
    else:
        text_msg = "Leere Matte" if not is_skill_unlocked("unlock_deck") else "Klicke zum Aufdecken!"
        c.create_text(layout["cx"], 42 * s, text=text_msg, fill=CREAM, font=font("Arial", 14, True), tags="ui")

    # Geld-Counter: kleine Filzmatte im Stil der großen Matten (Schatten, Rand, Naht, Filz-Struktur)
    euro = f"{money / 100:.2f}".replace(".", ",")
    label = f"Geld: {euro} €"
    fnt = font("Arial", 12, True)
    probe = c.create_text(0, 0, anchor="w", text=label, font=fnt)
    bb = c.bbox(probe)
    c.delete(probe)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]

    coin_r, pad, gap = 9 * s, 11 * s, 8 * s
    x0, y0 = 16 * s, 8 * s
    x1 = x0 + pad + 2 * coin_r + gap + tw + pad
    y1 = y0 + th + 14 * s
    ym = (y0 + y1) / 2

    rounded(c, x0 + 4 * s, y0 + 5 * s, x1 + 4 * s, y1 + 5 * s, 11 * s,
            fill="#3a2210", outline="", tags="ui")                       # Schatten auf dem Holz
    rounded(c, x0, y0, x1, y1, 11 * s, fill="#e3b82f", outline="#8a6a10",
            width=max(2, int(3 * s)), tags="ui")                         # gelber Filz mit Rand
    rnd = random.Random(5)
    for _ in range(max(6, int((x1 - x0) * (y1 - y0) / 450))):            # Filz-Struktur
        fx = rnd.uniform(x0 + 6 * s, x1 - 6 * s)
        fy = rnd.uniform(y0 + 6 * s, y1 - 6 * s)
        c.create_line(fx, fy, fx + 1, fy + 1,
                      fill=rnd.choice(["#e9c43f", "#d4a626", "#dcb02b"]), tags="ui")
    rounded(c, x0 + 4 * s, y0 + 4 * s, x1 - 4 * s, y1 - 4 * s, 8 * s, fill="",
            outline="#f7dc78", dash=(4, 4), tags="ui")                   # genähtete Naht

    ccx = x0 + pad + coin_r                                              # Münze
    c.create_oval(ccx - coin_r, ym - coin_r, ccx + coin_r, ym + coin_r, fill="#f7e7a3",
                  outline="#7a5a0e", width=max(1, int(2 * s)), tags="ui")
    c.create_oval(ccx - coin_r * 0.55, ym - coin_r * 0.55, ccx + coin_r * 0.55, ym + coin_r * 0.55,
                  outline="#7a5a0e", width=max(1, int(1.2 * s)), tags="ui")

    tx = ccx + coin_r + gap
    c.create_text(tx + 1.2 * s, ym + 1.2 * s, anchor="w", text=label, fill="#f9e9a6",
                  font=fnt, tags="ui")                                   # heller Schatten auf Gelb
    c.create_text(tx, ym, anchor="w", text=label, fill="#3a2210", font=fnt, tags="ui")

    draw_pause_button(y1 - y0)
    if paused:
        draw_pause_banner()

    msg = "Klick auf grüne Matte = Karte ziehen     F11 = Vollbild" if is_skill_unlocked("unlock_deck") else "Kaufe zuerst das Deck in der rechten Matte, um zu starten!"
    c.create_text(w / 2 + 1, h - 17 * s, text=msg, fill="#2e1a0c", font=font("Arial", 10, True), tags="ui")
    c.create_text(w / 2, h - 18 * s, text=msg, fill=CREAM, font=font("Arial", 10, True), tags="ui")


def draw_card_stack(sx=1.0):
    if screen != "game":
        return
    c = canvas
    s, cx, cy = layout["s"], layout["cx"], layout["cy"]
    c.delete("card")

    cw, ch = CARD_W * s, CARD_H * s
    w = cw * max(sx, 0.02)

    for i in range(3, 0, -1):
        off_x = i * 2.5 * s
        off_y = i * 3 * s
        x0, x1 = cx - w / 2 + off_x, cx + w / 2 + off_x
        y0, y1 = cy - ch / 2 + off_y, cy + ch / 2 + off_y
        rounded(c, x0, y0, x1, y1, 18 * s, fill="#d93838", outline="#7a1212", width=max(1, int(s)), tags="card")

    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - ch / 2, cy + ch / 2
    off = 6 * s

    rounded(c, x0 + off, y0 + off * 1.3, x1 + off, y1 + off * 1.3, 18 * s, fill="#124a24", outline="", tags="card")
    rounded(c, x0, y0, x1, y1, 18 * s, fill="#ffffff", outline="#222222", width=max(1, int(2 * s)), tags="card")

    if w > 20 * s:
        inset = 8 * s
        rounded(c, x0 + inset, y0 + inset, x1 - inset, y1 - inset, 12 * s, fill="#a31c1c", outline="#7a1212", width=max(1, int(2 * s)), tags="card")
        hx, hy = (x0 + x1) / 2, (y0 + y1) / 2
        hw, hh = (x1 - x0) * 0.25, (y1 - y0) * 0.25
        c.create_polygon(hx, hy - hh, hx + hw, hy, hx, hy + hh, hx - hw, hy, fill="#d93838", outline="#e6a1a1", width=max(1, int(s)), tags="card")


def draw_card(card, sx=1.0, blank=False):
    if screen != "game":
        return
    c = canvas
    s, cx, cy = layout["s"], layout["cx"], layout["cy"]
    c.delete("card")

    if not is_skill_unlocked("unlock_deck"):
        return

    if deck_unlocked_but_not_drawn:
        draw_card_stack(sx)
        return

    cw, ch = CARD_W * s, CARD_H * s
    w = cw * max(sx, 0.02)
    for i in range(2, 0, -1):
        off_x = i * 2 * s
        off_y = i * 2.5 * s
        x0, x1 = cx - w / 2 + off_x, cx + w / 2 + off_x
        y0, y1 = cy - ch / 2 + off_y, cy + ch / 2 + off_y
        rounded(c, x0, y0, x1, y1, 18 * s, fill="#d93838", outline="", tags="card")

    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - ch / 2, cy + ch / 2
    off = 6 * s

    rounded(c, x0 + off, y0 + off * 1.3, x1 + off, y1 + off * 1.3, 18 * s, fill="#124a24", outline="", tags="card")
    rounded(c, x0, y0, x1, y1, 18 * s, fill="#ffffff", outline="#222222", width=max(1, int(2 * s)), tags="card")
    if blank or card is None:
        return

    rank, (sym, _, color) = card
    left, top = cx - cw / 2, cy - ch / 2

    for ang, px, py in ((0, left + 24 * s, top + 26 * s), (180, left + cw - 24 * s, top + ch - 28 * s)):
        sign = 1 if ang == 0 else -1
        corner = "J" if rank == "JK" else rank
        c.create_text(px, py, text=corner, angle=ang, fill=color, font=font("Arial", 20 if len(corner) < 2 else 16, True), tags="card")
        c.create_text(px, py + sign * 28 * s, text=sym, angle=ang, fill=color, font=font("Segoe UI Symbol", 18), tags="card")

    if rank == "JK":
        # Joker: Rahmen mit Narrenkappe (drei Zipfel mit Bommeln) und Schriftzug
        inset_x, inset_y = 52 * s, 46 * s
        rounded(c, left + inset_x, top + inset_y, left + cw - inset_x, top + ch - inset_y, 10 * s,
                fill="#fbf1d6", outline=color, width=max(1, int(2 * s)), tags="card")
        by = cy + 4 * s
        tips = [(cx - 58 * s, cy - 24 * s), (cx, cy - 72 * s), (cx + 58 * s, cy - 24 * s)]
        c.create_polygon(cx - 40 * s, by, cx - 44 * s, cy - 44 * s, tips[0][0], tips[0][1], cx - 28 * s, cy - 30 * s,
                         cx - 10 * s, cy - 52 * s, tips[1][0], tips[1][1], cx + 10 * s, cy - 52 * s,
                         cx + 28 * s, cy - 30 * s, tips[2][0], tips[2][1], cx + 44 * s, cy - 44 * s, cx + 40 * s, by,
                         fill=color, outline=color, width=max(1, int(2 * s)), tags="card")
        for tx, ty in tips:
            c.create_oval(tx - 7 * s, ty - 7 * s, tx + 7 * s, ty + 7 * s, fill="#f2c75a", outline=color, width=max(1, int(2 * s)), tags="card")
        rounded(c, cx - 44 * s, by - 2 * s, cx + 44 * s, by + 16 * s, 6 * s, fill="#f2c75a", outline=color, width=max(1, int(2 * s)), tags="card")
        # Gesicht des Narren unter der Kappe
        fy = cy + 54 * s
        c.create_oval(cx - 28 * s, fy - 28 * s, cx + 28 * s, fy + 28 * s, fill="#ffffff", outline=color, width=max(1, int(2 * s)), tags="card")
        for ex in (-10, 10):
            c.create_oval(cx + (ex - 3) * s, fy - 10 * s, cx + (ex + 3) * s, fy - 4 * s, fill=color, outline=color, tags="card")
        c.create_arc(cx - 14 * s, fy - 6 * s, cx + 14 * s, fy + 14 * s, start=200, extent=140, style="arc",
                     outline=color, width=max(2, int(2.5 * s)), tags="card")
        c.create_text(cx, cy + 100 * s, text="JOKER", fill=color, font=font("Georgia", 22, True), tags="card")
    elif rank in ("1", "A"):
        c.create_text(cx, cy, text=sym, fill=color, font=font("Segoe UI Symbol", 90), tags="card")
    elif rank in ("B", "D", "K"):
        # Bildkarte: Rahmen, großer Buchstabe, Symbole oben und unten
        inset_x, inset_y = 52 * s, 46 * s
        rounded(c, left + inset_x, top + inset_y, left + cw - inset_x, top + ch - inset_y, 10 * s,
                fill="#fbf1d6", outline=color, width=max(1, int(2 * s)), tags="card")
        c.create_text(cx, cy - 62 * s, text=sym, fill=color, font=font("Segoe UI Symbol", 30), tags="card")
        c.create_text(cx, cy, text=rank, fill=color, font=font("Georgia", 64, True), tags="card")
        c.create_text(cx, cy + 62 * s, text=sym, angle=180, fill=color, font=font("Segoe UI Symbol", 30), tags="card")
    else:
        for fx, fy in PIPS[rank]:
            c.create_text(left + fx * cw, top + fy * ch, text=sym, angle=180 if fy > 0.5 else 0, fill=color, font=font("Segoe UI Symbol", 28), tags="card")


def redraw_all():
    compute_layout()
    if screen != "game":
        draw_menu()
        return
    draw_table()
    draw_ui()
    draw_skill_tree()
    draw_card(current)
    canvas.tag_raise("pause")


def on_resize(event=None):
    global resize_job
    if resize_job:
        root.after_cancel(resize_job)
    resize_job = root.after(40, redraw_all)


# ---------------------------------------------------------------- Pause
def draw_pause_button(height):
    """Kleine rote Filzmatte oben rechts mit direktem Pause-/Wiedergabe-Symbol (ohne Kreis)."""
    c, w, s = canvas, layout["w"], layout["s"]
    mw = height * 1.6
    x1, y0 = w - 16 * s, 8 * s
    x0, y1 = x1 - mw, y0 + height
    ym = (y0 + y1) / 2

    rounded(c, x0 + 4 * s, y0 + 5 * s, x1 + 4 * s, y1 + 5 * s, 11 * s,
            fill="#3a2210", outline="", tags="ui")                           # Schatten auf dem Holz
    rounded(c, x0, y0, x1, y1, 11 * s, fill="#a3212b", outline="#5e0f15",
            width=max(2, int(3 * s)), tags="ui")                             # roter Filz mit Rand
    rnd = random.Random(9)
    for _ in range(max(6, int(mw * height / 450))):                          # Filz-Struktur
        fx = rnd.uniform(x0 + 6 * s, x1 - 6 * s)
        fy = rnd.uniform(y0 + 6 * s, y1 - 6 * s)
        c.create_line(fx, fy, fx + 1, fy + 1,
                      fill=rnd.choice(["#ad2630", "#8f1b24", "#9c1f29"]), tags="ui")
    rounded(c, x0 + 4 * s, y0 + 4 * s, x1 - 4 * s, y1 - 4 * s, 8 * s, fill="",
            outline="#e0646c", dash=(4, 4), tags="ui")                       # genähtete Naht

    bx, r = (x0 + x1) / 2, height * 0.3                                      # Klick-Bereich
    pause_btn["x"], pause_btn["y"], pause_btn["r"] = bx, ym, r * 1.15
    
    sym_col = "#f2c75a" if pause_hover else CREAM
    u = r * 0.75
    
    # Direktes Zeichnen des Symbols ohne weißen Hintergrundkreis
    if paused:                                                               # Weiter-Dreieck
        c.create_polygon(bx - u * 0.5, ym - u, bx - u * 0.5, ym + u, bx + u * 0.8, ym,
                         fill=sym_col, outline="", tags="ui")
    else:                                                                    # zwei Pause-Balken
        for sgn in (-1, 1):
            c.create_rectangle(bx + sgn * u * 0.5 - u * 0.25, ym - u, bx + sgn * u * 0.5 + u * 0.25, ym + u,
                               fill=sym_col, outline="", tags="ui")


def draw_pause_banner():
    global pause_menu_buttons
    c, w, h, s = canvas, layout["w"], layout["h"], layout["s"]
    mx, my = w / 2, h / 2
    bw, bh = 340 * s, 150 * s
    x0, y0, x1, y1 = mx - bw / 2, my - bh / 2, mx + bw / 2, my + bh / 2
    
    rounded(c, x0 + 5 * s, y0 + 6 * s, x1 + 5 * s, y1 + 6 * s, 16 * s,
            fill="#2e1a0c", outline="", tags=("ui", "pause"))
    rounded(c, x0, y0, x1, y1, 16 * s, fill="#6b3e1d", outline="#2e1a0c",
            width=max(2, int(3 * s)), tags=("ui", "pause"))
    rounded(c, x0 + 6 * s, y0 + 6 * s, x1 - 6 * s, y1 - 6 * s, 11 * s, fill="",
            outline="#c9a064", dash=(5, 5), tags=("ui", "pause"))
            
    c.create_text(mx + 2 * s, y0 + 22 * s + 2 * s, text="Pausiert", fill="#2e1a0c",
                  font=("Georgia", max(10, int(24 * s)), "bold"), tags=("ui", "pause"))
    c.create_text(mx, y0 + 22 * s, text="Pausiert", fill=CREAM,
                  font=("Georgia", max(10, int(24 * s)), "bold"), tags=("ui", "pause"))

    # Menü-Buttons im Pausenbanner zeichnen
    pause_menu_buttons = {}
    btn_w, btn_h = 260 * s, 32 * s
    
    # 1. Weiter-Button
    bx1, by1 = mx - btn_w / 2, y0 + 52 * s
    rounded(c, bx1, by1, bx1 + btn_w, by1 + btn_h, 8 * s, fill="#4a2a12", outline="#c9a064", width=2, tags=("ui", "pause"))
    c.create_text(mx, by1 + btn_h / 2, text="Weiter spielen", fill=CREAM, font=font("Arial", 11, True), tags=("ui", "pause"))
    pause_menu_buttons["resume"] = (bx1, by1, bx1 + btn_w, by1 + btn_h)

    # 2. Zum Hauptmenü-Button
    bx2, by2 = mx - btn_w / 2, y0 + 94 * s
    rounded(c, bx2, by2, bx2 + btn_w, by2 + btn_h, 8 * s, fill="#4a2a12", outline="#c9a064", width=2, tags=("ui", "pause"))
    c.create_text(mx, by2 + btn_h / 2, text="Zum Hauptmenü", fill=CREAM, font=font("Arial", 11, True), tags=("ui", "pause"))
    pause_menu_buttons["home"] = (bx2, by2, bx2 + btn_w, by2 + btn_h)


def pause_hit(x, y):
    return (x - pause_btn["x"]) ** 2 + (y - pause_btn["y"]) ** 2 <= pause_btn["r"] ** 2


def toggle_pause(event=None):
    global paused
    if screen != "game":
        return
    paused = not paused
    draw_ui()
    canvas.tag_raise("pause")


# ---------------------------------------------------------------- Speicherstände (4 Slots)
NUM_SLOTS = 4
SAVE_NAME = "card_cremental_saves.json"
NAME_MAX = 16                    # längster Slot-Name
save_data = {"slots": [None] * NUM_SLOTS, "names": [None] * NUM_SLOTS}
renaming = None                  # Slot, der gerade umbenannt wird
rename_entry = None              # Eingabefeld dafür
current_slot = None              # Slot des laufenden Spiels
confirm_delete = None            # Slot, bei dem gerade "Sicher?" angezeigt wird


def find_save_file():
    # Neben dem Skript speichern; ist dort nicht schreibbar, dann im Benutzerordner
    for folder in (os.path.dirname(os.path.abspath(__file__)), os.path.expanduser("~")):
        path = os.path.join(folder, SAVE_NAME)
        try:
            with open(path, "a", encoding="utf-8"):
                pass
            return path
        except OSError:
            continue
    return None


SAVE_FILE = find_save_file()


def slot_name(i):
    return save_data["names"][i] or f"Slot {i + 1}"


def load_file():
    save_data["slots"] = [None] * NUM_SLOTS
    save_data["names"] = [None] * NUM_SLOTS
    if not SAVE_FILE:
        return
    try:
        with open(SAVE_FILE, encoding="utf-8") as f:
            raw = json.load(f)
        slots = raw.get("slots", [])
        for i in range(min(NUM_SLOTS, len(slots))):
            if isinstance(slots[i], dict):
                save_data["slots"][i] = slots[i]
        names = raw.get("names", [])
        for i in range(min(NUM_SLOTS, len(names))):
            if isinstance(names[i], str) and names[i].strip():
                save_data["names"][i] = names[i].strip()[:NAME_MAX]
    except (OSError, ValueError, AttributeError):
        pass


def write_file():
    if not SAVE_FILE:
        return
    try:
        tmp = SAVE_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(save_data, f, ensure_ascii=False, indent=1)
        os.replace(tmp, SAVE_FILE)           # erst komplett schreiben, dann ersetzen
    except OSError:
        pass


def snapshot():
    return {
        "money": money,
        "skills": {sid: {"unlocked": d["unlocked"], "level": d.get("level", 0)} for sid, d in SKILLS.items()},
        "current": current,
        "undrawn": deck_unlocked_but_not_drawn,
        "pan": [tree_pan["x"], tree_pan["y"]],
        "saved": time.time(),
    }


def save_game():
    if current_slot is None:
        return
    save_data["slots"][current_slot] = snapshot()
    write_file()


def sync_animations():
    # Linien und Knoten sofort im Endzustand zeigen (ohne Aufbau-Animation)
    for key in color_anim:
        color_anim[key] = color_target(key)
    for key in edge_anim:
        edge_anim[key] = edge_target(key[0])


def reset_state():
    global money, current, deck, deck_unlocked_but_not_drawn, target_hovered_skill, tooltip_active_skill
    money = 10
    current = None
    deck = []
    deck_unlocked_but_not_drawn = True
    for d in SKILLS.values():
        d["unlocked"] = False
        if d.get("repeatable"):
            d["level"] = 0
    tree_pan["x"] = tree_pan["y"] = 0.0
    for sid in hover_progress:
        hover_progress[sid] = 0.0
    target_hovered_skill = None
    tooltip_active_skill = None
    sync_animations()


def apply_snapshot(data):
    global money, current, deck_unlocked_but_not_drawn
    money = int(data["money"])
    for sid, saved in data.get("skills", {}).items():
        if sid in SKILLS:
            SKILLS[sid]["unlocked"] = bool(saved.get("unlocked", False))
            if SKILLS[sid].get("repeatable"):
                SKILLS[sid]["level"] = max(0, min(int(saved.get("level", 0)), SKILLS[sid].get("max_level", 999)))
    deck_unlocked_but_not_drawn = bool(data.get("undrawn", True))
    cur = data.get("current")
    current = (cur[0], tuple(cur[1])) if cur else None
    pan = data.get("pan", [0, 0])
    tree_pan["x"], tree_pan["y"] = float(pan[0]), float(pan[1])
    if is_skill_unlocked("unlock_deck"):
        new_deck()
        if current in deck:                  # die aktuell liegende Karte gehört nicht in den Stapel
            deck.remove(current)
    sync_animations()


def slot_info(i):
    data = save_data["slots"][i]
    if not data:
        return None
    try:
        euro = f"{int(data['money']) / 100:.2f}".replace(".", ",")
        n = sum(1 for d in data.get("skills", {}).values() if d.get("unlocked") or d.get("level", 0) > 0)
        return f"{euro} €  ·  {n} Fähigkeiten"
    except (KeyError, ValueError, TypeError):
        return "beschädigter Spielstand"


def open_slot(i):
    global current_slot, paused
    current_slot = i
    paused = False
    reset_state()
    data = save_data["slots"][i]
    if data:
        try:
            apply_snapshot(data)
        except (KeyError, ValueError, TypeError, IndexError):
            reset_state()                    # kaputter Spielstand: neu anfangen
    save_game()                              # leerer Slot ist ab jetzt belegt
    set_screen("game")


def autosave():
    if screen == "game":
        save_game()
    root.after(5000, autosave)


def quit_app(event=None):
    if screen == "game":
        save_game()
    root.destroy()


# ---------------------------------------------------------------- Slot umbenennen (Rechtsklick)
def rename_font():
    return ("Arial", max(8, int(14 * layout["s"])), "bold")


def place_rename_entry():
    """Eingabefeld über dem Slot-Namen (wird auch nach dem Neuzeichnen wieder angelegt)."""
    if renaming is None:
        return
    key = f"slot{renaming}"
    if key not in home_buttons:
        return
    x0, y0, x1, y1 = home_buttons[key]
    s = layout["s"]
    rename_entry.config(font=rename_font())
    canvas.delete("rename")
    canvas.create_window(x0 + 20 * s, (y0 + y1) / 2 - 10 * s, anchor="w", window=rename_entry, tags="rename")


def start_rename(event):
    global renaming, rename_entry
    hit = home_button_at(event.x, event.y)
    finish_rename(True)                                  # laufende Eingabe zuerst übernehmen
    if not (hit and hit.startswith("slot")):
        return
    i = int(hit[4:])
    renaming = i
    rename_entry = tk.Entry(root, font=rename_font(), width=NAME_MAX, bg="#2e1a0c", fg=CREAM,
                            insertbackground=CREAM, relief="flat", highlightthickness=2,
                            highlightbackground="#c9a064", highlightcolor="#f2c75a",
                            validate="key",
                            validatecommand=(root.register(lambda p: len(p) <= NAME_MAX), "%P"))
    rename_entry.insert(0, slot_name(i))
    rename_entry.bind("<Return>", lambda e: (finish_rename(True), "break")[1])
    rename_entry.bind("<Escape>", lambda e: (finish_rename(False), "break")[1])
    rename_entry.bind("<FocusOut>", lambda e: finish_rename(True))
    draw_menu_buttons()                                  # Namen des Slots ausblenden
    place_rename_entry()
    rename_entry.focus_set()
    rename_entry.select_range(0, "end")
    rename_entry.icursor("end")


def finish_rename(commit=True):
    global renaming, rename_entry
    if renaming is None:
        return
    i, entry = renaming, rename_entry
    name = entry.get().strip()
    renaming = None
    rename_entry = None
    canvas.delete("rename")
    entry.destroy()
    if commit:
        save_data["names"][i] = name[:NAME_MAX] if name and name != f"Slot {i + 1}" else None
        write_file()
    root.focus_set()
    if screen == "slots":
        draw_menu_buttons()


# ---------------------------------------------------------------- Startbildschirm & Slot-Auswahl
HOME_MAT = (540, 430)            # Größe der roten Matte (Entwurfspixel)


def set_screen(name):
    global screen, home_hover, confirm_delete
    finish_rename(True)
    screen = name
    home_hover = None
    confirm_delete = None
    canvas.config(cursor="")
    canvas.delete("all")
    redraw_all()


def draw_menu():
    """Holztisch mit großer roter Filzmatte: Startbildschirm oder Slot-Auswahl."""
    c = canvas
    w, h, s = layout["w"], layout["h"], layout["s"]
    c.delete("all")
    mx, my = w / 2, h / 2

    rnd, planks = build_wood()
    draw_wood(planks, "home")
    draw_mat(rnd, mx, my, "#a3212b", "#5e0f15", ["#ad2630", "#8f1b24", "#9c1f29"], "#e0646c",
             "home", size=HOME_MAT)

    top = my - HOME_MAT[1] / 2 * s
    if screen == "home":
        title, ty, size = "Card Cremental", 90, 40
        hint = "Wähle 'Spielen' zum Starten     F11 = Vollbild"
        for i, (sym, col) in enumerate((("♥", CREAM), ("♦", CREAM), ("♠", "#3a0a10"), ("♣", "#3a0a10"))):
            c.create_text(mx + (i - 1.5) * 52 * s, top + 150 * s, text=sym, fill=col,
                          font=("Segoe UI Symbol", max(8, int(30 * s))), tags="home")
    else:
        title, ty, size = "Spielstand wählen", 55, 28
        hint = "Rechtsklick auf einen Slot = umbenennen     Wird automatisch gespeichert     F11 = Vollbild"
    title_font = ("Georgia", max(10, int(size * s)), "bold")
    c.create_text(mx + 2.5 * s, top + ty * s + 3 * s, text=title, fill="#4a0c12", font=title_font, tags="home")
    c.create_text(mx, top + ty * s, text=title, fill=CREAM, font=title_font, tags="home")

    c.create_text(mx + 1, h - 17 * s, text=hint, fill="#2e1a0c", font=font("Arial", 10, True), tags="home")
    c.create_text(mx, h - 18 * s, text=hint, fill=CREAM, font=font("Arial", 10, True), tags="home")
    draw_menu_buttons()
    place_rename_entry()


def draw_plate(x0, y0, x1, y1, hot):
    """Holz-Platte mit Schatten und genähtem Rand (Knöpfe und Slots)."""
    c, s = canvas, layout["s"]
    rounded(c, x0 + 4 * s, y0 + 5 * s, x1 + 4 * s, y1 + 5 * s, 14 * s,
            fill="#4a0c12", outline="", tags="hbtn")                         # Schatten auf dem Filz
    rounded(c, x0, y0, x1, y1, 14 * s, fill="#8a5a2b" if hot else "#6b3e1d",
            outline="#2e1a0c", width=max(2, int(3 * s)), tags="hbtn")        # Holz
    rounded(c, x0 + 5 * s, y0 + 5 * s, x1 - 5 * s, y1 - 5 * s, 10 * s, fill="",
            outline="#c9a064", dash=(5, 5), tags="hbtn")                     # Naht


def menu_button(key, y, bw, bh, label, size=17):
    c, s = canvas, layout["s"]
    mx = layout["w"] / 2
    x0, y0, x1, y1 = mx - bw * s / 2, y - bh * s / 2, mx + bw * s / 2, y + bh * s / 2
    home_buttons[key] = (x0, y0, x1, y1)
    hot = home_hover == key
    draw_plate(x0, y0, x1, y1, hot)
    c.create_text(mx + 1.5 * s, y + 1.5 * s, text=label, fill="#2e1a0c",
                  font=font("Arial", size, True), tags="hbtn")
    c.create_text(mx, y, text=label, fill="#f2c75a" if hot else CREAM,
                  font=font("Arial", size, True), tags="hbtn")


def slot_button(i, y):
    c, s = canvas, layout["s"]
    mx = layout["w"] / 2
    bw, bh = 400 * s, 54 * s
    x0, y0, x1, y1 = mx - bw / 2, y - bh / 2, mx + bw / 2, y + bh / 2
    key = f"slot{i}"
    home_buttons[key] = (x0, y0, x1, y1)
    hot = home_hover == key
    draw_plate(x0, y0, x1, y1, hot)

    info = slot_info(i)
    if renaming != i:
        c.create_text(x0 + 20 * s + 1.2 * s, y - 10 * s + 1.2 * s, anchor="w", text=slot_name(i),
                      fill="#2e1a0c", font=font("Arial", 15, True), tags="hbtn")
        c.create_text(x0 + 20 * s, y - 10 * s, anchor="w", text=slot_name(i),
                      fill="#f2c75a" if hot else CREAM, font=font("Arial", 15, True), tags="hbtn")
    c.create_text(x0 + 20 * s, y + 12 * s, anchor="w",
                  text=info if info else "Leer  –  neues Spiel starten",
                  fill="#f2c75a" if info else "#c9a064", font=font("Arial", 10, True), tags="hbtn")

    if info:                                                   # Löschen-Knopf (zweimal klicken)
        confirm = confirm_delete == i
        dx1 = x1 - 14 * s
        dx0 = dx1 - (84 * s if confirm else 34 * s)
        dy0, dy1 = y - 17 * s, y + 17 * s
        dkey = f"del{i}"
        home_buttons[dkey] = (dx0, dy0, dx1, dy1)
        dhot = home_hover == dkey
        rounded(c, dx0, dy0, dx1, dy1, 8 * s,
                fill="#c0303a" if confirm else ("#6e1f26" if dhot else "#4a2a12"),
                outline="#2e1a0c", width=max(2, int(2 * s)), tags="hbtn")
        c.create_text((dx0 + dx1) / 2, (dy0 + dy1) / 2, text="Sicher?" if confirm else "✕", fill=CREAM,
                      font=font("Arial", 10 if confirm else 13, True), tags="hbtn")


def draw_menu_buttons():
    c = canvas
    w, h, s = layout["w"], layout["h"], layout["s"]
    top = h / 2 - HOME_MAT[1] / 2 * s
    c.delete("hbtn")
    home_buttons.clear()
    if screen == "home":
        menu_button("play", top + 245 * s, 220, 52, "Spielen")
        menu_button("quit", top + 315 * s, 220, 52, "Beenden")
    else:
        for i in range(NUM_SLOTS):
            slot_button(i, top + (125 + 66 * i) * s)
        menu_button("back", top + 392 * s, 180, 38, "Zurück", size=13)


def home_button_at(x, y):
    for key in reversed(list(home_buttons)):               # später gezeichnete (obere) Knöpfe zuerst
        x0, y0, x1, y1 = home_buttons[key]
        if x0 <= x <= x1 and y0 <= y <= y1:
            return key
    return None


def home_motion(event):
    global home_hover
    hit = home_button_at(event.x, event.y)
    if hit != home_hover:
        home_hover = hit
        draw_menu_buttons()
    canvas.config(cursor="hand2" if hit else "")


def home_click(event):
    global confirm_delete
    if renaming is not None:                             # Klick daneben übernimmt den Namen
        finish_rename(True)
        return
    hit = home_button_at(event.x, event.y)
    if screen == "home":
        if hit == "play":
            set_screen("slots")
        elif hit == "quit":
            quit_app()
        return

    # Slot-Auswahl
    if hit and hit.startswith("del"):
        i = int(hit[3:])
        if confirm_delete == i:                              # zweiter Klick: wirklich löschen
            save_data["slots"][i] = None
            save_data["names"][i] = None
            write_file()
            confirm_delete = None
        else:
            confirm_delete = i
        draw_menu_buttons()
        return
    confirm_delete = None
    if hit and hit.startswith("slot"):
        open_slot(int(hit[4:]))
    elif hit == "back":
        set_screen("home")
    else:
        draw_menu_buttons()


def go_home(event=None):
    if screen == "home" or renaming is not None:         
        return
    if screen == "game":
        save_game()
    set_screen("home")


# ---------------------------------------------------------------- Hover & Animationsschleife
def update_hover_animation():
    global anim_job
    anim_active = False

    for sid in SKILLS:
        target = 1.0 if sid == target_hovered_skill and is_skill_reachable(sid) else 0.0
        current_val = hover_progress[sid]

        if abs(current_val - target) > 0.005:
            diff = target - current_val
            step = diff * 0.25 if diff > 0 else diff * 0.15
            hover_progress[sid] = current_val + step
            anim_active = True
        else:
            hover_progress[sid] = target

    if step_reveal():
        anim_active = True

    draw_skill_tree()

    if anim_active:
        anim_job = root.after(16, update_hover_animation)
    else:
        anim_job = None


def trigger_tooltip(sid):
    global tooltip_active_skill
    if target_hovered_skill == sid and is_skill_reachable(sid):
        tooltip_active_skill = sid
        redraw_all()


def on_mouse_move(event):
    global target_hovered_skill, hover_timer, tooltip_active_skill, mouse_pos, anim_job, pause_hover
    if screen != "game":
        home_motion(event)
        return
    over = pause_hit(event.x, event.y)
    if over != pause_hover:                       # Pause-Knopf hervorheben
        pause_hover = over
        canvas.config(cursor="hand2" if over else "")
        draw_ui()
    if paused:
        return
    mouse_pos["x"] = event.x
    mouse_pos["y"] = event.y

    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    mw, mh = MAT_W * s, MAT_H * s
    mx0, my0, mx1, my1 = bx - mw / 2, cy - mh / 2, bx + mw / 2, cy + mh / 2

    new_hovered = None
    if mx0 <= event.x <= mx1 and my0 <= event.y <= my1:
        node_w = 22 * s
        px, py = tree_pan["x"] * s, tree_pan["y"] * s
        for sid, data in SKILLS.items():
            nx = bx + data["ox"] * s + px
            ny = cy + data["oy"] * s + py
            if nx - node_w <= event.x <= nx + node_w and ny - node_w <= event.y <= ny + node_w:
                if is_skill_reachable(sid):
                    new_hovered = sid
                break

    if new_hovered != target_hovered_skill:
        target_hovered_skill = new_hovered
        tooltip_active_skill = None
        if hover_timer:
            root.after_cancel(hover_timer)
            hover_timer = None

        if target_hovered_skill:
            hover_timer = root.after(5000, lambda: trigger_tooltip(target_hovered_skill))

        if not anim_job:
            anim_job = root.after(16, update_hover_animation)


# ---------------------------------------------------------------- Ablauf
def start_cooldown():
    global cooldown_active
    cooldown_active = True
    root.after(COOLDOWN_MS, stop_cooldown)


def stop_cooldown():
    global cooldown_active
    cooldown_active = False


def next_card(event=None):
    global busy, deck_unlocked_but_not_drawn, current
    if paused or busy or cooldown_active or not is_skill_unlocked("unlock_deck"):
        return

    busy = True
    if deck_unlocked_but_not_drawn:
        deck_unlocked_but_not_drawn = False
        current = draw_from_deck()
        flip_from_back(0)
    else:
        flip(0)


def flip_from_back(frame):
    global busy, current
    if frame == FLIP_FRAMES:
        draw_ui()
    if frame >= 2 * FLIP_FRAMES:
        draw_card(current)
        busy = False
        return
    sx = abs(1 - (frame + 1) / FLIP_FRAMES) if frame < FLIP_FRAMES else (frame + 1 - FLIP_FRAMES) / FLIP_FRAMES
    if frame < FLIP_FRAMES:
        draw_card_stack(sx)
    else:
        draw_card(current, sx)
    root.after(DELAY, flip_from_back, frame + 1)


def flip(frame):
    global busy, current
    if frame == FLIP_FRAMES:
        current = draw_from_deck()
        draw_ui()
    if frame >= 2 * FLIP_FRAMES:
        draw_card(current)
        busy = False
        return
    draw_card(current, abs(1 - (frame + 1) / FLIP_FRAMES), blank=True)
    root.after(DELAY, flip, frame + 1)


def on_right_press(event):
    global drag_start
    if screen == "slots":
        start_rename(event)
        return
    if screen != "game" or paused:
        return
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    mw, mh = MAT_W * s, MAT_H * s
    mx0, my0, mx1, my1 = bx - mw / 2, cy - mh / 2, bx + mw / 2, cy + mh / 2

    if mx0 <= event.x <= mx1 and my0 <= event.y <= my1:
        drag_start["x"] = event.x
        drag_start["y"] = event.y


def on_right_drag(event):
    global drag_start
    if screen != "game" or paused:
        return
    s = layout["s"]
    dx = event.x - drag_start["x"]
    dy = event.y - drag_start["y"]

    tree_pan["x"] += dx / s
    tree_pan["y"] += dy / s

    drag_start["x"] = event.x
    drag_start["y"] = event.y
    draw_skill_tree()


def handle_click(event):
    global money, current, deck_unlocked_but_not_drawn
    if screen != "game":
        home_click(event)
        return
    if pause_hit(event.x, event.y):
        toggle_pause()
        return
    
    # Klicks im Pausierungs-Menü prüfen
    if paused:
        for btn_name, (x0, y0, x1, y1) in pause_menu_buttons.items():
            if x0 <= event.x <= x1 and y0 <= event.y <= y1:
                if btn_name == "resume":
                    toggle_pause()
                elif btn_name == "home":
                    go_home()
        return

    if cooldown_active:
        return

    s, bx, cy = layout["s"], layout["bx"], layout["cy"]

    mw, mh = MAT_W * s, MAT_H * s
    mx0, my0, mx1, my1 = bx - mw / 2, cy - mh / 2, bx + mw / 2, cy + mh / 2

    if mx0 <= event.x <= mx1 and my0 <= event.y <= my1:
        node_w = 22 * s
        px, py = tree_pan["x"] * s, tree_pan["y"] * s
        for sid, data in SKILLS.items():
            if data.get("repeatable") and data["level"] >= data.get("max_level", 999):
                continue
            if not data.get("repeatable") and data["unlocked"]:
                continue

            nx = bx + data["ox"] * s + px
            ny = cy + data["oy"] * s + py
            if nx - node_w <= event.x <= nx + node_w and ny - node_w <= event.y <= ny + node_w:
                reachable = is_skill_reachable(sid)
                current_cost = get_skill_cost(data)

                if reachable and money >= current_cost:
                    money -= current_cost
                    if data.get("repeatable"):
                        data["level"] += 1
                    else:
                        data["unlocked"] = True

                    if sid == "unlock_deck":
                        new_deck()
                        deck_unlocked_but_not_drawn = True
                        start_cooldown()
                    elif sid in ("high_cards", "face_cards", "joker"):
                        new_deck()
                        start_cooldown()
                    elif sid == "auto_draw":
                        start_cooldown()

                    redraw_all()
                    kick_anim()
                    save_game()
                return
        return

    if is_skill_unlocked("unlock_deck"):
        next_card()


def check_auto_draw():
    if screen == "game" and not paused and is_skill_unlocked("auto_draw") and is_skill_unlocked("unlock_deck") and not busy and not deck_unlocked_but_not_drawn and not cooldown_active:
        next_card()
    root.after(2000, check_auto_draw)


def live_ui_update():
    if screen == "game":
        draw_ui()
        draw_skill_tree()
        canvas.tag_raise("pause")
    root.after(250, live_ui_update)


def toggle_fullscreen(event=None):
    root.attributes("-fullscreen", not root.attributes("-fullscreen"))


def end_fullscreen(event=None):
    root.attributes("-fullscreen", False)


# Bindings und Initialisierung
canvas.bind("<Configure>", on_resize)
canvas.bind("<Button-1>", handle_click)
canvas.bind("<Button-3>", on_right_press)
canvas.bind("<B3-Motion>", on_right_drag)
canvas.bind("<Motion>", on_mouse_move)

root.bind("<F11>", toggle_fullscreen)
root.bind("<Escape>", end_fullscreen)

load_file()
root.protocol("WM_DELETE_WINDOW", quit_app)
redraw_all()
root.after(5000, autosave)
root.after(2000, check_auto_draw)
root.after(250, live_ui_update)
root.mainloop()
