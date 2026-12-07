from datetime import datetime
import json, os, random, tkinter as tk
from tkinter import messagebox

SAVE_FILE = "dominos_save.json"
DIFF = {1: ("Paisible", "★"), 2: ("Facile", "★★"), 3: ("Moyen", "★★★"), 4: ("Difficile", "★★★★"), 5: ("Extrême", "★★★★★"), 6: ("Impossible", "★★★★★★")}
PIP_POS = {
    0: [], 1: [(0.5, 0.5)], 2: [(0.25, 0.25), (0.75, 0.75)],
    3: [(0.25, 0.25), (0.5, 0.5), (0.75, 0.75)],
    4: [(0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75)],
    5: [(0.25, 0.25), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.75, 0.75)],
    6: [(0.25, 0.22), (0.75, 0.22), (0.25, 0.5), (0.75, 0.5), (0.25, 0.78), (0.75, 0.78)]
}

def coups_dom(t, chaine):
    if not chaine: return ["D"]
    g, d = chaine[0][0], chaine[-1][1]
    res = []
    if g in t: res.append("G")
    if d in t and (d != g or len(chaine) > 1): res.append("D")
    return res

def eval_dom(t, main, chaine):
    pts = t[0] + t[1]
    dbl = 15 if t[0] == t[1] else 0
    freq = sum(1 for x in main if x[0] in t or x[1] in t)
    return pts * 2 + dbl + freq * 5

def draw_domino(cv, cx, cy, t, face=True, horiz=False, tag="d", sc=1.0, sel=False):
    w, h = (64 * sc, 32 * sc) if horiz else (32 * sc, 64 * sc)
    if sel and not horiz: cy -= 12 * sc
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    cv.create_rectangle(x0 + 3 * sc, y0 + 4 * sc, x1 + 3 * sc, y1 + 4 * sc, fill="#142617", outline="", tags=tag)
    cv.create_rectangle(x0, y0, x1, y1, fill="#f8fafc" if face else "#1e293b", outline="#facc15" if sel else "#111", width=max(2 if sel else 1, int((3 if sel else 2) * sc)), tags=tag)
    if not face:
        cv.create_oval(cx - 5 * sc, cy - 5 * sc, cx + 5 * sc, cy + 5 * sc, fill="#d97706", outline="", tags=tag)
        return
    if horiz:
        cv.create_line(cx, y0 + 3 * sc, cx, y1 - 3 * sc, fill="#334155", width=max(1, int(2 * sc)), tags=tag)
        halves = [(t[0], x0, y0, w / 2, h), (t[1], cx, y0, w / 2, h)]
    else:
        cv.create_line(x0 + 3 * sc, cy, x1 - 3 * sc, cy, fill="#334155", width=max(1, int(2 * sc)), tags=tag)
        halves = [(t[0], x0, y0, w, h / 2), (t[1], x0, cy, w, h / 2)]
    r = max(2.0, 3.0 * sc)
    for val, hx, hy, hw, hh in halves:
        for px, py in PIP_POS[val]:
            qx, qy = hx + px * hw, hy + py * hh
            cv.create_oval(qx - r, qy - r, qx + r, qy + r, fill="#111827", outline="", tags=tag)
    cv.create_oval(cx - 2.5 * sc, cy - 2.5 * sc, cx + 2.5 * sc, cy + 2.5 * sc, fill="#eab308", outline="#78350f", width=1, tags=tag)
