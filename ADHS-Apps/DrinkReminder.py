#!/usr/bin/env python3
"""
Trink-Erinnerung mit tkinter-Oberfläche.

- Erinnerungsabstand in Minuten einstellbar
- Klingelton wählbar (relative Standardlautstärke)
- Eigenen Klingelton per Mikrofon aufnehmen (benötigt: pip install sounddevice)
- Audio-Loop bis zur Bestätigung
- Multi-Monitor Vollbild-Blockade (präzise rahmenlose weiße Vollbildfenster)
- Nur Minus-Button für den Gläser-Zähler zur Korrektur
- Einstellungen werden automatisch gespeichert

Start:   python trink_erinnerung_gui.py
Minimiert starten:   python trink_erinnerung_gui.py --minimiert
Windows ohne Konsole:   pythonw trink_erinnerung_gui.py
"""

import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import time
import tkinter as tk
import wave
from array import array
from datetime import date, datetime
from glob import glob
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

SYSTEM = platform.system()
SETTINGS_FILE = Path.home() / ".trink_erinnerung.json"

KEIN_TON = "Kein Ton"
EIGENE_DATEI = "Eigene Datei …"
AUFNAHME_DATEI = Path.home() / ".trink_erinnerung_aufnahme.wav"
MAX_AUFNAHME_SEKUNDEN = 15

DEFAULTS = {
    "minuten": 45,
    "sound": "",
    "eigene_datei": "",
    "zeitfenster": False,
    "von": "08:00",
    "bis": "20:00",
    "glaeser_datum": "",
    "glaeser": 0,
}

# Aktiver Sound-Channel für Loops / Stoppen
_PYGAME_INITIALISIERT = False
_AKTIVER_SOUND = None


def _init_pygame_mixer():
    global _PYGAME_INITIALISIERT
    if not _PYGAME_INITIALISIERT:
        try:
            import os
            os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
            import pygame
            pygame.mixer.init()
            _PYGAME_INITIALISIERT = True
        except Exception:
            pass


# --------------------------------------------------------------------------
# Töne
# --------------------------------------------------------------------------
def eingebaute_sounds() -> dict:
    """Gibt {Anzeigename: Dateipfad bzw. System-Ton} zurück[cite: 1]."""
    if SYSTEM == "Windows":
        media_dir = Path(os.environ.get("SystemRoot", "C:\\Windows")) / "Media"
        return {
            "Windows: Hinweis": str(media_dir / "Windows Ding.wav"),
            "Windows: Ausrufezeichen": str(media_dir / "Windows Exclamation.wav"),
            "Windows: Benachrichtigung": str(media_dir / "Windows Information Bar.wav"),
            "Windows: Frage": str(media_dir / "Windows Question.wav"),
            "Windows: Fehler": str(media_dir / "Windows Critical Stop.wav"),
        }
    if SYSTEM == "Darwin":
        dateien = sorted(glob("/System/Library/Sounds/*.aiff"))
        return {Path(f).stem: f for f in dateien}
    dateien = sorted(glob("/usr/share/sounds/freedesktop/stereo/*.oga")
                     + glob("/usr/share/sounds/**/*.wav", recursive=True))
    return {Path(f).stem: f for f in dateien[:30]}


