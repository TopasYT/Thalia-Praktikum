"""
Card Cremental  -  Spielkarte auf Filzmatte und Holztisch (nur tkinter, keine Installation).
Gesperrte Skills verbergen Namen/Preis und vergrößern sich nicht beim Hovern.

Ordnerstruktur:
    game/scripts/card_cremental.py   = dieses Script
    game/files/m1.mp3 .. m5.mp3      = Hintergrundmusik (zufällige Reihenfolge, kein Lied doppelt hintereinander)
    game/files/card.wav              = Kartenzieh-Sound
    game/files/unlock.wav (oder .mp3) = Sound beim Kaufen im Skill-Tree
    game/files/flash.mp3             = Sound beim Wechsel zwischen den Skill-Trees (Flash)
    game/files/icon.ico              = Fenster-Icon
    game/readme.md

Bedienung:
    Startbildschirm: "Spielen" = Speicherslot wählen, "Credits" = Mitwirkende, "Beenden" = Programm schließen
    Speicherslots:   4 Slots, Klick auf einen Slot = laden bzw. neues Spiel, "✕" = Slot löschen,
                     Rechtsklick auf einen Slot = umbenennen (Enter = übernehmen, Esc = abbrechen)
    Gespeichert wird automatisch (alle 5 Sekunden, bei jedem Kauf, beim Zurückgehen und Beenden)
    Esc                             = Pause anhalten / fortsetzen (hält Ziehen und Kaufen an)
    Buttons im Pausenmenü         = Weiter spielen, Code eingeben, Settings, Zum Hauptmenü
    Admin-Code im Code-Feld       = öffnet den Geld-Editor auf der Pausen-Matte (Geld in € direkt setzen)
    Klick auf die Karte             = nächste Karte ziehen / aufdecken (nur wenn die Maus über der Karte ist;
                                      danach 2 Sekunden Zieh-Cooldown, per Skill bis auf 1 Sekunde)
    Schmale gelbe Matte in der Mitte = Liste der letzten Züge (neuester oben)
    Rechte Maustaste auf blauer Matte gedrückt halten + ziehen = Skill-Tree verschieben
                                      (nur solange der Mauszeiger über der blauen Matte ist)
    Klick auf Skill-Tree            = Skills kaufen / upgraden
    Rebirth (rechts vom Deck)       = gibt dir 1 Rebirthtoken und setzt den Skill-Tree zurück
    Grauer Knopf in der rechten oberen Ecke der blauen Matte = zwischen Skill-Tree (blau) und Rebirth-Tree (lila) wechseln
    F11                             = Vollbild an/aus
    Esc                             = Vollbild beenden

Speicherort der Spielstände (läuft auch als PyInstaller-EXE):
    %APPDATA%\\CardCremental\\card_cremental_saves.json
    (Ist dieser Ordner nicht beschreibbar, wird automatisch ein Ersatzordner genutzt.)
"""
import ctypes
import json
import math
import os
import random
import sys
import shutil
import tempfile
import time
import traceback
import tkinter as tk
import tkinter.font as tkfont
try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageTk
    PIL_OK = True
except ImportError:
    Image = ImageChops = ImageDraw = ImageFilter = ImageFont = ImageTk = None
    PIL_OK = False

try:
    import winsound              # Windows-eigener Sound (für den Kartenzieh-Sound)
except ImportError:
    winsound = None

BASE_W, BASE_H = 980, 560        # Entwurfsgröße (drei Matten nebeneinander)
CARD_W, CARD_H = 240, 336        # Kartengröße
MAT_W, MAT_H = 390, 480          # Größe der Filzmatten (grün und blau)
HIST_W = 120                     # Breite der schmalen gelben Matte (Zug-Liste)
MONEY_MAT_H = 42                 # Höhe der Geld-Matte über der gelben Matte
HIST_GAP = 16                    # Abstand zwischen den Matten
HIST_MAX = 13                    # So viele letzte Züge werden angezeigt
HIST_FADE = 0.9                  # unterster Eintrag ist zu 90 % in die Mattenfarbe ausgeblasst
HIST_FADE_START = 0.45           # Ausblassen beginnt erst ab hier (Anteil der Liste von oben)
FLIP_FRAMES = 8                  # Umdrehen der Karte (je Hälfte)
FLIP_OUT_FRAMES = 14             # die alte oberste Karte wird nach links aus dem Bildschirm geschoben
FLIP_TURN_START = 6              # ab diesem Bild beginnt sich die neue Karte umzudrehen (während die alte noch rausrutscht)
DELAY = 16
DRAW_COOLDOWN_MS = 2000          # Zieh-Cooldown: so lange wartet man zwischen zwei Karten
COOLDOWN_STEP_MS = 100           # Skill "Cooldown": so viel kürzer pro Stufe
SWAP_SPIN_FRAMES = 20            # Länge der Dreh-Animation des Wechsel-Knopfs
CD_TICK_MS = 50                  # Takt, in dem der Zieh-Cooldown herunterzählt
BUY_COOLDOWN_MS = 300            # Kurzer Cooldown nach Deck-Kauf
INFINITE_MONEY = 10 ** 18        # Praktisch unendliches Geld in Cent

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
rebirth_tokens = 0               # gesammelte Rebirthtoken
admin_infinite_money = False     # bleibt nach Rebirth aktiv und hält Geld auf unendlich
tree_mode = "skills"             # "skills" = blauer Skill-Tree, "rebirth" = lila Rebirth-Tree
swap_hover = False               # Maus über dem grauen Wechsel-Knopf?
cursor_state = ""                # aktueller Mauszeiger auf der Spielfläche ("hand2" = klickbar)
swap_angle = 0.0                 # aktuelle Drehung des Symbols im Wechsel-Knopf (Grad)
swap_job = None                  # laufende Dreh-Animation
swap_btn = {"x": -100.0, "y": -100.0, "r": 0.0}   # Lage des Wechsel-Knopfs
MAT_SWAP_FRAMES = 22             # Dauer der Flash-Animation (Rebirth) in Frames (~0,35 s)
SWIRL_FRAMES = 21                # Dauer der Wirbel-Animation beim Tree-Wechsel in Frames (~0,34 s, läuft nach Uhrzeit)
SWIRL_COVER_AT = 1.0             # Anteil der Animation, nach dem der Wirbel die ganze Matte füllt
mat_swap_anim = {"active": False, "frame": 0, "from_mode": "skills", "to_mode": "skills",
                 "style": "flash",  # "flash" = Leuchten (Rebirth), "swirl" = Wirbel vom Knopf (Tree-Wechsel)
                 "frames": 22,      # Dauer dieser Animation in Frames
                 "tint": None,      # Farbe des Flashs ("skills" = blau, "rebirth" = lila); None = nach Ziel-Tree
                 "on_mid": None}    # wird einmal zur Mitte des Flashs ausgeführt (z. B. Rebirth-Reset)
mat_swap_job = None
history = []                     # letzte Züge: (Karte, Ertrag in ct), neuester zuerst
money = 10                       # Startkapital: exakt 10 ct
screen = "home"                  # "home" = Startbildschirm, "slots" = Slot-Auswahl, "credits" = Credits, "game" = Spiel
paused = False                   # Pause (Karten ziehen und Kaufen sind angehalten)
pause_menu_buttons = {}          # Klick-Bereiche im Pausen-Banner
pause_panel = None               # Inhalt der Pausen-Matte: None = Pausenmenü, "settings", "code" oder "money"
code_entry = None                # Eingabefeld für Codes (liegt direkt auf der Pausen-Matte)
code_status = None               # (Meldung, ok) nach dem Bestätigen eines Codes
slider_tracks = {}               # Lautstärkeregler: key -> (x links, x rechts) der Schiene
dragging_slider = None           # Regler, der gerade mit der Maus gezogen wird
music_volume = 0.5               # Hintergrundmusik-Lautstärke (0.0 .. 1.0, Standard mittig = 0.5)
sfx_volume = 0.5                 # Soundeffekt-Lautstärke (0.0 .. 1.0, Standard mittig = 0.5)
home_hover = None                # Knopf unter der Maus auf dem Startbildschirm
home_buttons = {}                # Knopf-Rechtecke des Startbildschirms
busy = False
cooldown_active = False
draw_cd_left = 0.0               # verbleibender Zieh-Cooldown in ms (0 = Karte kann gezogen werden)
draw_cd_total = float(DRAW_COOLDOWN_MS)   # Länge des gerade laufenden Cooldowns (für den Balken)
cd_last_tick = time.monotonic()  # Zeitpunkt des letzten Cooldown-Takts
deck_unlocked_but_not_drawn = True
save_ok = True                   # False, wenn das Speichern nicht funktioniert hat
resize_job = None
layout = {"s": 1.0, "w": BASE_W, "h": BASE_H, "cx": 219, "mx": 490, "bx": 761, "cy": BASE_H / 2}

tree_pan = {"x": 0.0, "y": 0.0}
drag_start = {"x": 0, "y": 0, "armed": False, "tracking": False}   # armed = Ziehen wurde auf der blauen Matte gestartet

# Hover & Animations Status
hovered_skill = None
target_hovered_skill = None
hover_progress = {sid: 0.0 for sid in ["unlock_deck", "val_boost", "high_cards", "draw_cooldown", "rebirth"]}
anim_job = None

hover_timer = None
tooltip_active_skill = None
mouse_pos = {"x": 0, "y": 0}

HIGH_CARD_VALUES = {
    "6": 60, "7": 70, "8": 80, "9": 90, "10": 100
}

FACE_CARD_NAMES = {"B": "Jack", "D": "Queen", "K": "King", "A": "Ace"}

# --- SKILL TREE DATENSTRUKTUR ---
SKILLS = {
    "unlock_deck": {
        "name": "Unlock Deck", "cost": 10, "icon": "deck", "desc": "Starts the card game (1-5).",
        "ox": 0, "oy": 0, "shape": "square", "unlocked": False, "repeatable": False, "edges": ["val_boost", "high_cards", "draw_cooldown", "rebirth"]
    },
    "val_boost": {
        "name": "Card Value +10%", "base_cost": 20, "cost_scale": 1.4, "icon": "coin_arrow", "desc": "Permanently increases the value of all drawn cards by +10%.",
        "ox": -110, "oy": 0, "shape": "circle", "unlocked": False, "repeatable": True, "level": 0, "max_level": 10, "edges": []
    },
    "high_cards": {
        "name": "High Numbers (6-10)", "cost": 500, "icon": "gem", "desc": "Adds the high card values 6 to 10 to the deck.",
        "ox": 0, "oy": -110, "shape": "circle", "unlocked": False, "repeatable": False, "edges": []
    },
    "draw_cooldown": {
        "name": "Cooldown -0.1 s", "base_cost": 50, "cost_scale": 1.5, "icon": "cooldown",
        "desc": "Reduces the draw cooldown by 0.1 seconds per level.",
        "ox": 0, "oy": 110, "shape": "circle", "unlocked": False, "repeatable": True, "level": 0, "max_level": 10, "edges": []
    },
    "rebirth": {
        # Hauptknoten (Quadrat), beliebig oft kaufbar: jeder Kauf gibt 1 Rebirthtoken und setzt den Skill-Tree zurück
        "name": "Rebirth", "base_cost": 1000, "cost_scale": 2.0, "icon": "rebirth",
        "desc": "Gives you 1 rebirth token and resets the skill tree.",
        "ox": 110, "oy": 0, "shape": "square", "unlocked": False, "repeatable": True, "infinite": True,
        "level": 0, "max_level": 10 ** 9, "edges": []
    },
}

# ---------------------------------------------------------------- Ressourcen-Helper für PyInstaller
def resource_path(relative_path):
    """Findet Dateien aus dem Ordner files/ (lokal: game/files, in der PyInstaller-EXE: <temp>/files)."""
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, "files", relative_path)
    base = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(base, "..", "files", relative_path))

# ---------------------------------------------------------------- Hintergrundmusik (Loop)
MUSIC_FILES = ["m1.mp3", "m2.mp3", "m3.mp3", "m4.mp3", "m5.mp3"]   # liegen in game/files/ (mp3 oder wav)
MUSIC_ALIAS = "ccmusic"
music_open = False
music_recent = []                # zuletzt gespielte Lieder (neuestes hinten), höchstens 2
MUSIC_FADE_IN_MS = 3000          # Dauer des sanften Einblendens der Musik beim Start
MUSIC_FADE_STEP_MS = 50
music_fade = 1.0                 # 0..1, Faktor auf die Musiklautstärke während des Einblendens

def _mci(cmd):
    """Schickt einen MCI-Befehl (Windows). Gibt (ok, Antworttext) zurück."""
    try:
        buf = ctypes.create_unicode_buffer(256)
        err = ctypes.windll.winmm.mciSendStringW(cmd, buf, 255, 0)
        return err == 0, buf.value
    except Exception:
        return False, ""

MUSIC_BASE_SCALE = 0.65          # Hintergrundmusik von Grund aus etwas leiser bei gleicher Reglerposition
SFX_BASE_BOOST = 1.45            # Soundeffekte von Grund aus etwas lauter bei gleicher Reglerposition
UNLOCK_EXTRA_MULT = 4.0          # Unlock-Sound zusätzlich viermal so laut wie Basis-SFX (max. 100 % im MCI)

def effective_music_gain():
    return max(0.0, min(1.0, music_volume * MUSIC_BASE_SCALE))

def effective_sfx_gain(mult=1.0):
    if sfx_volume <= 0.001:
        return 0.0
    return max(0.0, min(1.0, sfx_volume * SFX_BASE_BOOST * mult))

def apply_music_volume():
    """Setzt die Lautstärke für die Hintergrundmusik (0..1000 im MCI)."""
    if not music_open:
        return
    vol = max(0, min(1000, int(round(effective_music_gain() * music_fade * 1000))))
    _mci(f"setaudio {MUSIC_ALIAS} volume to {vol}")

def music_fade_step(elapsed=0):
    """Blendet die Musik von 0 auf die eingestellte Lautstärke ein (der Lautstärkeregler wirkt dabei weiter)."""
    global music_fade
    if not music_open:
        return
    u = min(1.0, elapsed / float(MUSIC_FADE_IN_MS))
    music_fade = u * u                  # quadratisch: klingt gleichmäßiger als linear, da das Ohr leise Töne stärker wahrnimmt
    apply_music_volume()
    if u < 1.0:
        root.after(MUSIC_FADE_STEP_MS, music_fade_step, elapsed + MUSIC_FADE_STEP_MS)

def set_music_volume(val):
    global music_volume
    music_volume = max(0.0, min(1.0, float(val)))
    apply_music_volume()

def set_sfx_volume(val):
    global sfx_volume
    sfx_volume = max(0.0, min(1.0, float(val)))
    vol = max(0, min(1000, int(round(effective_sfx_gain(UNLOCK_EXTRA_MULT) * 1000))))
    _mci(f"setaudio {UNLOCK_ALIAS} volume to {vol}")
    fvol = max(0, min(1000, int(round(effective_sfx_gain(1.35) * 1000))))
    _mci(f"setaudio {FLASH_ALIAS} volume to {fvol}")

def pick_next_track():
    """Wählt zufällig das nächste Lied. Die letzten beiden Lieder sind gesperrt, damit weder dasselbe
    Lied zweimal hintereinander (A-A) noch vor und nach einem anderen Lied (A-B-A) läuft.
    Gibt es zu wenige Lieder, wird nur noch das letzte (bzw. gar keins) gesperrt."""
    tracks = [f for f in MUSIC_FILES if os.path.exists(resource_path(f))]
    if not tracks:
        return None
    for blocked in (music_recent[-2:], music_recent[-1:], []):
        choices = [f for f in tracks if f not in blocked]
        if choices:
            break
    track = random.choice(choices)
    music_recent.append(track)
    del music_recent[:-2]
    return track

def play_track(track):
    """Schließt das bisherige Lied, öffnet das neue unter MUSIC_ALIAS und spielt es ab."""
    global music_open
    if music_open:
        _mci(f"close {MUSIC_ALIAS}")
        music_open = False
    path = resource_path(track)
    kind = "waveaudio" if path.lower().endswith(".wav") else "mpegvideo"
    ok, _ = _mci(f'open "{path}" type {kind} alias {MUSIC_ALIAS}')
    if not ok:
        return False
    music_open = True
    apply_music_volume()
    _mci(f"play {MUSIC_ALIAS} from 0")
    return True

def start_music():
    global music_fade
    track = pick_next_track()
    if track is None:
        return
    music_fade = 0.0                    # startet stumm ...
    if not play_track(track):
        return
    music_fade_step(0)                  # ... und blendet sanft ein
    root.after(1000, music_loop_check)

def music_loop_check():
    """Startet ein zufälliges neues Lied, sobald das aktuelle zu Ende ist."""
    if not music_open:
        return
    ok, mode = _mci(f"status {MUSIC_ALIAS} mode")
    if ok and mode == "stopped":
        track = pick_next_track()
        if track is None or not play_track(track):
            return
    root.after(1000, music_loop_check)

