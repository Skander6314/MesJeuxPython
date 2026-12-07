from datetime import datetime
import json, os, random, tkinter as tk
from tkinter import messagebox

SAVE_FILE = "noufi_save.json"
COUL = ["♦", "♥", "♠", "♣"]
VALS = [6, 7, 8, 9, 10, 11, 12, 13, 14]
DIFF = {1: ("Paisible", "★"), 2: ("Facile", "★★"), 3: ("Moyen", "★★★"), 4: ("Difficile", "★★★★"), 5: ("Extrême", "★★★★★"), 6: ("Impossible", "★★★★★★")}
PIPS = {6: [(23, 22), (53, 22), (23, 56), (53, 56), (23, 90), (53, 90)], 7: [(23, 22), (53, 22), (38, 39), (23, 56), (53, 56), (23, 90), (53, 90)], 8: [(23, 20), (53, 20), (38, 38), (23, 56), (53, 56), (38, 74), (23, 92), (53, 92)], 9: [(23, 20), (53, 20), (23, 44), (53, 44), (38, 56), (23, 68), (53, 68), (23, 92), (53, 92)], 10: [(23, 20), (53, 20), (38, 32), (23, 44), (53, 44), (23, 68), (53, 68), (38, 80), (23, 92), (53, 92)]}

def pts_noufi(c):
    v = c[0]
    if v == 14: return 11
    return 10 if v >= 11 else v

def est_jouable_noufi(c, ranges, debut=False):
    if debut: return c == (9, "♦")
    v, cl = c
    lo, hi = ranges[cl]
    if lo is None: return v == 9
    return v == lo - 1 or v == hi + 1