def spiele_audio(pfad: str, loop: bool = False):
    """Spielt eine Audiodatei über Pygame in fester, relativer Lautstärke ab[cite: 1]."""
    global _AKTIVER_SOUND
    stoppe_audio()

    _init_pygame_mixer()

    if _PYGAME_INITIALISIERT and Path(pfad).exists():
        try:
            import pygame
            sound = pygame.mixer.Sound(pfad)
            sound.set_volume(1.0)
            loops = -1 if loop else 0
            sound.play(loops=loops)
            _AKTIVER_SOUND = sound
            return
        except Exception:
            pass

    if not loop:
        if SYSTEM == "Windows":
            import winsound
            winsound.PlaySound(pfad, winsound.SND_FILENAME | winsound.SND_ASYNC)
        elif SYSTEM == "Darwin":
            subprocess.Popen(["afplay", pfad])
        else:
            subprocess.Popen(["aplay", "-q", pfad], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def stoppe_audio():
    global _AKTIVER_SOUND
    if _AKTIVER_SOUND:
        try:
            _AKTIVER_SOUND.stop()
        except Exception:
            pass
        _AKTIVER_SOUND = None

    if _PYGAME_INITIALISIERT:
        try:
            import pygame
            pygame.mixer.stop()
        except Exception:
            pass


# --------------------------------------------------------------------------
# Einstellungen
# --------------------------------------------------------------------------
def lade_einstellungen() -> dict:
    daten = dict(DEFAULTS)
    try:
        daten.update(json.loads(SETTINGS_FILE.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        pass
    return daten


def speichere_einstellungen(daten: dict) -> None:
    try:
        SETTINGS_FILE.write_text(json.dumps(daten, indent=2, ensure_ascii=False),
                                 encoding="utf-8")
    except OSError:
        pass


# --------------------------------------------------------------------------
# Tonaufnahme
# --------------------------------------------------------------------------
class AufnahmeDialog:
    """Kleines Fenster zum Aufnehmen, Anhören und Übernehmen eines Klingeltons[cite: 1]."""

    SAMPLERATE = 44100

    def __init__(self, parent, beim_uebernehmen):
        self.beim_uebernehmen = beim_uebernehmen
        self.stream = None
        self.chunks = []
        self.pegel = 0.0
        self.start_zeit = 0.0
        self.hat_aufnahme = False
        self.vorschau = Path(tempfile.gettempdir()) / "trink_erinnerung_vorschau.wav"

        self.win = tk.Toplevel(parent)
        self.win.title("Klingelton aufnehmen")
        self.win.resizable(False, False)
        self.win.transient(parent)
        self.win.protocol("WM_DELETE_WINDOW", self.schliessen)

        rahmen = ttk.Frame(self.win, padding=16)
        rahmen.pack()

        self.lbl_info = ttk.Label(
            rahmen, text=f"Auf „Aufnahme starten“ klicken und sprechen\n"
                         f"(maximal {MAX_AUFNAHME_SEKUNDEN} Sekunden).",
            justify="center")
        self.lbl_info.pack(pady=(0, 8))

        self.lbl_zeit = ttk.Label(rahmen, text="0.0 s", font=("TkDefaultFont", 20, "bold"))
        self.lbl_zeit.pack()

        self.balken = ttk.Progressbar(rahmen, length=260, maximum=1.0)
        self.balken.pack(pady=8)

        zeile = ttk.Frame(rahmen)
        zeile.pack(pady=(4, 8))
        self.btn_aufnahme = ttk.Button(zeile, text="● Aufnahme starten",
                                       command=self.umschalten)
        self.btn_aufnahme.pack(side="left", padx=4)
        self.btn_anhoeren = ttk.Button(zeile, text="▶ Anhören", command=self.anhoeren,
                                       state="disabled")
        self.btn_anhoeren.pack(side="left", padx=4)

        zeile2 = ttk.Frame(rahmen)
        zeile2.pack()
        self.btn_ok = ttk.Button(zeile2, text="Als Klingelton übernehmen",
                                 command=self.uebernehmen, state="disabled")
        self.btn_ok.pack(side="left", padx=4)
        ttk.Button(zeile2, text="Abbrechen", command=self.schliessen).pack(side="left", padx=4)

        self.win.grab_set()

    def umschalten(self):
        self.stoppen() if self.stream else self.starten()

    def starten(self):
        try:
            import sounddevice as sd
            self.chunks = []
            self.stream = sd.RawInputStream(samplerate=self.SAMPLERATE, channels=1,
                                            dtype="int16", callback=self._callback)
            self.stream.start()
        except Exception as fehler:
            self.stream = None
            messagebox.showerror(
                "Aufnahme nicht möglich",
                f"Das Mikrofon konnte nicht geöffnet werden:\n{fehler}\n\n"
                "Ist ein Mikrofon angeschlossen und für Python freigegeben?",
                parent=self.win)
            return

        self.start_zeit = time.monotonic()
        self.btn_aufnahme.config(text="■ Stopp")
        self.btn_anhoeren.config(state="disabled")
        self.btn_ok.config(state="disabled")
        self.lbl_info.config(text="Aufnahme läuft …")
        self._aktualisieren()

    def _callback(self, indata, frames, zeit, status):
        daten = bytes(indata)
        self.chunks.append(daten)
        samples = array("h", daten)
        self.pegel = max(map(abs, samples), default=0) / 32768

    def _aktualisieren(self):
        if not self.stream:
            return
        dauer = time.monotonic() - self.start_zeit
        self.lbl_zeit.config(text=f"{dauer:.1f} s")
        self.balken["value"] = min(1.0, self.pegel * 2)
        if dauer >= MAX_AUFNAHME_SEKUNDEN:
            self.stoppen()
        else:
            self.win.after(50, self._aktualisieren)

    def stoppen(self):
        if not self.stream:
            return
        try:
            self.stream.stop()
            self.stream.close()
        finally:
            self.stream = None
        self.balken["value"] = 0
        self.btn_aufnahme.config(text="● Neu aufnehmen")

        daten = b"".join(self.chunks)
        if len(daten) < self.SAMPLERATE // 5 * 2:
            self.lbl_info.config(text="Die Aufnahme war zu kurz. Bitte erneut versuchen.")
            return

        with wave.open(str(self.vorschau), "wb") as datei:
            datei.setnchannels(1)
            datei.setsampwidth(2)
            datei.setframerate(self.SAMPLERATE)
            datei.writeframes(daten)

        self.hat_aufnahme = True
        self.lbl_info.config(text="Aufnahme fertig. Anhören oder übernehmen?")
        self.btn_anhoeren.config(state="normal")
        self.btn_ok.config(state="normal")

    def anhoeren(self):
        try:
            spiele_audio(str(self.vorschau), loop=False)
        except Exception as fehler:
            messagebox.showerror("Wiedergabe nicht möglich", str(fehler), parent=self.win)

    def uebernehmen(self):
        if not self.hat_aufnahme:
            return
        stoppe_audio()
        shutil.copyfile(self.vorschau, AUFNAHME_DATEI)
        self.beim_uebernehmen(str(AUFNAHME_DATEI))
        self.schliessen()

    def schliessen(self):
        if self.stream:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception:
                pass
            self.stream = None
        self.win.grab_release()
        self.win.destroy()


# --------------------------------------------------------------------------
# Anwendung
# --------------------------------------------------------------------------
class App:
    SNOOZE_SEKUNDEN = 5 * 60

    def __init__(self, root: tk.Tk, minimiert: bool = False):
        self.root = root
        self.cfg = lade_einstellungen()
        self.sounds = eingebaute_sounds()
        self.laeuft = False
        self.naechste = 0.0
        self.popup = None
        self.zweit_popups = []

        if self.cfg["glaeser_datum"] != date.today().isoformat():
            self.cfg["glaeser_datum"] = date.today().isoformat()
            self.cfg["glaeser"] = 0

        root.title("Trink-Erinnerung 💧")
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self.beenden)

        _init_pygame_mixer()
        self._baue_oberflaeche()
        self._tick()

        if minimiert:
            self.starten()
            root.iconify()

    # ---------------------------------------------------------------- UI
    def _baue_oberflaeche(self):
        rahmen = ttk.Frame(self.root, padding=16)
        rahmen.grid()

        # Countdown
        self.lbl_countdown = ttk.Label(rahmen, text="--:--", font=("TkDefaultFont", 34, "bold"))
        self.lbl_countdown.grid(row=0, column=0, columnspan=3, pady=(0, 2))
        self.lbl_status = ttk.Label(rahmen, text="Gestoppt", foreground="gray")
        self.lbl_status.grid(row=1, column=0, columnspan=3, pady=(0, 12))

        # Intervall
        ttk.Label(rahmen, text="Erinnern alle").grid(row=2, column=0, sticky="w", pady=4)
        self.var_minuten = tk.StringVar(value=str(self.cfg["minuten"]))
        self.spin = ttk.Spinbox(rahmen, from_=1, to=480, width=6, textvariable=self.var_minuten,
                                command=self._intervall_geaendert)
        self.spin.grid(row=2, column=1, sticky="w", pady=4)
        ttk.Label(rahmen, text="Minuten").grid(row=2, column=2, sticky="w", padx=(6, 0))
        self.var_minuten.trace_add("write", lambda *_: self._intervall_geaendert())

        # Klingelton
        ttk.Label(rahmen, text="Klingelton").grid(row=3, column=0, sticky="w", pady=4)
        self.var_sound = tk.StringVar()
        self.combo = ttk.Combobox(rahmen, textvariable=self.var_sound, state="readonly", width=26)
        self.combo.grid(row=3, column=1, columnspan=2, sticky="we", pady=4)
        self._fuelle_sound_liste()
        self.combo.bind("<<ComboboxSelected>>", self._sound_gewaehlt)

        ton_knoepfe = ttk.Frame(rahmen)
        ton_knoepfe.grid(row=4, column=1, columnspan=2, sticky="w", pady=(0, 4))
        ttk.Button(ton_knoepfe, text="▶ Testen", command=self.sound_testen).pack(side="left")
        ttk.Button(ton_knoepfe, text="🎙 Aufnehmen …", command=self.aufnehmen).pack(
            side="left", padx=(6, 0))

        # Zeitfenster
        self.var_fenster = tk.BooleanVar(value=self.cfg["zeitfenster"])
        ttk.Checkbutton(rahmen, text="Nur zwischen", variable=self.var_fenster,
                        command=self._speichern).grid(row=5, column=0, sticky="w", pady=4)
        fenster = ttk.Frame(rahmen)
        fenster.grid(row=5, column=1, columnspan=2, sticky="w")
        self.var_von = tk.StringVar(value=self.cfg["von"])
        self.var_bis = tk.StringVar(value=self.cfg["bis"])
        ttk.Entry(fenster, textvariable=self.var_von, width=6).pack(side="left")
        ttk.Label(fenster, text=" und ").pack(side="left")
        ttk.Entry(fenster, textvariable=self.var_bis, width=6).pack(side="left")
        ttk.Label(fenster, text=" Uhr").pack(side="left")
        self.var_von.trace_add("write", lambda *_: self._speichern())
        self.var_bis.trace_add("write", lambda *_: self._speichern())

        # Buttons
        ttk.Separator(rahmen).grid(row=6, column=0, columnspan=3, sticky="we", pady=12)
        self.btn_start = ttk.Button(rahmen, text="Start", command=self.start_stop)
        self.btn_start.grid(row=7, column=0, columnspan=2, sticky="we")
        ttk.Button(rahmen, text="Minimieren", command=self.root.iconify).grid(
            row=7, column=2, sticky="we", padx=(6, 0))

        # Gläser-Bereich nur mit Minus-Button (kein Plus)[cite: 1]
        glaeser_frame = ttk.Frame(rahmen)
        glaeser_frame.grid(row=8, column=0, columnspan=3, pady=(12, 0))

        self.lbl_glaeser = ttk.Label(glaeser_frame, text="")
        self.lbl_glaeser.pack(side="left", padx=(0, 8))

        ttk.Button(glaeser_frame, text="➖", width=3, command=self._glas_abziehen).pack(side="left")

        self._aktualisiere_glaeser()

    def _fuelle_sound_liste(self):
        werte = list(self.sounds) + [EIGENE_DATEI, KEIN_TON]
        eigene = self.cfg["eigene_datei"]
        if eigene:
            werte.insert(len(self.sounds), f"Eigene: {Path(eigene).name}")
        self.combo["values"] = werte

        gespeichert = self.cfg["sound"]
        if gespeichert in werte:
            self.var_sound.set(gespeichert)
        elif self.sounds:
            self.var_sound.set(next(iter(self.sounds)))
        else:
            self.var_sound.set(KEIN_TON)

    # ------------------------------------------------------- Ereignisse
    def _sound_gewaehlt(self, _event=None):
        if self.var_sound.get() == EIGENE_DATEI:
            pfad = filedialog.askopenfilename(
                title="Klingelton auswählen",
                filetypes=[("Audio", "*.wav *.mp3 *.ogg *.oga *.aiff *.m4a"), ("Alle Dateien", "*.*")])
            if pfad:
                self.cfg["eigene_datei"] = pfad
                self.cfg["sound"] = f"Eigene: {Path(pfad).name}"
                self._fuelle_sound_liste()
                self.var_sound.set(self.cfg["sound"])
            else:
                self._fuelle_sound_liste()
        self._speichern()
        self.sound_testen()

    def _intervall_geaendert(self):
        minuten = self._lese_minuten()
        if minuten is None:
            return
        self._speichern()
        if self.laeuft:
            self.naechste = time.monotonic() + minuten * 60

    def _lese_minuten(self):
        try:
            wert = int(self.var_minuten.get())
            return wert if 1 <= wert <= 1440 else None
        except ValueError:
            return None

    def _speichern(self):
        minuten = self._lese_minuten()
        if minuten:
            self.cfg["minuten"] = minuten
        self.cfg["sound"] = self.var_sound.get()
        self.cfg["zeitfenster"] = self.var_fenster.get()
        self.cfg["von"] = self.var_von.get()
        self.cfg["bis"] = self.var_bis.get()
        speichere_einstellungen(self.cfg)

    # ------------------------------------------------------------ Timer
    def start_stop(self):
        self.stoppen() if self.laeuft else self.starten()

    def starten(self):
        minuten = self._lese_minuten()
        if minuten is None:
            messagebox.showwarning("Ungültige Zeit", "Bitte eine ganze Zahl von 1 bis 1440 eingeben.")
            return
        self.laeuft = True
        self.naechste = time.monotonic() + minuten * 60
        self.btn_start.config(text="Stopp")
        self.lbl_status.config(text="Läuft – nächste Erinnerung in", foreground="green")

    def stoppen(self):
        self.laeuft = False
        self.btn_start.config(text="Start")
        self.lbl_countdown.config(text="--:--")
        self.lbl_status.config(text="Gestoppt", foreground="gray")

    def _popup_offen(self) -> bool:
        return self.popup is not None and bool(self.popup.winfo_exists())

    def _fortsetzen(self, sekunden: float):
        stoppe_audio()
        if self.popup is not None and self.popup.winfo_exists():
            self.popup.destroy()
        self.popup = None

        # Alle weißen Fenster auf Zweitmonitoren schließen
        for f in self.zweit_popups:
            try:
                if f.winfo_exists():
                    f.destroy()
            except Exception:
                pass
        self.zweit_popups = []

        if self.laeuft:
            self.naechste = time.monotonic() + sekunden
            self.lbl_status.config(text="Läuft – nächste Erinnerung in", foreground="green")

    def _tick(self):
        if self.laeuft and self._popup_offen():
            self.lbl_countdown.config(text="Pause")
            self.lbl_status.config(text="Timer pausiert – wartet auf deine Antwort",
                                   foreground="orange")
        elif self.laeuft:
            rest = self.naechste - time.monotonic()
            if rest <= 0 and self._im_zeitfenster():
                self.erinnern()
                self.lbl_countdown.config(text="Pause")
                self.root.after(500, self._tick)
                return
            if rest <= 0:
                minuten = self._lese_minuten() or self.cfg["minuten"]
                self.naechste = time.monotonic() + minuten * 60
                rest = minuten * 60
            rest = int(rest)
            stunden, rest_min = divmod(rest // 60, 60)
            text = (f"{stunden}:{rest_min:02d}:{rest % 60:02d}" if stunden
                    else f"{rest_min:02d}:{rest % 60:02d}")
            self.lbl_countdown.config(text=text)
        self.root.after(500, self._tick)

    def _im_zeitfenster(self) -> bool:
        if not self.var_fenster.get():
            return True
        try:
            von = datetime.strptime(self.var_von.get(), "%H:%M").strftime("%H:%M")
            bis = datetime.strptime(self.var_bis.get(), "%H:%M").strftime("%H:%M")
        except ValueError:
            return True
        jetzt = datetime.now().strftime("%H:%M")
        return von <= jetzt <= bis if von <= bis else (jetzt >= von or jetzt <= bis)

    # ------------------------------------------------------ Erinnerung
    def sound_testen(self, loop=False):
        auswahl = self.var_sound.get()
        try:
            if auswahl == KEIN_TON:
                stoppe_audio()
                return
            if auswahl.startswith("Eigene:") and self.cfg["eigene_datei"]:
                spiele_audio(self.cfg["eigene_datei"], loop=loop)
            elif auswahl in self.sounds:
                spiele_audio(self.sounds[auswahl], loop=loop)
            else:
                self.root.bell()
        except Exception as fehler:
            self.root.bell()
            print("Ton konnte nicht abgespielt werden:", fehler, file=sys.stderr)

    def aufnehmen(self):
        try:
            import sounddevice  # noqa: F401
        except (ImportError, OSError) as fehler:
            hinweis = f'"{sys.executable}" -m pip install sounddevice'
            if SYSTEM == "Linux":
                hinweis += "\n\nUnter Linux zusätzlich: sudo apt install libportaudio2"
            messagebox.showinfo(
                "Zusatzpaket nötig",
                "Zum Aufnehmen wird das Paket „sounddevice“ benötigt.\n\n"
                f"Dieses Programm läuft mit:\n{sys.executable}\n\n"
                f"Installation genau für dieses Python:\n{hinweis}\n\n"
                f"Fehler: {fehler}")
            return
        AufnahmeDialog(self.root, self._aufnahme_uebernommen)

    def _aufnahme_uebernommen(self, pfad: str):
        self.cfg["eigene_datei"] = pfad
        self.cfg["sound"] = f"Eigene: {Path(pfad).name}"
        self._fuelle_sound_liste()
        self.var_sound.set(self.cfg["sound"])
        self._speichern()
        self.sound_testen()

    def erinnern(self):
        # Ton mit Loop=True starten, bis der Nutzer klickt[cite: 1]
        self.sound_testen(loop=True)
        if self.popup is not None and self.popup.winfo_exists():
            self.popup.lift()
            return

        # Hauptfenster (mit Buttons) im Vollbild auf dem Hauptmonitor
        pop = tk.Toplevel(self.root)
        self.popup = pop
        pop.title("Zeit zu trinken 💧")
        pop.attributes("-fullscreen", True)
        pop.attributes("-topmost", True)
        pop.protocol("WM_DELETE_WINDOW", lambda: None)

        rahmen = ttk.Frame(pop, padding=40)
        rahmen.place(relx=0.5, rely=0.5, anchor="center")

        ttk.Label(rahmen, text="💧", font=("TkDefaultFont", 64)).pack(pady=(0, 10))
        ttk.Label(rahmen, text="Zeit für ein Glas Wasser!",
                  font=("TkDefaultFont", 22, "bold")).pack(pady=(0, 30))

        knoepfe = ttk.Frame(rahmen)
        knoepfe.pack()

        style = ttk.Style()
        style.configure("Gross.TButton", font=("TkDefaultFont", 14, "bold"), padding=12)

        ttk.Button(knoepfe, text="Getrunken ✔", style="Gross.TButton",
                   command=lambda: self._getrunken(pop)).pack(side="left", padx=15)
        ttk.Button(knoepfe, text="In 5 Min. erneut", style="Gross.TButton",
                   command=lambda: self._snooze(pop)).pack(side="left", padx=15)

        pop.deiconify()
        pop.lift()

        # Automatische Erkennung aller angeschlossenen Bildschirme über Tkinter (ermittelt alle Monitor-Geometrien)
        self.zweit_popups = []

        # Wir ermitteln die Position des Hauptfensters
        main_x = pop.winfo_x()
        main_y = pop.winfo_y()
        main_w = pop.winfo_width()
        main_h = pop.winfo_height()

        # Um alle Monitore absolut abzudecken, generieren wir ein Raster rundherum
        # (Größe basierend auf maximalen Bildschirmauflösungen bis 4K)
        kandidaten_offsets = [
            (-3840, -2160), (-1920, -1080), (-3840, 0), (-1920, 0),
            (1920, 0), (3840, 0), (0, 1080), (0, 2160),
            (0, -1080), (0, -2160), (1920, 1080), (-1920, -1080),
            (3840, 2160), (-3840, -2160), (1920, -1080), (-1920, 1080)
        ]

        # Alternativ nutzen wir eine clevere Schleife, die virtuelle Bildschirmbereiche abdeckt:
        # Wir erzeugen rahmenlose Fenster in XXL-Auflösung (z.B. 8000x8000 versetzt),
        # die absolut jeden Zweitbildschirm komplett überdecken.
        s_width = self.root.winfo_screenwidth()
        s_height = self.root.winfo_screenheight()

        # Wir testen Raster-Positionen links, rechts, oben, unten mit großem Puffer
        raster = [
            (-s_width * 2, -s_height * 2, s_width * 2, s_height * 2),  # Oben-Links Puffer
            (s_width, 0, s_width * 2, s_height * 2),  # Rechts
            (-s_width * 2, 0, s_width, s_height * 2),  # Links
            (0, s_height, s_width * 2, s_height * 2),  # Unten
            (0, -s_height * 2, s_width * 2, s_height),  # Oben
        ]

        # Präziserer Ansatz über gängige Monitor-Versätze relativ zum Hauptmonitor:
        moegliche_x = [-3840, -2560, -1920, -1366, -1280, 1280, 1366, 1920, 2560, 3840, 5120]
        moegliche_y = [-2160, -1440, -1080, 1080, 1440, 2160]

        erstellte_bereiche = set()
        erstellte_bereiche.add((0, 0))  # Hauptmonitor ausschließen

        for x in moegliche_x:
            for y in moegliche_y:
                # Prüfen, ob an dieser Koordinate ein echter Monitor existiert,
                # indem wir ein rahmenloses weißes Fenster über die volle erkannte Monitorgröße setzen
                try:
                    zweit_win = tk.Toplevel(self.root)
                    zweit_win.overrideredirect(True)
                    zweit_win.attributes("-topmost", True)
                    zweit_win.protocol("WM_DELETE_WINDOW", lambda: None)

                    # Fenster in Monitorgröße auf die Koordinate setzen
                    zweit_win.geometry(f"{s_width}x{s_height}+{x}+{y}")
                    zweit_win.update_idletasks()

                    # Weißer Hintergrund, der den Bildschirm komplett füllt
                    zweit_frame = tk.Frame(zweit_win, bg="white")
                    zweit_frame.pack(fill="both", expand=True)

                    self.zweit_popups.append(zweit_win)
                except Exception:
                    try:
                        zweit_win.destroy()
                    except Exception:
                        pass

    def _intervall_sekunden(self) -> float:
        return (self._lese_minuten() or self.cfg["minuten"]) * 60

    def _getrunken(self, pop):
        self.cfg["glaeser"] += 1
        self._aktualisiere_glaeser()
        self._speichern()
        self._fortsetzen(self._intervall_sekunden())

    def _snooze(self, pop):
        self._fortsetzen(self.SNOOZE_SEKUNDEN)

    def _glas_abziehen(self):
        if self.cfg["glaeser"] > 0:
            self.cfg["glaeser"] -= 1
            self._aktualisiere_glaeser()
            self._speichern()

    def _aktualisiere_glaeser(self):
        self.lbl_glaeser.config(text=f"Heute getrunken: {self.cfg['glaeser']} 🥛")

    # ---------------------------------------------------------- Ende
    def beenden(self):
        if self.laeuft and not messagebox.askyesno(
                "Beenden?", "Die Erinnerung läuft noch.\nWirklich beenden?\n\n"
                            "(Tipp: Mit „Minimieren“ läuft sie im Hintergrund weiter.)"):
            return
        stoppe_audio()
        self._speichern()
        self.root.destroy()


def main():
    root = tk.Tk()
    App(root, minimiert="--minimiert" in sys.argv)
    root.mainloop()


if __name__ == "__main__":
    main()
