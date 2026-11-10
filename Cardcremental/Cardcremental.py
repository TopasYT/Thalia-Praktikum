"""
Card Cremental  -  Spielkarte auf Filzmatte und Holztisch (nur tkinter, keine Installation).
Symbole einfarbig, Münz-Pfeil zeigt nach oben an der rechten oberen Ecke.

Bedienung:
    Leertaste / Klick auf grüne Matte = nächste Karte ziehen / aufdecken
    Rechte Maustaste auf blauer Matte gedrückt halten + ziehen = Skill-Tree verschieben
    Klick auf Skill-Tree = Skills kaufen / upgraden
    F11                             = Vollbild an/aus
    Esc                             = Vollbild beenden
"""
import random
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
busy = False
cooldown_active = False
deck_unlocked_but_not_drawn = True
resize_job = None
layout = {"s": 1.0, "w": BASE_W, "h": BASE_H, "cx": 230, "bx": 650, "cy": BASE_H / 2}

tree_pan = {"x": 0.0, "y": 0.0}
drag_start = {"x": 0, "y": 0}

HIGH_CARD_VALUES = {
    "6": 60, "7": 70, "8": 80, "9": 90, "10": 100
}

# --- SKILL TREE DATENSTRUKTUR ---
SKILLS = {
    "unlock_deck": {
        "name": "Deck freischalten", "cost": 10, "icon": "🃏", "desc": "Startet das Kartenspiel (1-5)",
        "ox": 0, "oy": 0, "unlocked": False, "repeatable": False, "edges": ["val_boost", "karo_bonus", "high_cards"]
    },
    "val_boost": {
        "name": "Kartenwert +10%", "base_cost": 20, "cost_scale": 1.4, "icon": "coin_arrow", "desc": "Erhöht Kartenwert um +10% (max. 10x)",
        "ox": -110, "oy": 0, "unlocked": False, "repeatable": True, "level": 0, "max_level": 10, "edges": []
    },
    "karo_bonus": {
        "name": "Karos Glück", "cost": 40, "icon": "♦", "desc": "Karo-Karten bringen doppelt",
        "ox": 110, "oy": 0, "unlocked": False, "repeatable": False, "edges": []
    },
    "high_cards": {
        "name": "Große Zahlen (6-10)", "cost": 500, "icon": "💎", "desc": "6-10 bringen massive Erträge",
        "ox": 0, "oy": -110, "unlocked": False, "repeatable": False, "edges": ["auto_draw"]
    },
    "auto_draw": {
        "name": "Autopilot", "cost": 250, "icon": "⏳", "desc": "Zieht automatisch alle 2 Sek.",
        "ox": 0, "oy": -200, "unlocked": False, "repeatable": False, "edges": []
    }
}

# ---------------------------------------------------------------- Fenster (FRÜH INITIALISIERT)
root = tk.Tk()
root.title("Card Cremental - Monochromatic Icons Edition")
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


def new_deck():
    global deck
    ranks = ["1", "2", "3", "4", "5"]
    if is_skill_unlocked("high_cards"):
        ranks += ["6", "7", "8", "9", "10"]
    deck = [(r, s) for s in SUITS for r in ranks]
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
    base_value = HIGH_CARD_VALUES[rank] if rank in HIGH_CARD_VALUES else int(rank)

    val_level = SKILLS["val_boost"]["level"]
    percent_multiplier = 1.0 + (val_level * 0.1)

    suit_multiplier = 2 if card[1][1] == "Karo" and is_skill_unlocked("karo_bonus") else 1

    earned = int(base_value * percent_multiplier * suit_multiplier)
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


def draw_mat(rnd, mx, my, fill, border, specks, stitch):
    c, s = canvas, layout["s"]
    mw, mh = MAT_W * s, MAT_H * s
    x0, y0, x1, y1 = mx - mw / 2, my - mh / 2, mx + mw / 2, my + mh / 2
    rounded(c, x0 + 8 * s, y0 + 11 * s, x1 + 8 * s, y1 + 11 * s, 26 * s, fill="#3a2210", outline="", tags="mat")
    rounded(c, x0, y0, x1, y1, 26 * s, fill=fill, outline=border, width=max(2, int(4 * s)), tags="mat")
    for _ in range(int(mw * mh / 450)):
        fx = rnd.uniform(x0 + 14 * s, x1 - 14 * s)
        fy = rnd.uniform(y0 + 14 * s, y1 - 14 * s)
        c.create_line(fx, fy, fx + 1, fy + 1, fill=rnd.choice(specks), tags="mat")
    rounded(c, x0 + 10 * s, y0 + 10 * s, x1 - 10 * s, y1 - 10 * s, 18 * s, fill="", outline=stitch, dash=(6, 6), tags="mat")


