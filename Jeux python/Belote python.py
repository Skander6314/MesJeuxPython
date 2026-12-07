from datetime import datetime
import json, os, random, tkinter as tk
from tkinter import messagebox

SAVE_FILE = "belote_save.json"
COUL = ["♦", "♥", "♠", "♣"]
J_NOMS = ["Sud", "Ouest", "Nord", "Est"]
DIFF = {1: ("Paisible", "★"), 2: ("Facile", "★★"), 3: ("Moyen", "★★★"), 4: ("Difficile", "★★★★"), 5: ("Extrême", "★★★★★"), 6: ("Impossible", "★★★★★★")}
PIPS = {1: [(38, 56)], 7: [(23, 22), (53, 22), (38, 39), (23, 56), (53, 56), (23, 90), (53, 90)], 8: [(23, 20), (53, 20), (38, 38), (23, 56), (53, 56), (38, 74), (23, 92), (53, 92)], 9: [(23, 20), (53, 20), (23, 44), (53, 44), (38, 56), (23, 68), (53, 68), (23, 92), (53, 92)], 10: [(23, 20), (53, 20), (38, 32), (23, 44), (53, 44), (23, 68), (53, 68), (38, 80), (23, 92), (53, 92)]}
ORD_A = {7: 0, 8: 1, 12: 2, 13: 3, 10: 4, 1: 5, 9: 6, 11: 7}
ORD_N = {7: 0, 8: 1, 9: 2, 11: 3, 12: 4, 13: 5, 10: 6, 1: 7}
PTS_A = {7: 0, 8: 0, 12: 3, 13: 4, 10: 10, 1: 11, 9: 14, 11: 20}
PTS_N = {7: 0, 8: 0, 9: 0, 11: 2, 12: 3, 13: 4, 10: 10, 1: 11}

def pts_b(c, atout):
    return PTS_A[c[0]] if c[1] == atout else PTS_N[c[0]]

def force_b(c, dem, atout):
    if c[1] == atout: return 100 + ORD_A[c[0]]
    if c[1] == dem: return 50 + ORD_N[c[0]]
    return -1

def gagnant_pli(pli, atout):
    dem = pli[0][1][1]
    return max(pli, key=lambda x: force_b(x[1], dem, atout))[0]

def coups_belote(main, pli, atout):
    if not pli: return list(main)
    dem = pli[0][1][1]
    g_act = gagnant_pli(pli, atout)
    part_maitre = (g_act == (pli[-1][0] + 2) % 4) if len(pli) >= 2 else False
    meme_c = [c for c in main if c[1] == dem]
    if meme_c:
        if dem == atout:
            max_f = max(force_b(c, dem, atout) for _, c in pli if c[1] == atout)
            plus_fort = [c for c in meme_c if force_b(c, dem, atout) > max_f]
            return plus_fort or meme_c
        return meme_c
    if part_maitre: return list(main)
    atouts = [c for c in main if c[1] == atout]
    if atouts:
        atouts_pli = [c for _, c in pli if c[1] == atout]
        if atouts_pli:
            max_f = max(force_b(c, dem, atout) for c in atouts_pli)
            surcoupe = [c for c in atouts if force_b(c, dem, atout) > max_f]
            return surcoupe or atouts
        return atouts
    return list(main)
