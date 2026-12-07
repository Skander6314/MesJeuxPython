from datetime import datetime
from itertools import combinations
import json, os, random, tkinter as tk
from tkinter import messagebox

SAVE_FILE = "rami_save.json"
COUL = ["♦", "♥", "♠", "♣"]
DIFF = {1: ("Paisible", "★"), 2: ("Facile", "★★"), 3: ("Moyen", "★★★"), 4: ("Difficile", "★★★★"), 5: ("Extrême", "★★★★★"), 6: ("Impossible", "★★★★★★")}
PIPS = {1: [(38, 56)], 2: [(38, 26), (38, 86)], 3: [(38, 22), (38, 56), (38, 90)], 4: [(23, 26), (53, 26), (23, 86), (53, 86)], 5: [(23, 26), (53, 26), (38, 56), (23, 86), (53, 86)], 6: [(23, 22), (53, 22), (23, 56), (53, 56), (23, 90), (53, 90)], 7: [(23, 22), (53, 22), (38, 39), (23, 56), (53, 56), (23, 90), (53, 90)], 8: [(23, 20), (53, 20), (38, 38), (23, 56), (53, 56), (38, 74), (23, 92), (53, 92)], 9: [(23, 20), (53, 20), (23, 44), (53, 44), (38, 56), (23, 68), (53, 68), (23, 92), (53, 92)], 10: [(23, 20), (53, 20), (38, 32), (23, 44), (53, 44), (23, 68), (53, 68), (38, 80), (23, 92), (53, 92)]}

def pts_carte(c, as_un=False):
    v, cl = c
    if cl == "★": return 25
    if v == 1: return 1 if as_un else 11
    return 10 if v >= 10 else v

def valid_meld(cards):
    if len(cards) < 3: return None
    joks = [c for c in cards if c[1] == "★"]
    regs = [c for c in cards if c[1] != "★"]
    if not regs or len(joks) > len(regs): return None
    vals = [c[0] for c in regs]; cols = [c[1] for c in regs]
    if len(set(vals)) == 1 and len(set(cols)) == len(regs) and len(cards) <= 4:
        pts = sum(pts_carte(c) for c in regs) + len(joks) * pts_carte(regs[0])
        return ("set", pts, cards)
    if len(set(cols)) == 1 and len(set(vals)) == len(regs):
        col = cols[0]
        for a_hi in (False, True):
            svals = sorted([14 if (a_hi and v == 1) else v for v in vals])
            if a_hi and 1 not in vals: continue
            lo, hi = svals[0], svals[-1]; span = hi - lo + 1
            if span <= len(cards) and len(cards) <= 13:
                rem = len(cards) - span; start = max(1 if not a_hi else 2, lo - rem); end = start + len(cards) - 1
                if end > (14 if a_hi else 13): continue
                seq, ji, pts = [], 0, 0
                for sv in range(start, end + 1):
                    rv = 1 if (a_hi and sv == 14) else sv
                    if (rv, col) in regs: seq.append((rv, col)); pts += pts_carte((rv, col), not a_hi)
                    else: seq.append(joks[ji]); ji += 1; pts += pts_carte((rv, col), not a_hi)
                return ("run", pts, seq)
    return None

def peut_completer(m, c):
    for pos in (0, len(m["cards"])):
        nv = [c] + m["cards"] if pos == 0 else m["cards"] + [c]
        res = valid_meld(nv)
        if res and res[0] == m["type"]: return ("add", res)
    for i, x in enumerate(m["cards"]):
        if x[1] == "★" and c[1] != "★":
            nv = list(m["cards"]); nv[i] = c
            res = valid_meld(nv)
            if res and res[0] == m["type"]: return ("swap", res, x)
    return None
