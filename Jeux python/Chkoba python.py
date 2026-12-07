from itertools import combinations
import json, os, random, tkinter as tk
from tkinter import messagebox

SAVE_FILE = "chkoba_save.json"
COUL = ["♦", "♥", "♠", "♣"]
DIFF = {1: ("Paisible", "★"), 2: ("Facile", "★★"), 3: ("Moyen", "★★★"), 4: ("Difficile", "★★★★"), 5: ("Extrême", "★★★★★"), 6: ("Impossible", "★★★★★★")}
PIPS = {1: [(38, 56)], 2: [(38, 26), (38, 86)], 3: [(38, 22), (38, 56), (38, 90)], 4: [(23, 26), (53, 26), (23, 86), (53, 86)], 5: [(23, 26), (53, 26), (38, 56), (23, 86), (53, 86)], 6: [(23, 22), (53, 22), (23, 56), (53, 56), (23, 90), (53, 90)], 7: [(23, 22), (53, 22), (38, 39), (23, 56), (53, 56), (23, 90), (53, 90)]}

def prises(c, t):
    m = [[x] for x in t if x[0] == c[0]]
    return m or [list(b) for r in range(2, len(t) + 1) for b in combinations(t, r) if sum(x[0] for x in b) == c[0]]

def eval_ia(c, p, t, n, k):
    if not p: return (-90 if c == (7, "♦") else -30 if c[0] == 7 else -15 if c[1] == "♦" else 0) - (45 if n >= 5 and sum(x[0] for x in t) + c[0] <= 10 else 0)
    a = [c] + p
    return (100 if len(p) == len(t) and k else 0) + (80 if (7, "♦") in a else 0) + sum(25 for x in a if x[0] == 7 and x != (7, "♦")) + sum(12 for x in a if x[0] == 6) + sum(10 for x in a if x[1] == "♦") + len(a) * 3