def draw_card(cv, cx, cy, c, face=True, tag="c", sc=1.0, sel=False):
    hw, hh = 38 * sc, 56 * sc
    if sel: cy -= 14 * sc
    x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
    P = lambda x, y: (x0 + x * sc, y0 + y * sc)
    cv.create_rectangle(x0 + 4 * sc, y0 + 5 * sc, x1 + 4 * sc, y1 + 5 * sc, fill="#162819", outline="", tags=tag)
    cv.create_rectangle(x0, y0, x1, y1, fill="#fff", outline="#facc15" if sel else "#111", width=max(2 if sel else 1, int((3 if sel else 2) * sc)), tags=tag)
    if not face:
        cv.create_rectangle(*P(5, 5), *P(71, 107), fill="#1d4ed8", outline="#1e3a8a", tags=tag)
        for d in range(10, 105, 10): cv.create_line(*P(6, d), *P(70, d), fill="#93c5fd", dash=(2, 3), tags=tag)
        cv.create_oval(cx - 11 * sc, cy - 11 * sc, cx + 11 * sc, cy + 11 * sc, fill="#eff6ff", outline="#1e40af", width=max(1, int(2 * sc)), tags=tag)
        return
    v, cl = c; col = "#dc2626" if cl in ["♦", "♥"] else "#111"; w1 = max(1, int(sc))
    lt = {1: "A", 11: "V", 12: "D", 13: "R"}.get(v, str(v)); fs = ("Georgia", max(7, int(10 * sc)), "bold")
    for px, py, t in [(11, 13, lt), (65, 99, lt), (11, 26, cl), (65, 86, cl)]: cv.create_text(*P(px, py), text=t, fill=col, font=fs, tags=tag)
    if v in PIPS:
        for px, py in PIPS[v]: cv.create_text(*P(px, py), text=cl, fill=col, font=("Georgia", max(8, int(14 * sc)), "bold"), tags=tag)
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
        if v in (12, 13): cv.create_polygon(*P(31, Y(18)), *P(33, Y(10)), *P(38, Y(15)), *P(43, Y(10)), *P(45, Y(18)), fill="#facc15", outline="#111", width=w1, tags=tag)
        else: cv.create_polygon(*P(30, Y(18)), *P(33, Y(12)), *P(44, Y(12)), *P(46, Y(18)), fill="#dc2626", outline="#111", width=w1, tags=tag)
    cv.create_line(*P(17, 56), *P(59, 56), fill="#111", width=max(1, int(2 * sc)), tags=tag)