def stop_music():
    global music_open, flash_open
    _mci(f"close {UNLOCK_ALIAS}")
    _mci(f"close {FLASH_ALIAS}")
    flash_open = False
    if music_open:
        music_open = False
        _mci(f"stop {MUSIC_ALIAS}")
        _mci(f"close {MUSIC_ALIAS}")

# ---------------------------------------------------------------- Kartenzieh-Sound
CARD_SOUND = "card.wav"          # liegt in game/files/

def play_card_sound():
    """Spielt den Kartenzieh-Sound (asynchron, die Musik läuft ungestört weiter)."""
    if winsound is None or effective_sfx_gain() <= 0.001:
        return
    path = resource_path(CARD_SOUND)
    if not os.path.exists(path):
        return
    try:
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
    except Exception:
        pass

# ---------------------------------------------------------------- Unlock-Sound (Skill-Tree)
UNLOCK_SOUND_CANDIDATES = ("unlock.wav", "unlock.mp3")   # liegt in game/files/ (wav oder mp3)
UNLOCK_ALIAS = "ccunlock"

def play_unlock_sound():
    """Spielt den Unlock-Sound bei jedem erfolgreichen Kauf im Skill-Tree (überlagert die Musik)."""
    gain = effective_sfx_gain(UNLOCK_EXTRA_MULT)
    if gain <= 0.001:
        return
    path = None
    for name in UNLOCK_SOUND_CANDIDATES:
        candidate = resource_path(name)
        if os.path.exists(candidate):
            path = candidate
            break
    if path is None:
        return
    _mci(f"close {UNLOCK_ALIAS}")                          # vorherigen Sound beenden, falls er noch läuft
    kind = "waveaudio" if path.lower().endswith(".wav") else "mpegvideo"
    ok, _ = _mci(f'open "{path}" type {kind} alias {UNLOCK_ALIAS}')
    if ok:
        vol = max(0, min(1000, int(round(gain * 1000))))
        _mci(f"setaudio {UNLOCK_ALIAS} volume to {vol}")
        _mci(f"play {UNLOCK_ALIAS} from 0")

# ---------------------------------------------------------------- Flash-Soundeffekt beim Mattenwechsel (files/flash.mp3)
FLASH_SOUND_CANDIDATES = ("flash.mp3", "flash.wav")
FLASH_ALIAS = "ccflash"
flash_open = False

def open_flash_sound():
    """Öffnet files/flash.mp3 einmalig vorab, damit der Sound ohne Verzögerung mit dem Flash startet."""
    global flash_open
    if flash_open:
        return True
    for name in FLASH_SOUND_CANDIDATES:
        path = resource_path(name)
        if os.path.exists(path):
            kind = "waveaudio" if path.lower().endswith(".wav") else "mpegvideo"
            flash_open, _ = _mci(f'open "{path}" type {kind} alias {FLASH_ALIAS}')
            return flash_open
    return False

def play_flash_sound():
    """Spielt während der Flash-Animation beim Mattenwechsel files/flash.mp3 ab (überlagert die Musik)."""
    gain = effective_sfx_gain(1.35)
    if gain <= 0.001 or not open_flash_sound():
        return
    vol = max(0, min(1000, int(round(gain * 1000))))
    _mci(f"setaudio {FLASH_ALIAS} volume to {vol}")
    _mci(f"play {FLASH_ALIAS} from 0")              # startet auch neu, falls der Sound noch läuft

# ---------------------------------------------------------------- Fenster & Icon
root = tk.Tk()
root.title("Card Cremental - Hidden Locked Skills Edition")
root.geometry("980x700")
root.minsize(520, 380)
root.configure(bg="#4a2a12")

try:
    root.iconbitmap(resource_path("icon.ico"))
except Exception:
    pass

canvas = tk.Canvas(root, bg="#4a2a12", highlightthickness=0)
canvas.pack(fill="both", expand=True)

def get_skill_cost(data):
    if data is SKILLS.get("rebirth"):              # jeder weitere Rebirth wird teurer (zählt über Resets hinweg)
        return int(data["base_cost"] * (data["cost_scale"] ** rebirth_tokens))
    if data.get("repeatable"):
        return int(data["base_cost"] * (data["cost_scale"] ** data["level"]))
    return data["cost"]

def is_skill_unlocked(sid):
    data = SKILLS.get(sid)
    if data is None:                      # abgeschalteter Skill
        return False
    if data.get("repeatable"):
        return data["level"] > 0
    return data["unlocked"]

def skill_level(sid):
    data = SKILLS.get(sid)
    return data["level"] if data and data.get("repeatable") else 0

def draw_cooldown_ms():
    """Aktueller Zieh-Cooldown: 2,0 s minus 0,1 s pro Stufe des Cooldown-Skills (min. 1,0 s)."""
    return max(1000, DRAW_COOLDOWN_MS - COOLDOWN_STEP_MS * skill_level("draw_cooldown"))

def is_skill_done(sid):
    data = SKILLS[sid]
    if data.get("repeatable"):
        return data["level"] >= data.get("max_level", 999)
    return data["unlocked"]

def is_skill_reachable(sid):
    if sid == "unlock_deck" or is_skill_unlocked(sid):
        return True
    requires = SKILLS[sid].get("requires")
    if requires:
        return all(is_skill_done(p) for p in requires)
    return any(is_skill_unlocked(p) for p in SKILLS if sid in SKILLS[p]["edges"])

def is_skill_visible(sid):
    if is_skill_reachable(sid):
        return True
    return any(is_skill_reachable(p) and sid in SKILLS[p]["edges"] for p in SKILLS)

REVEAL_STEP = 0.05

def color_target(key):
    src, tgt = key
    if SKILLS[tgt].get("requires"):
        return 1.0 if is_skill_done(src) else 0.0
    return 1.0 if is_skill_unlocked(src) else 0.0

color_anim = {(sid, t): color_target((sid, t))
              for sid, d in SKILLS.items() for t in d["edges"]}

def node_reach(sid):
    if sid == "unlock_deck" or is_skill_unlocked(sid):
        return 1.0
    requires = SKILLS[sid].get("requires")
    if requires:
        return min(color_anim[(p, sid)] for p in requires)
    best = 0.0
    for p, d in SKILLS.items():
        if sid in d["edges"]:
            best = max(best, color_anim[(p, sid)])
    return best

def edge_target(sid):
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

try:
    STIPPLE_OK = str(root.tk.call("tk", "windowingsystem")) != "aqua"
except Exception:
    STIPPLE_OK = True
MAT_BLUE = "#1f4e8c"
TREE_PALETTES = {
    "skills": {"fill": "#1f4e8c", "border": "#12305a", "specks": ["#245a9e", "#1a4378", "#215192"], "stitch": "#4a82c8"},
    "rebirth": {"fill": "#5b2a8c", "border": "#33174f", "specks": ["#6a37a0", "#4c2377", "#58288a"], "stitch": "#b58de6"},
}

def _hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def _rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(
        max(0, min(255, int(round(rgb[0])))),
        max(0, min(255, int(round(rgb[1])))),
        max(0, min(255, int(round(rgb[2])))),
    )

def _lerp_hex(c1, c2, t):
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    return _rgb_to_hex((r1 + (r2 - r1) * t, g1 + (g2 - g1) * t, b1 + (b2 - b1) * t))

def mat_swap_progress():
    """Gibt (t_raw, t_ease, from_mode, to_mode) zurück."""
    if not mat_swap_anim["active"]:
        return 1.0, 1.0, tree_mode, tree_mode
    t = min(1.0, max(0.0, mat_swap_anim["frame"] / float(mat_swap_anim.get("frames", MAT_SWAP_FRAMES))))
    ease = 1.0 - (1.0 - t) ** 3
    return t, ease, mat_swap_anim["from_mode"], mat_swap_anim["to_mode"]

def mat_swap_switch_at():
    """Zeitpunkt (0..1), ab dem die Zielmatte gilt: Flash in der Mitte, Wirbel sobald er alles bedeckt."""
    return 0.0 if mat_swap_anim.get("style") == "swirl" else 0.5    # Wirbel: neuer Tree sofort (im Wirbel sichtbar)

def tree_palette():
    # Rand wechselt zusammen mit der Matte (unter voller Abdeckung) auf die Zielfarbe
    if mat_swap_anim["active"]:
        t_raw, _, from_mode, to_mode = mat_swap_progress()
        return TREE_PALETTES[to_mode if t_raw >= mat_swap_switch_at() else from_mode]
    return TREE_PALETTES[tree_mode]
STITCH_INSET = 10
FADE_BANDS = ["gray75", "gray50", "gray25", "gray12"]
FADE_BAND_W = 9

MAT_RADIUS = 26

def win_geom():
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    L, R = bx - MAT_W * s / 2, bx + MAT_W * s / 2
    T, B = cy - MAT_H * s / 2, cy + MAT_H * s / 2
    return L, T, R, B, min(MAT_RADIUS * s, (R - L) / 2, (B - T) / 2) / 2

def in_rr(x, y, rect):
    L, T, R, B, d = rect
    if x < L or x > R or y < T or y > B:
        return False
    p = min(x - L, R - x) / d
    q = min(y - T, B - y) / d
    if p >= 1 or q >= 1:
        return True
    return math.sqrt(p) + math.sqrt(q) >= 1

def rr_outline(rect, n=8, step=3.0):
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
    s = layout["s"]
    L, T, R, B, _ = win_geom()
    k = STITCH_INSET * s + extra
    L, T, R, B = L + k, T + k, R - k, B - k
    return L, T, R, B, min(18 * s, (R - L) / 2, (B - T) / 2) / 2

def ring_points(outer, inner, step=3.0):
    o = rr_outline(outer, step=step)
    i = rr_outline(inner, step=step)
    pts = o + [o[0], i[0]] + i[:0:-1] + [i[0]]
    return [v for pt in pts for v in pt]

def shadow_crescent(rect, dx, dy):
    L, T, R, B, d = rect
    shifted = (L + dx, T + dy, R + dx, B + dy, d)
    run_s = [pt for pt in rr_outline(shifted) if not in_rr(pt[0], pt[1], rect)]
    run_w = [pt for pt in rr_outline(rect) if in_rr(pt[0], pt[1], shifted)]
    return run_s + run_w[::-1]

def deck_ranks():
    ranks = ["1", "2", "3", "4", "5"]
    if is_skill_unlocked("high_cards"):
        ranks += ["6", "7", "8", "9", "10"]
    return ranks

def card_in_play(card):
    return card[0] in deck_ranks()

def new_deck():
    global deck
    deck = [(r, s) for s in SUITS for r in deck_ranks()]
    random.shuffle(deck)

def draw_from_deck():
    global money, current, deck
    if not deck:
        new_deck()

    card = deck.pop()

    if current is not None and card_in_play(current):      # Karten abgeschalteter Skills kommen nicht zurück ins Deck
        insert_pos = random.randint(0, len(deck))
        deck.insert(insert_pos, current)

    rank = card[0]
    if rank in HIGH_CARD_VALUES:
        base_value = HIGH_CARD_VALUES[rank]
    else:
        base_value = int(rank)

    val_level = skill_level("val_boost")
    percent_multiplier = 1.0 + (val_level * 0.1)

    earned = int(base_value * percent_multiplier)
    money = INFINITE_MONEY if admin_infinite_money else money + earned
    history.insert(0, (card, earned))
    del history[HIST_MAX:]
    return card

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
    off = (MAT_W / 2 + HIST_GAP + HIST_W / 2) * s          # Mitte der gelben Matte -> Mitte der grünen/blauen
    # Alle Matten als ein Block vertikal zentriert: Geld-Matte + Abstand + große Matten
    cy = h / 2 + (MONEY_MAT_H + HIST_GAP) / 2 * s
    layout.update(w=w, h=h, s=s, cx=w / 2 - off, mx=w / 2, bx=w / 2 + off, cy=cy)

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
    c, s, bx, cy = canvas, layout["s"], layout["bx"], layout["cy"]
    rect = win_geom()
    draw_wood(planks, "frame", rect)
    crescent = shadow_crescent(rect, 8 * s, 11 * s)
    if len(crescent) >= 3:
        c.create_polygon(*[v for pt in crescent for v in pt], fill="#3a2210", outline="", tags="frame")
    L, T, R, B, _ = rect
    stitch = stitch_geom()
    pal = tree_palette()
    c.create_polygon(*ring_points(rect, stitch), fill=pal["fill"], outline="", tags="frame")
    rounded(c, L, T, R, B, 26 * s, fill="", outline=pal["border"], width=max(2, int(4 * s)), tags="frame")
    sL, sT, sR, sB, _ = stitch
    rounded(c, sL, sT, sR, sB, 18 * s, fill="", outline=pal["stitch"], dash=(6, 6), tags="frame")
    if STIPPLE_OK:
        bw = FADE_BAND_W * s
        for i, pattern in enumerate(FADE_BANDS):
            c.create_polygon(*ring_points(stitch_geom(i * bw), stitch_geom((i + 1) * bw), step=4.0),
                             fill=pal["fill"], outline="", stipple=pattern, tags="frame")


_mat_flash_photo = None
_mat_flash_cache = {"key": None, "mask": None, "color": None}

MAT_FLASH_PEAK_ALPHA = 225       # maximale Deckkraft des Flashs (0-255)
REBIRTH_FLASH_PEAK_ALPHA = 255   # beim Rebirth deckt der Flash in der Mitte komplett
MAT_FLASH_RISE = 0.45            # bis hierhin (Anteil der Animation) blendet der Flash ein ...
MAT_FLASH_HOLD_END = 0.55        # ... hält kurz voll (Tree-Wechsel bei 0.5) und blendet danach aus

def _smootherstep(u):
    u = min(1.0, max(0.0, u))
    return u * u * u * (u * (u * 6 - 15) + 10)

def mat_flash_strength(t_raw):
    """Weiche Glockenkurve: sanft ein, kurzes Halten um die Mitte, sanft aus."""
    if t_raw < MAT_FLASH_RISE:
        return _smootherstep(t_raw / MAT_FLASH_RISE)
    if t_raw <= MAT_FLASH_HOLD_END:
        return 1.0
    return 1.0 - _smootherstep((t_raw - MAT_FLASH_HOLD_END) / (1.0 - MAT_FLASH_HOLD_END))

def tk_round_poly(x0, y0, x1, y1, r, grow=0.0, ox=0.0, oy=0.0, step=1.5):
    """Umriss genau wie rounded() auf dem Canvas, als Punktliste für Pillow.
    Tk (smooth=True) biegt nur zwischen den Kantenmitten: die Ecke ist halb so groß wie r und eine
    quadratische Kurve statt eines Kreisbogens - darum hier rr_outline() mit r / 2.
    grow vergrößert (bzw. verkleinert, wenn negativ) den Umriss gleichmäßig nach außen,
    ox/oy verschieben ihn in die Koordinaten eines Bildausschnitts."""
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    # Ecke so mitwachsen lassen, dass ihr Abstand zur Original-Kurve überall etwa grow beträgt
    d = max(0.5, r / 2 + 1.17 * grow)
    rect = (x0 - grow - ox, y0 - grow - oy, x1 + grow - ox, y1 + grow - oy, d)
    return rr_outline(rect, n=16, step=step)

def draw_mat_flash_overlay(t_raw, to_mode):
    """Weiß-lila/blaues Flash-Überblenden über die Matte, das danach wegblendet und den anderen Tree freigibt."""
    global _mat_flash_photo
    c = canvas
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    mw, mh = MAT_W * s, MAT_H * s

    strength = mat_flash_strength(t_raw)
    peak = mat_swap_anim.get("peak") or MAT_FLASH_PEAK_ALPHA
    alpha = int(max(0, min(255, round(strength * peak))))
    if alpha <= 0:
        _mat_flash_photo = None
        return

    # Weiß gemischt mit Lila (bei Rebirth) oder Blau (bei Skills)
    tint_rgb = (182, 118, 255) if to_mode == "rebirth" else (110, 175, 255)
    flash_hex = _lerp_hex("#ffffff", _rgb_to_hex(tint_rgb), 0.38)
    flash_rgb = _hex_to_rgb(flash_hex)

    if not PIL_OK:
        # Fallback ohne Pillow (PIL): abgerundetes Polygon mit Stipple-Abstufung
        stipple = "" if strength > 0.8 else ("gray75" if strength > 0.55 else ("gray50" if strength > 0.3 else "gray25"))
        kw = {"fill": flash_hex, "outline": "", "tags": "matswap_fx"}
        if stipple and STIPPLE_OK:
            kw["stipple"] = stipple
        rounded(c, bx - mw / 2, cy - mh / 2, bx + mw / 2, cy + mh / 2, 26 * s, **kw)
        return

    # Weicher Rand: die Form wird leicht vergrößert und weichgezeichnet, sodass der Flash
    # die Matte voll abdeckt und sanft über den Rahmen ausglüht statt hart abzuschneiden.
    blur = max(2.0, 9 * s)
    grow = blur * 1.4                    # weit genug, dass auch der Mattenrand fast voll bedeckt ist
    pad = grow + blur * 2.5
    x0 = max(0, int(math.floor(bx - mw / 2 - pad)))
    y0 = max(0, int(math.floor(cy - mh / 2 - pad)))
    x1 = min(int(layout["w"]), int(math.ceil(bx + mw / 2 + pad)))
    y1 = min(int(layout["h"]), int(math.ceil(cy + mh / 2 + pad)))
    w_px, h_px = max(1, x1 - x0), max(1, y1 - y0)

    # Weichgezeichnete Grundmaske nur bei geänderter Geometrie neu berechnen (spart Zeit pro Frame)
    key = (x0, y0, w_px, h_px, round(s, 4), flash_rgb)
    if _mat_flash_cache["key"] != key:
        mask = Image.new("L", (w_px, h_px), 0)
        ImageDraw.Draw(mask).polygon(tk_round_poly(bx - mw / 2, cy - mh / 2, bx + mw / 2, cy + mh / 2,
                                                   MAT_RADIUS * s, grow=grow, ox=x0, oy=y0), fill=255)
        _mat_flash_cache["mask"] = mask.filter(ImageFilter.GaussianBlur(blur))
        _mat_flash_cache["color"] = Image.new("RGB", (w_px, h_px), flash_rgb)
        _mat_flash_cache["key"] = key

    scale = alpha / 255.0
    frame_mask = _mat_flash_cache["mask"].point([int(v * scale + 0.5) for v in range(256)])
    img = _mat_flash_cache["color"].copy()
    img.putalpha(frame_mask)

    _mat_flash_photo = ImageTk.PhotoImage(img)
    c.create_image(x0, y0, anchor="nw", image=_mat_flash_photo, tags="matswap_fx")