def draw_table():
    c = canvas
    w, h, s = layout["w"], layout["h"], layout["s"]
    c.delete("bg", "mat")

    rnd = random.Random(7)
    y = 0.0
    while y < h:
        ph = 90 * s * rnd.uniform(0.9, 1.1)
        c.create_rectangle(0, y, w, y + ph, fill=rnd.choice(WOOD), outline="", tags="bg")
        for _ in range(int(w / 25) + 12):
            gx = rnd.uniform(-50, w)
            gy = y + rnd.uniform(3 * s, ph - 3 * s)
            ln = rnd.uniform(40, 300) * s
            c.create_line(gx, gy, gx + ln, gy + rnd.uniform(-2, 2) * s, fill=rnd.choice(GRAIN), tags="bg")
        sx = rnd.uniform(0.1, 0.9) * w
        c.create_line(sx, y, sx, y + ph, fill="#3a2210", width=max(1, int(2 * s)), tags="bg")
        y += ph
        c.create_line(0, y, w, y, fill="#2e1a0c", width=max(2, int(3 * s)), tags="bg")

    cy = layout["cy"]
    draw_mat(rnd, layout["cx"], cy, "#1f7a3a", "#0f4d22", ["#238540", "#1b6f34", "#228039"], "#2e9e4f")
    draw_mat(rnd, layout["bx"], cy, "#1f4e8c", "#12305a", ["#245a9e", "#1a4378", "#215192"], "#4a82c8")


def draw_coin_arrow_icon(c, x, y, s, fg_color):
    """Zeichnet eine einfarbige Münze mit Pfeil nach oben an der rechten oberen Ecke."""
    r = 8 * s
    # Münz-Grundkörper (einfarbig im Stil der Box-Schrift)
    c.create_oval(x - r, y - r, x + r, y + r, fill="", outline=fg_color, width=max(1, int(1.5 * s)), tags="skills")
    c.create_oval(x - r * 0.65, y - r * 0.65, x + r * 0.65, y + r * 0.65, fill="", outline=fg_color, width=max(1, int(0.8 * s)), tags="skills")

    # Pfeil an der rechten oberen Ecke, der nach oben zeigt
    px, py = x + r * 0.5, y - r * 0.5
    # Pfeilschaft (senkrecht nach oben)
    c.create_line(px, py + 5 * s, px, py - 3 * s, fill=fg_color, width=max(2, int(1.5 * s)), tags="skills")
    # Pfeilspitze (nach oben)
    c.create_polygon(
        px, py - 5 * s,
        px - 3 * s, py - 1 * s,
        px + 3 * s, py - 1 * s,
        fill=fg_color, outline=fg_color, tags="skills"
    )