class Belote:
    def __init__(self, r):
        self.r = r; r.title("Belote (Belatout)"); r.geometry("1080x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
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
            nm, et = DIFF[d["niv"]]; dt = d.get("date", f"Partie #{idx + 1}")
            row = tk.Frame(fr, bg="#5c3a21", bd=2, relief="groove"); row.pack(fill="x", pady=4, padx=4)
            tk.Button(row, text=f"▶ {dt} | NS {d['tns']}-{d['teo']} EO (/{d['obj']}) | {et} {nm}", font=("Arial", 10, "bold"), width=38, bg="#d97706", fg="white", anchor="w", padx=8, command=lambda i=idx: self.charger(i)).pack(side="left", padx=4, pady=4)
            tk.Button(row, text="🗑", font=("Arial", 11, "bold"), width=3, bg="#b91c1c", fg="white", command=lambda i=idx: self.confirm_suppr(i)).pack(side="right", padx=4, pady=4)
    def cfg(self):
        self.clr(); self.r.configure(bg="#5c3a21"); self.cib = tk.IntVar(value=1000); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="BELOTE (BELATOUT)", font=("Georgia", 28, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=14)
        tk.Label(box, text="Objectif (pts) :", font=("Arial", 12, "bold"), bg="#5c3a21", fg="#fef3c7").pack()
        fo = tk.Frame(box, bg="#5c3a21"); fo.pack(pady=10)
        for p in (500, 1000, 1500): tk.Radiobutton(fo, text=f"{p} pts", variable=self.cib, value=p, indicatoron=0, width=8, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706").pack(side="left", padx=6)
        for n, (nm, et) in DIFF.items(): tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=24, bg="#166534", fg="#facc15", command=lambda x=n: self.match(x)).pack(pady=4)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=16)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
    def sauver(self):
        lst = self.lire_saves()
        if self.sid is None: self.sid = int(datetime.now().timestamp() * 1000)
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "niv": self.niv, "obj": self.obj, "tns": self.tns, "teo": self.teo, "donneur": self.donneur, "atout": self.atout, "preneur": self.preneur, "mains": self.mains, "pli": self.pli, "tour": self.tour, "pns": self.pns, "peo": self.peo, "bns": self.bns, "beo": self.beo, "bel_done": self.bel_done}
        lst = [x for x in lst if x.get("id") != self.sid]; lst.insert(0, data); self.ecrire_saves(lst)
    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id")
        self.niv, (self.nd, self.ed), self.obj, self.tns, self.teo = d["niv"], DIFF[d["niv"]], d["obj"], d["tns"], d["teo"]
        self.donneur, self.atout, self.preneur = d["donneur"], d["atout"], d["preneur"]
        self.mains = [[tuple(c) for c in m] for m in d["mains"]]
        self.pli = [(j, tuple(c)) for j, c in d["pli"]]; self.tour = d["tour"]
        self.pns, self.peo, self.bns, self.beo, self.bel_done = d["pns"], d["peo"], d["bns"], d["beo"], d["bel_done"]
        self.phase, self.lk = "jeu", False; self.init_plateau(); self.maj()
        if self.tour != 0: self.r.after(500, self.ia_joue)
    def menu_pause(self):
        if self.lk or self.ov: return
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=340, height=340)
        tk.Label(self.ov, text="⏸ PAUSE", font=("Georgia", 18, "bold"), bg="#3b1f0e", fg="#facc15").pack(pady=14)
        tk.Button(self.ov, text="▶ Reprendre", font=("Arial", 11, "bold"), width=24, bg="#166534", fg="white", command=self.fermer_ov).pack(pady=4)
        tk.Button(self.ov, text="⛶ Plein écran / Fenêtre", font=("Arial", 11, "bold"), width=24, bg="#475569", fg="white", command=self.toggle_fs).pack(pady=4)
        tk.Button(self.ov, text="↻ Recommencer", font=("Arial", 11, "bold"), width=24, bg="#2563eb", fg="white", command=lambda: self.match(self.niv)).pack(pady=4)
        if hasattr(self, "phase") and self.phase == "jeu":
            tk.Button(self.ov, text="💾 Quitter et sauvegarder", font=("Arial", 11, "bold"), width=24, bg="#d97706", fg="white", command=lambda: (self.sauver(), self.cfg())).pack(pady=4)
        tk.Button(self.ov, text="✖ Quitter sans sauvegarder", font=("Arial", 11, "bold"), width=24, bg="#b91c1c", fg="white", command=self.cfg).pack(pady=4)
    def match(self, niv):
        self.niv, (self.nd, self.ed), self.obj, self.tns, self.teo, self.donneur = niv, DIFF[niv], self.cib.get(), 0, 0, 3; self.manche()
    def dims(self):
        w = max(680, self.r.winfo_width()); h = max(620, self.r.winfo_height())
        return w, h, max(0.76, min(1.3, h / 740))
    def init_plateau(self):
        self.clr(); self.cv = tk.Canvas(self.r, bg="#854d27", highlightthickness=0); self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.redraw_all())
        tk.Button(self.r, text="⏸", font=("Arial", 14, "bold"), bg="#334155", fg="white", command=self.menu_pause).place(relx=0.985, y=14, anchor="ne", width=44, height=40)
        self.fb_ench = tk.Frame(self.r, bg="#14532d", bd=3, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.r.update_idletasks(); self.redraw_all()
    def redraw_all(self):
        if not self.cv: return
        w, h, _ = self.dims(); self.cv.delete("bg")
        for i, x in enumerate(range(0, w + 70, 70)):
            self.cv.create_rectangle(x, 0, x + 70, h, fill="#8c5327" if i % 2 == 0 else "#7c4720", outline="#5c3314", width=2, tags="bg")
            for g in range(16, 62, 22): self.cv.create_line(x + g, 0, x + g + 4, h, fill="#6e3d19", dash=(18, 9), tags="bg")
        tx0, ty0, tx1, ty1 = w * 0.14, h * 0.24, w * 0.72, h * 0.74
        self.cv.create_rectangle(tx0, ty0, tx1, ty1, fill="#14532d", outline="#052e16", width=6, tags="bg")
        self.cv.create_rectangle(tx0 + 8, ty0 + 8, tx1 - 8, ty1 - 8, fill="#166534", outline="#86efac", dash=(8, 5), width=2, tags="bg")
        bx0, by0, bx1, by1 = w * 0.75, h * 0.18, w * 0.97, h * 0.62
        self.cv.create_rectangle(bx0, by0, bx1, by1, fill="#f8fafc", outline="#1e293b", width=3, tags="bg")
        self.cv.create_text((bx0 + bx1) / 2, by0 + 18, text="FEUILLE BELATOUT", fill="#1e3a8a", font=("Arial", 10, "bold"), tags="bg")
        self.cv.create_line(bx0, by0 + 34, bx1, by0 + 34, fill="#94a3b8", tags="bg")
        c1, c2, c3 = bx0 + (bx1 - bx0) * 0.34, bx0 + (bx1 - bx0) * 0.67, bx1
        self.cv.create_line(c1, by0 + 34, c1, by1, fill="#94a3b8", tags="bg"); self.cv.create_line(c2, by0 + 34, c2, by1, fill="#94a3b8", tags="bg")
        self.cv.create_text((bx0 + c1) / 2, by0 + 50, text="Nord-Sud", fill="#dc2626", font=("Arial", 9, "bold"), tags="bg")
        self.cv.create_text((c2 + c3) / 2, by0 + 50, text="Est-Ouest", fill="#1e293b", font=("Arial", 9, "bold"), tags="bg")
        for k, lbl in enumerate(["Levées", "Belote", "Total", "Marques", "Contrat"]):
            y = by0 + 82 + k * 42; self.cv.create_line(bx0, y - 20, bx1, y - 20, fill="#cbd5e1", tags="bg")
            self.cv.create_text((c1 + c2) / 2, y, text=lbl, fill="#334155", font=("Arial", 9, "bold"), tags="bg")
        self.t_tbl = {}
        for k in range(4):
            y = by0 + 82 + k * 42
            self.t_tbl[f"ns_{k}"] = self.cv.create_text((bx0 + c1) / 2, y, text="0", fill="#111", font=("Arial", 10, "bold"), tags="bg")
            self.t_tbl[f"eo_{k}"] = self.cv.create_text((c2 + c3) / 2, y, text="0", fill="#111", font=("Arial", 10, "bold"), tags="bg")
        self.t_contrat = self.cv.create_text((bx0 + bx1) / 2, by0 + 250, text="-", fill="#166534", font=("Arial", 10, "bold"), tags="bg")
        for lbl, x, y, col in [("Nord (Partenaire)", w * 0.43, h * 0.04, "#86efac"), ("Sud (Vous)", w * 0.43, h * 0.96, "#facc15"), ("Ouest", w * 0.06, h * 0.49, "#fca5a5"), ("Est", w * 0.72, h * 0.21, "#fca5a5")]:
            self.cv.create_text(x, y, text=lbl, fill=col, font=("Arial", 10, "bold"), tags="bg")
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w * 0.43, h * 0.21, text=cur_msg, fill="#fef08a", font=("Arial", 11, "bold"), tags=("bg", "msg"))
        self.maj()
    def manche(self):
        self.donneur = (self.donneur + 1) % 4
        paq = [(v, c) for v in [1, 7, 8, 9, 10, 11, 12, 13] for c in COUL]; random.shuffle(paq)
        self.mains = [paq[i * 5:(i + 1) * 5] for i in range(4)]; self.reste_paq = paq[20:]
        self.retourne = self.reste_paq.pop(0); self.atout = None; self.preneur = None
        self.pli = []; self.pns = 0; self.peo = 0; self.bns = 0; self.beo = 0; self.bel_done = [False] * 4
        self.phase = "ench1"; self.tour = (self.donneur + 1) % 4; self.ench_cnt = 0; self.lk = False
        self.trier_sud(); self.init_plateau(); self.enchere_step()
    def trier_sud(self):
        ord_map = ORD_A if self.atout else ORD_N
        self.mains[0].sort(key=lambda c: (COUL.index(c[1]), ORD_A[c[0]] if c[1] == self.atout else ord_map[c[0]]))
    def pos_pli_j(self, j):
        w, h, _ = self.dims(); cx, cy = w * 0.43, h * 0.49
        return [(cx, cy + 52), (cx - 72, cy), (cx, cy - 52), (cx + 72, cy)][j]
    def maj(self):
        if not self.cv or not hasattr(self, "t_tbl"): return
        w, h, sc = self.dims(); self.cv.delete("d")
        vals = {"ns_0": self.pns, "eo_0": self.peo, "ns_1": self.bns, "eo_1": self.beo, "ns_2": self.pns + self.bns, "eo_2": self.peo + self.beo, "ns_3": f"{self.tns}/{self.obj}", "eo_3": f"{self.teo}/{self.obj}"}
        for k, v in vals.items(): self.cv.itemconfig(self.t_tbl[k], text=str(v))
        self.cv.itemconfig(self.t_contrat, text=f"{J_NOMS[self.preneur]} : {self.atout}" if self.atout else "Enchères...")
        for i in range(len(self.mains[2])): draw_card(self.cv, w * 0.43 + (i - (len(self.mains[2]) - 1) / 2) * 34, h * 0.12, None, False, "d", sc * 0.68)
        for i in range(len(self.mains[1])): draw_card(self.cv, w * 0.06, h * 0.36 + i * 24, None, False, "d", sc * 0.62)
        for i in range(len(self.mains[3])): draw_card(self.cv, w * 0.68, h * 0.36 + i * 24, None, False, "d", sc * 0.62)
        if self.phase in ("ench1", "ench2") and self.retourne:
            draw_card(self.cv, w * 0.43, h * 0.49, self.retourne, True, "d", sc * 0.9)
        for j, c in self.pli: draw_card(self.cv, *self.pos_pli_j(j), c, True, "d", sc * 0.85)
        leg = coups_belote(self.mains[0], self.pli, self.atout) if (self.phase == "jeu" and self.tour == 0 and not self.lk) else []
        span = min(w * 0.56, max(1, len(self.mains[0]) - 1) * 52)
        for i, c in enumerate(self.mains[0]):
            x = w * 0.43 - span / 2 + i * (span / max(1, len(self.mains[0]) - 1) if len(self.mains[0]) > 1 else 0)
            tg = f"s{i}"; draw_card(self.cv, x, h * 0.84, c, True, ("d", tg), sc * 0.9, c in leg)
            self.cv.tag_bind(tg, "<Button-1>", lambda e, idx=i: self.clic_carte(idx))
        self.cv.tag_raise("msg")
    def anim_mouv(self, c, x0, y0, x1, y1, cb, st=0):
        if st > 6: self.cv.delete("a"); return cb()
        _, _, sc = self.dims(); self.cv.delete("a"); t = st / 6
        draw_card(self.cv, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c, True, "a", sc * 0.85)
        self.r.after(20, lambda: self.anim_mouv(c, x0, y0, x1, y1, cb, st + 1))
    def enchere_step(self):
        for w in self.fb_ench.winfo_children(): w.destroy()
        self.fb_ench.place_forget(); self.maj()
        if self.tour == 0:
            self.cv.itemconfig(self.msg, text=f"Enchères ({'Tour 1' if self.phase=='ench1' else 'Tour 2'}) : À vous !")
            if self.phase == "ench1":
                tk.Button(self.fb_ench, text=f"✔ Prendre {self.retourne[1]}", font=("Arial", 10, "bold"), bg="#166534", fg="#facc15", command=lambda: self.valider_contrat(0, self.retourne[1])).pack(side="left", padx=6, pady=6)
            else:
                for cl in COUL:
                    if cl != self.retourne[1]:
                        tk.Button(self.fb_ench, text=cl, font=("Arial", 12, "bold"), bg="#166534", fg="white", width=4, command=lambda c=cl: self.valider_contrat(0, c)).pack(side="left", padx=4, pady=6)
            tk.Button(self.fb_ench, text="✖ Passer", font=("Arial", 10, "bold"), bg="#b91c1c", fg="white", command=self.passer_ench).pack(side="left", padx=6, pady=6)
            self.fb_ench.place(relx=0.43, rely=0.66, anchor="center")
        else:
            self.cv.itemconfig(self.msg, text=f"Enchères : {J_NOMS[self.tour]} réfléchit...")
            self.r.after(450, self.ia_enchere)
    def passer_ench(self):
        self.ench_cnt += 1
        if self.ench_cnt >= 4:
            if self.phase == "ench1": self.phase = "ench2"; self.ench_cnt = 0; self.tour = (self.donneur + 1) % 4; return self.enchere_step()
            self.cv.itemconfig(self.msg, text="Tout le monde passe ! Nouvelle donne..."); return self.r.after(700, self.manche)
        self.tour = (self.tour + 1) % 4; self.enchere_step()
    def ia_enchere(self):
        j = self.tour; m = self.mains[j]
        if self.phase == "ench1":
            cl = self.retourne[1]; sc = sum(PTS_A[c[0]] + 5 for c in m + [self.retourne] if c[1] == cl)
            if sc >= 34: return self.valider_contrat(j, cl)
        else:
            for cl in COUL:
                if cl != self.retourne[1] and sum(PTS_A[c[0]] + 5 for c in m if c[1] == cl) >= 36:
                    return self.valider_contrat(j, cl)
        self.passer_ench()
    def valider_contrat(self, preneur, atout):
        for w in self.fb_ench.winfo_children(): w.destroy()
        self.fb_ench.place_forget(); self.preneur = preneur; self.atout = atout; self.mains[preneur].append(self.retourne)
        for j in range(4):
            nb = 2 if j == preneur else 3
            self.mains[j].extend(self.reste_paq[:nb]); self.reste_paq = self.reste_paq[nb:]
        self.trier_sud(); self.phase = "jeu"; self.tour = (self.donneur + 1) % 4; self.maj()
        if self.tour != 0: self.r.after(500, self.ia_joue)
        else: self.cv.itemconfig(self.msg, text=f"{J_NOMS[preneur]} prend à {atout} ! À vous d'entamer !")
    def verif_belote(self, j, c):
        if c[1] == self.atout and c[0] in (12, 13) and not self.bel_done[j]:
            autre = 13 if c[0] == 12 else 12
            if (autre, self.atout) in self.mains[j]:
                self.bel_done[j] = True
                if j in (0, 2): self.bns += 20
                else: self.beo += 20
                self.cv.itemconfig(self.msg, text=f"📣 {J_NOMS[j]} annonce BELOTE (+20 pts) !")
    def clic_carte(self, i):
        if self.lk or self.ov or self.phase != "jeu" or self.tour != 0: return
        c = self.mains[0][i]
        if c not in coups_belote(self.mains[0], self.pli, self.atout):
            self.cv.itemconfig(self.msg, text="Coup interdit ! Fournissez ou coupez à l'atout."); return
        self.lk = True; self.verif_belote(0, c); self.mains[0].pop(i); w, h, _ = self.dims(); self.maj()
        self.anim_mouv(c, w * 0.43, h * 0.84, *self.pos_pli_j(0), lambda: self.apres_coup(0, c))
    def ia_joue(self):
        j = self.tour; leg = coups_belote(self.mains[j], self.pli, self.atout)
        c = random.choice(leg) if self.niv <= 2 else max(leg, key=lambda x: pts_b(x, self.atout))
        self.verif_belote(j, c); self.mains[j].remove(c); w, h, _ = self.dims(); self.maj()
        starts = [(w * 0.43, h * 0.84), (w * 0.06, h * 0.49), (w * 0.43, h * 0.12), (w * 0.68, h * 0.49)]
        self.anim_mouv(c, *starts[j], *self.pos_pli_j(j), lambda: self.apres_coup(j, c))
    def apres_coup(self, j, c):
        self.pli.append((j, c)); self.maj()
        if len(self.pli) < 4:
            self.tour = (j + 1) % 4; self.lk = (self.tour != 0)
            if self.tour == 0: self.cv.itemconfig(self.msg, text="À vous de jouer !"); self.maj()
            else: self.r.after(400, self.ia_joue)
        else: self.r.after(650, self.fin_pli)
    def fin_pli(self):
        g = gagnant_pli(self.pli, self.atout); pts = sum(pts_b(c, self.atout) for _, c in self.pli) + (10 if not self.mains[0] else 0)
        if g in (0, 2): self.pns += pts
        else: self.peo += pts
        self.pli = []; self.tour = g; self.maj()
        if not self.mains[0]: return self.fin_manche()
        self.lk = (self.tour != 0)
        if self.tour == 0: self.cv.itemconfig(self.msg, text="Vous remportez le pli ! À vous !"); self.maj()
        else: self.cv.itemconfig(self.msg, text=f"{J_NOMS[g]} remporte le pli..."); self.r.after(450, self.ia_joue)
    def fin_manche(self):
        self.lk = False; ns_tot = self.pns + self.bns; eo_tot = self.peo + self.beo
        if self.preneur in (0, 2):
            if ns_tot < 82: ns_tot, eo_tot = self.bns, 162 + self.beo; res = "Nord-Sud est DEDANS !"
            else: res = "Contrat réussi par Nord-Sud !"
        else:
            if eo_tot < 82: eo_tot, ns_tot = self.beo, 162 + self.bns; res = "Est-Ouest est DEDANS !"
            else: res = "Contrat réussi par Est-Ouest !"
        self.tns += ns_tot; self.teo += eo_tot; self.maj()
        msg = f"{res}\nManche : Nord-Sud +{ns_tot} | Est-Ouest +{eo_tot}\n\nTOTAL : Nord-Sud {self.tns} - {self.teo} Est-Ouest (Obj: {self.obj})"
        if self.tns >= self.obj or self.teo >= self.obj:
            if self.sid is not None: self.ecrire_saves([x for x in self.lire_saves() if x.get("id") != self.sid])
            if messagebox.askyesno("Fin Belote", f"{'VICTOIRE NORD-SUD !' if self.tns > self.teo else 'VICTOIRE EST-OUEST !'}\n\n{msg}\n\nNouvelle partie ?"): self.cfg()
            else: self.r.destroy()
        else: messagebox.showinfo("Manche terminée", msg); self.manche()

if __name__ == "__main__":
    r = tk.Tk(); Belote(r); r.mainloop()
