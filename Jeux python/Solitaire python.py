from datetime import datetime
import json, os, random, tkinter as tk
from tkinter import messagebox

SAVE_FILE = "solitaire_save.json"
COUL = ["♦", "♥", "♠", "♣"]
MODES = {1: ("Classique (1 carte)", "★"), 3: ("Difficile (3 cartes)", "★★★")}
PIPS = {1: [(38, 56)], 2: [(38, 26), (38, 86)], 3: [(38, 22), (38, 56), (38, 90)], 4: [(23, 26), (53, 26), (23, 86), (53, 86)], 5: [(23, 26), (53, 26), (38, 56), (23, 86), (53, 86)], 6: [(23, 22), (53, 22), (23, 56), (53, 56), (23, 90), (53, 90)], 7: [(23, 22), (53, 22), (38, 39), (23, 56), (53, 56), (23, 90), (53, 90)], 8: [(23, 20), (53, 20), (38, 38), (23, 56), (53, 56), (38, 74), (23, 92), (53, 92)], 9: [(23, 20), (53, 20), (23, 44), (53, 44), (38, 56), (23, 68), (53, 68), (23, 92), (53, 92)], 10: [(23, 20), (53, 20), (38, 32), (23, 44), (53, 44), (23, 68), (53, 68), (38, 80), (23, 92), (53, 92)]}

def est_rouge(c): return c[1] in ("♦", "♥")

def peut_sur_col(carte, cible):
    if not cible: return carte[0] == 13
    return est_rouge(carte) != est_rouge(cible) and carte[0] == cible[0] - 1

def peut_sur_fond(carte, pile):
    if not pile: return carte[0] == 1
    return carte[1] == pile[-1][1] and carte[0] == pile[-1][0] + 1

def draw_card(cv, cx, cy, c, face=True, tag="c", sc=1.0, sel=False):
    hw, hh = 38 * sc, 56 * sc
    x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
    P = lambda x, y: (x0 + x * sc, y0 + y * sc)
    cv.create_rectangle(x0 + 3 * sc, y0 + 4 * sc, x1 + 3 * sc, y1 + 4 * sc, fill="#162819", outline="", tags=tag)
    cv.create_rectangle(x0, y0, x1, y1, fill="#fff", outline="#facc15" if sel else "#111", width=max(2 if sel else 1, int((3 if sel else 2) * sc)), tags=tag)
    if not face:
        cv.create_rectangle(*P(5, 5), *P(71, 107), fill="#b91c1c", outline="#7f1d1d", tags=tag)
        for d in range(10, 105, 10): cv.create_line(*P(6, d), *P(70, d), fill="#fca5a5", dash=(2, 3), tags=tag)
        cv.create_oval(cx - 11 * sc, cy - 11 * sc, cx + 11 * sc, cy + 11 * sc, fill="#fef2f2", outline="#991b1b", width=max(1, int(2 * sc)), tags=tag)
        return
    v, cl = c; w1 = max(1, int(sc))
    col = "#dc2626" if cl in ["♦", "♥"] else "#111"
    lt = {1: "A", 11: "V", 12: "D", 13: "R"}.get(v, str(v)); fs = ("Georgia", max(7, int(10 * sc)), "bold")
    for px, py, t in [(11, 13, lt), (65, 99, lt), (11, 26, cl), (65, 86, cl)]: cv.create_text(*P(px, py), text=t, fill=col, font=fs, tags=tag)
    if v in PIPS:
        for px, py in PIPS[v]: cv.create_text(*P(px, py), text=cl, fill=col, font=("Georgia", max(9, int(14 * sc)), "bold"), tags=tag)
        return
    cv.create_rectangle(*P(17, 6), *P(59, 106), outline="#111", width=w1, tags=tag)
    for s in (1, -1):
        Y = lambda y: 56 - s * (56 - y)
        cv.create_oval(*P(20, Y(32)), *P(56, Y(62)), fill="#15803d", outline="#111", width=w1, tags=tag)
        cv.create_oval(*P(22, Y(34)), *P(54, Y(60)), fill="#dc2626", outline="#111", width=w1, tags=tag)
        cv.create_polygon(*P(25, Y(34)), *P(51, Y(34)), *P(48, Y(43)), *P(28, Y(43)), fill="#facc15", outline="#111", width=w1, tags=tag)
        cv.create_rectangle(*P(30, Y(43)), *P(46, Y(55)), fill="#fff", outline="#111", width=w1, tags=tag)
        cv.create_oval(*P(26, Y(16)), *P(50, Y(34)), fill="#e5e7eb" if v == 13 else "#fef3c7", outline="#111", width=w1, tags=tag)
        cv.create_oval(*P(31, Y(17)), *P(45, Y(32)), fill="#fde68a", outline="#111", width=w1, tags=tag)
        for ex in (35, 41): cv.create_oval(*P(ex - 1, Y(22)), *P(ex + 1, Y(24)), fill="#111", tags=tag)
        if v in (12, 13): cv.create_polygon(*P(31, Y(18)), *P(33, Y(10)), *P(38, Y(15)), *P(43, Y(10)), *P(45, Y(18)), fill="#facc15", outline="#111", width=w1, tags=tag)
        else: cv.create_polygon(*P(30, Y(18)), *P(33, Y(12)), *P(44, Y(12)), *P(46, Y(18)), fill="#dc2626", outline="#111", width=w1, tags=tag)
    cv.create_line(*P(17, 56), *P(59, 56), fill="#111", width=max(1, int(2 * sc)), tags=tag)
    cv.create_line(*P(21, 74), *P(55, 38), fill="#fff", width=max(2, int(3 * sc)), tags=tag)