def draw_card(cv, cx, cy, c, face=True, tag="c", sc=1.0):
    hw, hh = 38 * sc, 56 * sc
    x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
    P = lambda x, y: (x0 + x * sc, y0 + y * sc)
    cv.create_rectangle(x0 + 4 * sc, y0 + 5 * sc, x1 + 4 * sc, y1 + 5 * sc, fill="#162819", outline="", tags=tag)
    cv.create_rectangle(x0, y0, x1, y1, fill="#fff", outline="#111", width=max(1, int(2 * sc)), tags=tag)
    if not face:
        cv.create_rectangle(*P(5, 5), *P(71, 107), fill="#b91c1c", outline="#7f1d1d", tags=tag)
        for d in range(10, 105, 10): cv.create_line(*P(6, d), *P(70, d), fill="#fca5a5", dash=(2, 3), tags=tag)
        cv.create_oval(cx - 11 * sc, cy - 11 * sc, cx + 11 * sc, cy + 11 * sc, fill="#fef2f2", outline="#991b1b", width=max(1, int(2 * sc)), tags=tag)
        return
    v, cl = c; col = "#dc2626" if cl in ["♦", "♥"] else "#111"; w1 = max(1, int(sc))
    if v in PIPS:
        for px, py in PIPS[v]: cv.create_text(*P(px, py), text=cl, fill=col, font=("Georgia", max(10, int(17 * sc)), "bold"), tags=tag)
        return
    cv.create_rectangle(*P(4, 4), *P(72, 108), outline="#111", width=w1, tags=tag)
    lt = {8: "D", 9: "V", 10: "R"}[v]; fs = ("Georgia", max(7, int(10 * sc)), "bold")
    for px, py, t in [(12, 14, lt), (64, 98, lt), (12, 27, cl), (64, 85, cl)]: cv.create_text(*P(px, py), text=t, fill=col, font=fs, tags=tag)
    for s in (1, -1):
        Y = lambda y: 56 - s * (56 - y)
        cv.create_oval(*P(15, Y(32)), *P(61, Y(62)), fill="#15803d", outline="#111", width=w1, tags=tag)
        cv.create_oval(*P(18, Y(34)), *P(58, Y(60)), fill="#dc2626", outline="#111", width=w1, tags=tag)
        cv.create_polygon(*P(23, Y(34)), *P(53, Y(34)), *P(49, Y(43)), *P(27, Y(43)), fill="#facc15", outline="#111", width=w1, tags=tag)
        for kx in (30, 38, 46): cv.create_line(*P(kx, Y(34)), *P(kx, Y(43)), fill="#111", width=w1, tags=tag)
        cv.create_rectangle(*P(29, Y(43)), *P(47, Y(55)), fill="#fff", outline="#111", width=w1, tags=tag)
        cv.create_rectangle(*P(31, Y(46)), *P(45, Y(53)), fill="#facc15", outline="#111", width=w1, tags=tag)
        cv.create_oval(*P(25, Y(16)), *P(51, Y(34)), fill="#e5e7eb" if v == 10 else "#fef3c7", outline="#111", width=w1, tags=tag)
        cv.create_oval(*P(31, Y(17)), *P(45, Y(32)), fill="#fde68a", outline="#111", width=w1, tags=tag)
        for ex in (35, 41): cv.create_oval(*P(ex - 1, Y(22)), *P(ex + 1, Y(24)), fill="#111", tags=tag)
        if v == 10:
            cv.create_arc(*P(33, Y(25)), *P(43, Y(31)), start=180, extent=180, fill="#d1d5db", outline="#111", tags=tag)
            cv.create_polygon(*P(31, Y(18)), *P(33, Y(10)), *P(38, Y(15)), *P(43, Y(10)), *P(45, Y(18)), fill="#facc15", outline="#111", width=w1, tags=tag)
        elif v == 8:
            cv.create_polygon(*P(32, Y(17)), *P(35, Y(11)), *P(38, Y(15)), *P(41, Y(11)), *P(44, Y(17)), fill="#facc15", outline="#111", width=w1, tags=tag)
            cv.create_line(*P(55, Y(36)), *P(55, Y(25)), fill="#15803d", width=max(1, int(2 * sc)), tags=tag)
            cv.create_oval(*P(52, Y(20)), *P(58, Y(26)), fill="#dc2626", outline="#111", tags=tag)
        else:
            cv.create_polygon(*P(30, Y(18)), *P(33, Y(12)), *P(44, Y(12)), *P(46, Y(18)), fill="#dc2626", outline="#111", width=w1, tags=tag)
            cv.create_rectangle(*P(20, Y(36)), *P(26, Y(55)), fill="#1d4ed8", outline="#111", width=w1, tags=tag)
            cv.create_rectangle(*P(50, Y(36)), *P(56, Y(55)), fill="#1d4ed8", outline="#111", width=w1, tags=tag)
    cv.create_line(*P(16, 56), *P(60, 56), fill="#111", width=max(1, int(2 * sc)), tags=tag)
    cv.create_line(*P(20, 74), *P(56, 38), fill="#fff", width=max(2, int(4 * sc)), tags=tag)
    cv.create_line(*P(20, 74), *P(56, 38), fill="#111", width=w1, dash=(3, 2), tags=tag)