def draw_card(cv, cx, cy, c, face=True, tag="c", sc=1.0, sel=False):
    hw, hh = 38 * sc, 56 * sc
    if sel: cy -= 16 * sc
    x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
    P = lambda x, y: (x0 + x * sc, y0 + y * sc)
    cv.create_rectangle(x0 + 4 * sc, y0 + 5 * sc, x1 + 4 * sc, y1 + 5 * sc, fill="#162819", outline="", tags=tag)
    cv.create_rectangle(x0, y0, x1, y1, fill="#fff", outline="#facc15" if sel else "#111", width=max(2 if sel else 1, int((3 if sel else 2) * sc)), tags=tag)
    if not face:
        cv.create_rectangle(*P(5, 5), *P(71, 107), fill="#b91c1c", outline="#7f1d1d", tags=tag)
        for d in range(10, 105, 10): cv.create_line(*P(6, d), *P(70, d), fill="#fca5a5", dash=(2, 3), tags=tag)
        cv.create_oval(cx - 11 * sc, cy - 11 * sc, cx + 11 * sc, cy + 11 * sc, fill="#fef2f2", outline="#991b1b", width=max(1, int(2 * sc)), tags=tag)
        return
    v, cl = c; w1 = max(1, int(sc))
    if cl == "★":
        cv.create_rectangle(*P(4, 4), *P(72, 108), outline="#7c3aed", width=w1, tags=tag)
        for px, py in [(12, 15), (64, 97)]: cv.create_text(*P(px, py), text="★", fill="#7c3aed", font=("Georgia", max(9, int(13 * sc)), "bold"), tags=tag)
        cv.create_oval(*P(18, 34), *P(58, 78), fill="#fef08a", outline="#7c3aed", width=max(1, int(2 * sc)), tags=tag)
        cv.create_text(*P(38, 56), text="JOKER", fill="#b91c1c", font=("Georgia", max(8, int(11 * sc)), "bold"), tags=tag)
        return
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
class Rami:
    def __init__(self, r):
        self.r = r; r.title("Rami Tunisien"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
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
            nm, et = DIFF[d["niv"]]; dt = d.get("date", f"Partie #{idx + 1}"); nbj = d.get("nb_j", 2)
            row = tk.Frame(fr, bg="#5c3a21", bd=2, relief="groove"); row.pack(fill="x", pady=4, padx=4)
            tk.Button(row, text=f"▶ {dt} | {nbj}J | Max {d['obj']} | {et} {nm}", font=("Arial", 10, "bold"), width=38, bg="#d97706", fg="white", anchor="w", padx=8, command=lambda i=idx: self.charger(i)).pack(side="left", padx=4, pady=4)
            tk.Button(row, text="🗑", font=("Arial", 11, "bold"), width=3, bg="#b91c1c", fg="white", command=lambda i=idx: self.confirm_suppr(i)).pack(side="right", padx=4, pady=4)
    def cfg(self):
        self.clr(); self.r.configure(bg="#5c3a21"); self.sid = None
        self.cib = tk.IntVar(value=100); self.nbj_var = tk.IntVar(value=2)
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="RAMI TUNISIEN", font=("Georgia", 30, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=10)
        tk.Label(box, text="Nombre de joueurs :", font=("Arial", 11, "bold"), bg="#5c3a21", fg="#fef3c7").pack()
        fj = tk.Frame(box, bg="#5c3a21"); fj.pack(pady=6)
        for j in range(2, 7):
            tk.Radiobutton(fj, text=f"{j} J", variable=self.nbj_var, value=j, indicatoron=0, width=5, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706").pack(side="left", padx=4)
        tk.Label(box, text="Score d'élimination :", font=("Arial", 11, "bold"), bg="#5c3a21", fg="#fef3c7").pack(pady=(4, 0))
        fo = tk.Frame(box, bg="#5c3a21"); fo.pack(pady=6)
        for p in (100, 150, 200):
            tk.Radiobutton(fo, text=f"{p} pts", variable=self.cib, value=p, indicatoron=0, width=8, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706").pack(side="left", padx=6)
        for n, (nm, et) in DIFF.items():
            tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=24, bg="#166534", fg="#facc15", command=lambda x=n: self.match(x)).pack(pady=3)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=12)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
    def sauver(self):
        lst = self.lire_saves()
        if self.sid is None: self.sid = int(datetime.now().timestamp() * 1000)
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "niv": self.niv, "nb_j": self.nb_j, "obj": self.obj, "scores": self.scores, "paq": self.paq, "defausse": self.defausse, "melds": self.melds, "mains": self.mains, "ouverts": self.ouverts}
        lst = [x for x in lst if x.get("id") != self.sid]; lst.insert(0, data); self.ecrire_saves(lst)
    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id"); self.niv, (self.nd, self.ed) = d["niv"], DIFF[d["niv"]]
        self.nb_j = d.get("nb_j", 2); self.obj = d["obj"]
        if "mains" in d:
            self.scores = list(d["scores"]); self.mains = [[tuple(c) for c in m] for m in d["mains"]]; self.ouverts = list(d["ouverts"])
        else:
            self.nb_j = 2; self.scores = [d.get("tj", 0), d.get("tia", 0)]
            self.mains = [[tuple(c) for c in d["mj"]], [tuple(c) for c in d["mia"]]]; self.ouverts = [d["oj"], d["oia"]]
        self.paq = [tuple(c) for c in d["paq"]]; self.defausse = [tuple(c) for c in d["defausse"]]
        self.melds = [{"type": m["type"], "cards": [tuple(c) for c in m["cards"]], "own": m["own"]} for m in d["melds"]]
        self.sel = set(); self.phase = "piocher"; self.pts_tour = 0; self.pris_def = None; self.snap = None; self.lk = False
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="Partie reprise ! Piochez (Paquet ou Défausse) !")
    def menu_pause(self):
        if self.lk or self.ov: return
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=340, height=340)
        tk.Label(self.ov, text="⏸ PAUSE", font=("Georgia", 18, "bold"), bg="#3b1f0e", fg="#facc15").pack(pady=14)
        tk.Button(self.ov, text="▶ Reprendre", font=("Arial", 11, "bold"), width=24, bg="#166534", fg="white", command=self.fermer_ov).pack(pady=4)
        tk.Button(self.ov, text="⛶ Plein écran / Fenêtre", font=("Arial", 11, "bold"), width=24, bg="#475569", fg="white", command=self.toggle_fs).pack(pady=4)
        tk.Button(self.ov, text="↻ Recommencer", font=("Arial", 11, "bold"), width=24, bg="#2563eb", fg="white", command=lambda: self.match(self.niv)).pack(pady=4)
        tk.Button(self.ov, text="💾 Quitter et sauvegarder", font=("Arial", 11, "bold"), width=24, bg="#d97706", fg="white", command=lambda: (self.sauver(), self.cfg())).pack(pady=4)
        tk.Button(self.ov, text="✖ Quitter sans sauvegarder", font=("Arial", 11, "bold"), width=24, bg="#b91c1c", fg="white", command=self.cfg).pack(pady=4)
    def match(self, niv):
        self.niv, (self.nd, self.ed), self.obj, self.nb_j = niv, DIFF[niv], self.cib.get(), self.nbj_var.get()
        self.scores = [0] * self.nb_j; self.manche()
    def dims(self):
        w = max(540, self.r.winfo_width()); h = max(620, self.r.winfo_height())
        sc = max(0.78, min(1.3, h / 760)); return w, h, sc
    def init_plateau(self):
        self.clr(); self.cv = tk.Canvas(self.r, bg="#854d27", highlightthickness=0); self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.redraw_all())
        tk.Button(self.r, text="⏸", font=("Arial", 14, "bold"), bg="#334155", fg="white", command=self.menu_pause).place(relx=0.985, y=14, anchor="ne", width=44, height=40)
        fb = tk.Frame(self.r, bg="#5c3a21"); fb.place(relx=0.5, rely=0.985, anchor="s")
        for txt, bg, cmd in [("▲ Poser", "#166534", self.poser_sel), ("🗑 Jeter", "#b91c1c", self.jeter_sel), ("↺ Rappeler", "#d97706", self.rappeler), ("123 Val", "#334155", lambda: self.trier(0)), ("♦♥ Coul", "#334155", lambda: self.trier(1))]:
            tk.Button(fb, text=txt, font=("Arial", 9, "bold"), bg=bg, fg="white", padx=8, pady=4, command=cmd).pack(side="left", padx=3)
        self.r.update_idletasks(); self.redraw_all()
    def redraw_all(self):
        if not self.cv: return
        w, h, _ = self.dims(); self.cv.delete("bg")
        for i, x in enumerate(range(0, w + 70, 70)):
            self.cv.create_rectangle(x, 0, x + 70, h, fill="#8c5327" if i % 2 == 0 else "#7c4720", outline="#5c3314", width=2, tags="bg")
            for g in range(16, 62, 22): self.cv.create_line(x + g, 0, x + g + 4, h, fill="#6e3d19", dash=(18, 9), tags="bg")
        tx0, ty0, tx1, ty1 = w * 0.14, h * 0.275, w * 0.86, h * 0.675
        self.cv.create_rectangle(tx0, ty0, tx1, ty1, fill="#14532d", outline="#052e16", width=6, tags="bg")
        self.cv.create_rectangle(tx0 + 8, ty0 + 8, tx1 - 8, ty1 - 8, fill="#166534", outline="#86efac", dash=(8, 5), width=2, tags="bg")
        h_box = 42 + self.nb_j * 26
        self.cv.create_rectangle(14, 14, 136, h_box, fill="#3b1f0e", outline="#facc15", width=2, tags="bg")
        self.cv.create_text(75, 28, text=f"Max {self.obj} pts", fill="#fef3c7", font=("Arial", 9, "bold"), tags="bg")
        self.lbl_scores = []
        for idx in range(self.nb_j):
            y = 48 + idx * 25
            nom = "Vous" if idx == 0 else f"Ordi {idx}"
            col = "#86efac" if idx == 0 else "#fca5a5"
            tid = self.cv.create_text(75, y, text=f"{nom}: {self.scores[idx]}", fill=col, font=("Arial", 9, "bold"), tags="bg")
            self.lbl_scores.append(tid)
        self.cv.create_oval(w / 2 - 22, h * 0.905 - 22, w / 2 + 22, h * 0.905 + 22, fill="#38bdf8", outline="white", width=2, tags="bg")
        self.cv.create_text(w / 2, h * 0.905, text="🧑", font=("Arial", 17), tags="bg")
        for idx in range(1, self.nb_j):
            cx, _ = self.pos_ia(idx, 0, 1)
            self.cv.create_oval(cx - 18, h * 0.038 - 18, cx + 18, h * 0.038 + 18, fill="#38bdf8", outline="white", width=2, tags="bg")
            self.cv.create_text(cx, h * 0.038, text="🤖", font=("Arial", 14), tags="bg")
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w / 2, h * 0.245, text=cur_msg, fill="#fef08a", font=("Arial", 11, "bold"), tags=("bg", "msg"))
        self.maj()
    def manche(self):
        nb_paq = 3 if self.nb_j >= 5 else 2
        self.paq = [(v, c) for _ in range(nb_paq) for v in range(1, 14) for c in COUL] + [(0, "★") for _ in range(nb_paq * 2)]
        random.shuffle(self.paq)
        self.mains = [[self.paq.pop() for _ in range(15 if i == 0 else 14)] for i in range(self.nb_j)]
        self.ouverts = [False] * self.nb_j
        self.defausse, self.melds, self.sel = [], [], set()
        self.phase, self.pts_tour, self.pris_def, self.snap, self.lk = "jeter", 0, None, None, True
        self.init_plateau(); self.cv.itemconfig(self.msg, text="Distribution (15 cartes)... À vous de jouer ou jeter !")
        self.anim_distrib()
    def pos_main(self, idx, tot):
        w, h, _ = self.dims(); span = min(w * 0.76, max(1, tot - 1) * 44)
        dx = span / max(1, tot - 1) if tot > 1 else 0
        return w / 2 - span / 2 + idx * dx, h * 0.785
    def pos_ia(self, ia_idx, c_idx, tot):
        w, h, _ = self.dims(); nb_ia = self.nb_j - 1
        zone_w = (w * 0.74) / nb_ia
        cx = w * 0.16 + zone_w * (ia_idx - 0.5)
        span = min(zone_w * 0.75, max(1, tot - 1) * 14)
        dx = span / max(1, tot - 1) if tot > 1 else 0
        return cx - span / 2 + c_idx * dx, h * 0.135
    def pos_paq(self):
        w, h, _ = self.dims(); return max(58, w * 0.07), h * 0.475
    def pos_def(self):
        w, h, _ = self.dims(); return min(w - 58, w * 0.93), h * 0.475
    def pos_meld(self, mi, ci, tot_c):
        w, h, sc = self.dims(); cols = 4; col, row = mi % cols, mi // cols
        cw = (w * 0.68) / cols; cx = w * 0.16 + cw * (col + 0.5)
        dx = min(22 * sc, (cw - 36 * sc) / max(1, tot_c - 1)) if tot_c > 1 else 0
        return cx - (tot_c - 1) * dx / 2 + ci * dx, h * 0.355 + row * (102 * sc)
    def maj(self):
        if not self.cv: return
        _, h, sc = self.dims(); self.cv.delete("d")
        for idx, tid in enumerate(self.lbl_scores):
            nom = "Vous" if idx == 0 else f"Ordi {idx}"
            etat = "✓" if self.ouverts[idx] else (f"{self.pts_tour}/51" if idx == 0 else "F")
            self.cv.itemconfig(tid, text=f"{nom}: {self.scores[idx]} [{etat}]")
        px, py = self.pos_paq()
        if self.paq:
            draw_card(self.cv, px, py, None, False, ("d", "paq"), sc * 0.85)
            self.cv.create_oval(px - 20, py - 20, px + 20, py + 20, fill="#2563eb", outline="white", width=2, tags=("d", "paq"))
            self.cv.create_text(px, py, text=str(len(self.paq)), fill="white", font=("Arial", 12, "bold"), tags=("d", "paq"))
            self.cv.tag_bind("paq", "<Button-1>", lambda e: self.piocher())
        dx, dy = self.pos_def()
        if self.defausse:
            draw_card(self.cv, dx, dy, self.defausse[-1], True, ("d", "def"), sc * 0.85)
            self.cv.tag_bind("def", "<Button-1>", lambda e: self.prendre_def())
        else:
            self.cv.create_rectangle(dx - 30 * sc, dy - 45 * sc, dx + 30 * sc, dy + 45 * sc, outline="#fef08a", dash=(4, 3), tags="d")
        sc_ia = 0.58 if self.nb_j >= 4 else 0.70
        for ia_i in range(1, self.nb_j):
            cx, _ = self.pos_ia(ia_i, 0, 1)
            self.cv.create_text(cx, h * 0.205, text=f"Ordi {ia_i} ({len(self.mains[ia_i])})", fill="#fef3c7", font=("Arial", 8, "bold"), tags="d")
            for i in range(len(self.mains[ia_i])):
                draw_card(self.cv, *self.pos_ia(ia_i, i, len(self.mains[ia_i])), None, False, "d", sc * sc_ia)
        for mi, m in enumerate(self.melds):
            tg = f"md_{mi}"
            for ci, c in enumerate(m["cards"]): draw_card(self.cv, *self.pos_meld(mi, ci, len(m["cards"])), c, True, ("d", tg), sc * 0.72)
            self.cv.tag_bind(tg, "<Button-1>", lambda e, x=mi: self.clic_meld(x))
        for i, c in enumerate(self.mains[0]):
            tg = f"mj_{i}"; draw_card(self.cv, *self.pos_main(i, len(self.mains[0])), c, True, ("d", tg), sc * 0.92, i in self.sel)
            self.cv.tag_bind(tg, "<Button-1>", lambda e, x=i: self.toggle_sel(x))
        self.cv.tag_raise("msg")
    def anim_mouv(self, items, cb, st=0):
        if st > 6: self.cv.delete("a"); return cb()
        _, _, sc = self.dims(); self.cv.delete("a"); t = st / 6
        for c, x0, y0, x1, y1, f in items: draw_card(self.cv, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c, f, "a", sc * 0.85)
        self.cv.tag_raise("msg"); self.r.after(20, lambda: self.anim_mouv(items, cb, st + 1))
    def anim_distrib(self, k=0):
        if k >= 10: self.cv.delete("a"); self.lk = False; return self.maj()
        _, _, sc = self.dims(); px, py = self.pos_paq(); cible = k % self.nb_j
        cx, cy = self.pos_main(k, 15) if cible == 0 else self.pos_ia(cible, k, 14)
        self.cv.delete("a"); draw_card(self.cv, (px + cx) / 2, (py + cy) / 2, None, False, "a", sc * 0.8)
        self.r.after(30, lambda: self.anim_distrib(k + 1))
    def toggle_sel(self, i):
        if self.lk or self.ov: return
        if i in self.sel: self.sel.remove(i)
        else: self.sel.add(i)
        self.maj()
    def trier(self, mode):
        if self.lk or self.ov: return
        self.sel.clear()
        if mode == 0: self.mains[0].sort(key=lambda c: (99 if c[1] == "★" else (14 if c[0] == 1 else c[0]), c[1]))
        else: self.mains[0].sort(key=lambda c: ("Z" if c[1] == "★" else c[1], 14 if c[0] == 1 else c[0]))
        self.maj()
    def piocher(self):
        if self.lk or self.ov or self.phase != "piocher": return
        if not self.paq:
            if len(self.defausse) <= 1: return self.fin_manche(None)
            top = self.defausse.pop(); self.paq = self.defausse; self.defausse = [top]; random.shuffle(self.paq)
        self.lk = True; c = self.paq.pop(); px, py = self.pos_paq(); tx, ty = self.pos_main(len(self.mains[0]), len(self.mains[0]) + 1)
        self.maj()
        def fin_p():
            self.mains[0].append(c); self.phase = "jeter"; self.pts_tour = 0; self.pris_def = None
            self.snap = (list(self.mains[0]), [{"type": m["type"], "cards": list(m["cards"]), "own": m["own"]} for m in self.melds], self.ouverts[0])
            self.lk = False; self.cv.itemconfig(self.msg, text="Carte piochée ! Posez vos jeux ou jetez une carte."); self.maj()
        self.anim_mouv([(c, px, py, tx, ty, True)], fin_p)
    def prendre_def(self):
        if self.lk or self.ov or self.phase != "piocher" or not self.defausse: return
        self.lk = True; c = self.defausse.pop(); dx, dy = self.pos_def(); tx, ty = self.pos_main(len(self.mains[0]), len(self.mains[0]) + 1)
        self.maj()
        def fin_d():
            self.mains[0].append(c); self.phase = "jeter"; self.pts_tour = 0; self.pris_def = c
            self.snap = (list(self.mains[0]), [{"type": m["type"], "cards": list(m["cards"]), "own": m["own"]} for m in self.melds], self.ouverts[0])
            self.lk = False; self.cv.itemconfig(self.msg, text="Défausse prise ! (Ouvrez à ≥51 pts si fermé)"); self.maj()
        self.anim_mouv([(c, dx, dy, tx, ty, True)], fin_d)
    def rappeler(self):
        if self.lk or self.ov or self.phase != "jeter" or not self.snap: return
        mj, ml, oj = self.snap
        self.mains[0] = list(mj); self.melds = [{"type": m["type"], "cards": list(m["cards"]), "own": m["own"]} for m in ml]
        self.ouverts[0] = oj; self.pts_tour = 0; self.sel.clear(); self.cv.itemconfig(self.msg, text="Poses du tour annulées."); self.maj()
    def poser_sel(self):
        if self.lk or self.ov or self.phase != "jeter" or len(self.sel) < 3: return
        idxs = sorted(self.sel); cards = [self.mains[0][i] for i in idxs]
        res = valid_meld(cards)
        if not res: self.cv.itemconfig(self.msg, text="Combinaison invalide ! (Brelan/Carré ou Suite même couleur)"); return
        typ, pts, seq = res; self.lk = True
        mvs = [(self.mains[0][i], *self.pos_main(i, len(self.mains[0])), *self.pos_meld(len(self.melds), k, len(seq)), True) for k, i in enumerate(idxs)]
        for i in reversed(idxs): self.mains[0].pop(i)
        self.sel.clear(); self.maj()
        def fin_pos():
            self.melds.append({"type": typ, "cards": seq, "own": 0}); self.pts_tour += pts
            if not self.ouverts[0] and self.pts_tour >= 51: self.ouverts[0] = True
            self.lk = False
            if not self.mains[0] and self.ouverts[0]: return self.fin_manche(0)
            self.cv.itemconfig(self.msg, text=f"Posé ({pts} pts) ! Total ouverture : {self.pts_tour}/51"); self.maj()
        self.anim_mouv(mvs, fin_pos)
    def clic_meld(self, mi):
        if self.lk or self.ov or self.phase != "jeter" or len(self.sel) != 1: return
        if not self.ouverts[0]: self.cv.itemconfig(self.msg, text="Ouvrez d'abord à ≥ 51 pts avant de compléter !"); return
        idx = next(iter(self.sel)); c = self.mains[0][idx]; res = peut_completer(self.melds[mi], c)
        if not res: self.cv.itemconfig(self.msg, text="Cette carte ne va pas sur ce jeu !"); return
        self.lk = True; x0, y0 = self.pos_main(idx, len(self.mains[0])); tx, ty = self.pos_meld(mi, 0, len(self.melds[mi]["cards"]))
        self.mains[0].pop(idx); self.sel.clear(); self.maj()
        def fin_c():
            self.melds[mi]["cards"] = res[1][2]
            if res[0] == "swap": self.mains[0].append(res[2])
            self.lk = False
            if not self.mains[0]: return self.fin_manche(0)
            self.cv.itemconfig(self.msg, text="Jeu complété !" if res[0] == "add" else "Joker récupéré !"); self.maj()
        self.anim_mouv([(c, x0, y0, tx, ty, True)], fin_c)
    def jeter_sel(self):
        if self.lk or self.ov or self.phase != "jeter" or len(self.sel) != 1:
            if self.phase == "jeter": self.cv.itemconfig(self.msg, text="Sélectionnez exactement 1 carte à jeter !")
            return
        if self.pris_def and not self.ouverts[0]:
            self.cv.itemconfig(self.msg, text="Ouverture à 51 pts requise ! Cliquez sur Rappeler."); return
        idx = next(iter(self.sel)); c = self.mains[0][idx]
        if self.pris_def and c == self.pris_def and len(self.mains[0]) > 1:
            self.cv.itemconfig(self.msg, text="Interdit de rejeter la carte prise de la défausse !"); return
        self.lk = True; x0, y0 = self.pos_main(idx, len(self.mains[0])); dx, dy = self.pos_def()
        self.mains[0].pop(idx); self.sel.clear(); self.maj()
        def fin_j():
            self.defausse.append(c); self.pris_def = None; self.snap = None
            if not self.mains[0]: return self.fin_manche(0)
            self.phase = "ia"; self.cv.itemconfig(self.msg, text="Tour de Ordi 1..."); self.maj(); self.r.after(450, lambda: self.tour_ia(1))
        self.anim_mouv([(c, x0, y0, dx, dy, True)], fin_j)
    def tour_ia(self, ia_i):
        if ia_i >= self.nb_j:
            self.phase = "piocher"; self.lk = False
            self.cv.itemconfig(self.msg, text="À vous ! Piochez (Paquet ou Défausse) !"); return self.maj()
        if not self.paq:
            if len(self.defausse) <= 1: return self.fin_manche(None)
            top = self.defausse.pop(); self.paq = self.defausse; self.defausse = [top]; random.shuffle(self.paq)
        main = self.mains[ia_i]; main.append(self.paq.pop())
        trouves, pts_ia, reste = [], 0, list(main)
        for r_len in (4, 3):
            ok = True
            while ok and len(reste) >= r_len:
                ok = False
                for cb in combinations(reste, r_len):
                    res = valid_meld(list(cb))
                    if res:
                        trouves.append(res); pts_ia += res[1]
                        for x in cb: reste.remove(x)
                        ok = True; break
        if trouves and (self.ouverts[ia_i] or pts_ia >= 51):
            self.ouverts[ia_i] = True; self.mains[ia_i] = reste; main = reste
            for res in trouves: self.melds.append({"type": res[0], "cards": res[2], "own": ia_i})
        if self.ouverts[ia_i] and len(main) > 1:
            for c in list(main):
                if len(main) <= 1: break
                for m in self.melds:
                    res = peut_completer(m, c)
                    if res:
                        m["cards"] = res[1][2]; main.remove(c)
                        if res[0] == "swap": main.append(res[2])
                        break
        if not main: return self.fin_manche(ia_i)
        main.sort(key=lambda x: pts_carte(x))
        c_jet = main.pop() if main[-1][1] != "★" else main.pop(0)
        x0, y0 = self.pos_ia(ia_i, 0, len(main) + 1); dx, dy = self.pos_def(); self.maj()
        def fin_ia():
            self.defausse.append(c_jet)
            if not main: return self.fin_manche(ia_i)
            suiv = f"Tour de Ordi {ia_i + 1}..." if ia_i + 1 < self.nb_j else f"Ordi {ia_i} jette {c_jet[0]}{c_jet[1]}. Piochez !"
            self.cv.itemconfig(self.msg, text=suiv); self.maj()
            self.r.after(400, lambda: self.tour_ia(ia_i + 1))
        self.anim_mouv([(c_jet, x0, y0, dx, dy, True)], fin_ia)
    def fin_manche(self, gagnant):
        self.lk = False; self.maj()
        lignes_pen = []
        for idx in range(self.nb_j):
            pen = 0 if gagnant == idx else (100 if not self.ouverts[idx] else sum(pts_carte(c) for c in self.mains[idx]))
            self.scores[idx] += pen
            nom = "Vous" if idx == 0 else f"Ordi {idx}"
            lignes_pen.append(f"{nom} : +{pen} pts (Total : {self.scores[idx]})")
        self.maj()
        tit = "RAMI ! Vous gagnez la manche !" if gagnant == 0 else (f"Ordi {gagnant} fait RAMI !" if gagnant else "Paquet épuisé !")
        msg = f"{tit}\n\n" + "\n".join(lignes_pen) + f"\n\n(Limite d'élimination : {self.obj} pts)"
        if any(s >= self.obj for s in self.scores):
            if self.sid is not None: self.ecrire_saves([x for x in self.lire_saves() if x.get("id") != self.sid])
            g_final = min(range(self.nb_j), key=lambda i: self.scores[i])
            res_f = "🏆 VICTOIRE FINALE !" if g_final == 0 else f"💻 Ordi {g_final} remporte la partie !"
            if messagebox.askyesno("Fin de partie", f"{res_f}\n\n{msg}\n\nNouvelle partie ?"): self.cfg()
            else: self.r.destroy()
        else:
            messagebox.showinfo("Manche terminée", msg); self.manche()

if __name__ == "__main__":
    r = tk.Tk(); Rami(r); r.attributes("-fullscreen", False); r.state("zoomed"); r.mainloop()