class Solitaire:
    def __init__(self, r):
        self.r = r; r.title("Solitaire"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
        r.bind("<F11>", lambda e: self.toggle_fs()); r.bind("<Escape>", lambda e: self.toggle_fs(False))
        self.ov = None; self.cv = None; self.sid = None; self.cfg()
    def toggle_fs(self, val=None):
        self.fs = (not self.fs) if val is None else val; self.r.attributes("-fullscreen", self.fs)
    def clr(self):
        self.ov = None; self.cv = None
        for w in self.r.winfo_children(): w.destroy()
    def fermer_ov(self):
        if self.ov: self.ov.destroy(); self.ov = None
    def lire_saves(self):
        if not os.path.exists(SAVE_FILE): return []
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f: d = json.load(f)
            return d if isinstance(d, list) else [d]
        except Exception: return []
    def ecrire_saves(self, lst):
        if lst:
            with open(SAVE_FILE, "w", encoding="utf-8") as f: json.dump(lst, f)
        elif os.path.exists(SAVE_FILE): os.remove(SAVE_FILE)
    def confirm_suppr(self, idx):
        self.fermer_ov()
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=360, height=190)
        tk.Label(self.ov, text="Voulez-vous vraiment supprimer\ncette sauvegarde ?", font=("Arial", 12, "bold"), bg="#3b1f0e", fg="#fef3c7").pack(pady=24)
        fb = tk.Frame(self.ov, bg="#3b1f0e"); fb.pack(pady=6)
        tk.Button(fb, text="Oui", font=("Arial", 11, "bold"), width=10, bg="#b91c1c", fg="white", command=lambda: self.suppr_save(idx)).pack(side="left", padx=12)
        tk.Button(fb, text="Non", font=("Arial", 11, "bold"), width=10, bg="#166534", fg="white", command=self.liste_saves).pack(side="left", padx=12)
    def suppr_save(self, idx):
        lst = self.lire_saves()
        if 0 <= idx < len(lst): lst.pop(idx)
        self.ecrire_saves(lst); self.cfg()
        if lst: self.liste_saves()
    def liste_saves(self):
        self.fermer_ov(); lst = self.lire_saves()
        if not lst: return
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=480, height=440)
        top = tk.Frame(self.ov, bg="#22140b"); top.pack(fill="x")
        tk.Label(top, text=f"📂 PARTIES SAUVEGARDÉES ({len(lst)})", font=("Arial", 11, "bold"), bg="#22140b", fg="#facc15", pady=8).pack(side="left", padx=10)
        tk.Button(top, text="✖", font=("Arial", 10, "bold"), bg="#b91c1c", fg="white", command=self.fermer_ov).pack(side="right", padx=6, pady=4)
        cv_s = tk.Canvas(self.ov, bg="#3b1f0e", highlightthickness=0); sb = tk.Scrollbar(self.ov, orient="vertical", command=cv_s.yview)
        fr = tk.Frame(cv_s, bg="#3b1f0e"); fr.bind("<Configure>", lambda e: cv_s.configure(scrollregion=cv_s.bbox("all")))
        cv_s.create_window((0, 0), window=fr, anchor="nw"); cv_s.configure(yscrollcommand=sb.set)
        cv_s.pack(side="left", fill="both", expand=True, padx=6, pady=6); sb.pack(side="right", fill="y")
        for idx, d in enumerate(lst):
            nm, et = MODES[d["mode"]]; dt = d.get("date", f"Partie #{idx + 1}")
            row = tk.Frame(fr, bg="#5c3a21", bd=2, relief="groove"); row.pack(fill="x", pady=4, padx=4)
            tk.Button(row, text=f"▶ {dt} | {d['score']} pts ({d['coups']} coups) | {et} {nm}", font=("Arial", 10, "bold"), width=38, bg="#d97706", fg="white", anchor="w", padx=8, command=lambda i=idx: self.charger(i)).pack(side="left", padx=4, pady=4)
            tk.Button(row, text="🗑", font=("Arial", 11, "bold"), width=3, bg="#b91c1c", fg="white", command=lambda i=idx: self.confirm_suppr(i)).pack(side="right", padx=4, pady=4)
    def cfg(self):
        self.clr(); self.r.configure(bg="#5c3a21"); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="SOLITAIRE", font=("Georgia", 30, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=14)
        tk.Label(box, text="Choisissez le mode de jeu :", font=("Arial", 12, "bold"), bg="#5c3a21", fg="#fef3c7").pack(pady=6)
        for m, (nm, et) in MODES.items():
            tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=26, bg="#166534", fg="#facc15", pady=4, command=lambda x=m: self.start(x)).pack(pady=6)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=16)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