_swirl_cache = {"key": None, "mask": None, "base": None}
_swirl_photo = None
SWIRL_ARMS = 5                   # Anzahl der großen Wirbelarme
SWIRL_TWIST = 2.4                # wie stark sich die großen Arme krümmen (Bogenmaß von innen nach außen)
SWIRL_SPIN = 3.2                 # wie weit sich der Wirbel während der Animation dreht (Bogenmaß)
SWIRL_EDGE_W = 2.0               # Breite der dunklen Kante um den Wirbel
SWIRL_SMALL_LEN = 0.45           # kleine Spitzen zwischen den großen Armen: Länge relativ zu den großen
SWIRL_SMALL_W = 0.35             # ... und Breite an der Basis relativ zu den großen
# Unruhige Kante des Kerns, damit man keinen Kreis erkennt: (Zacken rundum, Stärke, Drehtempo)
SWIRL_WOBBLE = ((3, 0.06, 1.7), (7, 0.035, -2.3), (12, 0.02, 3.1))
SWIRL_WOBBLE_MIN = 1.0 - sum(w[1] for w in SWIRL_WOBBLE)    # kleinster Kernradius (Anteil)
SWIRL_MASK_SCALE = 0.5           # Wirbel-Maske in halber Auflösung rechnen (schneller, weichere Kante)

def _swirl_core_poly(cx, cy, r, spin, steps=72):
    """Kern des Wirbels: grob rund, aber mit wandernden Beulen statt einer glatten Kreiskante."""
    pts = []
    for j in range(steps):
        a = 2 * math.pi * j / steps
        f = 1.0 + sum(amp * math.sin(n * a + sp * spin) for n, amp, sp in SWIRL_WOBBLE)
        pts.append((cx + r * f * math.cos(a), cy + r * f * math.sin(a)))
    return pts

def _swirl_poly(cx, cy, r0, r1, a0, twist, w_base, steps=22):
    """Ein gebogener Wirbelarm von Radius r0 bis r1, an der Basis w_base breit, zur Spitze schmal."""
    left, right = [], []
    for j in range(steps + 1):
        u = j / steps
        r = r0 + (r1 - r0) * u
        a = a0 - twist * u                                  # im Uhrzeigersinn nach außen gebogen
        half = w_base * (1.0 - u) ** 0.9 / 2
        da = half / max(r, 1.0)
        left.append((cx + r * math.cos(a - da), cy + r * math.sin(a - da)))
        right.append((cx + r * math.cos(a + da), cy + r * math.sin(a + da)))
    return left + right[::-1]