class Dominos:
    def __init__(self, r):
        self.r = r; r.title("Dominos"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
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
        self.clr(); self.r.configure(bg="#5c3a21"); self.cib = tk.IntVar(value=100); self.nbj_var = tk.IntVar(value=2); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="DOMINOS", font=("Georgia", 30, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=10)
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
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "niv": self.niv, "nb_j": self.nb_j, "obj": self.obj, "scores": self.scores, "pioche": self.pioche, "chaine": self.chaine, "mains": self.mains}
        lst = [x for x in lst if x.get("id") != self.sid]; lst.insert(0, data); self.ecrire_saves(lst)
    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id"); self.niv, (self.nd, self.ed) = d["niv"], DIFF[d["niv"]]
        self.nb_j = d.get("nb_j", 2); self.obj = d["obj"]
        if "mains" in d:
            self.scores = list(d["scores"]); self.mains = [[tuple(t) for t in m] for m in d["mains"]]
        else:
            self.nb_j = 2; self.scores = [d.get("tj", 0), d.get("tia", 0)]; self.mains = [[tuple(t) for t in d["mj"]], [tuple(t) for t in d["mia"]]]
        self.pioche = [tuple(t) for t in d["pioche"]]; self.chaine = [tuple(t) for t in d["chaine"]]
        self.sel_idx = None; self.lk = False; self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="Partie reprise ! À vous de jouer !")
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
        paq = [(i, j) for i in range(7) for j in range(i, 7)]; random.shuffle(paq)
        self.mains = [[paq.pop() for _ in range(7)] for _ in range(self.nb_j)]
        self.pioche = paq; self.chaine = []; self.sel_idx = None; self.lk = False
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="À vous de poser un domino !")
    def dims(self):
        w = max(540, self.r.winfo_width()); h = max(620, self.r.winfo_height())
        sc = max(0.78, min(1.3, h / 760)); return w, h, sc
    def init_plateau(self):
        self.clr(); self.cv = tk.Canvas(self.r, bg="#854d27", highlightthickness=0); self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.redraw_all())
        tk.Button(self.r, text="⏸", font=("Arial", 14, "bold"), bg="#334155", fg="white", command=self.menu_pause).place(relx=0.985, y=14, anchor="ne", width=44, height=40)
        self.r.update_idletasks(); self.redraw_all()
    def redraw_all(self):
        if not self.cv: return
        w, h, _ = self.dims(); self.cv.delete("bg")
        for i, x in enumerate(range(0, w + 70, 70)):
            self.cv.create_rectangle(x, 0, x + 70, h, fill="#8c5327" if i % 2 == 0 else "#7c4720", outline="#5c3314", width=2, tags="bg")
            for g in range(16, 62, 22): self.cv.create_line(x + g, 0, x + g + 4, h, fill="#6e3d19", dash=(18, 9), tags="bg")
        tx0, ty0, tx1, ty1 = w * 0.16, h * 0.22, w * 0.84, h * 0.72
        self.cv.create_rectangle(tx0, ty0, tx1, ty1, fill="#14532d", outline="#052e16", width=6, tags="bg")
        self.cv.create_rectangle(tx0 + 8, ty0 + 8, tx1 - 8, ty1 - 8, fill="#166534", outline="#86efac", dash=(8, 5), width=2, tags="bg")
        self.cv.create_rectangle(14, 14, 142, 42 + self.nb_j * 25, fill="#3b1f0e", outline="#facc15", width=2, tags="bg")
        self.cv.create_text(78, 28, text=f"Objectif : {self.obj} pts", fill="#fef3c7", font=("Arial", 9, "bold"), tags="bg")
        self.lbl_sc = [self.cv.create_text(78, 48 + i * 24, text="", fill="#86efac" if i == 0 else "#fca5a5", font=("Arial", 9, "bold"), tags="bg") for i in range(self.nb_j)]
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w / 2, h * 0.255, text=cur_msg, fill="#fef08a", font=("Arial", 11, "bold"), tags=("bg", "msg"))
        self.maj()

    def pos_chaine_cible(self, cote):
        w, h, sc = self.dims()
        if not self.chaine: return w / 2, h * 0.48
        cols = 10; sc_c = sc * 0.68; step_x = 68 * sc_c; step_y = 44 * sc_c
        n = len(self.chaine); rows = (n - 1) // cols + 1
        y_start = h * 0.48 - ((rows - 1) * step_y) / 2
        idx = 0 if cote == "G" else n - 1
        rw, cl = idx // cols, idx % cols
        if rw % 2 == 1: cl = cols - 1 - cl
        n_in_row = min(cols, n - rw * cols)
        x_start = w / 2 - ((n_in_row - 1) * step_x) / 2 if rw % 2 == 0 else w / 2 - ((cols - 1) * step_x) / 2
        return x_start + cl * step_x, y_start + rw * step_y

    def anim_dom(self, t, x0, y0, x1, y1, face, horiz, sc_a, cb, st=0):
        if st > 7: self.cv.delete("anim"); return cb()
        self.cv.delete("anim"); p = 1 - (1 - st / 7) ** 2
        draw_domino(self.cv, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, t, face, horiz, "anim", sc_a, False)
        self.cv.tag_raise("msg")
        self.r.after(18, lambda: self.anim_dom(t, x0, y0, x1, y1, face, horiz, sc_a, cb, st + 1))

    def maj(self):
        if not self.cv: return
        w, h, sc = self.dims(); self.cv.delete("d")
        for i, tid in enumerate(self.lbl_sc):
            self.cv.itemconfig(tid, text=f"{'Vous' if i == 0 else f'Ordi {i}'} : {self.scores[i]} pts")
        px, py = w * 0.16 - 52 * sc, h * 0.28
        self.cv.create_rectangle(px - 34 * sc, py - 48 * sc, px + 34 * sc, py + 52 * sc, fill="#3b1f0e", outline="#facc15", width=2, tags=("d", "pio"))
        draw_domino(self.cv, px, py - 6 * sc, (0, 0), False, False, ("d", "pio"), sc * 0.72)
        self.cv.create_text(px, py + 34 * sc, text=f"Pioche ({len(self.pioche)})", fill="#fef3c7", font=("Arial", 9, "bold"), tags=("d", "pio"))
        self.cv.tag_bind("pio", "<Button-1>", lambda e: self.piocher_j())
        if self.chaine:
            cols = 10; sc_c = sc * 0.68; step_x = 68 * sc_c; step_y = 44 * sc_c
            rows = (len(self.chaine) - 1) // cols + 1
            y_start = h * 0.48 - ((rows - 1) * step_y) / 2
            for idx, t in enumerate(self.chaine):
                rw, cl = idx // cols, idx % cols
                if rw % 2 == 1: cl = cols - 1 - cl
                n_in_row = min(cols, len(self.chaine) - rw * cols)
                x_start = w / 2 - ((n_in_row - 1) * step_x) / 2 if rw % 2 == 0 else w / 2 - ((cols - 1) * step_x) / 2
                cx, cy = x_start + cl * step_x, y_start + rw * step_y
                tgs = ["d"] + (["end_G"] if idx == 0 else []) + (["end_D"] if idx == len(self.chaine) - 1 else [])
                draw_domino(self.cv, cx, cy, t, True, True, tuple(tgs), sc_c, self.sel_idx is not None and (idx == 0 or idx == len(self.chaine) - 1))
            self.cv.tag_bind("end_G", "<Button-1>", lambda e: self.poser_cote("G"))
            self.cv.tag_bind("end_D", "<Button-1>", lambda e: self.poser_cote("D"))
        pos_robots = {2: [(1, w * 0.5, h * 0.11, True)], 3: [(1, w * 0.08, h * 0.54, False), (2, w * 0.5, h * 0.11, True)], 4: [(1, w * 0.08, h * 0.54, False), (2, w * 0.5, h * 0.11, True), (3, w * 0.92, h * 0.48, False)]}
        for ia_i, bx, by, est_haut in pos_robots[self.nb_j]:
            n = len(self.mains[ia_i])
            self.cv.create_text(bx, by - (34 * sc if est_haut else (n * 11 * sc + 24)), text=f"Ordi {ia_i} ({n})", fill="#fef3c7", font=("Arial", 9, "bold"), tags="d")
            for k in range(n):
                cx = bx + (k - (n - 1) / 2) * (26 * sc) if est_haut else bx
                cy = by if est_haut else by + (k - (n - 1) / 2) * (22 * sc)
                draw_domino(self.cv, cx, cy, (0, 0), False, not est_haut, "d", sc * 0.62)
        nj = len(self.mains[0])
        for i, t in enumerate(self.mains[0]):
            jouable = (not self.lk) and bool(coups_dom(t, self.chaine))
            est_sel = (self.sel_idx == i)
            sc_d = sc * (1.03 if est_sel else (0.98 if jouable else 0.88))
            cx = w / 2 + (i - (nj - 1) / 2) * min(56 * sc, (w * 0.80) / max(1, nj))
            cy = h * 0.84 - (20 * sc if est_sel else (11 * sc if jouable else 0))
            tg = f"mj_{i}"
            draw_domino(self.cv, cx, cy, t, True, False, ("d", tg), sc_d, False)
            hw, hh = 16 * sc_d, 32 * sc_d
            if est_sel: self.cv.create_rectangle(cx - hw, cy - hh, cx + hw, cy + hh, outline="#facc15", width=3, tags=("d", tg))
            hov = self.cv.create_rectangle(cx - hw, cy - hh, cx + hw, cy + hh, fill="#fef08a", stipple="gray25", outline="#fef08a", width=2, state="hidden", tags=("d", tg))
            self.cv.tag_bind(tg, "<Enter>", lambda e, hid=hov: self.cv.itemconfig(hid, state="normal"))
            self.cv.tag_bind(tg, "<Leave>", lambda e, hid=hov: self.cv.itemconfig(hid, state="hidden"))
            self.cv.tag_bind(tg, "<Button-1>", lambda e, x=i: self.clic_j(x))
        self.cv.tag_raise("msg")
    def inserer(self, t, cote):
        if not self.chaine: self.chaine.append(t); return
        if cote == "G":
            g = self.chaine[0][0]
            self.chaine.insert(0, t if t[1] == g else (t[1], t[0]))
        else:
            d = self.chaine[-1][1]
            self.chaine.append(t if t[0] == d else (t[1], t[0]))

    def exec_pose_j(self, i, cote):
        w, h, sc = self.dims()
        nj = len(self.mains[0])
        x0 = w / 2 + (i - (nj - 1) / 2) * min(56 * sc, (w * 0.80) / max(1, nj))
        y0 = h * 0.84 - 15 * sc
        x1, y1 = self.pos_chaine_cible(cote)
        self.lk = True; self.sel_idx = None
        t = self.mains[0].pop(i)
        self.maj()
        def fin_p():
            self.inserer(t, cote)
            self.apres_coup(0)
        self.anim_dom(t, x0, y0, x1, y1, True, True, sc * 0.78, fin_p)

    def clic_j(self, i):
        if self.lk or self.ov: return
        t = self.mains[0][i]; cs = coups_dom(t, self.chaine)
        if not cs:
            self.cv.itemconfig(self.msg, text="Ce domino ne peut pas être posé !"); return
        if len(cs) == 1:
            self.exec_pose_j(i, cs[0])
        else:
            self.sel_idx = i; self.maj()
            self.cv.itemconfig(self.msg, text="Choisissez le côté : cliquez sur le domino de Gauche ou de Droite !")

    def poser_cote(self, cote):
        if self.lk or self.ov or self.sel_idx is None: return
        t = self.mains[0][self.sel_idx]
        if cote in coups_dom(t, self.chaine):
            self.exec_pose_j(self.sel_idx, cote)

    def piocher_j(self):
        if self.lk or self.ov: return
        if any(coups_dom(t, self.chaine) for t in self.mains[0]):
            self.cv.itemconfig(self.msg, text="Vous avez déjà un domino jouable !"); return
        if self.pioche:
            self.lk = True
            w, h, sc = self.dims()
            px, py = w * 0.16 - 52 * sc, h * 0.28
            nj = len(self.mains[0]) + 1
            tx = w / 2 + ((nj - 1) / 2) * min(56 * sc, (w * 0.80) / max(1, nj))
            ty = h * 0.84
            t = self.pioche.pop()
            self.maj()
            def fin_pio():
                self.mains[0].append(t); self.lk = False; self.maj()
                if not any(coups_dom(x, self.chaine) for x in self.mains[0]) and not self.pioche:
                    self.cv.itemconfig(self.msg, text="Pioche vide et aucun coup : vous passez !"); self.lk = True; self.r.after(800, lambda: self.tour_ia(1))
                else:
                    self.cv.itemconfig(self.msg, text=f"Domino {t[0]}|{t[1]} pioché !")
            self.anim_dom(t, px, py, tx, ty, True, False, sc * 0.88, fin_pio)
        else:
            self.cv.itemconfig(self.msg, text="Pioche vide : vous passez votre tour !"); self.lk = True; self.r.after(800, lambda: self.tour_ia(1))

    def apres_coup(self, joueur):
        self.maj()
        if not self.mains[joueur]: return self.fin_multi("domino", joueur)
        if not self.pioche and all(not any(coups_dom(t, self.chaine) for t in m) for m in self.mains):
            return self.fin_multi("bloc", None)
        suiv = (joueur + 1) % self.nb_j
        if suiv == 0:
            self.lk = False
            if not any(coups_dom(t, self.chaine) for t in self.mains[0]):
                if self.pioche: self.cv.itemconfig(self.msg, text="Aucun coup ! Cliquez sur la Pioche à gauche du tapis.")
                else: self.cv.itemconfig(self.msg, text="Aucun coup et pioche vide : vous passez..."); self.lk = True; self.r.after(900, lambda: self.tour_ia(1))
            else:
                self.cv.itemconfig(self.msg, text="À vous de jouer !")
        else:
            self.lk = True; self.cv.itemconfig(self.msg, text=f"Tour de Ordi {suiv}...")
            self.r.after(450, lambda: self.tour_ia(suiv))

    def tour_ia(self, ia_i):
        w, h, sc = self.dims()
        pos_r = {
            2: {1: (w * 0.5, h * 0.11, True)},
            3: {1: (w * 0.08, h * 0.54, False), 2: (w * 0.5, h * 0.11, True)},
            4: {1: (w * 0.08, h * 0.54, False), 2: (w * 0.5, h * 0.11, True), 3: (w * 0.92, h * 0.48, False)}
        }
        bx, by, est_haut = pos_r[self.nb_j][ia_i]
        main = self.mains[ia_i]
        jouables = [(idx, t, coups_dom(t, self.chaine)) for idx, t in enumerate(main) if coups_dom(t, self.chaine)]

        if not jouables and self.pioche:
            px, py = w * 0.16 - 52 * sc, h * 0.28
            n = len(main)
            tx = bx + (n / 2) * (26 * sc) if est_haut else bx
            ty = by if est_haut else by + (n / 2) * (22 * sc)
            t_pio = self.pioche.pop()
            self.cv.itemconfig(self.msg, text=f"Ordi {ia_i} pioche...")
            self.maj()
            def fin_pio_ia():
                main.append(t_pio); self.maj()
                self.r.after(300, lambda: self.tour_ia(ia_i))
            return self.anim_dom((0, 0), px, py, tx, ty, False, not est_haut, sc * 0.65, fin_pio_ia)

        if not jouables:
            self.cv.itemconfig(self.msg, text=f"Ordi {ia_i} passe son tour !"); self.maj()
            return self.apres_coup(ia_i)

        if self.niv <= 2: idx, tia, cs = random.choice(jouables)
        else: idx, tia, cs = max(jouables, key=lambda x: eval_dom(x[1], main, self.chaine))

        n_avant = len(main)
        x0 = bx + (idx - (n_avant - 1) / 2) * (26 * sc) if est_haut else bx
        y0 = by if est_haut else by + (idx - (n_avant - 1) / 2) * (22 * sc)
        main.pop(idx); self.maj()
        x1, y1 = self.pos_chaine_cible(cs[0])

        def fin_pose_ia():
            self.inserer(tia, cs[0])
            self.cv.itemconfig(self.msg, text=f"Ordi {ia_i} pose {tia[0]}|{tia[1]}.")
            self.apres_coup(ia_i)

        self.anim_dom(tia, x0, y0, x1, y1, True, True, sc * 0.75, fin_pose_ia)

    def fin_multi(self, mode, gagnant):
        self.lk = False; self.maj()
        restes = [sum(a + b for a, b in m) for m in self.mains]
        if mode == "domino":
            gain = sum(restes[i] for i in range(self.nb_j) if i != gagnant)
            self.scores[gagnant] += gain
            nom_g = "Vous faites" if gagnant == 0 else f"Ordi {gagnant} fait"
            tit = f"DOMINO ! {nom_g} DOMINO (+{gain} pts) !"
        else:
            gagnant = min(range(self.nb_j), key=lambda i: restes[i])
            gain = max(0, sum(restes[i] for i in range(self.nb_j) if i != gagnant) - restes[gagnant])
            self.scores[gagnant] += gain
            nom_g = "Vous gagnez" if gagnant == 0 else f"Ordi {gagnant} gagne"
            tit = f"Jeu bloqué ! {nom_g} (+{gain} pts) !"
        recap = "\n".join(f"{'Vous' if i == 0 else f'Ordi {i}'} : {self.scores[i]} pts (reste main : {restes[i]})" for i in range(self.nb_j))
        msg = f"{tit}\n\n{recap}\n\nObjectif : {self.obj} pts"
        if any(s >= self.obj for s in self.scores):
            if self.sid is not None: self.ecrire_saves([x for x in self.lire_saves() if x.get("id") != self.sid])
            g_fin = max(range(self.nb_j), key=lambda i: self.scores[i])
            res_f = "🏆 VICTOIRE FINALE ! 🏆" if g_fin == 0 else f"💻 Ordi {g_fin} remporte la partie !"
            if messagebox.askyesno("Fin de partie", f"{res_f}\n\n{msg}\n\nNouvelle partie ?"): self.cfg()
            else: self.r.destroy()
        else:
            messagebox.showinfo("Manche terminée", msg); self.manche()

if __name__ == "__main__":
    r = tk.Tk(); app = Dominos(r); app.fs = False; r.attributes("-fullscreen", False); r.state("zoomed"); r.mainloop()