def draw_skill_tree():
    c = canvas
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    c.delete("skills")

    c.create_text(bx, cy - 235 * s, text="FÄHIGKEITEN", fill=CREAM, font=font("Arial", 14, True), tags="skills")

    node_w = 22 * s
    px, py = tree_pan["x"] * s, tree_pan["y"] * s

    # Orthogonale Verbindungslinien von Kante zu Kante zeichnen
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

            src_active = is_skill_unlocked(sid)
            tgt_active = is_skill_unlocked(target_id)
            target_cost = get_skill_cost(t_data)
            maxed = t_data.get("repeatable") and t_data["level"] >= t_data.get("max_level", 999)

            if not src_active:
                base_color = "#4a5568"
            elif maxed or (tgt_active and not t_data.get("repeatable")):
                base_color = "#3182ce"
            elif money >= target_cost:
                base_color = "#48bb78"  # Genug Geld -> Grün
            else:
                base_color = "#742a2a"  # Zu wenig Geld -> Rot

            mid_y = (y1 + y2) / 2

            # Hintergrund-Linie zeichnen
            c.create_line(x1, y1, x1, mid_y, width=max(2, int(4 * s)), fill=base_color, tags="skills")
            c.create_line(x1, mid_y, x2, mid_y, width=max(2, int(4 * s)), fill=base_color, tags="skills")
            c.create_line(x2, mid_y, x2, y2, width=max(2, int(4 * s)), fill=base_color, tags="skills")

            # Blauer Fortschritt für bereits gekaufte Stufen darüberlegen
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

            if current_lvl > 0 and num_segments > 0:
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

    # Tile-Knoten zeichnen
    for sid, data in SKILLS.items():
        x = bx + data["ox"] * s + px
        y = cy + data["oy"] * s + py

        unlocked = is_skill_unlocked(sid)
        maxed = data.get("repeatable") and data["level"] >= data.get("max_level", 999)
        reachable = unlocked or sid == "unlock_deck" or any(is_skill_unlocked(p) for p in SKILLS if sid in SKILLS[p]["edges"])

        current_cost = get_skill_cost(data)

        box_x1, box_y1, box_x2, box_y2 = x - node_w, y - node_w, x + node_w, y + node_w
        r = 6 * s
        line_w = max(2, int(3 * s))

        if maxed or (unlocked and not data.get("repeatable")):
            bg_col = "#2b6cb0"
            outline_col = "#63b3ed"
            txt_col = "#63b3ed" if maxed else "#f2c75a"
            sub_col = "#63b3ed"
            show_icon = True
        elif reachable:
            if money >= current_cost:
                bg_col = "#2f855a"  # Grün (kaufbar)
                outline_col = "#48bb78"
            else:
                bg_col = "#742a2a"  # Rot (zu teuer)
                outline_col = "#9b2c2c"
            txt_col = CREAM
            sub_col = "#cbd5e0"
            show_icon = True
        else:
            bg_col = "#3a414e"  # Grau (gesperrt)
            outline_col = "#4a5568"
            txt_col = "#718096"
            sub_col = "#4a5568"
            show_icon = False

        rounded(c, box_x1, box_y1, box_x2, box_y2, r, fill=bg_col, outline="", tags="skills")
        rounded(c, box_x1, box_y1, box_x2, box_y2, r, fill="", outline=outline_col, width=line_w, tags="skills")

        if show_icon:
            if data["icon"] == "coin_arrow":
                draw_coin_arrow_icon(c, x, y - 3 * s, s, txt_col)
            else:
                # Text-Symbole einfarbig in passender Textfarbe zeichnen
                c.create_text(x, y - 3 * s, text=data["icon"], fill=txt_col, font=font("Segoe UI Symbol", 14), tags="skills")

        if data.get("repeatable"):
            name_label = f"{data['name']} ({data['level']}/{data['max_level']})"
        else:
            name_label = data["name"]

        c.create_text(x, y + node_w + 9 * s, text=name_label, fill=txt_col, font=font("Arial", 8, True), tags="skills")

        if not maxed and (not unlocked or data.get("repeatable")):
            cost_txt = f"{current_cost / 100:.2f} €".replace(".", ",") if current_cost >= 100 else f"{current_cost} ct"
            c.create_text(x, y + node_w + 20 * s, text=cost_txt, fill=sub_col, font=font("Arial", 7), tags="skills")
        elif maxed:
            c.create_text(x, y + node_w + 20 * s, text="MAX", fill="#63b3ed", font=font("Arial", 7, True), tags="skills")