class Chkoba:
    def __init__(self, r):
        self.r = r; r.title("Chkoba"); r.geometry("960x720"); r.minsize(540, 720); self.fs = True; r.attributes("-fullscreen", True)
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
        cv_s = tk.Canvas(self.ov, bg="#3b1f0e", highlightthickness=0)
        sb = tk.Scrollbar(self.ov, orient="vertical", command=cv_s.yview)
        fr = tk.Frame(cv_s, bg="#3b1f0e")
        fr.bind("<Configure>", lambda e: cv_s.configure(scrollregion=cv_s.bbox("all")))
        cv_s.create_window((0, 0), window=fr, anchor="nw")
        cv_s.configure(yscrollcommand=sb.set)
        cv_s.pack(side="left", fill="both", expand=True, padx=6, pady=6); sb.pack(side="right", fill="y")
        for idx, d in enumerate(lst):
            nm, et = DIFF[d["niv"]]; dt = d.get("date", f"Partie #{idx + 1}")
            row = tk.Frame(fr, bg="#5c3a21", bd=2, relief="groove"); row.pack(fill="x", pady=4, padx=4)
            tk.Button(row, text=f"▶ {dt} | {d['tj']}-{d['tia']} (/{d['obj']}) | {et} {nm}", font=("Arial", 10, "bold"), width=38, bg="#d97706", fg="white", anchor="w", padx=8, command=lambda i=idx: self.charger(i)).pack(side="left", padx=4, pady=4)
            tk.Button(row, text="🗑", font=("Arial", 11, "bold"), width=3, bg="#b91c1c", fg="white", command=lambda i=idx: self.confirm_suppr(i)).pack(side="right", padx=4, pady=4)
    def cfg(self):
        self.clr(); self.r.configure(bg="#5c3a21"); self.cib = tk.IntVar(value=21); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="CHKOBA", font=("Georgia", 28, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=14)
        tk.Label(box, text="Objectif (écart 2 pts) :", font=("Arial", 12, "bold"), bg="#5c3a21", fg="#fef3c7").pack()
        fo = tk.Frame(box, bg="#5c3a21"); fo.pack(pady=10)
        for p in (11, 21, 31): tk.Radiobutton(fo, text=f"{p} pts", variable=self.cib, value=p, indicatoron=0, width=8, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706").pack(side="left", padx=6)
        for n, (nm, et) in DIFF.items(): tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=24, bg="#166534", fg="#facc15", command=lambda x=n: self.match(x)).pack(pady=4)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=16)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
    def sauver(self):
        from datetime import datetime
        lst = self.lire_saves()
        if self.sid is None: self.sid = int(datetime.now().timestamp() * 1000)
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "niv": self.niv, "obj": self.obj, "tj": self.tj, "tia": self.tia, "paq": self.paq, "tab": self.tab, "pj": self.pj, "pia": self.pia, "cj": self.cj, "cia": self.cia, "der": self.der, "mj": self.mj, "mia": self.mia}
        lst = [x for x in lst if x.get("id") != self.sid]
        lst.insert(0, data); self.ecrire_saves(lst)
    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id")
        self.niv, (self.nd, self.ed), self.obj, self.tj, self.tia = d["niv"], DIFF[d["niv"]], d["obj"], d["tj"], d["tia"]
        self.paq, self.tab, self.pj, self.pia = [tuple(x) for x in d["paq"]], [tuple(x) for x in d["tab"]], [tuple(x) for x in d["pj"]], [tuple(x) for x in d["pia"]]
        self.cj, self.cia, self.der = d["cj"], d["cia"], d["der"]
        self.mj, self.mia, self.lk = [tuple(x) for x in d["mj"]], [tuple(x) for x in d["mia"]], False
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="Partie reprise ! À vous !")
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
    def inv(self):
        if self.ov: return
        self.ov = tk.Frame(self.r, bg="#14532d", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=480, height=540)
        top = tk.Frame(self.ov, bg="#052e16"); top.pack(fill="x")
        dj, s7, s6 = sum(c[1] == "♦" for c in self.pj), sum(c[0] == 7 for c in self.pj), sum(c[0] == 6 for c in self.pj)
        tk.Label(top, text=f"Cartes:{len(self.pj)} | Dinari:{dj} | 7♦:{'Oui' if (7, '♦') in self.pj else 'Non'} | 7:{s7} | 6:{s6} | Chk:{self.cj}", font=("Arial", 9, "bold"), bg="#052e16", fg="#facc15", pady=8).pack(side="left", padx=8)
        tk.Button(top, text="✖", font=("Arial", 10, "bold"), bg="#b91c1c", fg="white", command=self.fermer_ov).pack(side="right", padx=6, pady=4)
        ci = tk.Canvas(self.ov, bg="#166534", highlightthickness=0); ci.pack(fill="both", expand=True, padx=6, pady=6)
        if not self.pj: ci.create_text(230, 220, text="Aucune carte prise pour le moment", fill="white", font=("Arial", 12, "bold"))
        for i, c in enumerate(self.pj): draw_card(ci, 52 + (i % 5) * 88, 65 + (i // 5) * 118, c, True, f"v{i}")
    def match(self, niv):
        self.niv, (self.nd, self.ed), self.obj, self.tj, self.tia = niv, DIFF[niv], self.cib.get(), 0, 0; self.manche()
    def dims(self):
        w = max(540, self.r.winfo_width()); h = max(620, self.r.winfo_height())
        sc = max(0.85, min(1.45, h / 720))
        return w, h, sc
    def init_plateau(self):
        self.clr()
        self.cv = tk.Canvas(self.r, bg="#854d27", highlightthickness=0)
        self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.redraw_all())
        tk.Button(self.r, text="⏸", font=("Arial", 14, "bold"), bg="#334155", fg="white", command=self.menu_pause).place(relx=0.985, y=14, anchor="ne", width=44, height=40)
        self.fp = tk.Frame(self.r, bg="#166534")
        self.r.update_idletasks()
        self.redraw_all()
    def redraw_all(self):
        if not self.cv: return
        w, h, sc = self.dims()
        self.cv.delete("bg")
        for i, x in enumerate(range(0, w + 70, 70)):
            self.cv.create_rectangle(x, 0, x + 70, h, fill="#8c5327" if i % 2 == 0 else "#7c4720", outline="#5c3314", width=2, tags="bg")
            for g in range(16, 62, 22): self.cv.create_line(x + g, 0, x + g + 4, h, fill="#6e3d19", dash=(18, 9), tags="bg")
        tx0, ty0, tx1, ty1 = w * 0.16, h * 0.295, w * 0.84, h * 0.705
        self.cv.create_rectangle(tx0, ty0, tx1, ty1, fill="#14532d", outline="#052e16", width=6, tags="bg")
        self.cv.create_rectangle(tx0 + 8, ty0 + 8, tx1 - 8, ty1 - 8, fill="#166534", outline="#86efac", dash=(8, 5), width=2, tags="bg")
        self.cv.create_rectangle(14, 14, 108, 194, fill="#3b1f0e", outline="#facc15", width=2, tags="bg")
        self.cv.create_text(61, 104, text=f"Score/ {self.obj}", fill="#fef3c7", angle=90, font=("Arial", 11, "bold"), tags="bg")
        self.tsia = self.cv.create_text(61, 34, text=str(self.tia), fill="#facc15", font=("Arial", 16, "bold"), tags="bg")
        self.tcia = self.cv.create_text(61, 55, text=f"★Chk: {self.cia}", fill="#fca5a5", font=("Arial", 9, "bold"), tags="bg")
        self.tsj = self.cv.create_text(61, 152, text=str(self.tj), fill="#facc15", font=("Arial", 16, "bold"), tags="bg")
        self.tcj = self.cv.create_text(61, 173, text=f"★Chk: {self.cj}", fill="#86efac", font=("Arial", 9, "bold"), tags="bg")
        for y, ic in [(h * 0.048, "🤖"), (h * 0.942, "🧑")]:
            self.cv.create_oval(w / 2 - 30, y - 30, w / 2 + 30, y + 30, fill="#38bdf8", outline="#e0f2fe", width=3, tags="bg")
            self.cv.create_oval(w / 2 - 24, y - 24, w / 2 + 24, y + 24, fill="white", outline="#0284c7", width=2, tags="bg")
            self.cv.create_text(w / 2, y, text=ic, font=("Arial", 22), tags="bg")
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w / 2, h * 0.262, text=cur_msg, fill="#fef08a", font=("Arial", 12, "bold"), tags=("bg", "msg"))
        self.maj()
    def manche(self):
        self.paq = [(v, c) for v in range(1, 11) for c in COUL]; random.shuffle(self.paq)
        self.tab, self.pj, self.pia, self.cj, self.cia, self.der, self.mj, self.mia, self.lk = [self.paq.pop() for _ in range(4)], [], [], 0, 0, None, [], [], True
        self.init_plateau(); self.donne()
    def pos_tab(self, idx, tot):
        w, h, _ = self.dims()
        cols = max(2, (tot + 1) // 2); col, row = idx % cols, idx // cols
        dx = min(190, w * 0.16) if tot <= 4 else min(130, w * 0.11)
        x0 = w / 2 - (cols - 1) * dx / 2
        y0 = h * 0.415 if tot > 2 else h * 0.50
        return x0 + col * dx, y0 + row * (h * 0.175)
    def pos_main(self, idx, joueur=True):
        w, h, _ = self.dims(); dx = min(115, w * 0.11)
        return w / 2 + (idx - 1) * dx, (h * 0.81 if joueur else h * 0.155)
    def pos_paq(self):
        w, h, _ = self.dims(); return w * 0.88, h * 0.50
    def pos_tas(self, joueur=True):
        w, h, _ = self.dims(); return max(68, w * 0.085), (h * 0.72 if joueur else h * 0.34)
    def draw_tas(self, x, y, nb, sc, joueur=False):
        if nb <= 0: return
        s = sc * 0.78; tgs = ("d", "tas_j") if joueur else "d"
        if nb > 2: draw_card(self.cv, x - 4, y - 4, None, False, tgs, s)
        draw_card(self.cv, x, y, None, False, tgs, s)
        self.cv.create_oval(x - 19, y - 19, x + 19, y + 19, fill="#d97706", outline="white", width=2, tags=tgs)
        self.cv.create_text(x, y, text=str(nb), fill="white", font=("Arial", 11, "bold"), tags=tgs)
        if joueur:
            self.cv.create_text(x, y + 52 * s, text="🎒 Voir", fill="#fef08a", font=("Arial", 9, "bold"), tags=tgs)
            self.cv.tag_bind("tas_j", "<Button-1>", lambda e: self.inv())
            self.cv.tag_bind("tas_j", "<Enter>", lambda e: self.cv.config(cursor="hand2"))
            self.cv.tag_bind("tas_j", "<Leave>", lambda e: self.cv.config(cursor=""))
    def maj(self):
        if not self.cv: return
        _, _, sc = self.dims(); self.cv.delete("d")
        self.cv.itemconfig(self.tsj, text=str(self.tj)); self.cv.itemconfig(self.tsia, text=str(self.tia))
        self.cv.itemconfig(self.tcj, text=f"★Chk: {self.cj}"); self.cv.itemconfig(self.tcia, text=f"★Chk: {self.cia}")
        self.draw_tas(*self.pos_tas(False), len(self.pia), sc, False)
        self.draw_tas(*self.pos_tas(True), len(self.pj), sc, True)
        if self.paq:
            px, py = self.pos_paq(); draw_card(self.cv, px, py, None, False, "d", sc)
            self.cv.create_oval(px - 22, py - 22, px + 22, py + 22, fill="#2563eb", outline="white", width=2, tags="d")
            self.cv.create_text(px, py, text=str(len(self.paq)), fill="white", font=("Arial", 13, "bold"), tags="d")
        for i in range(len(self.mia)): draw_card(self.cv, *self.pos_main(i, False), None, False, "d", sc)
        for i, c in enumerate(self.tab): draw_card(self.cv, *self.pos_tab(i, len(self.tab)), c, True, "d", sc)
        for i, c in enumerate(self.mj):
            tg = f"m{i}"; draw_card(self.cv, *self.pos_main(i, True), c, True, ("d", tg), sc); self.cv.tag_bind(tg, "<Button-1>", lambda e, x=i: self.clic(x))
        self.cv.tag_raise("msg")
    def anim_mouv(self, items, cb, st=0):
        if st > 7: self.cv.delete("a"); return cb()
        _, _, sc = self.dims(); self.cv.delete("a"); t = st / 7
        for c, x0, y0, x1, y1, f in items: draw_card(self.cv, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c, f, "a", sc)
        self.cv.tag_raise("msg")
        self.r.after(24, lambda: self.anim_mouv(items, cb, st + 1))
    def anim(self, st=0, k=0):
        if k >= 6: self.cv.delete("a"); self.lk = False; return self.maj()
        _, _, sc = self.dims(); px, py = self.pos_paq(); cx, cy = self.pos_main(k // 2, k % 2 == 0)
        self.cv.delete("a"); t = (st + 1) / 5
        draw_card(self.cv, px + (cx - px) * t, py + (cy - py) * t, None, False, "a", sc)
        self.cv.tag_raise("msg")
        self.r.after(18, lambda: self.anim(st + 1 if st < 4 else 0, k if st < 4 else k + 1))
    def donne(self):
        if not self.mj and not self.mia:
            if not self.paq: return self.fin()
            self.mj, self.mia = [self.paq.pop() for _ in range(3)], [self.paq.pop() for _ in range(3)]
            self.maj(); self.cv.itemconfig(self.msg, text="Distribution..."); self.anim()
        else: self.lk = False; self.maj()
    def clic(self, i):
        if self.lk or self.ov: return
        x0, y0 = self.pos_main(i, True); self.lk, cj = True, self.mj.pop(i); pri = prises(cj, self.tab); self.maj()
        if not pri:
            tx, ty = self.pos_tab(len(self.tab), len(self.tab) + 1)
            self.cv.itemconfig(self.msg, text=f"Vous posez {cj[0]}{cj[1]}")
            self.anim_mouv([(cj, x0, y0, tx, ty, True)], lambda: (self.tab.append(cj), self.maj(), self.r.after(400, self.ia)))
        elif len(pri) == 1: self.prise_j(cj, pri[0], x0, y0)
        else:
            self.cv.itemconfig(self.msg, text="Choisissez votre prise :")
            for w in self.fp.winfo_children(): w.destroy()
            for p in pri: tk.Button(self.fp, text="+".join(f"{c[0]}{c[1]}" for c in p), bg="#facc15", font=("Arial", 10, "bold"), command=lambda pr=p: self.prise_j(cj, pr, x0, y0)).pack(side="left", padx=4)
            self.fp.place(relx=0.5, rely=0.71, anchor="n")
    def prise_j(self, cj, pr, x0, y0):
        for w in self.fp.winfo_children(): w.destroy()
        self.fp.place_forget(); tx, ty = self.pos_tas(True)
        mvs = [(cj, x0, y0, tx, ty, True)] + [(c, *self.pos_tab(self.tab.index(c), len(self.tab)), tx, ty, True) for c in pr]
        for c in pr: self.tab.remove(c)
        self.maj()
        def fin_p():
            self.pj.extend([cj] + pr); self.der = "j"
            if not self.tab and (self.paq or self.mia): self.cj += 1; self.cv.itemconfig(self.msg, text="*** CHKOBA POUR VOUS ! (+1) ***")
            else: self.cv.itemconfig(self.msg, text=f"Pris : {len(pr)} carte(s)")
            self.maj(); self.r.after(500, self.ia)
        self.anim_mouv(mvs, fin_p)
    def ia(self):
        chk = bool(self.paq or self.mj); cps = [(i, c, p) for i, c in enumerate(self.mia) for p in (prises(c, self.tab) or [None])]
        if self.niv == 1: ch = random.choice([c for c in cps if not c[2]] or cps) if random.random() < 0.7 else random.choice(cps)
        elif self.niv == 2: ch = random.choice(cps)
        elif self.niv == 3: ch = max([c for c in cps if c[2]], key=lambda x: len(x[2]), default=random.choice(cps))
        else:
            ev = sorted([(eval_ia(cp[1], cp[2], self.tab, self.niv, chk) - (35 if self.niv == 6 and cp[2] and 0 < sum(c[0] for c in self.tab if c not in cp[2]) <= 10 else 0), cp) for cp in cps], key=lambda x: x[0], reverse=True)
            ch = ev[1][1] if (self.niv == 4 and len(ev) > 1 and random.random() < 0.25) else ev[0][1]
        i, cia, pia = ch; x0, y0 = self.pos_main(i, False); self.mia.pop(i)
        if self.niv == 6 and not pia and self.paq and random.random() < 0.35:
            for k, cp in enumerate(self.paq):
                if prises(cp, self.tab): self.paq[k], cia = cia, cp; pia = max(prises(cia, self.tab), key=len); break
        if not pia:
            tx, ty = self.pos_tab(len(self.tab), len(self.tab) + 1); self.maj()
            self.cv.itemconfig(self.msg, text=f"Ordi ({self.ed}) pose {cia[0]}{cia[1]}")
            self.anim_mouv([(cia, x0, y0, tx, ty, True)], lambda: (self.tab.append(cia), self.cv.itemconfig(self.msg, text=f"Ordi pose {cia[0]}{cia[1]}. À vous !"), self.donne()))
        else:
            tx, ty = self.pos_tas(False)
            mvs = [(cia, x0, y0, tx, ty, True)] + [(c, *self.pos_tab(self.tab.index(c), len(self.tab)), tx, ty, True) for c in pia]
            for c in pia: self.tab.remove(c)
            self.maj(); self.cv.itemconfig(self.msg, text=f"Ordi mange avec {cia[0]}{cia[1]}...")
            def fin_ia():
                self.pia.extend([cia] + pia); self.der = "ia"
                if not self.tab and chk: self.cia += 1; self.cv.itemconfig(self.msg, text="*** CHKOBA ORDI ! *** À vous !")
                else: self.cv.itemconfig(self.msg, text=f"Ordi prend {len(pia)} carte(s) avec {cia[0]}{cia[1]}. À vous !")
                self.donne()
            self.anim_mouv(mvs, fin_ia)
    def fin(self):
        if self.tab: (self.pj if self.der == "j" else self.pia).extend(self.tab); self.tab.clear()
        self.maj()
        pj, pia = self.cj + (len(self.pj) > len(self.pia)), self.cia + (len(self.pia) > len(self.pj))
        dj, dia = sum(c[1] == "♦" for c in self.pj), sum(c[1] == "♦" for c in self.pia)
        pj, pia = pj + (dj > dia) + ((7, "♦") in self.pj), pia + (dia > dj) + ((7, "♦") not in self.pj)
        sj, sia, xj, xia = sum(c[0] == 7 for c in self.pj), sum(c[0] == 7 for c in self.pia), sum(c[0] == 6 for c in self.pj), sum(c[0] == 6 for c in self.pia)
        pj, pia = pj + ((sj, xj) > (sia, xia)), pia + ((sia, xia) > (sj, xj))
        self.tj, self.tia = self.tj + pj, self.tia + pia; self.maj()
        msg = f"Manche: +{pj} Vous | +{pia} Ordi\nCartes: {len(self.pj)}-{len(self.pia)} | Dinari: {dj}-{dia}\n7♦: {'Vous' if (7, '♦') in self.pj else 'Ordi'} | Bermila: {sj}x7,{xj}x6 vs {sia}x7,{xia}x6\nChkoba: {self.cj}-{self.cia}\n\nTOTAL: Vous {self.tj} - {self.tia} Ordi (Obj:{self.obj})"
        if (self.tj >= self.obj or self.tia >= self.obj) and abs(self.tj - self.tia) >= 2:
            if self.sid is not None: self.ecrire_saves([x for x in self.lire_saves() if x.get("id") != self.sid])
            if messagebox.askyesno("Fin", f"{'VICTOIRE FINALE !' if self.tj > self.tia else 'DÉFAITE FINALE !'}\n\n{msg}\n\nNouvelle partie ?"): self.cfg()
            else: self.r.destroy()
        else: messagebox.showinfo("Manche suivante", msg + ("\n(Écart < 2 pts : prolongation !)" if (self.tj >= self.obj or self.tia >= self.obj) else "")); self.manche()

_c1, _m1, _j1, _i1, _d1 = Chkoba.cfg, Chkoba.match, Chkoba.maj, Chkoba.ia, Chkoba.donne

def _chk_cfg(self):
    _c1(self); self.nb_j = tk.IntVar(value=getattr(self, "_nb", 2)); b = self.r.winfo_children()[0]
    f = tk.Frame(b, bg="#5c3a21"); f.pack(before=b.winfo_children()[3], pady=4)
    for n, t in [(2, "2 Joueurs (1v1)"), (4, "4 Joueurs (2v2)")]:
        tk.Radiobutton(f, text=t, variable=self.nb_j, value=n, indicatoron=0, width=15, font=("Arial", 10, "bold"), bg="#1e3a8a", fg="white", selectcolor="#d97706").pack(side="left", padx=4)

def _pos_seat4(self, seat, idx):
    w, h, _ = self.dims()
    if seat == 0: return self.pos_main(idx, True)
    if seat == 2: return w / 2 + (idx - 1) * min(95, w * 0.09), h * 0.145
    if seat == 1: return w * 0.085, h * 0.42 + (idx - 1) * 58
    return w * 0.915, h * 0.42 + (idx - 1) * 58

def _chk_maj4(self):
    if getattr(self, "_nb", 2) != 4 or not hasattr(self, "m4"): return _j1(self)
    self.mia = []
    _j1(self)
    w, h, sc = self.dims()
    if self.paq:
        self.cv.delete("d")
        self.cv.itemconfig(self.tsj, text=str(self.tj)); self.cv.itemconfig(self.tsia, text=str(self.tia))
        self.cv.itemconfig(self.tcj, text=f"★Chk: {self.cj}"); self.cv.itemconfig(self.tcia, text=f"★Chk: {self.cia}")
        self.draw_tas(*self.pos_tas(False), len(self.pia), sc, False); self.draw_tas(*self.pos_tas(True), len(self.pj), sc, True)
        px, py = w * 0.82, h * 0.64; draw_card(self.cv, px, py, None, False, "d", sc * 0.72)
        self.cv.create_oval(px - 17, py - 17, px + 17, py + 17, fill="#2563eb", outline="white", width=2, tags="d")
        self.cv.create_text(px, py, text=str(len(self.paq)), fill="white", font=("Arial", 10, "bold"), tags="d")
        for i, c in enumerate(self.tab): draw_card(self.cv, *self.pos_tab(i, len(self.tab)), c, True, "d", sc)
        for i, c in enumerate(self.mj):
            tg = f"m{i}"; draw_card(self.cv, *self.pos_main(i, True), c, True, ("d", tg), sc); self.cv.tag_bind(tg, "<Button-1>", lambda e, x=i: self.clic(x))
    for seat, nom, col, lx, ly in [(2, "Nord (Allié)", "#86efac", w * 0.5, h * 0.018), (1, "Ouest", "#fca5a5", w * 0.085, h * 0.25), (3, "Est", "#fca5a5", w * 0.915, h * 0.25)]:
        self.cv.create_text(lx, ly, text=nom, fill=col, font=("Arial", 10, "bold"), tags="d")
        for i in range(len(self.m4[seat])):
            draw_card(self.cv, *_pos_seat4(self, seat, i), None, False, "d", sc * 0.72)
    self.cv.tag_raise("msg")

def _chk_m(self, niv):
    self._nb = self.nb_j.get()
    if self._nb == 2: return _m1(self, niv)
    self.niv, (self.nd, self.ed), self.obj, self.tj, self.tia = niv, DIFF[niv], self.cib.get(), 0, 0
    self.paq = [(v, c) for v in range(1, 11) for c in COUL]; random.shuffle(self.paq)
    self.tab, self.pj, self.pia, self.cj, self.cia, self.der, self.lk = [self.paq.pop() for _ in range(4)], [], [], 0, 0, None, False
    self.m4 = [[self.paq.pop() for _ in range(3)] for _ in range(4)]
    self.mj, self.mia = self.m4[0], []
    self.init_plateau(); self.cv.itemconfig(self.msg, text="4 Joueurs : Vous + Nord (Allié) vs Ouest + Est — À vous !"); self.maj()

def _chk_tour4(self, seat=1):
    if seat > 3:
        if not self.mj and not any(self.m4[1:]):
            if not self.paq: return self.fin()
            for s in range(4): self.m4[s] = [self.paq.pop() for _ in range(3)]
            self.mj = self.m4[0]
        self.lk = False; self.cv.itemconfig(self.msg, text="À vous de jouer (Sud) !"); return self.maj()
    m = self.m4[seat]
    if not m: return _chk_tour4(self, seat + 1)
    noms = {1: "Ouest", 2: "Nord (Allié)", 3: "Est"}
    chk = bool(self.paq or any(self.m4[s] for s in range(4) if s != seat))
    cps = [(i, c, p) for i, c in enumerate(m) for p in (prises(c, self.tab) or [None])]
    i, cia, pia = max(cps, key=lambda x: eval_ia(x[1], x[2], self.tab, self.niv, chk))
    x0, y0 = _pos_seat4(self, seat, i); m.pop(i); self.maj()
    if not pia:
        tx, ty = self.pos_tab(len(self.tab), len(self.tab) + 1)
        self.cv.itemconfig(self.msg, text=f"{noms[seat]} pose {cia[0]}{cia[1]}")
        self.anim_mouv([(cia, x0, y0, tx, ty, True)], lambda: (self.tab.append(cia), self.maj(), self.r.after(350, lambda: _chk_tour4(self, seat + 1))))
    else:
        allie = (seat == 2); tx, ty = self.pos_tas(allie)
        mvs = [(cia, x0, y0, tx, ty, True)] + [(c, *self.pos_tab(self.tab.index(c), len(self.tab)), tx, ty, True) for c in pia]
        for c in pia: self.tab.remove(c)
        self.maj()
        def fin_s():
            (self.pj if allie else self.pia).extend([cia] + pia); self.der = "j" if allie else "ia"
            if not self.tab and chk:
                if allie: self.cj += 1; self.cv.itemconfig(self.msg, text="*** CHKOBA NORD (ALLIÉ) ! (+1) ***")
                else: self.cia += 1; self.cv.itemconfig(self.msg, text=f"*** CHKOBA {noms[seat].upper()} ! ***")
            else: self.cv.itemconfig(self.msg, text=f"{noms[seat]} prend avec {cia[0]}{cia[1]}")
            self.maj(); self.r.after(400, lambda: _chk_tour4(self, seat + 1))
        self.anim_mouv(mvs, fin_s)

Chkoba.cfg, Chkoba.match, Chkoba.maj = _chk_cfg, _chk_m, _chk_maj4
Chkoba.ia = lambda self: _chk_tour4(self, 1) if getattr(self, "_nb", 2) == 4 else _i1(self)

if __name__ == "__main__":
    r = tk.Tk(); Chkoba(r); r.attributes("-fullscreen", False); r.state("zoomed"); r.mainloop()