class Solitaire:
    def __init__(self, r):
        self.r = r; r.title("Solitaire"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
        r.bind("<F11>", lambda e: self.toggle_fs()); r.bind("<Escape>", lambda e: self.toggle_fs(False))
        self.ov = None; self.cv = None; self.sid = None; self.cfg()
    def toggle_fs(self, val=None):
        self.fs = (not self.fs) if val is None else val; self.r.attributes("-fullscreen", self.fs)
    def clr(self):
        self.ov = None; self.cv = None
        for w in self.r.winfo_children(): w.destroy()
    def fermer_ov(self):
        if self.ov: self.ov.destroy(); self.ov = None
    def lire_saves(self):
        if not os.path.exists(SAVE_FILE): return []
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f: d = json.load(f)
            return d if isinstance(d, list) else [d]
        except Exception: return []
    def ecrire_saves(self, lst):
        if lst:
            with open(SAVE_FILE, "w", encoding="utf-8") as f: json.dump(lst, f)
        elif os.path.exists(SAVE_FILE): os.remove(SAVE_FILE)
    def confirm_suppr(self, idx):
        self.fermer_ov()
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=360, height=190)
        tk.Label(self.ov, text="Voulez-vous vraiment supprimer\ncette sauvegarde ?", font=("Arial", 12, "bold"), bg="#3b1f0e", fg="#fef3c7").pack(pady=24)
        fb = tk.Frame(self.ov, bg="#3b1f0e"); fb.pack(pady=6)
        tk.Button(fb, text="Oui", font=("Arial", 11, "bold"), width=10, bg="#b91c1c", fg="white", command=lambda: self.suppr_save(idx)).pack(side="left", padx=12)
        tk.Button(fb, text="Non", font=("Arial", 11, "bold"), width=10, bg="#166534", fg="white", command=self.liste_saves).pack(side="left", padx=12)
    def suppr_save(self, idx):
        lst = self.lire_saves()
        if 0 <= idx < len(lst): lst.pop(idx)
        self.ecrire_saves(lst); self.cfg()
        if lst: self.liste_saves()
    def liste_saves(self):
        self.fermer_ov(); lst = self.lire_saves()
        if not lst: return
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=480, height=440)
        top = tk.Frame(self.ov, bg="#22140b"); top.pack(fill="x")
        tk.Label(top, text=f"📂 PARTIES SAUVEGARDÉES ({len(lst)})", font=("Arial", 11, "bold"), bg="#22140b", fg="#facc15", pady=8).pack(side="left", padx=10)
        tk.Button(top, text="✖", font=("Arial", 10, "bold"), bg="#b91c1c", fg="white", command=self.fermer_ov).pack(side="right", padx=6, pady=4)
        cv_s = tk.Canvas(self.ov, bg="#3b1f0e", highlightthickness=0); sb = tk.Scrollbar(self.ov, orient="vertical", command=cv_s.yview)
        fr = tk.Frame(cv_s, bg="#3b1f0e"); fr.bind("<Configure>", lambda e: cv_s.configure(scrollregion=cv_s.bbox("all")))
        cv_s.create_window((0, 0), window=fr, anchor="nw"); cv_s.configure(yscrollcommand=sb.set)
        cv_s.pack(side="left", fill="both", expand=True, padx=6, pady=6); sb.pack(side="right", fill="y")
        for idx, d in enumerate(lst):
            nm, et = MODES[d["mode"]]; dt = d.get("date", f"Partie #{idx + 1}")
            row = tk.Frame(fr, bg="#5c3a21", bd=2, relief="groove"); row.pack(fill="x", pady=4, padx=4)
            tk.Button(row, text=f"▶ {dt} | {d['score']} pts ({d['coups']} coups) | {et} {nm}", font=("Arial", 10, "bold"), width=38, bg="#d97706", fg="white", anchor="w", padx=8, command=lambda i=idx: self.charger(i)).pack(side="left", padx=4, pady=4)
            tk.Button(row, text="🗑", font=("Arial", 11, "bold"), width=3, bg="#b91c1c", fg="white", command=lambda i=idx: self.confirm_suppr(i)).pack(side="right", padx=4, pady=4)
    def cfg(self):
        self.clr(); self.r.configure(bg="#5c3a21"); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="SOLITAIRE", font=("Georgia", 30, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=14)
        tk.Label(box, text="Choisissez le mode de jeu :", font=("Arial", 12, "bold"), bg="#5c3a21", fg="#fef3c7").pack(pady=6)
        for m, (nm, et) in MODES.items():
            tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=26, bg="#166534", fg="#facc15", pady=4, command=lambda x=m: self.start(x)).pack(pady=6)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=16)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