def _point_in_poly(x, y, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi:
            inside = not inside
        j = i
    return inside

def swirl_geometry(t_raw):
    """Form des Wirbels (in Canvas-Koordinaten) zum Zeitpunkt t_raw: Mittelpunkt am Wechsel-Knopf, Kern + Arme."""
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    mw, mh = MAT_W * s, MAT_H * s
    u = min(1.0, t_raw / SWIRL_COVER_AT)
    grow = 0.05 + 0.95 * _smootherstep(u)                  # sanft anlaufen, schnell wachsen, weich auslaufen
    ccx, ccy = bx + mw / 2 - 30 * s, cy - mh / 2 + 30 * s
    # bis zur entferntesten Ecke - auch an der engsten Stelle der unruhigen Kernkante
    r_full = math.hypot(mw - 30 * s, mh - 30 * s) * 1.03 / SWIRL_WOBBLE_MIN
    core = r_full * grow
    tip = core * 1.3 + 22 * s * (1.0 - grow)
    spin = SWIRL_SPIN * (1.0 - (1.0 - min(1.0, t_raw)) ** 2)   # dreht schnell los und läuft weich aus

    r0 = core * 0.35
    rate = SWIRL_TWIST / max(tip - r0, 1e-6)               # Krümmung pro Pixel Radius (gilt für alle Arme)
    arms = []
    for k in range(SWIRL_ARMS):
        a_big = spin + 2 * math.pi * k / SWIRL_ARMS
        arms.append(_swirl_poly(ccx, ccy, r0, tip, a_big, SWIRL_TWIST, tip * 0.55))
        # kleine Spitze genau zwischen zwei großen Armen, gleich gekrümmt (läuft parallel mit)
        r0s = core * 0.6
        r1s = core + (tip - core) * SWIRL_SMALL_LEN
        a_small = a_big + math.pi / SWIRL_ARMS - rate * (r0s - r0)
        arms.append(_swirl_poly(ccx, ccy, r0s, r1s, a_small, rate * (r1s - r0s), tip * 0.55 * SWIRL_SMALL_W, steps=14))
    core_poly = _swirl_core_poly(ccx, ccy, core, spin)
    return {"cx": ccx, "cy": ccy, "core": core, "core_poly": core_poly, "tip": tip, "spin": spin,
            "arms": arms, "covered": u >= 1.0}

def point_in_swirl(x, y, g):
    d2 = (x - g["cx"]) ** 2 + (y - g["cy"]) ** 2
    if g["covered"] or d2 <= (g["core"] * SWIRL_WOBBLE_MIN) ** 2:
        return True
    if d2 > g["tip"] ** 2:
        return False
    return _point_in_poly(x, y, g["core_poly"]) or any(_point_in_poly(x, y, arm) for arm in g["arms"])

def _old_mat_image(w_px, h_px, ox, oy, mode):
    """Die alte Matte als Bild (Filz, Rand, Sprenkel, gestrichelte Naht) - wird vom Wirbel aufgerissen."""
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    pal = TREE_PALETTES[mode]
    L, T = bx - MAT_W * s / 2 - ox, cy - MAT_H * s / 2 - oy
    R, B = L + MAT_W * s, T + MAT_H * s
    img = Image.new("RGBA", (w_px, h_px), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bw = max(2, int(4 * s))
    # Ecken wie rounded() auf dem Canvas; der Rand liegt dort mittig auf der Kante (halb innen, halb außen)
    d.polygon(tk_round_poly(L, T, R, B, MAT_RADIUS * s, grow=bw / 2), fill=pal["border"])
    d.polygon(tk_round_poly(L, T, R, B, MAT_RADIUS * s, grow=-bw / 2), fill=pal["fill"])
    rnd = random.Random(3)
    for _ in range(int(MAT_W * s * MAT_H * s / 450)):
        d.point((rnd.uniform(L + 14 * s, R - 14 * s), rnd.uniform(T + 14 * s, B - 14 * s)), fill=rnd.choice(pal["specks"]))
    k = STITCH_INSET * s                                    # Naht wie in draw_mat: 10 px eingerückt, r = 18
    path = tk_round_poly(L + k, T + k, R - k, B - k, 18 * s)
    path.append(path[0])
    on, run, acc = True, [path[0]], 0.0                     # Naht gestrichelt (6 an, 6 aus) wie auf dem Canvas
    for (xa, ya), (xb, yb) in zip(path, path[1:]):
        acc += math.hypot(xb - xa, yb - ya)
        run.append((xb, yb))
        if acc >= 6:
            if on and len(run) >= 2:
                d.line(run, fill=pal["stitch"], width=1)
            on, run, acc = not on, [(xb, yb)], 0.0
    return img

def draw_mat_swirl_overlay(t_raw, from_mode, to_mode):
    """Wirbel als Fenster: außerhalb liegt noch die alte Matte, im Wirbel sieht man schon die neue Matte
    mit dem neuen Tree (der darunter gezeichnet ist). Der alte Tree wird in draw_old_tree_in_swirl ergänzt."""
    global _swirl_photo
    c = canvas
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    mw, mh = MAT_W * s, MAT_H * s
    g = swirl_geometry(t_raw)
    if g["covered"]:                                       # Matte ganz vom Wirbel gefüllt -> nur noch neuer Tree
        _swirl_photo = None
        return

    edge = 3 * s
    x0 = max(0, int(math.floor(bx - mw / 2 - edge)))
    y0 = max(0, int(math.floor(cy - mh / 2 - edge)))
    x1 = min(int(layout["w"]), int(math.ceil(bx + mw / 2 + edge)))
    y1 = min(int(layout["h"]), int(math.ceil(cy + mh / 2 + edge)))
    w_px, h_px = max(1, x1 - x0), max(1, y1 - y0)

    key = (x0, y0, w_px, h_px, round(s, 4), from_mode)
    if _swirl_cache["key"] != key:                         # Maske + Bild der alten Matte nur bei Bedarf neu
        mask = Image.new("L", (w_px, h_px), 0)
        ImageDraw.Draw(mask).polygon(tk_round_poly(bx - mw / 2, cy - mh / 2, bx + mw / 2, cy + mh / 2,
                                                   MAT_RADIUS * s, grow=edge, ox=x0, oy=y0), fill=255)
        _swirl_cache["mask"] = mask
        _swirl_cache["base"] = _old_mat_image(w_px, h_px, x0, y0, from_mode)
        _swirl_cache["key"] = key

    # Loch in Wirbelform (Kern + Arme) - in halber Auflösung gerechnet und danach hochskaliert:
    # spart pro Frame etwa drei Viertel der Rechenzeit und glättet die Kanten
    q = SWIRL_MASK_SCALE
    sw, sh = max(1, int(round(w_px * q))), max(1, int(round(h_px * q)))
    hole = Image.new("L", (sw, sh), 0)
    hd = ImageDraw.Draw(hole)
    for poly in [g["core_poly"]] + g["arms"]:
        hd.polygon([((x - x0) * q, (y - y0) * q) for x, y in poly], fill=255)

    # dunkle Kante rund um den Wirbel (dunkelblau bzw. dunkellila je nach neuem Tree)
    band = max(1, int(round(SWIRL_EDGE_W * s * q)))
    blur = ImageFilter.GaussianBlur(max(0.4, 0.7 * s * q))
    outline = hole.filter(ImageFilter.MaxFilter(2 * band + 1)).filter(blur).resize((w_px, h_px), Image.BILINEAR)
    hole = hole.filter(blur).resize((w_px, h_px), Image.BILINEAR)

    img = _swirl_cache["base"].copy()
    img.paste(_hex_to_rgb(TREE_PALETTES[to_mode]["border"]) + (255,), (0, 0), outline)
    keep = ImageChops.multiply(img.getchannel("A"), ImageChops.invert(hole))
    img.putalpha(ImageChops.multiply(keep, _swirl_cache["mask"]))

    _swirl_photo = ImageTk.PhotoImage(img)
    c.create_image(x0, y0, anchor="nw", image=_swirl_photo, tags="matswap_fx")

_drawing_old_tree = False

def swirl_active():
    return mat_swap_anim["active"] and mat_swap_anim.get("style") == "swirl"

def draw_old_tree_in_swirl():
    """Zeichnet den alten Tree über das Bild der alten Matte - aber nur außerhalb des Wirbels."""
    global tree_mode, _drawing_old_tree
    c = canvas
    c.delete("oldtree")
    if not swirl_active():
        return
    t_raw, _, from_mode, _ = mat_swap_progress()
    g = swirl_geometry(t_raw)
    if g["covered"]:
        return
    # neuen Tree kurz umtaggen, alten Tree zeichnen und als "oldtree" markieren
    c.addtag_withtag("newtree_tmp", "skills")
    c.dtag("newtree_tmp", "skills")
    saved, tree_mode, _drawing_old_tree = tree_mode, from_mode, True
    try:
        draw_skill_tree()
    finally:
        tree_mode, _drawing_old_tree = saved, False
    c.addtag_withtag("oldtree", "skills")
    c.dtag("oldtree", "skills")
    c.addtag_withtag("skills", "newtree_tmp")
    c.dtag("newtree_tmp", "newtree_tmp")

    s = layout["s"]
    L, T, R, B, _ = stitch_geom()
    for item in c.find_withtag("oldtree"):
        bb = c.bbox(item)
        if not bb:
            continue
        mx_, my_ = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        if not (L <= mx_ <= R and T <= my_ <= B) or point_in_swirl(mx_, my_, g):
            c.delete(item)                                  # im Wirbel (oder außerhalb der Matte) weg
    if c.find_withtag("matswap_fx"):
        c.tag_raise("oldtree", "matswap_fx")
    else:
        c.tag_raise("oldtree")

def draw_table():
    c = canvas
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    c.delete("bg", "mat", "frame", "gmat", "ymat", "matswap_fx")
    rnd, planks = build_wood()
    draw_wood(planks, "bg")
    t_raw, _, _, t_mode = mat_swap_progress()
    # Sobald die Animation die Matte voll abdeckt, ist bereits die Zielmatte aktiv
    active_mode = t_mode if (mat_swap_anim["active"] and t_raw >= mat_swap_switch_at()) else tree_mode
    pal = TREE_PALETTES[active_mode]
    draw_mat(rnd, bx, cy, pal["fill"], pal["border"], pal["specks"], pal["stitch"],
             "mat", shadow=False, draw_stitch=False)
    draw_frame(planks)

    if mat_swap_anim["active"]:
        if mat_swap_anim.get("style") == "swirl" and PIL_OK:
            draw_mat_swirl_overlay(t_raw, mat_swap_anim["from_mode"], t_mode)
        else:
            draw_mat_flash_overlay(t_raw, mat_swap_anim.get("tint") or t_mode)

    draw_mat(rnd, layout["cx"], cy, "#1f7a3a", "#0f4d22", ["#238540", "#1b6f34", "#228039"], "#2e9e4f", "gmat")
    draw_mat(rnd, layout["mx"], cy, "#e3b82f", "#8a6a10", ["#e9c43f", "#d4a626", "#dcb02b"], "#f7dc78", "ymat",
             size=(HIST_W, MAT_H))                              # schmale gelbe Matte: Zug-Liste

    # Die neu gezeichneten Matten dürfen bereits liegende Karten und den Cooldown-Balken nicht verdecken
    # (z. B. beim Mattenwechsel, wo nur der Tisch neu gezeichnet wird)
    c.tag_raise("card")
    c.tag_raise("cdbar")

def draw_skill_icon(c, kind, x, y, u, col, bg):
    w = max(2, int(1.7 * u))
    tag = "skills"
    def poly(pts, **kw):
        c.create_polygon(*[v for p in pts for v in p], tags=tag, **kw)

    if kind == "deck":
        rounded(c, x - 12 * u, y - 13 * u, x + 2 * u, y + 7 * u, 3 * u, fill=bg, outline=col, width=w, tags=tag)
        rounded(c, x - 3 * u, y - 7 * u, x + 11 * u, y + 13 * u, 3 * u, fill=bg, outline=col, width=w, tags=tag)
        cx_, cy_ = x + 4 * u, y + 3 * u
        poly([(cx_, cy_ - 5 * u), (cx_ + 3.5 * u, cy_), (cx_, cy_ + 5 * u), (cx_ - 3.5 * u, cy_)], fill=col, outline="")
    elif kind == "coin_arrow":
        c.create_oval(x - 12 * u, y - 12 * u, x + 12 * u, y + 12 * u, outline=col, width=w, tags=tag)
        c.create_oval(x - 8.5 * u, y - 8.5 * u, x + 8.5 * u, y + 8.5 * u, outline=col, width=max(1, int(0.8 * u)), tags=tag)
        c.create_line(x, y + 6 * u, x, y - 2 * u, width=w, fill=col, tags=tag)
        poly([(x, y - 8 * u), (x - 5 * u, y - 2 * u), (x + 5 * u, y - 2 * u)], fill=col, outline=col)
    elif kind == "diamond":
        poly([(x, y - 12 * u), (x + 9 * u, y), (x, y + 12 * u), (x - 9 * u, y)], fill=col, outline=col)
        poly([(x, y - 6.5 * u), (x + 4.5 * u, y), (x, y + 6.5 * u), (x - 4.5 * u, y)], fill="", outline=bg, width=max(1, int(0.9 * u)))
        c.create_line(x + 10 * u, y - 13 * u, x + 10 * u, y - 7 * u, fill=col, width=max(1, int(1.2 * u)), tags=tag)
        c.create_line(x + 7 * u, y - 10 * u, x + 13 * u, y - 10 * u, fill=col, width=max(1, int(1.2 * u)), tags=tag)
    elif kind == "gem":
        top = y - 8 * u
        girdle = y - 2 * u
        poly([(x - 8 * u, top), (x + 8 * u, top), (x + 13 * u, girdle), (x, y + 12 * u), (x - 13 * u, girdle)],
             fill="", outline=col, width=w)
        c.create_line(x - 13 * u, girdle, x + 13 * u, girdle, fill=col, width=max(1, int(1.2 * u)), tags=tag)
        for sgn in (-1, 1):
            c.create_line(x + sgn * 4 * u, top, x + sgn * 7 * u, girdle, x, y + 12 * u,
                          fill=col, width=max(1, int(1.2 * u)), tags=tag)
    elif kind == "rebirth":
        r = 11 * u
        c.create_arc(x - r, y - r, x + r, y + r, start=60, extent=290, style="arc", outline=col, width=w, tags=tag)
        ang = math.radians(350)                                       # Ende des Bogens -> Pfeilspitze
        px, py = x + r * math.cos(ang), y - r * math.sin(ang)
        dx, dy = -math.sin(ang), -math.cos(ang)
        nx, ny = -dy, dx
        poly([(px + dx * 6 * u, py + dy * 6 * u), (px + nx * 4.5 * u, py + ny * 4.5 * u), (px - nx * 4.5 * u, py - ny * 4.5 * u)],
             fill=col, outline=col)
        c.create_oval(x - 3 * u, y - 3 * u, x + 3 * u, y + 3 * u, fill=col, outline="", tags=tag)
    elif kind == "cooldown":
        r = 11 * u
        c.create_oval(x - r, y - r, x + r, y + r, outline=col, width=w, tags=tag)
        c.create_line(x, y, x, y - 7 * u, fill=col, width=w, tags=tag)             # langer Zeiger
        c.create_line(x, y, x + 5 * u, y + 3 * u, fill=col, width=w, tags=tag)     # kurzer Zeiger
        c.create_line(x - 3 * u, y - 14 * u, x + 3 * u, y - 14 * u, fill=col, width=w, tags=tag)   # Krone der Uhr
    else:
        c.create_text(x, y, text=str(kind), fill=col, font=font("Arial", 12, True), tags=tag)

def _mat_content_offset():
    return 0.0

def draw_rebirth_view():
    """Lila Rebirth-Tree: zeigt die Rebirthtoken (Upgrades dafür kommen später)."""
    c = canvas
    s, bx, cy = layout["s"], layout["bx"] + _mat_content_offset(), layout["cy"]
    r, my = 40 * s, cy - 75 * s
    c.create_oval(bx - r + 4 * s, my - r + 5 * s, bx + r + 4 * s, my + r + 5 * s, fill="#241038", outline="", tags="skills")
    c.create_oval(bx - r, my - r, bx + r, my + r, fill="#7a45b0", outline="#d9c2f2", width=max(2, int(4 * s)), tags="skills")
    c.create_oval(bx - r * 0.78, my - r * 0.78, bx + r * 0.78, my + r * 0.78, outline="#b58de6", width=max(1, int(2 * s)), tags="skills")
    draw_skill_icon(c, "rebirth", bx, my, 1.4 * s, CREAM, "#7a45b0")
    c.create_text(bx + 1.5 * s, cy + 12 * s + 1.5 * s, text=str(rebirth_tokens), fill="#241038", font=font("Georgia", 40, True), tags="skills")
    c.create_text(bx, cy + 12 * s, text=str(rebirth_tokens), fill=CREAM, font=font("Georgia", 40, True), tags="skills")
    c.create_text(bx, cy + 58 * s, text="Rebirth Tokens", fill="#e6d6f7", font=font("Arial", 12, True), tags="skills")
    c.create_text(bx, cy + 125 * s, text="Rebirth upgrades will\nappear here later", fill="#b58de6",
                  justify="center", font=font("Arial", 9), tags="skills")
    try:
        c.tag_lower("skills", "frame")
    except tk.TclError:
        pass

def swap_visible():
    return rebirth_tokens >= 1

def swap_under_flash():
    """Während des lila Rebirth-Flashs liegt der Wechsel-Knopf unter dem Flash
    (beim 1. Rebirth taucht er so erst auf, wenn der Flash wegblendet)."""
    return (mat_swap_anim["active"] and mat_swap_anim.get("style") == "flash"
            and mat_swap_anim.get("tint") == "rebirth")

def raise_overlays():
    """Stapelreihenfolge der Overlays ganz oben: Flash/Wirbel, alter Tree, Wechsel-Knopf, Pause."""
    c = canvas
    if swap_under_flash():
        c.tag_raise("swapbtn")
        c.tag_raise("matswap_fx")
    else:
        c.tag_raise("matswap_fx")
    c.tag_raise("oldtree")
    if not swap_under_flash():
        c.tag_raise("swapbtn")
    c.tag_raise("pause")

def draw_swap_button():
    """Kleiner Knopf oben rechts in der Matte: wechselt zwischen Skill-Tree und Rebirth-Tree.
    Erscheint erst nach dem 1. Rebirth und hat jeweils die Farbe der anderen Matte."""
    c = canvas
    c.delete("swapbtn")
    if not swap_visible():
        swap_btn["x"], swap_btn["y"], swap_btn["r"] = -100.0, -100.0, 0.0
        return
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    r = 12 * s
    x, y = bx + MAT_W * s / 2 - 30 * s, cy - MAT_H * s / 2 + 30 * s
    swap_btn["x"], swap_btn["y"], swap_btn["r"] = x, y, r * 1.1

    # Wenn die Matte blau ist ("skills"), ist der Knopf lila ("rebirth") und andersrum
    target_mode = "rebirth" if tree_mode == "skills" else "skills"
    tpal = TREE_PALETTES[target_mode]
    fill_col = tpal["stitch"] if swap_hover else tpal["fill"]
    outline_col = tpal["border"]
    shadow_col = tpal["border"]
    ink = "#f7efff" if target_mode == "rebirth" else "#e6f2ff"

    c.create_oval(x - r + 2 * s, y - r + 3 * s, x + r + 2 * s, y + r + 3 * s, fill=shadow_col, outline="", tags="swapbtn")
    c.create_oval(x - r, y - r, x + r, y + r, fill=fill_col,
                  outline=outline_col, width=max(2, int(2 * s)), tags="swapbtn")
    u = r / 12.0
    ar, lw = 6.4 * u, max(1, int(1.9 * u))
    for k in (0, 180):                                         # zwei Pfeile, um 180° versetzt
        st = 100 - swap_angle + k                              # Anfang des Bogens (Grad), dreht im Uhrzeigersinn
        c.create_arc(x - ar, y - ar, x + ar, y + ar, start=st, extent=140, style="arc",
                     outline=ink, width=lw, tags="swapbtn")
        ang = math.radians(st)                                 # Pfeilspitze am Bogenanfang (Uhrzeigersinn)
        px, py = x + ar * math.cos(ang), y - ar * math.sin(ang)
        dx, dy = math.sin(ang), math.cos(ang)
        nx, ny = -dy, dx
        c.create_polygon(px + dx * 4.2 * u, py + dy * 4.2 * u,
                         px + nx * 3.2 * u, py + ny * 3.2 * u,
                         px - nx * 3.2 * u, py - ny * 3.2 * u,
                         fill=ink, outline="", tags="swapbtn")
    if swap_under_flash() and c.find_withtag("matswap_fx"):
        c.tag_lower("swapbtn", "matswap_fx")                   # neu gezeichnet (z. B. Hover) -> trotzdem unter dem Flash

def spin_swap(frame=0):
    """Dreht das Symbol einmal komplett (erst schnell, dann langsamer)."""
    global swap_angle, swap_job
    if screen != "game":
        swap_job = None
        return
    t = min(1.0, frame / SWAP_SPIN_FRAMES)
    swap_angle = 360.0 * (1 - (1 - t) ** 3)
    draw_swap_button()
    if frame < SWAP_SPIN_FRAMES:
        swap_job = root.after(DELAY, spin_swap, frame + 1)
    else:
        swap_angle = 0.0
        swap_job = None
        draw_swap_button()

def card_hit(x, y):
    """Ist der Mauszeiger über der Karte (bzw. dem Kartenstapel)?"""
    s, cx, cy = layout["s"], layout["cx"], layout["cy"]
    return abs(x - cx) <= CARD_W * s / 2 and abs(y - cy) <= CARD_H * s / 2

def swap_hit(x, y):
    if not swap_visible() or swap_btn["r"] <= 0:
        return False
    return (x - swap_btn["x"]) ** 2 + (y - swap_btn["y"]) ** 2 <= swap_btn["r"] ** 2

def run_mat_swap_mid():
    """Führt die für die Flash-Mitte vorgemerkte Aktion aus (genau einmal, auch wenn die Animation abbricht)."""
    cb = mat_swap_anim.get("on_mid")
    mat_swap_anim["on_mid"] = None
    if cb:
        cb()

def step_mat_swap():
    global mat_swap_job, tree_mode
    if screen != "game" or not mat_swap_anim["active"]:
        mat_swap_anim["active"] = False
        mat_swap_job = None
        canvas.delete("oldtree")
        run_mat_swap_mid()
        return
    if mat_swap_anim.get("style") == "swirl" and mat_swap_anim.get("t0") is not None:
        # Wirbel läuft nach der Uhr: ein langsamer Frame bremst die Animation nicht, sie springt nur weiter
        mat_swap_anim["frame"] = (time.perf_counter() - mat_swap_anim["t0"]) * 1000.0 / DELAY
    else:
        mat_swap_anim["frame"] += 1
    t_raw, _, _, t_mode = mat_swap_progress()
    switch_at = mat_swap_switch_at()
    if t_raw >= switch_at and tree_mode != t_mode:
        tree_mode = t_mode
    if t_raw >= switch_at:
        run_mat_swap_mid()                     # unter voller Abdeckung, damit man den Wechsel nicht sieht
    if mat_swap_anim["frame"] >= mat_swap_anim.get("frames", MAT_SWAP_FRAMES):
        tree_mode = t_mode
        mat_swap_anim["active"] = False
        mat_swap_job = None
        canvas.delete("oldtree")
        run_mat_swap_mid()
        redraw_all()
        return
    draw_table()
    draw_skill_tree()
    draw_ui()
    raise_overlays()
    mat_swap_job = root.after(DELAY, step_mat_swap)

def toggle_tree(event=None):
    global target_hovered_skill, tooltip_active_skill, swap_job, mat_swap_job, tree_mode
    if screen != "game" or paused or not swap_visible():
        return
    run_mat_swap_mid()                         # evtl. noch offenen Rebirth-Reset vorher abschließen
    play_flash_sound()
    prev_mode = tree_mode
    next_mode = "rebirth" if tree_mode == "skills" else "skills"
    target_hovered_skill = None
    tooltip_active_skill = None

    mat_swap_anim["active"] = True
    mat_swap_anim["frame"] = 0
    mat_swap_anim["from_mode"] = prev_mode
    mat_swap_anim["to_mode"] = next_mode
    mat_swap_anim["style"] = "swirl" if PIL_OK else "flash"     # ohne Pillow: alter Flash
    mat_swap_anim["frames"] = SWIRL_FRAMES if PIL_OK else MAT_SWAP_FRAMES
    mat_swap_anim["tint"] = None
    mat_swap_anim["peak"] = None
    mat_swap_anim["on_mid"] = None
    mat_swap_anim["t0"] = time.perf_counter()
    if PIL_OK:
        tree_mode = next_mode                  # neuer Tree ist sofort aktiv und im Wirbel zu sehen

    redraw_all()
    if swap_job:
        root.after_cancel(swap_job)
    spin_swap(0)
    if mat_swap_job:
        root.after_cancel(mat_swap_job)
    mat_swap_job = root.after(DELAY, step_mat_swap)

def perform_rebirth():
    """Rebirth: 1 Token dazu und Skill-Tree zurücksetzen (läuft zur Mitte des Flashs)."""
    global rebirth_tokens, rebirth_pending
    rebirth_pending = False
    rebirth_tokens += 1
    reset_skill_tree_on_rebirth()
    redraw_all()
    kick_anim()
    save_game()

def start_rebirth_flash():
    """Gleiche Leucht-Animation wie beim Tree-Wechsel (in Lila), der Reset passiert unter dem Flash."""
    global target_hovered_skill, tooltip_active_skill, mat_swap_job
    run_mat_swap_mid()
    play_flash_sound()
    target_hovered_skill = None
    tooltip_active_skill = None
    mat_swap_anim["active"] = True
    mat_swap_anim["frame"] = 0
    mat_swap_anim["from_mode"] = tree_mode
    mat_swap_anim["to_mode"] = tree_mode
    mat_swap_anim["style"] = "flash"
    mat_swap_anim["frames"] = MAT_SWAP_FRAMES
    mat_swap_anim["peak"] = REBIRTH_FLASH_PEAK_ALPHA       # Rebirth: voll deckend, damit man den Reset nicht sieht
    mat_swap_anim["tint"] = "rebirth"
    mat_swap_anim["on_mid"] = perform_rebirth
    redraw_all()
    if mat_swap_job:
        root.after_cancel(mat_swap_job)
    mat_swap_job = root.after(DELAY, step_mat_swap)

def node_hit(data, x, y, nx, ny, node_w):
    """Liegt der Punkt auf dem Knoten? Kreise zählen nur innerhalb des Kreises, Quadrate im ganzen Feld."""
    if data.get("shape") == "circle":
        return (x - nx) ** 2 + (y - ny) ** 2 <= node_w ** 2
    return abs(x - nx) <= node_w and abs(y - ny) <= node_w

def draw_skill_tree():
    _draw_skill_tree_inner()
    if not _drawing_old_tree:
        draw_old_tree_in_swirl()                    # während des Wirbels: alter Tree außerhalb des Wirbels

REBIRTH_DONE_FILL = "#5b2a8c"    # abgeschlossene Rebirths: lila
REBIRTH_DONE_LINE = "#b58de6"

def draw_done_rebirths(c, bx, cy, px, py, node_w, s):
    """Lila Kette der abgeschlossenen Rebirths rechts vom Deck (bleiben auch nach dem Reset stehen)."""
    n = done_rebirth_count()
    if n <= 0:
        return
    deck = SKILLS["unlock_deck"]
    prev_x = bx + deck["ox"] * s + px
    y = cy + deck["oy"] * s + py
    line_w = max(2, int(4 * s))
    for i in range(1, n + 1):
        x = bx + REBIRTH_STEP * i * s + px
        c.create_line(prev_x + node_w, y, x - node_w, y, fill=REBIRTH_DONE_LINE, width=line_w, tags="skills")
        prev_x = x
    for i in range(1, n + 1):
        x = bx + REBIRTH_STEP * i * s + px
        r = 6 * s
        rounded(c, x - node_w, y - node_w, x + node_w, y + node_w, r, fill=REBIRTH_DONE_FILL, outline="", tags="skills")
        rounded(c, x - node_w, y - node_w, x + node_w, y + node_w, r, fill="", outline=REBIRTH_DONE_LINE,
                width=max(2, int(3 * s)), tags="skills")
        draw_skill_icon(c, "rebirth", x, y, 1.0 * s, "#f3e8ff", REBIRTH_DONE_FILL)
        c.create_text(x, y + node_w + 11 * s, text=f"Rebirth {i}", fill=REBIRTH_DONE_LINE,
                      font=font("Arial", 8, True), tags="skills")

def _draw_skill_tree_inner():
    if screen != "game":
        return
    c = canvas
    s, bx, cy = layout["s"], layout["bx"] + _mat_content_offset(), layout["cy"]
    c.delete("skills", "tooltip")
    if tree_mode == "rebirth":
        draw_rebirth_view()
        return

    node_w = 22 * s
    px, py = tree_pan["x"] * s, tree_pan["y"] * s

    for sid, data in SKILLS.items():
        cx_src = bx + data["ox"] * s + px
        cy_src = cy + data["oy"] * s + py
        for target_id in data["edges"]:
            t_data = SKILLS[target_id]
            cx_tgt = bx + t_data["ox"] * s + px
            cy_tgt = cy + t_data["oy"] * s + py

            dx = cx_tgt - cx_src
            dy = cy_tgt - cy_src
            if abs(dx) >= abs(dy):
                x1 = cx_src + (node_w if dx >= 0 else -node_w)
                y1 = cy_src
                x2 = cx_tgt + (-node_w if dx >= 0 else node_w)
                y2 = cy_tgt
            else:
                x1 = cx_src
                y1 = cy_src + (node_w if dy >= 0 else -node_w)
                x2 = cx_tgt
                y2 = cy_tgt + (-node_w if dy >= 0 else node_w)

            edge_t = edge_anim[(sid, target_id)]
            if edge_t <= 0.001:
                continue
            src_active = is_skill_done(sid) if t_data.get("requires") else is_skill_unlocked(sid)
            tgt_active = is_skill_unlocked(target_id)
            target_cost = get_skill_cost(t_data)
            maxed = t_data.get("repeatable") and t_data["level"] >= t_data.get("max_level", 999)

            color_t = color_anim[(sid, target_id)]
            path = [(x1, y1), (x2, y2)]
            line_w = max(2, int(4 * s))

            draw_partial_path(c, path, edge_t, line_w, "#4a5568")
            if src_active and color_t > 0.001:
                active_frac = min(edge_t, color_t)
                if maxed or (tgt_active and not t_data.get("repeatable")):
                    draw_partial_path(c, path, active_frac, line_w, "#3182ce")
                else:
                    avail_col = "#48bb78" if money >= target_cost else "#742a2a"
                    draw_partial_path(c, path, active_frac, line_w, avail_col)
                    if t_data.get("repeatable") and not t_data.get("infinite") and t_data["level"] > 0:
                        level_frac = min(active_frac, t_data["level"] / t_data["max_level"])
                        draw_partial_path(c, path, level_frac, line_w, "#3182ce")

    draw_done_rebirths(c, bx, cy, px, py, node_w, s)

    for sid, data in SKILLS.items():
        if sid == "rebirth" and rebirth_pending:
            continue                               # an seiner Stelle steht schon der lila (fertige) Knoten
        x = bx + data["ox"] * s + px
        y = cy + data["oy"] * s + py

        unlocked = is_skill_unlocked(sid)
        maxed = data.get("repeatable") and data["level"] >= data.get("max_level", 999)
        reachable = is_skill_reachable(sid)
        appear = node_appear(sid)
        if appear <= 0.01:
            continue

        current_cost = get_skill_cost(data)
        reach = node_reach(sid)
        reach_done = reach >= 1.0
        pop_x = max(0.0, min(1.0, (reach - 0.8) / 0.2))
        pop = 1.0 + 0.25 * math.sin(math.pi * pop_x)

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
            show_icon = False

        if data.get("shape") == "circle":          # Nebenknoten (Side): Kreis
            c.create_oval(box_x1, box_y1, box_x2, box_y2, fill=bg_col, outline=outline_col, width=line_w, tags="skills")
        else:                                      # Hauptknoten (Main): Quadrat
            rounded(c, box_x1, box_y1, box_x2, box_y2, r, fill=bg_col, outline="", tags="skills")
            rounded(c, box_x1, box_y1, box_x2, box_y2, r, fill="", outline=outline_col, width=line_w, tags="skills")

        if show_icon:
            draw_skill_icon(c, data["icon"], x, y, current_node_w / 22.0, txt_col, bg_col)

        if reachable and reach_done:
            name_label = data["name"]
            c.create_text(x, y + current_node_w + 11 * s, text=name_label, fill=txt_col, font=font("Arial", 8, True), tags="skills")

            if not maxed and (not unlocked or data.get("repeatable")):
                cost_txt = fmt_money(current_cost) if current_cost >= 100 else f"{current_cost} ct"
                if data.get("repeatable"):
                    if data.get("infinite"):
                        pass                       # Rebirth: nur der Preis (die Anzahl zeigt die lila Kette)
                    else:
                        cost_txt = f"{data['level']}/{data['max_level']} · {cost_txt}"
                c.create_text(x, y + current_node_w + 24 * s, text=cost_txt, fill=sub_col, font=font("Arial", 7), tags="skills")
            elif maxed:
                c.create_text(x, y + current_node_w + 24 * s, text="MAX", fill="#63b3ed", font=font("Arial", 7, True), tags="skills")

    if tooltip_active_skill and tooltip_active_skill in SKILLS and is_skill_reachable(tooltip_active_skill):
        d = SKILLS[tooltip_active_skill]
        pad_x, pad_y = 10 * s, 8 * s
        title_fnt = font("Arial", 8, True)
        body_fnt = font("Arial", 8, False)

        # Automatischer Zeilenumbruch anhand der gemessenen Textbreite
        def wrap_line(text, fnt, max_w):
            words = text.split()
            if not words:
                return [""]
            lines = []
            cur = words[0]
            for word in words[1:]:
                trial = f"{cur} {word}"
                probe_id = c.create_text(0, 0, anchor="nw", text=trial, font=fnt)
                bb = c.bbox(probe_id)
                c.delete(probe_id)
                w_px = (bb[2] - bb[0]) if bb else 0
                if w_px <= max_w:
                    cur = trial
                else:
                    lines.append(cur)
                    cur = word
            lines.append(cur)
            return lines

        max_text_w = 210 * s
        title_lines = []
        for raw_line in str(d["name"]).splitlines():
            title_lines.extend(wrap_line(raw_line, title_fnt, max_text_w))

        body_lines = []
        for raw_line in str(d["desc"]).splitlines():
            body_lines.extend(wrap_line(raw_line, body_fnt, max_text_w))

        all_lines = [(ln, title_fnt, "#f2c75a") for ln in title_lines] + [(ln, body_fnt, CREAM) for ln in body_lines]

        measured_lines = []
        max_line_w = 0.0
        total_text_h = 0.0
        line_gap = 2 * s
        for idx, (ln, fnt_use, col_use) in enumerate(all_lines):
            probe_id = c.create_text(0, 0, anchor="nw", text=ln, font=fnt_use)
            bb = c.bbox(probe_id)
            c.delete(probe_id)
            lw = (bb[2] - bb[0]) if bb else 0.0
            lh = (bb[3] - bb[1]) if bb else (11 * s)
            max_line_w = max(max_line_w, lw)
            measured_lines.append((ln, fnt_use, col_use, lh))
            total_text_h += lh + (line_gap if idx < len(all_lines) - 1 else 0.0)

        tw = max(90 * s, max_line_w + 2 * pad_x)
        th = max(24 * s, total_text_h + 2 * pad_y)

        # Tooltip innerhalb der sichtbaren Canvas-Grenzen halten
        tx = mouse_pos["x"] + 15 * s
        ty = mouse_pos["y"] + 15 * s
        margin = 8 * s
        if tx + tw + margin > layout["w"]:
            tx = max(margin, mouse_pos["x"] - tw - 12 * s)
        if ty + th + margin > layout["h"]:
            ty = max(margin, mouse_pos["y"] - th - 12 * s)
        tx = max(margin, min(tx, layout["w"] - tw - margin))
        ty = max(margin, min(ty, layout["h"] - th - margin))

        rounded(c, tx, ty, tx + tw, ty + th, 8 * s, fill="#1a202c", outline="#63b3ed", width=max(1, int(2 * s)), tags="tooltip")

        cur_y = ty + pad_y
        for ln, fnt_use, col_use, lh in measured_lines:
            c.create_text(tx + pad_x, cur_y, anchor="nw", text=ln, fill=col_use, font=fnt_use, tags="tooltip")
            cur_y += lh + line_gap

    try:
        c.tag_lower("skills", "frame")
    except tk.TclError:
        pass
    c.tag_raise("tooltip")

_ink_cache = {}

def text_ink_dy(fnt, text):
    """Verschiebung in y, damit die sichtbaren Zeichen (statt der ganzen Zeilenhöhe) bei anchor="w" mittig sitzen.
    Tk zentriert sonst inkl. Platz für Unterlängen/Akzente, wodurch Ziffern leicht versetzt wirken."""
    key = (fnt, text)
    if key in _ink_cache:
        return _ink_cache[key]
    f = tkfont.Font(root=root, font=fnt)
    asc, desc = f.metrics("ascent"), f.metrics("descent")
    em = (asc + desc) / 1.117                      # Arial: Zeilenhöhe = 1.117 em
    ink_top, ink_bot = -0.716 * em, 0.0            # Schätzung: Ziffern stehen 0.716 em über der Grundlinie
    if PIL_OK:
        try:                                       # genau ausmessen, falls die Schriftdatei gefunden wird
            pf = ImageFont.truetype("arialbd.ttf" if "bold" in fnt else "arial.ttf", max(1, round(em)))
            _, ink_top, _, ink_bot = pf.getbbox(text, anchor="ls")
        except Exception:
            pass
    baseline = asc - (asc + desc) / 2              # Grundlinie relativ zur Zeilenmitte
    dy = -(baseline + (ink_top + ink_bot) / 2)
    if len(_ink_cache) > 256:
        _ink_cache.clear()
    _ink_cache[key] = dy
    return dy

MONEY_SUFFIXES = ["k", "m", "b", "t", "qa", "qi", "sx", "sp", "oc", "no", "dc"]
COMPACT_FROM_EUR = 10_000        # ab hier kurz: 10k, 1.5m, 2b, ...

def fmt_money(amount_ct):
    """Geldbetrag (in Cent) als Text: unter 10.000 € genau (12.50 €), darüber kurz (10k €, 1.5m €, ...)."""
    eur = amount_ct / 100
    if abs(eur) < COMPACT_FROM_EUR:
        return f"{eur:.2f} €"
    i = -1
    val = eur
    while abs(val) >= 1000 and i < len(MONEY_SUFFIXES) - 1:
        val /= 1000
        i += 1
    txt = f"{val:.2f}" if abs(val) < 10 else (f"{val:.1f}" if abs(val) < 100 else f"{val:.0f}")
    if float(txt) >= 1000 and i < len(MONEY_SUFFIXES) - 1:   # z. B. 999.96k -> 1m statt 1000k
        val, i = float(txt) / 1000, i + 1
        txt = f"{val:.2f}"
    if "." in txt:
        txt = txt.rstrip("0").rstrip(".")
    return f"{txt}{MONEY_SUFFIXES[i]} €"

def format_money_label(amount_ct):
    if admin_infinite_money or amount_ct >= INFINITE_MONEY // 2:
        return ": ∞ €"
    return f": {fmt_money(amount_ct)}"

def draw_ui():
    if screen != "game":
        return
    c = canvas
    w, h, s = layout["w"], layout["h"], layout["s"]
    c.delete("ui")

    if is_skill_unlocked("unlock_deck") and deck_unlocked_but_not_drawn:
        c.create_text(layout["cx"], 42 * s, text="Click to reveal!", fill=CREAM, font=font("Arial", 14, True), tags="ui")

    # Geld-Matte direkt über der gelben Zug-Matte, gleich breit, Ecken wie bei den anderen Matten (Radius 26)
    label = format_money_label(money)
    coin_r, pad, gap = 9 * s, 14 * s, 7 * s
    hist_top = layout["cy"] - MAT_H * s / 2                 # Oberkante der gelben Matte
    x0, x1 = layout["mx"] - HIST_W * s / 2, layout["mx"] + HIST_W * s / 2
    y1 = hist_top - HIST_GAP * s                            # gleicher Abstand wie zwischen den Matten nebeneinander
    y0 = y1 - MONEY_MAT_H * s
    ym = (y0 + y1) / 2

    # Schrift verkleinern, bis Münze und Betrag auf die Matte passen
    avail = (x1 - x0) - 2 * pad - 2 * coin_r - gap
    for size in range(12, 6, -1):
        fnt = font("Arial", size, True)
        probe = c.create_text(0, 0, anchor="w", text=label, font=fnt)
        bb = c.bbox(probe)
        c.delete(probe)
        if bb[2] - bb[0] <= avail:
            break

    rounded(c, x0 + 8 * s, y0 + 11 * s, x1 + 8 * s, y1 + 11 * s, 26 * s, fill="#3a2210", outline="", tags="ui")   # Schatten wie bei draw_mat
    rounded(c, x0, y0, x1, y1, 26 * s, fill="#e3b82f", outline="#8a6a10", width=max(2, int(4 * s)), tags="ui")
    rnd = random.Random(5)
    for _ in range(max(6, int((x1 - x0) * (y1 - y0) / 450))):
        fx = rnd.uniform(x0 + 8 * s, x1 - 8 * s)
        fy = rnd.uniform(y0 + 8 * s, y1 - 8 * s)
        c.create_line(fx, fy, fx + 1, fy + 1, fill=rnd.choice(["#e9c43f", "#d4a626", "#dcb02b"]), tags="ui")
    rounded(c, x0 + 6 * s, y0 + 6 * s, x1 - 6 * s, y1 - 6 * s, 20 * s, fill="", outline="#f7dc78", dash=(6, 6), tags="ui")

    ccx = x0 + pad + coin_r
    c.create_oval(ccx - coin_r, ym - coin_r, ccx + coin_r, ym + coin_r, fill="#f7e7a3", outline="#7a5a0e", width=max(1, int(2 * s)), tags="ui")
    c.create_oval(ccx - coin_r * 0.55, ym - coin_r * 0.55, ccx + coin_r * 0.55, ym + coin_r * 0.55, outline="#7a5a0e", width=max(1, int(1.2 * s)), tags="ui")

    tx = ccx + coin_r + gap
    ty = ym + text_ink_dy(fnt, label)                       # sichtbare Ziffern genau mittig auf der Matte
    c.create_text(tx + 1.2 * s, ty + 1.2 * s, anchor="w", text=label, fill="#f9e9a6", font=fnt, tags="ui")
    c.create_text(tx, ty, anchor="w", text=label, fill="#3a2210", font=fnt, tags="ui")

    draw_history()
    draw_swap_button()
    if paused:
        draw_pause_banner()

    if not save_ok:
        msg = "Warning: game could not be saved (folder not writable)"
        msg_col = "#ff9a8a"
        c.create_text(w / 2 + 1, h - 17 * s, text=msg, fill="#2e1a0c", font=font("Arial", 10, True), tags="ui")
        c.create_text(w / 2, h - 18 * s, text=msg, fill=msg_col, font=font("Arial", 10, True), tags="ui")

def fmt_gain(n):
    return f"+{fmt_money(n)}" if n >= 100 else f"+{n} ct"

def draw_history():
    """Schmale gelbe Matte in der Mitte: die letzten Züge, neuester oben."""
    c = canvas
    s, mx, cy = layout["s"], layout["mx"], layout["cy"]
    x0, x1 = mx - HIST_W * s / 2, mx + HIST_W * s / 2
    top = cy - MAT_H * s / 2
    brown = "#3a2210"

    c.create_text(mx + 1, top + 31 * s + 1, text="LAST DRAWS", fill="#f9e9a6", font=font("Arial", 10, True), tags="ui")
    c.create_text(mx, top + 31 * s, text="LAST DRAWS", fill=brown, font=font("Arial", 10, True), tags="ui")
    c.create_line(x0 + 16 * s, top + 47 * s, x1 - 16 * s, top + 47 * s, fill="#b8892a", width=max(1, int(2 * s)), tags="ui")

    if not history:
        c.create_text(mx, top + 82 * s, text="no draws\nyet", fill="#8a6a10", justify="center",
                      font=font("Arial", 9), tags="ui")
        return
    for i, (card, gain) in enumerate(history):
        y = top + 68 * s + i * 32 * s
        if i == 0:                                           # neuester Zug hervorgehoben
            rounded(c, x0 + 8 * s, y - 14 * s, x1 - 8 * s, y + 14 * s, 8 * s, fill="#f4d869",
                    outline="#b8892a", width=max(1, int(s)), tags="ui")
        rank, (sym, _, col) = card
        label = "J" if rank == "JK" else rank
        pos = i / max(1, HIST_MAX - 1)                       # 0 = oben, 1 = unterster Platz
        u = max(0.0, (pos - HIST_FADE_START) / (1.0 - HIST_FADE_START))
        fade = HIST_FADE * u ** 1.3                          # erst ab der Mitte, nach unten immer stärker
        def faded(color):
            try:
                return _lerp_hex(color, "#e3b82f", fade)
            except (ValueError, TypeError):
                return color
        draw_suit(c, sym, x0 + 24 * s, y, 16 * s, faded(col), 0, "ui")
        c.create_text(x0 + 38 * s, y, anchor="w", text=label, fill=faded(brown), font=font("Arial", 11, True), tags="ui")
        c.create_text(x1 - 14 * s, y, anchor="e", text=fmt_gain(gain), fill=faded(brown if i == 0 else "#6b5212"),
                      font=font("Arial", 9, True), tags="ui")

# ---------------------------------------------------------------- Kartensymbole als eigene Grafiken
def _heart_unit():
    """Herz-Umriss (Einheitsgröße: Höhe 1, Mitte bei 0/0), Spitze zeigt nach unten."""
    pts = []
    for i in range(56):
        t = 2 * math.pi * i / 56
        hx = 16 * math.sin(t) ** 3
        f = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((hx, f))
    fmin, fmax = min(p[1] for p in pts), max(p[1] for p in pts)
    k, mid = 1.0 / (fmax - fmin), (fmax + fmin) / 2
    return [(hx * k * 0.9, -(f - mid) * k) for hx, f in pts]

HEART_UNIT = _heart_unit()
SUIT_STEM = [(-0.06, 0.12), (0.06, 0.12), (0.17, 0.5), (-0.17, 0.5)]      # Fuß von Pik und Kreuz

def draw_suit(c, sym, x, y, size, color, angle=0.0, tags="card"):
    """Zeichnet ein Kartensymbol (Herz, Karo, Pik, Kreuz) als Grafik statt als Textzeichen.
    size = Höhe in Pixeln, angle = Drehung in Grad (180 = auf dem Kopf)."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)

    def tr(px, py):
        px, py = px * size, py * size
        return x + px * ca - py * sa, y + px * sa + py * ca

    def poly(pts):
        c.create_polygon(*[v for p in pts for v in tr(*p)], fill=color, outline="", tags=tags)

    def circle(px, py, r):
        qx, qy = tr(px, py)
        rr = r * size
        c.create_oval(qx - rr, qy - rr, qx + rr, qy + rr, fill=color, outline="", tags=tags)

    if sym == "♥":
        poly(HEART_UNIT)
    elif sym == "♦":
        poly([(0, -0.5), (0.34, 0), (0, 0.5), (-0.34, 0)])
    elif sym == "♠":
        poly([(px * 0.9, -py * 0.8 - 0.1) for px, py in HEART_UNIT])     # umgedrehtes Herz = Spitze oben
        poly(SUIT_STEM)
    elif sym == "♣":
        circle(0, -0.22, 0.2)
        circle(-0.23, 0.07, 0.2)
        circle(0.23, 0.07, 0.2)
        circle(0, 0.0, 0.14)
        poly(SUIT_STEM)
    else:                                                                # z.B. Stern beim Joker
        poly([((0.5 if i % 2 == 0 else 0.2) * math.cos(math.radians(-90 + i * 36)),
               (0.5 if i % 2 == 0 else 0.2) * math.sin(math.radians(-90 + i * 36))) for i in range(10)])

# ---------------------------------------------------------------- Karten zeichnen
def pile_layers(c, s, cx, cy):
    """Die restlichen Karten des Stapels. Von der Seite sieht man nur weiße Kanten (der weiße Rand der
    Rückseite); sobald die oberste Karte sich wegdreht, liegt ihre rote Rückseite mit Muster offen."""
    cw, ch = CARD_W * s, CARD_H * s
    inset = 9 * s                                        # etwas breiter als bei der obersten Karte: seitlich bleibt es weiß
    for i in range(3, 0, -1):
        ox, oy = cx + i * 2.5 * s, cy + i * 3 * s
        x0, x1, y0, y1 = ox - cw / 2, ox + cw / 2, oy - ch / 2, oy + ch / 2
        rounded(c, x0, y0, x1, y1, 18 * s, fill="#ffffff", outline="#8c8c8c", width=max(1, int(s)), tags="card")
        rounded(c, x0 + inset, y0 + inset, x1 - inset, y1 - inset, 12 * s, fill="#a31c1c", outline="#7a1212",
                width=max(1, int(2 * s)), tags="card")
        hw, hh = cw * 0.25, ch * 0.25
        c.create_polygon(ox, oy - hh, ox + hw, oy, ox, oy + hh, ox - hw, oy, fill="#d93838", outline="#e6a1a1",
                         width=max(1, int(s)), tags="card")

def draw_back_card(c, s, cx, cy, sx=1.0):
    """Verdeckte Karte (Rückseite). sx < 1 staucht sie für das Umdrehen."""
    cw, ch = CARD_W * s, CARD_H * s
    w = cw * max(sx, 0.02)
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - ch / 2, cy + ch / 2
    rounded(c, x0, y0, x1, y1, 18 * s, fill="#ffffff", outline="#a8a8a8", width=max(1, int(1.2 * s)), tags="card")
    if w > 20 * s:
        inset = 8 * s
        rounded(c, x0 + inset, y0 + inset, x1 - inset, y1 - inset, 12 * s, fill="#a31c1c", outline="#7a1212", width=max(1, int(1.5 * s)), tags="card")
        hw, hh = w * 0.25, ch * 0.25
        c.create_polygon(cx, cy - hh, cx + hw, cy, cx, cy + hh, cx - hw, cy, fill="#d93838", outline="#e6a1a1", width=max(1, int(s)), tags="card")

def draw_face_card(c, s, card, cx, cy, sx=1.0, blank=False):
    """Aufgedeckte Karte mit Mittelpunkt (cx, cy). blank = nur weiße Fläche (beim Umdrehen)."""
    cw, ch = CARD_W * s, CARD_H * s
    w = cw * max(sx, 0.02)
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - ch / 2, cy + ch / 2
    rounded(c, x0, y0, x1, y1, 18 * s, fill="#ffffff", outline="#a8a8a8", width=max(1, int(1.2 * s)), tags="card")
    if blank or card is None:
        return

    rank, (sym, _, color) = card
    left, top = cx - cw / 2, cy - ch / 2

    for ang, px, py in ((0, left + 24 * s, top + 26 * s), (180, left + cw - 24 * s, top + ch - 28 * s)):
        sign = 1 if ang == 0 else -1
        corner = "J" if rank == "JK" else rank
        c.create_text(px, py, text=corner, angle=ang, fill=color, font=font("Arial", 20 if len(corner) < 2 else 16, True), tags="card")
        draw_suit(c, sym, px, py + sign * 28 * s, 19 * s, color, ang)

    if rank == "JK":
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
        fy = cy + 54 * s
        c.create_oval(cx - 28 * s, fy - 28 * s, cx + 28 * s, fy + 28 * s, fill="#ffffff", outline=color, width=max(1, int(2 * s)), tags="card")
        for ex in (-10, 10):
            c.create_oval(cx + (ex - 3) * s, fy - 10 * s, cx + (ex + 3) * s, fy - 4 * s, fill=color, outline=color, tags="card")
        c.create_arc(cx - 14 * s, fy - 6 * s, cx + 14 * s, fy + 14 * s, start=200, extent=140, style="arc",
                     outline=color, width=max(2, int(2.5 * s)), tags="card")
        c.create_text(cx, cy + 100 * s, text="JOKER", fill=color, font=font("Georgia", 22, True), tags="card")
    elif rank in ("1", "A"):
        draw_suit(c, sym, cx, cy, 96 * s, color)
    elif rank in ("B", "D", "K"):
        inset_x, inset_y = 52 * s, 46 * s
        rounded(c, left + inset_x, top + inset_y, left + cw - inset_x, top + ch - inset_y, 10 * s,
                fill="#fbf1d6", outline=color, width=max(1, int(2 * s)), tags="card")
        draw_suit(c, sym, cx, cy - 62 * s, 32 * s, color)
        c.create_text(cx, cy, text=rank, fill=color, font=font("Georgia", 64, True), tags="card")
        draw_suit(c, sym, cx, cy + 62 * s, 32 * s, color, 180)
    else:
        for fx, fy in PIPS[rank]:
            draw_suit(c, sym, left + fx * cw, top + fy * ch, 31 * s, color, 180 if fy > 0.5 else 0)

def draw_card_stack(sx=1.0):
    """Das verdeckte Deck (noch keine Karte aufgedeckt)."""
    if screen != "game":
        return
    c = canvas
    s, cx, cy = layout["s"], layout["cx"], layout["cy"]
    c.delete("card")
    pile_layers(c, s, cx, cy)
    draw_back_card(c, s, cx, cy, sx)

def draw_card(card, sx=1.0, blank=False):
    """Ruhezustand: Stapel mit der zuletzt gezogenen Karte obenauf."""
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
    pile_layers(c, s, cx, cy)
    draw_face_card(c, s, card, cx, cy, sx, blank)

def redraw_all():
    compute_layout()
    if screen != "game":
        draw_menu()
        return
    draw_table()
    draw_ui()
    draw_skill_tree()
    draw_card(current)
    draw_cooldown_bar()
    raise_overlays()

def on_resize(event=None):
    global resize_job
    if resize_job:
        root.after_cancel(resize_job)
    resize_job = root.after(40, redraw_all)

# ---------------------------------------------------------------- Settings & Code als rote Matte (keine eigenen Fenster)
def redraw_pause_content():
    """Zeichnet nur den Inhalt der Pausen-Matte neu (z. B. beim Ziehen eines Reglers)."""
    if screen == "game" and paused:
        draw_pause_content()
        canvas.tag_raise("pause")

def close_code_dialog():
    global pause_panel, code_entry, code_status
    entry = code_entry
    code_entry = None
    code_status = None
    canvas.delete("codeentry")
    if entry is not None:
        try:
            entry.destroy()
        except tk.TclError:
            pass
    if pause_panel in ("code", "money"):
        pause_panel = None
        root.focus_set()
        redraw_pause_content()

def close_settings_dialog():
    global pause_panel, dragging_slider
    dragging_slider = None
    if pause_panel == "settings":
        pause_panel = None
        save_game()
        redraw_pause_content()

def open_settings_dialog():
    """Im Spiel: Pausen-Matte zeigt die Settings. Im Hauptmenü: eigene Settings-Seite auf der roten Matte."""
    global pause_panel
    if screen != "game":
        set_screen("settings")
        return
    close_code_dialog()
    pause_panel = "settings"
    redraw_pause_content()

ADMIN_CODE = "ADMIN_01102011"    # öffnet den Geld-Editor auf der Pausen-Matte
MAX_EDIT_MONEY_CT = INFINITE_MONEY // 10   # Obergrenze im Geld-Editor (darüber würde "∞" angezeigt)

def open_code_dialog():
    """Pausen-Matte zeigt das Code-Eingabefeld."""
    global pause_panel, code_entry, code_status
    if screen != "game":
        return
    close_settings_dialog()
    if code_entry is None:
        code_entry = tk.Entry(root, width=20, justify="center", bg="#2e1a0c", fg=CREAM,
                              insertbackground=CREAM, relief="flat", font=font("Arial", 12, True),
                              highlightthickness=2, highlightbackground="#c9a064", highlightcolor="#f2c75a")
        code_entry.bind("<Return>", lambda e: (submit_code(), "break")[1])
        code_entry.bind("<Escape>", lambda e: (close_code_dialog(), "break")[1])
    code_status = None
    pause_panel = "code"
    redraw_pause_content()
    code_entry.focus_set()

def submit_code():
    global code_status
    if code_entry is None:
        return
    if pause_panel == "money":
        submit_money()
        return
    code = code_entry.get().strip().upper()
    if code == ADMIN_CODE:
        open_money_editor()
        return
    code_status = ("Please enter a code.", False) if not code else (f"Unknown code: {code}", False)
    code_entry.select_range(0, "end")
    code_entry.focus_set()
    redraw_pause_content()

def open_money_editor():
    """Admin: Pausen-Matte zeigt ein Feld, in dem man sein Geld (in €) direkt setzen kann."""
    global pause_panel, code_status
    pause_panel = "money"
    code_status = None
    code_entry.delete(0, "end")
    code_entry.insert(0, f"{(0 if admin_infinite_money else money) / 100:.2f}")
    code_entry.select_range(0, "end")
    code_entry.icursor("end")
    code_entry.focus_set()
    redraw_pause_content()

def submit_money():
    global money, admin_infinite_money, code_status
    raw = code_entry.get().replace("€", "").replace(" ", "").replace(",", ".")
    try:
        value_ct = int(round(float(raw) * 100))
        if not (0 <= value_ct <= MAX_EDIT_MONEY_CT):
            raise ValueError
    except (ValueError, OverflowError):
        code_status = ("Please enter a valid amount (e.g. 12.50).", False)
        code_entry.select_range(0, "end")
        code_entry.focus_set()
        redraw_pause_content()
        return
    money = value_ct
    admin_infinite_money = False              # alter "unendlich Geld"-Modus wird damit beendet
    code_status = (f"Money set to {fmt_money(money)}", True)
    redraw_all()
    save_game()
    root.after(800, lambda: close_code_dialog() if pause_panel == "money" else None)

def draw_volume_slider(c, key, label, value, cx, y, width, tags, registry):
    """Lautstärkeregler direkt auf dem Canvas (Klicken oder Ziehen auf der Schiene)."""
    s = layout["s"]
    tx0, tx1 = cx - width / 2, cx + width / 2
    c.create_text(tx0, y - 17 * s, anchor="w", text=label, fill=CREAM, font=font("Arial", 10, True), tags=tags)
    c.create_text(tx1, y - 17 * s, anchor="e", text=f"{int(round(value * 100))} %", fill="#f2c75a",
                  font=font("Arial", 10, True), tags=tags)
    th = 5 * s
    rounded(c, tx0, y - th, tx1, y + th, th, fill="#4a0c12", outline="#2e1a0c", width=max(1, int(2 * s)), tags=tags)
    kx = tx0 + (tx1 - tx0) * value
    if kx - tx0 > 1:
        rounded(c, tx0, y - th, kx, y + th, th, fill="#f2c75a", outline="", tags=tags)
    kr = 9 * s
    c.create_oval(kx - kr + 1.5 * s, y - kr + 2 * s, kx + kr + 1.5 * s, y + kr + 2 * s, fill="#4a0c12", outline="", tags=tags)
    c.create_oval(kx - kr, y - kr, kx + kr, y + kr, fill=CREAM, outline="#2e1a0c", width=max(1, int(2 * s)), tags=tags)
    slider_tracks[key] = (tx0, tx1)
    registry[key] = (tx0 - 12 * s, y - 15 * s, tx1 + 12 * s, y + 15 * s)

def set_slider_from_x(key, x):
    tx0, tx1 = slider_tracks.get(key, (0, 1))
    v = max(0.0, min(1.0, (x - tx0) / max(1.0, tx1 - tx0)))
    if key == "slider:music":
        set_music_volume(v)
    else:
        set_sfx_volume(v)
    if screen == "game":
        redraw_pause_content()
    else:
        draw_menu_buttons()

def start_slider_drag(key, x):
    global dragging_slider
    dragging_slider = key
    set_slider_from_x(key, x)

def on_left_drag(event):
    if dragging_slider:
        set_slider_from_x(dragging_slider, event.x)

def on_left_release(event):
    global dragging_slider
    if dragging_slider:
        dragging_slider = None
        write_file()                                   # Lautstärke direkt speichern

PAUSE_DIM_RGBA = (25, 25, 25, 120)    # graue Abdunklung des Spiels während der Pause (Alpha 0-255)
_pause_dim_cache = {"key": None, "photo": None}

def draw_pause_dim(c, w, h, tags):
    """Legt eine halbtransparente graue Fläche über das ganze Spiel."""
    if PIL_OK:
        key = (int(w), int(h))
        if _pause_dim_cache["key"] != key:              # Bild nur bei neuer Fenstergröße neu erzeugen
            img = Image.new("RGBA", (max(1, key[0]), max(1, key[1])), PAUSE_DIM_RGBA)
            _pause_dim_cache["photo"] = ImageTk.PhotoImage(img)
            _pause_dim_cache["key"] = key
        c.create_image(0, 0, anchor="nw", image=_pause_dim_cache["photo"], tags=tags)
    elif STIPPLE_OK:
        c.create_rectangle(0, 0, w, h, fill="#191919", outline="", stipple="gray50", tags=tags)

def draw_pause_banner():
    c, w, h, s = canvas, layout["w"], layout["h"], layout["s"]
    mx, my = w / 2, h / 2
    bw, bh = 340 * s, 224 * s
    draw_pause_dim(c, w, h, ("ui", "pause"))
    # Rote Filzmatte wie auf dem Startbildschirm (feste Zufallszahl, damit die Sprenkel beim Neuzeichnen nicht flackern)
    draw_mat(random.Random(11), mx, my, "#a3212b", "#5e0f15", ["#ad2630", "#8f1b24", "#9c1f29"], "#e0646c",
             ("ui", "pause"), size=(bw / s, bh / s))
    draw_pause_content()

def draw_pause_content():
    """Inhalt der Pausen-Matte: Pausenmenü, Settings oder Code-Eingabe."""
    global pause_menu_buttons
    c, w, h, s = canvas, layout["w"], layout["h"], layout["s"]
    c.delete("pcontent")
    tags = ("ui", "pause", "pcontent")
    mx, my = w / 2, h / 2
    bh = 224 * s
    y0 = my - bh / 2
    pause_menu_buttons = {}

    title = {"settings": "Settings", "code": "Enter Code", "money": "Edit Money"}.get(pause_panel, "Paused")
    tfont = ("Georgia", max(10, int(24 * s)), "bold")
    c.create_text(mx + 2 * s, y0 + 26 * s + 2 * s, text=title, fill="#4a0c12", font=tfont, tags=tags)
    c.create_text(mx, y0 + 26 * s, text=title, fill=CREAM, font=tfont, tags=tags)

    def button(key, x0, y, bw_, label):
        bh_ = 28 * s
        rounded(c, x0, y, x0 + bw_, y + bh_, 8 * s, fill="#4a2a12", outline="#c9a064", width=2, tags=tags)
        c.create_text(x0 + bw_ / 2, y + bh_ / 2, text=label, fill=CREAM, font=font("Arial", 11, True), tags=tags)
        pause_menu_buttons[key] = (x0, y, x0 + bw_, y + bh_)

    btn_w = 260 * s
    if pause_panel == "settings":
        draw_volume_slider(c, "slider:music", "Music", music_volume, mx, y0 + 86 * s, btn_w, tags, pause_menu_buttons)
        draw_volume_slider(c, "slider:sfx", "Sound Effects", sfx_volume, mx, y0 + 140 * s, btn_w, tags, pause_menu_buttons)
        button("back", mx - 90 * s, y0 + 176 * s, 180 * s, "Back")
    elif pause_panel in ("code", "money"):
        ey = y0 + 82 * s
        if code_entry is not None:
            code_entry.config(font=font("Arial", 12, True))
            if c.find_withtag("codeentry"):
                c.coords("codeentry", mx, ey)
            else:
                c.create_window(mx, ey, window=code_entry, tags="codeentry")
        if code_status:
            msg, ok = code_status
            c.create_text(mx, y0 + 122 * s, text=msg, fill="#68d391" if ok else "#ffd0c8",
                          font=font("Arial", 9, True), width=300 * s, tags=tags)
        elif pause_panel == "money":
            c.create_text(mx, y0 + 122 * s, text="Amount in € (e.g. 12.50)", fill="#f2c75a",
                          font=font("Arial", 9, True), tags=tags)
        half = 125 * s
        button("submit", mx - half - 5 * s, y0 + 150 * s, half, "Set" if pause_panel == "money" else "Confirm")
        button("back", mx + 5 * s, y0 + 150 * s, half, "Back")
    else:
        button("resume", mx - btn_w / 2, y0 + 48 * s, btn_w, "Resume")
        button("code", mx - btn_w / 2, y0 + 83 * s, btn_w, "Code")
        button("settings", mx - btn_w / 2, y0 + 118 * s, btn_w, "Settings")
        button("home", mx - btn_w / 2, y0 + 153 * s, btn_w, "Main Menu")

def toggle_pause(event=None):
    global paused
    if screen != "game":
        return
    paused = not paused
    if not paused:
        close_code_dialog()
        close_settings_dialog()                # das Admin-Fenster bleibt beim Weiterspielen offen
    draw_ui()
    canvas.tag_raise("pause")

# ---------------------------------------------------------------- Speicherstände (4 Slots)
NUM_SLOTS = 4
SAVE_NAME = "card_cremental_saves.json"
NAME_MAX = 16
save_data = {"slots": [None] * NUM_SLOTS, "names": [None] * NUM_SLOTS, "settings": {"music_volume": 0.5, "sfx_volume": 0.5}}
renaming = None
rename_entry = None
current_slot = None
confirm_delete = None

def candidate_dirs():
    """Mögliche Speicherordner in dieser Reihenfolge (funktioniert auch als PyInstaller-EXE)."""
    dirs = []
    base = os.getenv("APPDATA") or os.getenv("LOCALAPPDATA")
    if base:
        dirs.append(os.path.join(base, "CardCremental"))
    dirs.append(os.path.join(os.path.expanduser("~"), "CardCremental"))
    if getattr(sys, "frozen", False):
        dirs.append(os.path.dirname(sys.executable))          # Ordner der EXE (nicht der Temp-Ordner!)
    else:
        dirs.append(os.path.dirname(os.path.abspath(__file__)))
    dirs.append(os.path.join(tempfile.gettempdir(), "CardCremental"))
    return dirs

def find_save_file():
    """Nimmt den ersten Ordner, in dem man wirklich schreiben kann."""
    for folder in candidate_dirs():
        try:
            os.makedirs(folder, exist_ok=True)
            probe = os.path.join(folder, ".write_test")
            with open(probe, "w", encoding="utf-8") as f:
                f.write("ok")
            os.remove(probe)
        except OSError:
            continue
        save_path = os.path.join(folder, SAVE_NAME)
        bundled_save = resource_path(SAVE_NAME)
        if not os.path.exists(save_path) and os.path.exists(bundled_save):
            try:
                shutil.copy2(bundled_save, save_path)
            except OSError:
                pass
        return save_path
    return None

SAVE_FILE = find_save_file()

def slot_name(i):
    return save_data["names"][i] or f"Slot {i + 1}"

def load_file():
    global music_volume, sfx_volume
    save_data["slots"] = [None] * NUM_SLOTS
    save_data["names"] = [None] * NUM_SLOTS
    save_data["settings"] = {"music_volume": 0.5, "sfx_volume": 0.5}
    if not SAVE_FILE or not os.path.exists(SAVE_FILE):
        return
    try:
        with open(SAVE_FILE, encoding="utf-8") as f:
            raw = json.load(f)
        if not isinstance(raw, dict):
            raise ValueError("kein gültiger Spielstand")
        slots = raw.get("slots", [])
        for i in range(min(NUM_SLOTS, len(slots))):
            if isinstance(slots[i], dict):
                save_data["slots"][i] = slots[i]
        names = raw.get("names", [])
        for i in range(min(NUM_SLOTS, len(names))):
            if isinstance(names[i], str) and names[i].strip():
                save_data["names"][i] = names[i].strip()[:NAME_MAX]
        st = raw.get("settings", {})
        if isinstance(st, dict):
            music_volume = max(0.0, min(1.0, float(st.get("music_volume", 0.5))))
            sfx_volume = max(0.0, min(1.0, float(st.get("sfx_volume", 0.5))))
            save_data["settings"] = {"music_volume": music_volume, "sfx_volume": sfx_volume}
    except ValueError:
        # Datei kaputt: Kopie behalten, damit nichts unwiederbringlich überschrieben wird
        try:
            os.replace(SAVE_FILE, SAVE_FILE + ".kaputt")
        except OSError:
            pass
    except OSError:
        pass

def write_file():
    """Schreibt alle Slots. Mehrere Versuche (Virenscanner/Explorer sperren Dateien manchmal kurz)."""
    global save_ok
    save_data["settings"] = {"music_volume": music_volume, "sfx_volume": sfx_volume}
    if not SAVE_FILE:
        save_ok = False
        return False
    try:
        data = json.dumps(save_data, ensure_ascii=False, indent=1)
    except (TypeError, ValueError):
        save_ok = False
        return False
    tmp = SAVE_FILE + ".tmp"
    for _ in range(4):
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, SAVE_FILE)           # erst komplett schreiben, dann ersetzen
            save_ok = True
            return True
        except OSError:
            time.sleep(0.05)
    try:                                         # Notlösung: direkt in die Datei schreiben
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            f.write(data)
        save_ok = True
        return True
    except OSError:
        save_ok = False
        return False

def log_error(exc_type, exc, tb):
    """Fehler in einer Logdatei festhalten (bei --windowed gibt es sonst keine Konsole)."""
    try:
        folder = os.path.dirname(SAVE_FILE) if SAVE_FILE else tempfile.gettempdir()
        with open(os.path.join(folder, "card_cremental_error.log"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S") + "\n")
            f.write("".join(traceback.format_exception(exc_type, exc, tb)) + "\n")
    except Exception:
        pass

def snapshot():
    return {
        "money": INFINITE_MONEY if admin_infinite_money else money,
        "admin_infinite_money": admin_infinite_money,
        "skills": {sid: {"unlocked": d["unlocked"], "level": d.get("level", 0)} for sid, d in SKILLS.items()},
        "current": current,
        "tokens": rebirth_tokens,
        "history": [[c, e] for c, e in history],
        "undrawn": deck_unlocked_but_not_drawn,
        "pan": [tree_pan["x"], tree_pan["y"]],
        "saved": time.time(),
    }

def save_game():
    if current_slot is not None:
        save_data["slots"][current_slot] = snapshot()
    write_file()

REBIRTH_STEP = 110                # Abstand der Rebirth-Knoten in der Kette rechts vom Deck
rebirth_pending = False           # Rebirth gekauft, Reset läuft gleich unter dem Flash

def done_rebirth_count():
    """Anzahl der lila (abgeschlossenen) Rebirth-Knoten in der Kette."""
    return rebirth_tokens + (1 if rebirth_pending else 0)

def apply_rebirth_layout():
    """Rebirth-Kette rechts vom Deck: abgeschlossene Rebirths bleiben lila stehen, der nächste Rebirth-Knoten
    sitzt ein Feld rechts daneben (hängt am Deck). Baut außerdem die Animations-Tabellen der Kanten neu auf."""
    for sid, d in SKILLS.items():
        if sid != "unlock_deck" and "rebirth" in d["edges"]:
            d["edges"].remove("rebirth")
    if "rebirth" not in SKILLS["unlock_deck"]["edges"]:
        SKILLS["unlock_deck"]["edges"].append("rebirth")
    SKILLS["rebirth"]["ox"], SKILLS["rebirth"]["oy"] = REBIRTH_STEP * (rebirth_tokens + 1), 0
    keys = [(sid, t) for sid, d in SKILLS.items() for t in d["edges"]]
    for table in (color_anim, edge_anim):
        for key in list(table):
            if key not in keys:
                del table[key]
        for key in keys:
            table.setdefault(key, 0.0)

def sync_animations():
    apply_rebirth_layout()
    for key in color_anim:
        color_anim[key] = color_target(key)
    for key in edge_anim:
        edge_anim[key] = edge_target(key[0])

def reset_state():
    global money, current, deck, deck_unlocked_but_not_drawn, target_hovered_skill, tooltip_active_skill, draw_cd_left
    global rebirth_tokens, tree_mode, admin_infinite_money
    admin_infinite_money = False
    rebirth_tokens = 0
    tree_mode = "skills"
    money = 10
    draw_cd_left = 0.0
    current = None
    deck = []
    history.clear()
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

def reset_skill_tree_on_rebirth():
    """Setzt den gesamten Skill-Tree und das Kartendeck bei einem Rebirth zurück."""
    global money, current, deck, deck_unlocked_but_not_drawn, target_hovered_skill, tooltip_active_skill, draw_cd_left
    money = INFINITE_MONEY if admin_infinite_money else 10
    draw_cd_left = 0.0
    current = None
    deck = []
    history.clear()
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
    global money, current, deck_unlocked_but_not_drawn, rebirth_tokens, admin_infinite_money
    admin_infinite_money = bool(data.get("admin_infinite_money", False))
    money = INFINITE_MONEY if admin_infinite_money else int(data["money"])
    rebirth_tokens = max(0, int(data.get("tokens", 0)))
    for sid, saved in data.get("skills", {}).items():
        if sid in SKILLS:
            SKILLS[sid]["unlocked"] = bool(saved.get("unlocked", False))
            if SKILLS[sid].get("repeatable"):
                SKILLS[sid]["level"] = max(0, min(int(saved.get("level", 0)), SKILLS[sid].get("max_level", 999)))
    deck_unlocked_but_not_drawn = bool(data.get("undrawn", True))
    cur = data.get("current")
    current = (cur[0], tuple(cur[1])) if cur else None
    history.clear()
    for item in data.get("history", [])[:HIST_MAX]:
        try:
            c, e = item
            history.append(((c[0], tuple(c[1])), int(e)))
        except (TypeError, ValueError, IndexError):
            pass
    pan = data.get("pan", [0, 0])
    tree_pan["x"], tree_pan["y"] = float(pan[0]), float(pan[1])
    if is_skill_unlocked("unlock_deck"):
        new_deck()
        if current in deck:
            deck.remove(current)
    sync_animations()

def slot_info(i):
    data = save_data["slots"][i]
    if not data:
        return None
    try:
        is_inf = bool(data.get("admin_infinite_money", False)) or int(data["money"]) >= INFINITE_MONEY // 2
        geld_txt = "∞ €" if is_inf else fmt_money(int(data['money']))
        # nur Fähigkeiten zählen, die es im Spiel noch gibt
        n = sum(1 for sid, d in data.get("skills", {}).items()
                if sid in SKILLS and (d.get("unlocked") or d.get("level", 0) > 0))
        return f"{geld_txt}  ·  {n} skills"
    except (KeyError, ValueError, TypeError, AttributeError):
        return "corrupted save"

def open_slot(i):
    global current_slot, paused
    current_slot = i
    paused = False
    reset_state()
    data = save_data["slots"][i]
    if data:
        try:
            apply_snapshot(data)
        except (KeyError, ValueError, TypeError, IndexError, AttributeError):
            reset_state()
    save_game()
    set_screen("game")

def autosave():
    if screen == "game":
        save_game()
    root.after(5000, autosave)

def quit_app(event=None):
    run_mat_swap_mid()                         # laufenden Rebirth noch abschließen, bevor gespeichert wird
    close_code_dialog()
    close_settings_dialog()
    if screen == "game":
        save_game()
    else:
        write_file()
    stop_music()
    root.destroy()

def rename_font():
    return ("Arial", max(8, int(14 * layout["s"])), "bold")

def place_rename_entry():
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
    finish_rename(True)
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
    draw_menu_buttons()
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

HOME_MAT = (540, 430)

def set_screen(name):
    global screen, home_hover, confirm_delete, cursor_state
    close_code_dialog()
    close_settings_dialog()
    cursor_state = ""
    finish_rename(True)
    screen = name
    home_hover = None
    confirm_delete = None
    canvas.config(cursor="")
    canvas.delete("all")
    redraw_all()

def draw_menu():
    c = canvas
    w, h, s = layout["w"], layout["h"], layout["s"]
    c.delete("all")
    mx, my = w / 2, h / 2

    rnd, planks = build_wood()
    draw_wood(planks, "home")
    draw_mat(rnd, mx, my, "#a3212b", "#5e0f15", ["#ad2630", "#8f1b24", "#9c1f29"], "#e0646c", "home", size=HOME_MAT)

    top = my - HOME_MAT[1] / 2 * s
    if screen == "home":
        title, ty, size = "Card Cremental", 90, 40
        for i, (sym, col) in enumerate((("♥", CREAM), ("♦", CREAM), ("♠", "#3a0a10"), ("♣", "#3a0a10"))):
            draw_suit(c, sym, mx + (i - 1.5) * 52 * s, top + 150 * s, 36 * s, col, 0, "home")
    elif screen == "credits":
        title, ty, size = "Credits", 55, 28
    elif screen == "settings":
        title, ty, size = "Settings", 55, 28
    else:
        title, ty, size = "Select Save", 55, 28
    title_font = ("Georgia", max(10, int(size * s)), "bold")
    c.create_text(mx + 2.5 * s, top + ty * s + 3 * s, text=title, fill="#4a0c12", font=title_font, tags="home")
    c.create_text(mx, top + ty * s, text=title, fill=CREAM, font=title_font, tags="home")

    if screen == "credits":
        credits = (("MUSIC", "ZephirMusik", "downloaded from Pixabay"),
                   ("GAME", "TopasYT", ""),
                   ("ASSISTED BY", "Claude", "AI by Anthropic"))
        for i, (role, name, note) in enumerate(credits):
            yy = top + (112 + i * 82) * s
            c.create_text(mx, yy, text=role, fill="#f2c75a", font=font("Arial", 12, True), tags="home")
            c.create_text(mx + 1.5 * s, yy + 32 * s + 1.5 * s, text=name, fill="#4a0c12",
                          font=("Georgia", max(10, int(26 * s)), "bold"), tags="home")
            c.create_text(mx, yy + 32 * s, text=name, fill=CREAM,
                          font=("Georgia", max(10, int(26 * s)), "bold"), tags="home")
            if note:
                c.create_text(mx, yy + 58 * s, text=note, fill="#e0a0a5", font=font("Arial", 10, True), tags="home")

    if not SAVE_FILE or not save_ok:
        hint = "Warning: game cannot be saved (folder not writable)"
        hint_col = "#ff9a8a"
        c.create_text(mx + 1, h - 17 * s, text=hint, fill="#2e1a0c", font=font("Arial", 10, True), tags="home")
        c.create_text(mx, h - 18 * s, text=hint, fill=hint_col, font=font("Arial", 10, True), tags="home")
    draw_menu_buttons()
    place_rename_entry()

def draw_plate(x0, y0, x1, y1, hot):
    c, s = canvas, layout["s"]
    rounded(c, x0 + 4 * s, y0 + 5 * s, x1 + 4 * s, y1 + 5 * s, 14 * s, fill="#4a0c12", outline="", tags="hbtn")
    rounded(c, x0, y0, x1, y1, 14 * s, fill="#8a5a2b" if hot else "#6b3e1d", outline="#2e1a0c", width=max(2, int(3 * s)), tags="hbtn")
    rounded(c, x0 + 5 * s, y0 + 5 * s, x1 - 5 * s, y1 - 5 * s, 10 * s, fill="", outline="#c9a064", dash=(5, 5), tags="hbtn")

def menu_button(key, y, bw, bh, label, size=17, dx=0):
    """Knopf auf der Menü-Matte; dx = Versatz von der Mitte (unskaliert, z. B. für das 2x2-Raster)."""
    c, s = canvas, layout["s"]
    mx = layout["w"] / 2 + dx * s
    x0, y0, x1, y1 = mx - bw * s / 2, y - bh * s / 2, mx + bw * s / 2, y + bh * s / 2
    home_buttons[key] = (x0, y0, x1, y1)
    hot = home_hover == key
    draw_plate(x0, y0, x1, y1, hot)
    c.create_text(mx + 1.5 * s, y + 1.5 * s, text=label, fill="#2e1a0c", font=font("Arial", size, True), tags="hbtn")
    c.create_text(mx, y, text=label, fill="#f2c75a" if hot else CREAM, font=font("Arial", size, True), tags="hbtn")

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
        c.create_text(x0 + 20 * s + 1.2 * s, y - 10 * s + 1.2 * s, anchor="w", text=slot_name(i), fill="#2e1a0c", font=font("Arial", 15, True), tags="hbtn")
        c.create_text(x0 + 20 * s, y - 10 * s, anchor="w", text=slot_name(i), fill="#f2c75a" if hot else CREAM, font=font("Arial", 15, True), tags="hbtn")
    c.create_text(x0 + 20 * s, y + 12 * s, anchor="w", text=info if info else "Empty  –  start new game", fill="#f2c75a" if info else "#c9a064", font=font("Arial", 10, True), tags="hbtn")

    if info:
        confirm = confirm_delete == i
        dx1 = x1 - 14 * s
        dx0 = dx1 - (84 * s if confirm else 34 * s)
        dy0, dy1 = y - 17 * s, y + 17 * s
        dkey = f"del{i}"
        home_buttons[dkey] = (dx0, dy0, dx1, dy1)
        dhot = home_hover == dkey
        rounded(c, dx0, dy0, dx1, dy1, 8 * s, fill="#c0303a" if confirm else ("#6e1f26" if dhot else "#4a2a12"), outline="#2e1a0c", width=max(2, int(2 * s)), tags="hbtn")
        c.create_text((dx0 + dx1) / 2, (dy0 + dy1) / 2, text="Sure?" if confirm else "✕", fill=CREAM, font=font("Arial", 10 if confirm else 13, True), tags="hbtn")

def draw_menu_buttons():
    c = canvas
    w, h, s = layout["w"], layout["h"], layout["s"]
    top = h / 2 - HOME_MAT[1] / 2 * s
    c.delete("hbtn")
    home_buttons.clear()
    if screen == "home":
        # 2x2-Raster: Spielen | Settings / Credits | Beenden
        bw, bh, col = 220, 52, 120
        menu_button("play", top + 275 * s, bw, bh, "Play", dx=-col)
        menu_button("settings", top + 275 * s, bw, bh, "Settings", dx=col)
        menu_button("credits", top + 350 * s, bw, bh, "Credits", dx=-col)
        menu_button("quit", top + 350 * s, bw, bh, "Leave", dx=col)
    elif screen == "credits":
        menu_button("back", top + 392 * s, 180, 38, "Back", size=13)
    elif screen == "settings":
        mx = w / 2
        draw_volume_slider(c, "slider:music", "Music", music_volume, mx, top + 170 * s, 380 * s, "hbtn", home_buttons)
        draw_volume_slider(c, "slider:sfx", "Sound Effects", sfx_volume, mx, top + 260 * s, 380 * s, "hbtn", home_buttons)
        menu_button("back", top + 392 * s, 180, 38, "Back", size=13)
    else:
        for i in range(NUM_SLOTS):
            slot_button(i, top + (125 + 66 * i) * s)
        menu_button("back", top + 392 * s, 180, 38, "Back", size=13)

def home_button_at(x, y):
    for key in reversed(list(home_buttons)):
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
    if renaming is not None:
        finish_rename(True)
        return
    hit = home_button_at(event.x, event.y)
    if screen == "home":
        if hit == "play":
            set_screen("slots")
        elif hit == "settings":
            set_screen("settings")
        elif hit == "credits":
            set_screen("credits")
        elif hit == "quit":
            quit_app()
        return
    if screen == "credits":
        if hit == "back":
            set_screen("home")
        return
    if screen == "settings":
        if hit and hit.startswith("slider:"):
            start_slider_drag(hit, event.x)
        elif hit == "back":
            write_file()
            set_screen("home")
        return

    if hit and hit.startswith("del"):
        i = int(hit[3:])
        if confirm_delete == i:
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
    run_mat_swap_mid()                         # laufenden Rebirth noch abschließen, bevor gespeichert wird
    close_code_dialog()
    close_settings_dialog()
    if screen == "game":
        save_game()
    set_screen("home")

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
    global target_hovered_skill, hover_timer, tooltip_active_skill, mouse_pos, anim_job, swap_hover, cursor_state
    if screen != "game":
        home_motion(event)
        return
    over_swap = swap_hit(event.x, event.y) and not paused
    over_card = (not paused) and is_skill_unlocked("unlock_deck") and card_hit(event.x, event.y)
    over_pause_btn = paused and any(x0 <= event.x <= x1 and y0 <= event.y <= y1 for x0, y0, x1, y1 in pause_menu_buttons.values())
    if over_swap != swap_hover:
        swap_hover = over_swap
        draw_ui()
    want = "hand2" if (over_swap or over_card or over_pause_btn) else ""
    if want != cursor_state:                      # Hand-Zeiger nur über klickbaren Dingen
        cursor_state = want
        canvas.config(cursor=want)
    if paused:
        return
    mouse_pos["x"] = event.x
    mouse_pos["y"] = event.y

    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    mw, mh = MAT_W * s, MAT_H * s
    mx0, my0, mx1, my1 = bx - mw / 2, cy - mh / 2, bx + mw / 2, cy + mh / 2

    new_hovered = None
    if tree_mode == "skills" and mx0 <= event.x <= mx1 and my0 <= event.y <= my1:
        node_w = 22 * s
        px, py = tree_pan["x"] * s, tree_pan["y"] * s
        for sid, data in SKILLS.items():
            nx = bx + data["ox"] * s + px
            ny = cy + data["oy"] * s + py
            if node_hit(data, event.x, event.y, nx, ny, node_w):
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
            hover_timer = root.after(500, lambda: trigger_tooltip(target_hovered_skill))

        if not anim_job:
            anim_job = root.after(16, update_hover_animation)

def start_cooldown():
    global cooldown_active
    cooldown_active = True
    root.after(BUY_COOLDOWN_MS, stop_cooldown)

def stop_cooldown():
    global cooldown_active
    cooldown_active = False

def next_card(event=None):
    global busy, deck_unlocked_but_not_drawn, current, draw_cd_left, draw_cd_total
    if paused or busy or cooldown_active or draw_cd_left > 0 or not is_skill_unlocked("unlock_deck"):
        return

    busy = True
    play_card_sound()
    draw_cd_total = float(draw_cooldown_ms())
    draw_cd_left = draw_cd_total                # Zieh-Cooldown startet mit jeder Karte
    if deck_unlocked_but_not_drawn:
        deck_unlocked_but_not_drawn = False
        current = draw_from_deck()
        flip_from_back(0)
    else:
        flip(0, current)

def ease_out(t):
    return 1 - (1 - t) ** 3

def ease_in_out(t):
    return 3 * t * t - 2 * t * t * t

def draw_flip_scene(frame, old_card):
    """Ein Bild der Zieh-Animation:
    1. die oberste (alte) Karte wird nach links aus dem Bildschirm geschoben (erst langsam, dann schneller),
    2. währenddessen dreht sich die nächste Karte vom Stapel um und zeigt ihre Vorderseite."""
    c = canvas
    s, cx, cy = layout["s"], layout["cx"], layout["cy"]
    c.delete("card")
    reveal = FLIP_TURN_START + FLIP_FRAMES                      # ab hier liegt die neue Karte offen

    pile_layers(c, s, cx, cy)
    if frame < FLIP_TURN_START:
        draw_back_card(c, s, cx, cy, 1.0)                       # oberste Karte des Stapels (noch verdeckt)
    elif frame < reveal:
        draw_back_card(c, s, cx, cy, 1.0 - (frame - FLIP_TURN_START + 1) / FLIP_FRAMES)   # dreht sich weg ...
    else:
        sx = (frame - reveal + 1) / FLIP_FRAMES
        draw_face_card(c, s, current, cx, cy, sx, blank=sx < 1.0)                          # ... und zeigt die neue Karte

    if old_card is not None and frame < FLIP_OUT_FRAMES:
        dist = cx + CARD_W * s / 2 + 12 * s                     # so weit, bis die Karte komplett links aus dem Fenster ist
        t = (frame + 1) / FLIP_OUT_FRAMES
        draw_face_card(c, s, old_card, cx - dist * t * t, cy)   # liegt oben, beschleunigt beim Wegschieben

def flip_from_back(frame):
    """Allererste Karte: das verdeckte Deck dreht sich um."""
    global busy
    if frame == FLIP_FRAMES:
        draw_ui()
    if frame >= 2 * FLIP_FRAMES:
        draw_card(current)
        busy = False
        return
    c = canvas
    s, cx, cy = layout["s"], layout["cx"], layout["cy"]
    c.delete("card")
    pile_layers(c, s, cx, cy)
    if frame < FLIP_FRAMES:
        draw_back_card(c, s, cx, cy, 1.0 - (frame + 1) / FLIP_FRAMES)
    else:
        sx = (frame + 1 - FLIP_FRAMES) / FLIP_FRAMES
        draw_face_card(c, s, current, cx, cy, sx, blank=sx < 1.0)
    root.after(DELAY, flip_from_back, frame + 1)

def flip(frame, old_card):
    global busy, current
    reveal = FLIP_TURN_START + FLIP_FRAMES
    if frame == reveal:
        current = draw_from_deck()
        draw_ui()
    if frame >= max(reveal + FLIP_FRAMES, FLIP_OUT_FRAMES):
        draw_card(current)
        busy = False
        return
    draw_flip_scene(frame, old_card)
    root.after(DELAY, flip, frame + 1, old_card)

def over_blue_mat(x, y):
    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    return abs(x - bx) <= MAT_W * s / 2 and abs(y - cy) <= MAT_H * s / 2

def on_right_press(event):
    if screen == "slots":
        start_rename(event)
        return
    if screen != "game" or paused or tree_mode != "skills":
        return
    inside = over_blue_mat(event.x, event.y)
    drag_start.update(x=event.x, y=event.y, armed=inside, tracking=inside)   # nur auf der blauen Matte starten

def on_right_drag(event):
    """Verschiebt den Skill-Tree nur, solange der Mauszeiger über der blauen Matte ist."""
    if screen != "game" or paused or tree_mode != "skills" or not drag_start["armed"]:
        return
    if not over_blue_mat(event.x, event.y):
        drag_start["tracking"] = False             # Zeiger hat die Matte verlassen: nicht mehr mitziehen
        return
    if drag_start["tracking"]:
        s = layout["s"]
        tree_pan["x"] += (event.x - drag_start["x"]) / s
        tree_pan["y"] += (event.y - drag_start["y"]) / s
        draw_skill_tree()
    drag_start.update(x=event.x, y=event.y, tracking=True)   # bei Rückkehr auf die Matte ohne Sprung weitermachen

def on_right_release(event):
    drag_start.update(armed=False, tracking=False)

def handle_click(event):
    global money, current, deck_unlocked_but_not_drawn, rebirth_tokens, rebirth_pending
    if screen != "game":
        home_click(event)
        return
    if paused:
        for btn_name, (x0, y0, x1, y1) in list(pause_menu_buttons.items()):
            if x0 <= event.x <= x1 and y0 <= event.y <= y1:
                if btn_name.startswith("slider:"):
                    start_slider_drag(btn_name, event.x)
                elif btn_name == "resume":
                    toggle_pause()
                elif btn_name == "code":
                    open_code_dialog()
                elif btn_name == "settings":
                    open_settings_dialog()
                elif btn_name == "home":
                    go_home()
                elif btn_name == "submit":
                    submit_code()
                elif btn_name == "back":
                    if pause_panel in ("code", "money"):
                        close_code_dialog()
                    else:
                        close_settings_dialog()
                break
        return

    if swap_hit(event.x, event.y):
        toggle_tree()
        return

    if cooldown_active:
        return

    s, bx, cy = layout["s"], layout["bx"], layout["cy"]
    mw, mh = MAT_W * s, MAT_H * s
    mx0, my0, mx1, my1 = bx - mw / 2, cy - mh / 2, bx + mw / 2, cy + mh / 2

    if tree_mode == "rebirth" and mx0 <= event.x <= mx1 and my0 <= event.y <= my1:
        return                                   # im Rebirth-Tree gibt es (noch) nichts anzuklicken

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
            if node_hit(data, event.x, event.y, nx, ny, node_w):
                reachable = is_skill_reachable(sid)
                current_cost = get_skill_cost(data)

                if sid == "rebirth" and mat_swap_anim["active"]:
                    return                       # Rebirth läuft gerade schon (kein Doppelklick)
                if reachable and money >= current_cost:
                    play_unlock_sound()
                    if sid == "rebirth":
                        rebirth_pending = True       # Knoten wird sofort lila, der nächste rückt unter dem Flash nach
                        start_rebirth_flash()
                        return

                    if admin_infinite_money:
                        money = INFINITE_MONEY
                    else:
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

                    redraw_all()
                    kick_anim()
                    save_game()
                return
        return

    if card_hit(event.x, event.y) and is_skill_unlocked("unlock_deck"):
        next_card()                              # nur ein Klick auf die Karte selbst dreht sie

def draw_cooldown_bar():
    """Balken unter der Karte: füllt sich, bis die nächste Karte gezogen werden kann."""
    c = canvas
    c.delete("cdbar")
    if screen != "game" or draw_cd_left <= 0 or not is_skill_unlocked("unlock_deck"):
        return
    s, cx, cy = layout["s"], layout["cx"], layout["cy"]
    bw, bh = CARD_W * s * 0.8, 14 * s
    x0, x1 = cx - bw / 2, cx + bw / 2
    y0 = cy + CARD_H * s / 2 + 28 * s
    y1 = y0 + bh
    frac = max(0.0, min(1.0, 1.0 - draw_cd_left / max(1.0, draw_cd_total)))

    rounded(c, x0, y0, x1, y1, bh / 2, fill="#124a24", outline="#0b2e16", width=max(1, int(2 * s)), tags="cdbar")
    inner = 2 * s
    fx = x0 + inner + (bw - 2 * inner) * frac
    if fx - (x0 + inner) > 1:
        rounded(c, x0 + inner, y0 + inner, max(fx, x0 + inner + bh - 2 * inner), y1 - inner,
                (bh - 2 * inner) / 2, fill="#f2c75a", outline="", tags="cdbar")
    label = f"Next card in {draw_cd_left / 1000:.1f} s"
    c.create_text((x0 + x1) / 2 + 1, y1 + 11 * s + 1, text=label, fill="#0b2e16", font=font("Arial", 9, True), tags="cdbar")
    c.create_text((x0 + x1) / 2, y1 + 11 * s, text=label, fill=CREAM, font=font("Arial", 9, True), tags="cdbar")

def cooldown_tick():
    """Zieht die echt vergangene Zeit vom Zieh-Cooldown ab (nicht in der Pause und nicht im Menü)."""
    global draw_cd_left, cd_last_tick
    now = time.monotonic()
    dt_ms = (now - cd_last_tick) * 1000.0
    cd_last_tick = now
    if screen == "game" and not paused and draw_cd_left > 0:
        draw_cd_left = max(0.0, draw_cd_left - min(dt_ms, 250.0))
        draw_cooldown_bar()
    root.after(CD_TICK_MS, cooldown_tick)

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

def on_escape(event=None):
    """Esc im Spiel: Pause öffnen/schließen (aus Settings/Code zurück zum Pausenmenü). Sonst: Vollbild beenden."""
    if screen != "game":
        end_fullscreen()
        return
    if paused and pause_panel in ("code", "money"):
        close_code_dialog()
    elif paused and pause_panel == "settings":
        close_settings_dialog()
    else:
        toggle_pause()

canvas.bind("<Configure>", on_resize)
canvas.bind("<Button-1>", handle_click)
canvas.bind("<Button-3>", on_right_press)
canvas.bind("<B3-Motion>", on_right_drag)
canvas.bind("<ButtonRelease-3>", on_right_release)
canvas.bind("<Motion>", on_mouse_move)
canvas.bind("<B1-Motion>", on_left_drag)
canvas.bind("<ButtonRelease-1>", on_left_release)

root.bind("<F11>", toggle_fullscreen)
root.bind("<Escape>", on_escape)

root.report_callback_exception = log_error
load_file()
root.protocol("WM_DELETE_WINDOW", quit_app)
root.attributes("-fullscreen", True)
redraw_all()
start_music()
open_flash_sound()
root.after(5000, autosave)
root.after(250, live_ui_update)
root.after(CD_TICK_MS, cooldown_tick)
root.mainloop()