def draw_ui():
    c = canvas
    w, h, s = layout["w"], layout["h"], layout["s"]
    c.delete("ui")

    if current and is_skill_unlocked("unlock_deck") and not deck_unlocked_but_not_drawn:
        rank, (_, name, _) = current
        c.create_text(layout["cx"] + 1.5 * s, 43.5 * s, text=f"{name} {rank}", fill="#2e1a0c", font=font("Arial", 16, True), tags="ui")
        c.create_text(layout["cx"], 42 * s, text=f"{name} {rank}", fill=CREAM, font=font("Arial", 16, True), tags="ui")
    else:
        text_msg = "Leere Matte" if not is_skill_unlocked("unlock_deck") else "Klicke zum Aufdecken!"
        c.create_text(layout["cx"], 42 * s, text=text_msg, fill=CREAM, font=font("Arial", 14, True), tags="ui")

    euro = f"{money / 100:.2f}".replace(".", ",")
    t = c.create_text(20 * s, 12 * s, anchor="nw", text=f"Geld: {euro} €  ({money} ct)", fill="#f2c75a", font=font("Arial", 12, True), tags="ui")
    bx0, by0, bx1, by1 = c.bbox(t)
    pill = rounded(c, bx0 - 8 * s, by0 - 4 * s, bx1 + 8 * s, by1 + 4 * s, 10 * s, fill="#2e1a0c", outline="#c9a064", width=max(1, int(2 * s)), tags="ui")
    c.tag_lower(pill, t)

    msg = "Leertaste / Klick auf grüne Matte = Karte ziehen     F11 = Vollbild" if is_skill_unlocked("unlock_deck") else "Kaufe zuerst das Deck in der rechten Matte, um zu starten!"
    c.create_text(w / 2 + 1, h - 17 * s, text=msg, fill="#2e1a0c", font=font("Arial", 10, True), tags="ui")
    c.create_text(w / 2, h - 18 * s, text=msg, fill=CREAM, font=font("Arial", 10, True), tags="ui")


def draw_card_stack(sx=1.0):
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
        c.create_text(px, py, text=rank, angle=ang, fill=color, font=font("Arial", 20 if len(rank) < 2 else 16, True), tags="card")
        c.create_text(px, py + sign * 28 * s, text=sym, angle=ang, fill=color, font=font("Segoe UI Symbol", 18), tags="card")

    if rank == "1":
        c.create_text(cx, cy, text=sym, fill=color, font=font("Segoe UI Symbol", 90), tags="card")
    else:
        for fx, fy in PIPS[rank]:
            c.create_text(left + fx * cw, top + fy * ch, text=sym, angle=180 if fy > 0.5 else 0, fill=color, font=font("Segoe UI Symbol", 28), tags="card")


def redraw_all():
    compute_layout()
    draw_table()
    draw_ui()
    draw_skill_tree()
    draw_card(current)


def on_resize(event=None):
    global resize_job
    if resize_job:
        root.after_cancel(resize_job)
    resize_job = root.after(40, redraw_all)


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
    if busy or cooldown_active or not is_skill_unlocked("unlock_deck"):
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
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    mw, mh = MAT_W * s, MAT_H * s
    mx0, my0, mx1, my1 = bx - mw / 2, cy - mh / 2, bx + mw / 2, cy + mh / 2

    if mx0 <= event.x <= mx1 and my0 <= event.y <= my1:
        drag_start["x"] = event.x
        drag_start["y"] = event.y


def on_right_drag(event):
    global drag_start
    s = layout["s"]
    dx = event.x - drag_start["x"]
    dy = event.y - drag_start["y"]

    tree_pan["x"] += dx / s
    tree_pan["y"] += dy / s

    drag_start["x"] = event.x
    drag_start["y"] = event.y
    redraw_all()


def handle_click(event):
    global money, current, deck_unlocked_but_not_drawn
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
                reachable = is_skill_unlocked(sid) or sid == "unlock_deck" or any(is_skill_unlocked(p) for p in SKILLS if sid in SKILLS[p]["edges"])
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
                    elif sid == "high_cards":
                        new_deck()
                        start_cooldown()
                    elif sid == "auto_draw":
                        start_cooldown()

                    redraw_all()
                return
        return

    if is_skill_unlocked("unlock_deck"):
        next_card()


def check_auto_draw():
    if is_skill_unlocked("auto_draw") and is_skill_unlocked("unlock_deck") and not busy and not deck_unlocked_but_not_drawn and not cooldown_active:
        next_card()
    root.after(2000, check_auto_draw)


def live_ui_update():
    draw_ui()
    draw_skill_tree()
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

root.bind("<space>", next_card)
root.bind("<F11>", toggle_fullscreen)
root.bind("<Escape>", end_fullscreen)

redraw_all()
root.after(2000, check_auto_draw)
root.after(250, live_ui_update)
root.mainloop()