class Solitaire:
    def __init__(self, r):
        self.r = r; r.title("Solitaire"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
        r.bind("<F11>", lambda e: self.toggle_fs()); r.bind("<Escape>", lambda e: self.toggle_fs(False))
        self.ov = None; self.cv = None; self.sid = None; self.cfg()
    def toggle_fs(self, val=None):
        self.fs = (not self.fs) if val is None else val; self.r.attributes("-fullscreen", self.fs)
    def clr(self):
        self.ov = None; self.cv = None
        for w in self.r.winfo_children(): w.destroy()
    def fermer_ov(self):
        if self.ov: self.ov.destroy(); self.ov = None
    def lire_saves(self):
        if not os.path.exists(SAVE_FILE): return []
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f: d = json.load(f)
            return d if isinstance(d, list) else [d]
        except Exception: return []
    def ecrire_saves(self, lst):
        if lst:
            with open(SAVE_FILE, "w", encoding="utf-8") as f: json.dump(lst, f)
        elif os.path.exists(SAVE_FILE): os.remove(SAVE_FILE)
    def confirm_suppr(self, idx):
        self.fermer_ov()
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=360, height=190)
        tk.Label(self.ov, text="Voulez-vous vraiment supprimer\ncette sauvegarde ?", font=("Arial", 12, "bold"), bg="#3b1f0e", fg="#fef3c7").pack(pady=24)
        fb = tk.Frame(self.ov, bg="#3b1f0e"); fb.pack(pady=6)
        tk.Button(fb, text="Oui", font=("Arial", 11, "bold"), width=10, bg="#b91c1c", fg="white", command=lambda: self.suppr_save(idx)).pack(side="left", padx=12)
        tk.Button(fb, text="Non", font=("Arial", 11, "bold"), width=10, bg="#166534", fg="white", command=self.liste_saves).pack(side="left", padx=12)
    def suppr_save(self, idx):
        lst = self.lire_saves()
        if 0 <= idx < len(lst): lst.pop(idx)
        self.ecrire_saves(lst); self.cfg()
        if lst: self.liste_saves()
    def liste_saves(self):
        self.fermer_ov(); lst = self.lire_saves()
        if not lst: return
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=480, height=440)
        top = tk.Frame(self.ov, bg="#22140b"); top.pack(fill="x")
        tk.Label(top, text=f"📂 PARTIES SAUVEGARDÉES ({len(lst)})", font=("Arial", 11, "bold"), bg="#22140b", fg="#facc15", pady=8).pack(side="left", padx=10)
        tk.Button(top, text="✖", font=("Arial", 10, "bold"), bg="#b91c1c", fg="white", command=self.fermer_ov).pack(side="right", padx=6, pady=4)
        cv_s = tk.Canvas(self.ov, bg="#3b1f0e", highlightthickness=0); sb = tk.Scrollbar(self.ov, orient="vertical", command=cv_s.yview)
        fr = tk.Frame(cv_s, bg="#3b1f0e"); fr.bind("<Configure>", lambda e: cv_s.configure(scrollregion=cv_s.bbox("all")))
        cv_s.create_window((0, 0), window=fr, anchor="nw"); cv_s.configure(yscrollcommand=sb.set)
        cv_s.pack(side="left", fill="both", expand=True, padx=6, pady=6); sb.pack(side="right", fill="y")
        for idx, d in enumerate(lst):
            nm, et = MODES[d["mode"]]; dt = d.get("date", f"Partie #{idx + 1}")
            row = tk.Frame(fr, bg="#5c3a21", bd=2, relief="groove"); row.pack(fill="x", pady=4, padx=4)
            tk.Button(row, text=f"▶ {dt} | {d['score']} pts ({d['coups']} coups) | {et} {nm}", font=("Arial", 10, "bold"), width=38, bg="#d97706", fg="white", anchor="w", padx=8, command=lambda i=idx: self.charger(i)).pack(side="left", padx=4, pady=4)
            tk.Button(row, text="🗑", font=("Arial", 11, "bold"), width=3, bg="#b91c1c", fg="white", command=lambda i=idx: self.confirm_suppr(i)).pack(side="right", padx=4, pady=4)
    def cfg(self):
        self.clr(); self.r.configure(bg="#5c3a21"); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="SOLITAIRE", font=("Georgia", 30, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=14)
        tk.Label(box, text="Choisissez le mode de jeu :", font=("Arial", 12, "bold"), bg="#5c3a21", fg="#fef3c7").pack(pady=6)
        for m, (nm, et) in MODES.items():
            tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=26, bg="#166534", fg="#facc15", pady=4, command=lambda x=m: self.start(x)).pack(pady=6)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=16)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
    def sauver(self):
        lst = self.lire_saves()
        if self.sid is None: self.sid = int(datetime.now().timestamp() * 1000)
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "mode": self.mode, "score": self.score, "coups": self.coups, "pioche": self.pioche, "defausse": self.defausse, "fonds": self.fonds, "cols": self.cols}
        lst = [x for x in lst if x.get("id") != self.sid]; lst.insert(0, data); self.ecrire_saves(lst)

    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id"); self.mode = d["mode"]; self.score = d.get("score", 0); self.coups = d.get("coups", 0)
        self.pioche = [tuple(c) for c in d["pioche"]]; self.defausse = [tuple(c) for c in d["defausse"]]
        self.fonds = [[tuple(c) for c in f] for f in d["fonds"]]
        self.cols = [[(tuple(c), vis) for c, vis in col] for col in d["cols"]]
        self.sel = None; self.hist = []; self.lk = False
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="Partie reprise ! À vous de jouer !")

    def menu_pause(self):
        if self.lk or self.ov: return
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=340, height=340)
        tk.Label(self.ov, text="⏸ PAUSE", font=("Georgia", 18, "bold"), bg="#3b1f0e", fg="#facc15").pack(pady=14)
        tk.Button(self.ov, text="▶ Reprendre", font=("Arial", 11, "bold"), width=24, bg="#166534", fg="white", command=self.fermer_ov).pack(pady=4)
        tk.Button(self.ov, text="⛶ Plein écran / Fenêtre", font=("Arial", 11, "bold"), width=24, bg="#475569", fg="white", command=self.toggle_fs).pack(pady=4)
        tk.Button(self.ov, text="↻ Recommencer", font=("Arial", 11, "bold"), width=24, bg="#2563eb", fg="white", command=lambda: self.start(self.mode)).pack(pady=4)
        tk.Button(self.ov, text="💾 Quitter et sauvegarder", font=("Arial", 11, "bold"), width=24, bg="#d97706", fg="white", command=lambda: (self.sauver(), self.cfg())).pack(pady=4)
        tk.Button(self.ov, text="✖ Quitter sans sauvegarder", font=("Arial", 11, "bold"), width=24, bg="#b91c1c", fg="white", command=self.cfg).pack(pady=4)

    def start(self, mode):
        self.mode = mode; self.score = 0; self.coups = 0; self.sel = None; self.hist = []; self.lk = False
        paq = [(v, c) for v in range(1, 14) for c in COUL]; random.shuffle(paq)
        self.cols = [[(paq.pop(), k == i) for k in range(i + 1)] for i in range(7)]
        self.pioche = paq; self.defausse = []; self.fonds = [[], [], [], []]
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="Maintenez le clic pour déplacer une carte ou double-cliquez pour monter !")

    def dims(self):
        w = max(540, self.r.winfo_width()); h = max(620, self.r.winfo_height())
        sc = max(0.78, min(1.25, min(w / 1040, h / 740))); return w, h, sc

    def coords_zones(self):
        w, h, sc = self.dims()
        esp = min(125 * sc, (w - 220) / 7)
        return w, h, sc, esp, w / 2 - 3 * esp, 80 * sc, 215 * sc

    def init_plateau(self):
        self.clr(); self.cv = tk.Canvas(self.r, bg="#14532d", highlightthickness=0); self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.redraw_all())
        tk.Button(self.r, text="⏸", font=("Arial", 14, "bold"), bg="#334155", fg="white", command=self.menu_pause).place(relx=0.985, y=14, anchor="ne", width=44, height=40)
        fb = tk.Frame(self.r, bg="#5c3a21"); fb.place(relx=0.5, rely=0.985, anchor="s")
        for txt, bg, cmd in [("↩ Annuler", "#d97706", self.annuler), ("⚡ Auto-finir", "#166534", self.auto_finir), ("↻ Nouveau", "#2563eb", lambda: self.start(self.mode))]:
            tk.Button(fb, text=txt, font=("Arial", 10, "bold"), bg=bg, fg="white", padx=10, pady=4, command=cmd).pack(side="left", padx=4)
        self.r.update_idletasks(); self.redraw_all()

    def redraw_all(self):
        if not self.cv: return
        w, h, _ = self.dims(); self.cv.delete("bg")
        self.cv.create_rectangle(0, 0, w, h, fill="#14532d", outline="", tags="bg")
        self.cv.create_rectangle(10, 10, w - 10, h - 10, fill="#166534", outline="#86efac", dash=(8, 5), width=2, tags="bg")
        self.cv.create_rectangle(16, 16, 150, 88, fill="#3b1f0e", outline="#facc15", width=2, tags="bg")
        self.tscore = self.cv.create_text(83, 36, text=f"Score : {self.score}", fill="#facc15", font=("Arial", 11, "bold"), tags="bg")
        self.tcoups = self.cv.create_text(83, 64, text=f"Coups : {self.coups}", fill="#fef3c7", font=("Arial", 10, "bold"), tags="bg")
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w / 2, h - 55, text=cur_msg, fill="#fef08a", font=("Arial", 11, "bold"), tags=("bg", "msg"))
        self.cv.bind("<B1-Motion>", self.sur_glisser)
        self.cv.bind("<ButtonRelease-1>", self.sur_relacher)
        self.drag = None; self.maj()
    def anim_pile(self, cartes, x0, y0, x1, y1, cb, st=0):
        if st > 7: self.cv.delete("anim"); return cb()
        _, _, sc = self.dims(); self.cv.delete("anim")
        p = 1 - (1 - st / 7) ** 2
        cx, cy = x0 + (x1 - x0) * p, y0 + (y1 - y0) * p
        for k, c in enumerate(cartes):
            draw_card(self.cv, cx, cy + k * (26 * sc), c, True, "anim", sc * 0.9, False)
        self.cv.tag_raise("msg")
        self.r.after(18, lambda: self.anim_pile(cartes, x0, y0, x1, y1, cb, st + 1))

    def maj(self):
        if not self.cv: return
        w, h, sc, esp, ox, y_top, y_col = self.coords_zones()
        self.cv.delete("d")
        self.cv.itemconfig(self.tscore, text=f"Score : {self.score}")
        self.cv.itemconfig(self.tcoups, text=f"Coups : {self.coups}")
        drag = getattr(self, "drag", None)
        if self.pioche:
            draw_card(self.cv, ox, y_top, None, False, ("d", "pio"), sc * 0.9)
            self.cv.create_text(ox, y_top + 60 * sc, text=str(len(self.pioche)), fill="#fef3c7", font=("Arial", 9, "bold"), tags="d")
        else:
            self.cv.create_rectangle(ox - 34 * sc, y_top - 50 * sc, ox + 34 * sc, y_top + 50 * sc, outline="#86efac", dash=(4, 3), width=2, tags=("d", "pio"))
            self.cv.create_text(ox, y_top, text="↻", fill="#86efac", font=("Arial", 22, "bold"), tags=("d", "pio"))
        self.cv.tag_bind("pio", "<Button-1>", lambda e: self.tirer_pioche())
        dx = ox + esp
        if self.defausse:
            vis = self.defausse[-3:] if self.mode == 3 else self.defausse[-1:]
            for k, c in enumerate(vis):
                est_top = (k == len(vis) - 1)
                if est_top and drag and drag["src"] == "def": continue
                cx = dx + k * (18 * sc); tg = ("d", "def_top") if est_top else "d"
                draw_card(self.cv, cx, y_top, c, True, tg, sc * 0.9, est_top and self.sel == ("def", 0))
                if est_top:
                    self.cv.tag_bind("def_top", "<ButtonPress-1>", lambda e, x=cx, y=y_top: self.debut_drag(e, "def", 0, 0, x, y))
                    self.cv.tag_bind("def_top", "<Double-Button-1>", lambda e: self.auto_monter("def", 0))
        else:
            self.cv.create_rectangle(dx - 34 * sc, y_top - 50 * sc, dx + 34 * sc, y_top + 50 * sc, outline="#86efac", dash=(4, 3), tags="d")
        for fi in range(4):
            fx = ox + (3 + fi) * esp; tg = f"fd_{fi}"
            pile_f = self.fonds[fi][:-1] if (drag and drag["src"] == "fond" and drag["idx"] == fi) else self.fonds[fi]
            if pile_f:
                draw_card(self.cv, fx, y_top, pile_f[-1], True, ("d", tg), sc * 0.9, self.sel == ("fond", fi))
                self.cv.tag_bind(tg, "<ButtonPress-1>", lambda e, f_i=fi, x=fx, y=y_top: self.debut_drag(e, "fond", f_i, 0, x, y))
            else:
                self.cv.create_rectangle(fx - 34 * sc, y_top - 50 * sc, fx + 34 * sc, y_top + 50 * sc, outline="#facc15", width=2, tags=("d", tg))
                self.cv.create_text(fx, y_top, text=COUL[fi], fill="#fef08a", font=("Georgia", int(22 * sc)), tags=("d", tg))
                self.cv.tag_bind(tg, "<Button-1>", lambda e, x=fi: self.clic_fondation(x))
        for ci in range(7):
            cx = ox + ci * esp; col = self.cols[ci]
            if not col or (drag and drag["src"] == "col" and drag["idx"] == ci and drag["ri"] == 0):
                tg = f"col_vide_{ci}"
                self.cv.create_rectangle(cx - 34 * sc, y_col - 50 * sc, cx + 34 * sc, y_col + 50 * sc, outline="#86efac", dash=(4, 3), tags=("d", tg))
                self.cv.tag_bind(tg, "<Button-1>", lambda e, x=ci: self.clic_colonne(x, 0))
                if not col: continue
            dy_acc = 0
            for ri, (carte, vis) in enumerate(col):
                if drag and drag["src"] == "col" and drag["idx"] == ci and ri >= drag["ri"]: break
                cy = y_col + dy_acc; tg = f"c_{ci}_{ri}"
                est_sel = (self.sel and self.sel[0] == "col" and self.sel[1] == ci and ri >= self.sel[2])
                draw_card(self.cv, cx, cy, carte, vis, ("d", tg), sc * 0.9, est_sel)
                if vis:
                    self.cv.tag_bind(tg, "<ButtonPress-1>", lambda e, c_i=ci, r_i=ri, x=cx, y=cy: self.debut_drag(e, "col", c_i, r_i, x, y))
                    if ri == len(col) - 1:
                        self.cv.tag_bind(tg, "<Double-Button-1>", lambda e, x=ci: self.auto_monter("col", x))
                dy_acc += (26 if vis else 13) * sc
        self.cv.tag_raise("msg")

    def debut_drag(self, event, src, idx, ri, cx, cy):
        if self.lk or self.ov: return
        if src == "def" and self.defausse: cartes = [self.defausse[-1]]
        elif src == "fond" and self.fonds[idx]: cartes = [self.fonds[idx][-1]]
        elif src == "col" and self.cols[idx]: cartes = [c for c, _ in self.cols[idx][ri:]]
        else: return
        self.drag = {"src": src, "idx": idx, "ri": ri, "cartes": cartes, "x0": cx, "y0": cy, "dx": event.x - cx, "dy": event.y - cy, "moved": False}

    def sur_glisser(self, event):
        drag = getattr(self, "drag", None)
        if not drag or self.lk or self.ov: return
        if not drag["moved"]:
            if abs(event.x - drag["x0"] - drag["dx"]) < 5 and abs(event.y - drag["y0"] - drag["dy"]) < 5: return
            drag["moved"] = True; self.sel = None; self.maj()
        _, _, sc = self.dims(); self.cv.delete("drag_layer")
        cx, cy = event.x - drag["dx"], event.y - drag["dy"]
        for k, c in enumerate(drag["cartes"]):
            draw_card(self.cv, cx, cy + k * (26 * sc), c, True, "drag_layer", sc * 0.95, True)
    def sur_relacher(self, event):
        drag = getattr(self, "drag", None)
        if not drag: return
        self.drag = None; self.cv.delete("drag_layer")
        if not drag["moved"]:
            if drag["src"] == "def": self.clic_defausse()
            elif drag["src"] == "fond": self.clic_fondation(drag["idx"])
            elif drag["src"] == "col": self.clic_colonne(drag["idx"], drag["ri"])
            return

        w, h, sc, esp, ox, y_top, y_col = self.coords_zones()
        cx, cy = event.x - drag["dx"], event.y - drag["dy"]
        carte_top = drag["cartes"][0]
        src, idx, ri = drag["src"], drag["idx"], drag["ri"]

        if len(drag["cartes"]) == 1 and abs(cy - y_top) < 65 * sc:
            for fi in range(4):
                fx = ox + (3 + fi) * esp
                if abs(cx - fx) < 48 * sc and peut_sur_fond(carte_top, self.fonds[fi]):
                    self.memo_hist(); self.coups += 1
                    if src == "def": self.fonds[fi].append(self.defausse.pop()); self.score += 10
                    elif src == "col": self.fonds[fi].append(self.cols[idx].pop()[0]); self.reveler(idx); self.score += 10
                    elif src == "fond" and idx != fi: self.fonds[fi].append(self.fonds[idx].pop())
                    return self.verifier_victoire()

        if cy > y_top + 45 * sc:
            for ci in range(7):
                if src == "col" and idx == ci: continue
                col_x = ox + ci * esp
                if abs(cx - col_x) < 48 * sc:
                    cible = self.cols[ci][-1][0] if self.cols[ci] else None
                    if peut_sur_col(carte_top, cible):
                        self.memo_hist(); self.coups += 1
                        if src == "def": self.cols[ci].append((self.defausse.pop(), True)); self.score += 5
                        elif src == "fond": self.cols[ci].append((self.fonds[idx].pop(), True)); self.score = max(0, self.score - 10)
                        elif src == "col":
                            pile = self.cols[idx][ri:]
                            self.cols[ci].extend(pile); del self.cols[idx][ri:]; self.reveler(idx)
                        return self.maj()

        self.lk = True
        self.anim_pile(drag["cartes"], cx, cy, drag["x0"], drag["y0"], lambda: (setattr(self, "lk", False), self.maj()))

    def memo_hist(self):
        self.hist.append((self.score, list(self.pioche), list(self.defausse), [list(f) for f in self.fonds], [list(c) for c in self.cols]))
        if len(self.hist) > 30: self.hist.pop(0)

    def annuler(self):
        if not self.hist or self.lk or self.ov: return
        self.score, self.pioche, self.defausse, self.fonds, self.cols = self.hist.pop()
        self.sel = None; self.coups += 1; self.cv.itemconfig(self.msg, text="Coup annulé."); self.maj()

    def tirer_pioche(self):
        if self.lk or self.ov: return
        w, h, sc, esp, ox, y_top, _ = self.coords_zones()
        self.sel = None; self.memo_hist(); self.coups += 1
        if self.pioche:
            self.lk = True
            cartes_tirees = [self.pioche.pop() for _ in range(min(self.mode, len(self.pioche)))]
            self.maj()
            def fin_tir():
                self.defausse.extend(cartes_tirees); self.lk = False; self.maj()
            self.anim_pile([cartes_tirees[-1]], ox, y_top, ox + esp, y_top, fin_tir)
        elif self.defausse:
            self.pioche = list(reversed(self.defausse)); self.defausse.clear()
            self.score = max(0, self.score - 20); self.maj()

    def clic_defausse(self):
        if self.lk or self.ov or not self.defausse: return
        self.sel = None if self.sel == ("def", 0) else ("def", 0); self.maj()

    def clic_fondation(self, fi):
        if self.lk or self.ov: return
        w, h, sc, esp, ox, y_top, y_col = self.coords_zones()
        fx = ox + (3 + fi) * esp
        if self.sel:
            src, idx = self.sel[0], self.sel[1]
            if src == "def" and self.defausse and peut_sur_fond(self.defausse[-1], self.fonds[fi]):
                self.memo_hist(); c = self.defausse.pop(); self.sel = None; self.lk = True; self.maj()
                def fin_f1():
                    self.fonds[fi].append(c); self.score += 10; self.coups += 1; self.lk = False; self.verifier_victoire()
                return self.anim_pile([c], ox + esp, y_top, fx, y_top, fin_f1)
            if src == "col" and self.sel[2] == len(self.cols[idx]) - 1 and peut_sur_fond(self.cols[idx][-1][0], self.fonds[fi]):
                self.memo_hist(); c = self.cols[idx].pop()[0]; self.reveler(idx); self.sel = None; self.lk = True; self.maj()
                def fin_f2():
                    self.fonds[fi].append(c); self.score += 10; self.coups += 1; self.lk = False; self.verifier_victoire()
                return self.anim_pile([c], ox + idx * esp, y_col + len(self.cols[idx]) * 20 * sc, fx, y_top, fin_f2)
        if self.fonds[fi]: self.sel = None if self.sel == ("fond", fi) else ("fond", fi)
        else: self.sel = None
        self.maj()

    def clic_colonne(self, ci, ri):
        if self.lk or self.ov: return
        w, h, sc, esp, ox, y_top, y_col = self.coords_zones()
        col = self.cols[ci]; cible = col[-1][0] if col else None
        tx, ty = ox + ci * esp, y_col + len(col) * 22 * sc
        if self.sel:
            src, idx = self.sel[0], self.sel[1]
            if src == "def" and self.defausse and peut_sur_col(self.defausse[-1], cible):
                self.memo_hist(); c = self.defausse.pop(); self.sel = None; self.lk = True; self.maj()
                def fin_c1():
                    col.append((c, True)); self.score += 5; self.coups += 1; self.lk = False; self.maj()
                return self.anim_pile([c], ox + esp, y_top, tx, ty, fin_c1)
            if src == "fond" and self.fonds[idx] and peut_sur_col(self.fonds[idx][-1], cible):
                self.memo_hist(); c = self.fonds[idx].pop(); self.sel = None; self.lk = True; self.maj()
                def fin_c2():
                    col.append((c, True)); self.score = max(0, self.score - 10); self.coups += 1; self.lk = False; self.maj()
                return self.anim_pile([c], ox + (3 + idx) * esp, y_top, tx, ty, fin_c2)
            if src == "col" and idx != ci:
                pile = self.cols[idx][self.sel[2]:]
                if pile and peut_sur_col(pile[0][0], cible):
                    self.memo_hist(); cartes = [c for c, _ in pile]
                    del self.cols[idx][self.sel[2]:]; self.reveler(idx); self.sel = None; self.lk = True; self.maj()
                    def fin_c3():
                        col.extend(pile); self.coups += 1; self.lk = False; self.maj()
                    return self.anim_pile(cartes, ox + idx * esp, y_col + len(self.cols[idx]) * 20 * sc, tx, ty, fin_c3)
        self.sel = None if (not col or self.sel == ("col", ci, ri)) else ("col", ci, ri); self.maj()

    def reveler(self, ci):
        if self.cols[ci] and not self.cols[ci][-1][1]:
            self.cols[ci][-1] = (self.cols[ci][-1][0], True); self.score += 5

    def auto_monter(self, src, idx):
        if self.lk or self.ov: return
        carte = self.defausse[-1] if (src == "def" and self.defausse) else (self.cols[idx][-1][0] if (src == "col" and self.cols[idx]) else None)
        if not carte: return
        for fi in range(4):
            if peut_sur_fond(carte, self.fonds[fi]):
                self.sel = (src, idx) if src == "def" else ("col", idx, len(self.cols[idx]) - 1)
                return self.clic_fondation(fi)

    def auto_finir(self):
        if self.lk or self.ov: return
        if self.pioche or self.defausse or any(not vis for col in self.cols for _, vis in col):
            self.cv.itemconfig(self.msg, text="Retournez d'abord toutes les cartes cachées et videz la pioche !"); return
        self.lk = True
        w, h, sc, esp, ox, y_top, y_col = self.coords_zones()
        def step():
            for ci in range(7):
                if self.cols[ci]:
                    c = self.cols[ci][-1][0]
                    for fi in range(4):
                        if peut_sur_fond(c, self.fonds[fi]):
                            self.cols[ci].pop(); self.maj()
                            def fin_s(f_i=fi, carte_s=c):
                                self.fonds[f_i].append(carte_s); self.score += 10; self.maj()
                                self.r.after(30, step)
                            return self.anim_pile([c], ox + ci * esp, y_col + len(self.cols[ci]) * 20 * sc, ox + (3 + fi) * esp, y_top, fin_s)
            self.lk = False; self.verifier_victoire()
        step()

    def verifier_victoire(self):
        self.maj()
        if sum(len(f) for f in self.fonds) == 52:
            if self.sid is not None: self.ecrire_saves([x for x in self.lire_saves() if x.get("id") != self.sid])
            if messagebox.askyesno("VICTOIRE !", f"🏆 FÉLICITATIONS ! SOLITAIRE RÉUSSI ! 🏆\n\nScore : {self.score} pts | Coups : {self.coups}\n\nRejouer ?"): self.cfg()
            else: self.r.destroy()

if __name__ == "__main__":
    r = tk.Tk(); Solitaire(r); r.attributes("-fullscreen", False); r.state("zoomed"); r.mainloop()