def eval_noufi(c, main, ranges):
    v, cl = c
    pts = pts_noufi(c)
    # L'IA privilégie les cartes qui débloquent d'autres cartes de sa propre main
    suiv_aide = sum(12 for x in main if x[1] == cl and ((v <= 9 and x[0] < v) or (v >= 9 and x[0] > v)))
    # Évite d'ouvrir un nouveau 9 si elle n'a pas de cartes adjacentes
    malus_9 = -15 if (v == 9 and suiv_aide == 0) else 0
    return pts + suiv_aide + malus_9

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
    lt = {14: "A", 11: "V", 12: "D", 13: "R"}.get(v, str(v)); fs = ("Georgia", max(7, int(10 * sc)), "bold")
    for px, py, t in [(11, 13, lt), (65, 99, lt), (11, 26, cl), (65, 86, cl)]: cv.create_text(*P(px, py), text=t, fill=col, font=fs, tags=tag)
    if v == 14:
        cv.create_text(*P(38, 56), text=cl, fill=col, font=("Georgia", max(14, int(28 * sc)), "bold"), tags=tag); return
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
class Noufi:
    def __init__(self, r):
        self.r = r; r.title("Noufi (Le Neuf)"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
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
            tk.Button(row, text=f"▶ {dt} | {nbj}J | Obj {d['obj']} | {et} {nm}", font=("Arial", 10, "bold"), width=38, bg="#d97706", fg="white", anchor="w", padx=8, command=lambda i=idx: self.charger(i)).pack(side="left", padx=4, pady=4)
            tk.Button(row, text="🗑", font=("Arial", 11, "bold"), width=3, bg="#b91c1c", fg="white", command=lambda i=idx: self.confirm_suppr(i)).pack(side="right", padx=4, pady=4)
    def cfg(self):
        self.clr(); self.r.configure(bg="#5c3a21"); self.cib = tk.IntVar(value=100); self.nbj_var = tk.IntVar(value=2); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="NOUFI (LE NEUF)", font=("Georgia", 30, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=10)
        tk.Label(box, text="Nombre de joueurs :", font=("Arial", 11, "bold"), bg="#5c3a21", fg="#fef3c7").pack()
        fj = tk.Frame(box, bg="#5c3a21"); fj.pack(pady=6)
        for j in (2, 3, 4):
            tk.Radiobutton(fj, text=f"{j} Joueurs", variable=self.nbj_var, value=j, indicatoron=0, width=9, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706").pack(side="left", padx=5)
        tk.Label(box, text="Score de victoire :", font=("Arial", 11, "bold"), bg="#5c3a21", fg="#fef3c7").pack(pady=(4, 0))
        fo = tk.Frame(box, bg="#5c3a21"); fo.pack(pady=6)
        for p in (50, 100, 150):
            tk.Radiobutton(fo, text=f"{p} pts", variable=self.cib, value=p, indicatoron=0, width=8, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706").pack(side="left", padx=6)
        for n, (nm, et) in DIFF.items():
            tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=24, bg="#166534", fg="#facc15", command=lambda x=n: self.match(x)).pack(pady=3)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=12)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
    def sauver(self):
        lst = self.lire_saves()
        if self.sid is None: self.sid = int(datetime.now().timestamp() * 1000)
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "niv": self.niv, "nb_j": self.nb_j, "obj": self.obj, "scores": self.scores, "ranges": self.ranges, "mains": self.mains, "debut": self.debut}
        lst = [x for x in lst if x.get("id") != self.sid]; lst.insert(0, data); self.ecrire_saves(lst)

    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id"); self.niv, (self.nd, self.ed) = d["niv"], DIFF[d["niv"]]
        self.nb_j = d.get("nb_j", 2); self.obj = d["obj"]
        self.scores = list(d["scores"]); self.mains = [[tuple(c) for c in m] for m in d["mains"]]
        self.ranges = {k: tuple(v) if v[0] is not None else (None, None) for k, v in d["ranges"].items()}
        self.debut = d.get("debut", False); self.lk = False
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="Partie reprise ! À vous de jouer !")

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

    def manche(self):
        paq = [(v, c) for v in VALS for c in COUL]; random.shuffle(paq)
        n_cartes = 36 // self.nb_j
        self.mains = [[paq.pop() for _ in range(n_cartes)] for _ in range(self.nb_j)]
        self.ranges = {c: (None, None) for c in COUL}
        self.debut = True; self.lk = True
        premier = next(i for i, m in enumerate(self.mains) if (9, "♦") in m)
        self.init_plateau(); self.maj()
        if premier == 0:
            self.lk = False; self.cv.itemconfig(self.msg, text="Vous avez le 9♦ ! Posez le 9♦ pour commencer.")
        else:
            self.cv.itemconfig(self.msg, text=f"Ordi {premier} possède le 9♦ et commence...")
            self.r.after(700, lambda: self.tour_ia(premier))

    def dims(self):
        w = max(540, self.r.winfo_width()); h = max(620, self.r.winfo_height())
        sc = max(0.78, min(1.3, h / 760)); return w, h, sc

    def init_plateau(self):
        self.clr(); self.cv = tk.Canvas(self.r, bg="#854d27", highlightthickness=0); self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.redraw_all())
        tk.Button(self.r, text="⏸", font=("Arial", 14, "bold"), bg="#334155", fg="white", command=self.menu_pause).place(relx=0.985, y=14, anchor="ne", width=44, height=40)
        fb = tk.Frame(self.r, bg="#5c3a21"); fb.place(relx=0.5, rely=0.985, anchor="s")
        for txt, bg, cmd in [("⏭ Passer", "#b91c1c", self.passer_j), ("123 Val", "#334155", lambda: self.trier(0)), ("♦♥ Coul", "#334155", lambda: self.trier(1))]:
            tk.Button(fb, text=txt, font=("Arial", 9, "bold"), bg=bg, fg="white", padx=10, pady=4, command=cmd).pack(side="left", padx=4)
        self.r.update_idletasks(); self.redraw_all()
    def redraw_all(self):
        if not self.cv: return
        w, h, _ = self.dims(); self.cv.delete("bg")
        for i, x in enumerate(range(0, w + 70, 70)):
            self.cv.create_rectangle(x, 0, x + 70, h, fill="#8c5327" if i % 2 == 0 else "#7c4720", outline="#5c3314", width=2, tags="bg")
            for g in range(16, 62, 22): self.cv.create_line(x + g, 0, x + g + 4, h, fill="#6e3d19", dash=(18, 9), tags="bg")
        tx0, ty0, tx1, ty1 = w * 0.16, h * 0.20, w * 0.84, h * 0.72
        self.cv.create_rectangle(tx0, ty0, tx1, ty1, fill="#14532d", outline="#052e16", width=6, tags="bg")
        self.cv.create_rectangle(tx0 + 8, ty0 + 8, tx1 - 8, ty1 - 8, fill="#166534", outline="#86efac", dash=(8, 5), width=2, tags="bg")
        self.cv.create_rectangle(14, 14, 142, 42 + self.nb_j * 25, fill="#3b1f0e", outline="#facc15", width=2, tags="bg")
        self.cv.create_text(78, 28, text=f"Objectif : {self.obj} pts", fill="#fef3c7", font=("Arial", 9, "bold"), tags="bg")
        self.lbl_sc = [self.cv.create_text(78, 48 + i * 24, text="", fill="#86efac" if i == 0 else "#fca5a5", font=("Arial", 9, "bold"), tags="bg") for i in range(self.nb_j)]
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w / 2, h * 0.23, text=cur_msg, fill="#fef08a", font=("Arial", 11, "bold"), tags=("bg", "msg"))
        self.maj()

    def pos_col_cible(self, c):
        w, h, sc = self.dims()
        v, cl = c
        ci = COUL.index(cl)
        cx = w * 0.28 + ci * (w * 0.146)
        cy = h * 0.46 + (9 - v) * (16 * sc)
        return cx, cy

    def anim_carte(self, c, x0, y0, x1, y1, sc_a, cb, st=0):
        if st > 7: self.cv.delete("anim"); return cb()
        self.cv.delete("anim"); p = 1 - (1 - st / 7) ** 2
        draw_card(self.cv, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, c, True, "anim", sc_a, False)
        self.cv.tag_raise("msg")
        self.r.after(18, lambda: self.anim_carte(c, x0, y0, x1, y1, sc_a, cb, st + 1))

    def maj(self):
        if not self.cv: return
        w, h, sc = self.dims(); self.cv.delete("d")
        for i, tid in enumerate(self.lbl_sc):
            self.cv.itemconfig(tid, text=f"{'Vous' if i == 0 else f'Ordi {i}'} : {self.scores[i]} pts")
        # 4 colonnes du tapis (As en haut -> 9 au centre -> 6 en bas)
        for ci, cl in enumerate(COUL):
            cx = w * 0.28 + ci * (w * 0.146)
            lo, hi = self.ranges[cl]
            if lo is None:
                cy = h * 0.46
                self.cv.create_rectangle(cx - 28 * sc, cy - 42 * sc, cx + 28 * sc, cy + 42 * sc, outline="#86efac", dash=(4, 3), width=2, tags="d")
                self.cv.create_text(cx, cy, text=f"9{cl}", fill="#fef08a", font=("Georgia", int(16 * sc), "bold"), tags="d")
            else:
                for v in range(hi, lo - 1, -1):
                    _, cy = self.pos_col_cible((v, cl))
                    draw_card(self.cv, cx, cy, (v, cl), True, "d", sc * 0.72, v == 9)
        # Mains des adversaires
        pos_robots = {2: [(1, w * 0.5, h * 0.09, True)], 3: [(1, w * 0.08, h * 0.50, False), (2, w * 0.5, h * 0.09, True)], 4: [(1, w * 0.08, h * 0.50, False), (2, w * 0.5, h * 0.09, True), (3, w * 0.92, h * 0.50, False)]}
        for ia_i, bx, by, est_haut in pos_robots[self.nb_j]:
            n = len(self.mains[ia_i])
            self.cv.create_text(bx, by - (34 * sc if est_haut else (n * 9 * sc + 28)), text=f"Ordi {ia_i} ({n})", fill="#fef3c7", font=("Arial", 9, "bold"), tags="d")
            for k in range(n):
                cx = bx + (k - (n - 1) / 2) * (22 * sc) if est_haut else bx
                cy = by if est_haut else by + (k - (n - 1) / 2) * (18 * sc)
                draw_card(self.cv, cx, cy, None, False, "d", sc * 0.58)
        # Main du joueur (cartes jouables agrandies/montées + survol jaune clair transparent)
        nj = len(self.mains[0])
        for i, c in enumerate(self.mains[0]):
            jouable = (not self.lk) and est_jouable_noufi(c, self.ranges, self.debut)
            sc_c = sc * (0.94 if jouable else 0.84)
            cx = w / 2 + (i - (nj - 1) / 2) * min(46 * sc, (w * 0.80) / max(1, nj))
            cy = h * 0.82 - (14 * sc if jouable else 0)
            tg = f"mj_{i}"
            draw_card(self.cv, cx, cy, c, True, ("d", tg), sc_c, False)
            hw, hh = 38 * sc_c, 56 * sc_c
            hov = self.cv.create_rectangle(cx - hw, cy - hh, cx + hw, cy + hh, fill="#fef08a", stipple="gray25", outline="#fef08a", width=2, state="hidden", tags=("d", tg))
            self.cv.tag_bind(tg, "<Enter>", lambda e, hid=hov: self.cv.itemconfig(hid, state="normal"))
            self.cv.tag_bind(tg, "<Leave>", lambda e, hid=hov: self.cv.itemconfig(hid, state="hidden"))
            self.cv.tag_bind(tg, "<Button-1>", lambda e, x=i: self.clic_j(x))
        self.cv.tag_raise("msg")
    def trier(self, mode):
        if self.lk or self.ov: return
        if mode == 0: self.mains[0].sort(key=lambda c: (c[0], c[1]))
        else: self.mains[0].sort(key=lambda c: (c[1], c[0]))
        self.maj()

    def poser_sur_table(self, c):
        v, cl = c
        lo, hi = self.ranges[cl]
        if lo is None: self.ranges[cl] = (9, 9)
        elif v < lo: self.ranges[cl] = (v, hi)
        else: self.ranges[cl] = (lo, v)
        self.debut = False

    def clic_j(self, i):
        if self.lk or self.ov: return
        c = self.mains[0][i]
        if not est_jouable_noufi(c, self.ranges, self.debut):
            msg_err = "Vous devez poser le 9♦ pour commencer !" if self.debut else "Cette carte ne peut pas être posée !"
            self.cv.itemconfig(self.msg, text=msg_err); return
        w, h, sc = self.dims()
        nj = len(self.mains[0])
        x0 = w / 2 + (i - (nj - 1) / 2) * min(46 * sc, (w * 0.80) / max(1, nj))
        y0 = h * 0.82 - 14 * sc
        x1, y1 = self.pos_col_cible(c)
        self.lk = True
        self.mains[0].pop(i); self.maj()
        def fin_j():
            self.poser_sur_table(c)
            self.apres_coup(0)
        self.anim_carte(c, x0, y0, x1, y1, sc * 0.78, fin_j)

    def passer_j(self):
        if self.lk or self.ov: return
        if any(est_jouable_noufi(c, self.ranges, self.debut) for c in self.mains[0]):
            self.cv.itemconfig(self.msg, text="Vous avez une carte jouable, impossible de passer !"); return
        self.lk = True
        self.cv.itemconfig(self.msg, text="Vous passez votre tour...")
        self.r.after(550, lambda: self.apres_coup(0))

    def apres_coup(self, joueur):
        self.maj()
        if not self.mains[joueur]:
            return self.fin_manche(joueur)
        suiv = (joueur + 1) % self.nb_j
        if suiv == 0:
            self.lk = False
            if not any(est_jouable_noufi(c, self.ranges, self.debut) for c in self.mains[0]):
                self.cv.itemconfig(self.msg, text="Aucune carte jouable ! Cliquez sur '⏭ Passer'.")
            else:
                self.cv.itemconfig(self.msg, text="À vous de jouer !")
        else:
            self.lk = True
            self.cv.itemconfig(self.msg, text=f"Tour de Ordi {suiv}...")
            self.r.after(450, lambda: self.tour_ia(suiv))

    def tour_ia(self, ia_i):
        w, h, sc = self.dims()
        pos_r = {
            2: {1: (w * 0.5, h * 0.09, True)},
            3: {1: (w * 0.08, h * 0.50, False), 2: (w * 0.5, h * 0.09, True)},
            4: {1: (w * 0.08, h * 0.50, False), 2: (w * 0.5, h * 0.09, True), 3: (w * 0.92, h * 0.50, False)}
        }
        bx, by, est_haut = pos_r[self.nb_j][ia_i]
        main = self.mains[ia_i]
        jouables = [(idx, c) for idx, c in enumerate(main) if est_jouable_noufi(c, self.ranges, self.debut)]

        if not jouables:
            self.cv.itemconfig(self.msg, text=f"Ordi {ia_i} passe son tour !")
            self.maj()
            return self.apres_coup(ia_i)

        if self.niv <= 2: idx, c_ia = random.choice(jouables)
        elif self.niv <= 4: idx, c_ia = max(jouables, key=lambda x: pts_noufi(x[1]))
        else: idx, c_ia = max(jouables, key=lambda x: eval_noufi(x[1], main, self.ranges))

        n_avant = len(main)
        x0 = bx + (idx - (n_avant - 1) / 2) * (22 * sc) if est_haut else bx
        y0 = by if est_haut else by + (idx - (n_avant - 1) / 2) * (18 * sc)
        main.pop(idx); self.maj()
        x1, y1 = self.pos_col_cible(c_ia)
        nom_c = f"{ {14:'As', 11:'V', 12:'D', 13:'R'}.get(c_ia[0], c_ia[0]) }{c_ia[1]}"

        def fin_ia():
            self.poser_sur_table(c_ia)
            self.cv.itemconfig(self.msg, text=f"Ordi {ia_i} pose {nom_c}.")
            self.apres_coup(ia_i)

        self.anim_carte(c_ia, x0, y0, x1, y1, sc * 0.75, fin_ia)

    def fin_manche(self, gagnant):
        self.lk = False; self.maj()
        restes = [sum(pts_noufi(c) for c in m) for m in self.mains]
        gain = sum(restes[i] for i in range(self.nb_j) if i != gagnant)
        self.scores[gagnant] += gain
        self.maj()
        nom_g = "Vous gagnez" if gagnant == 0 else f"Ordi {gagnant} gagne"
        recap = "\n".join(f"{'Vous' if i == 0 else f'Ordi {i}'} : {self.scores[i]} pts (reste en main : {restes[i]} pts)" for i in range(self.nb_j))
        msg = f"🏆 {nom_g} la manche (+{gain} pts) !\n\n{recap}\n\nObjectif : {self.obj} pts"
        if any(s >= self.obj for s in self.scores):
            if self.sid is not None: self.ecrire_saves([x for x in self.lire_saves() if x.get("id") != self.sid])
            g_fin = max(range(self.nb_j), key=lambda i: self.scores[i])
            res_f = "🏆 VICTOIRE FINALE ! 🏆" if g_fin == 0 else f"💻 Ordi {g_fin} remporte la partie !"
            if messagebox.askyesno("Fin de partie", f"{res_f}\n\n{msg}\n\nNouvelle partie ?"): self.cfg()
            else: self.r.destroy()
        else:
            messagebox.showinfo("Manche terminée", msg); self.manche()

if __name__ == "__main__":
    r = tk.Tk(); app = Noufi(r); app.fs = False; r.attributes("-fullscreen", False); r.state("zoomed"); r.mainloop()
