from datetime import datetime
import json, os, random, tkinter as tk
from tkinter import messagebox

SAVE_FILE = "dames_save.json"
DIFF = {1: ("Paisible", "★"), 2: ("Facile", "★★"), 3: ("Moyen", "★★★"), 4: ("Difficile", "★★★★"), 5: ("Extrême", "★★★★★"), 6: ("Impossible", "★★★★★★")}
DIRS_ALL = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

def rafles_pion(b, r, c, p, pris):
    side = 1 if p > 0 else -1
    est_dame = abs(p) == 2
    chemins = []
    for dr, dc in DIRS_ALL:
        if not est_dame:
            mr, mc, jr, jc = r + dr, c + dc, r + 2 * dr, c + 2 * dc
            if 0 <= jr < 8 and 0 <= jc < 8 and b[mr][mc] * side < 0 and (mr, mc) not in pris and b[jr][jc] == 0:
                nb = [row[:] for row in b]; nb[r][c] = 0; nb[jr][jc] = p
                suites = rafles_pion(nb, jr, jc, p, pris | {(mr, mc)})
                if suites:
                    for s in suites: chemins.append([(jr, jc, (mr, mc))] + s)
                else:
                    chemins.append([(jr, jc, (mr, mc))])
        else:
            k = 1
            ennemi = None
            while 0 <= r + dr * k < 8 and 0 <= c + dc * k < 8:
                nr, nc = r + dr * k, c + dc * k
                val = b[nr][nc]
                if val == 0:
                    if ennemi and ennemi not in pris:
                        nb = [row[:] for row in b]; nb[r][c] = 0; nb[nr][nc] = p
                        suites = rafles_pion(nb, nr, nc, p, pris | {ennemi})
                        if suites:
                            for s in suites: chemins.append([(nr, nc, ennemi)] + s)
                        else:
                            chemins.append([(nr, nc, ennemi)])
                elif val * side > 0 or (nr, nc) in pris:
                    break
                else:
                    if ennemi is not None: break
                    ennemi = (nr, nc)
                k += 1
    return chemins
def coups_dames(b, side):
    rafles = []
    for r in range(8):
        for c in range(8):
            p = b[r][c]
            if p * side > 0:
                for ch in rafles_pion(b, r, c, p, set()):
                    rafles.append((r, c, ch))
    if rafles:
        mx = max(len(x[2]) for x in rafles)
        return [x for x in rafles if len(x[2]) == mx]
    mvs = []
    for r in range(8):
        for c in range(8):
            p = b[r][c]
            if p * side <= 0: continue
            if abs(p) == 1:
                dirs = [(-1, -1), (-1, 1)] if side > 0 else [(1, -1), (1, 1)]
                for dr, dc in dirs:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < 8 and 0 <= nc < 8 and b[nr][nc] == 0:
                        mvs.append((r, c, [(nr, nc, None)]))
            else:
                for dr, dc in DIRS_ALL:
                    k = 1
                    while 0 <= r + dr * k < 8 and 0 <= c + dc * k < 8 and b[r + dr * k][c + dc * k] == 0:
                        mvs.append((r, c, [(r + dr * k, c + dc * k, None)]))
                        k += 1
    return mvs

def simuler_dame(b, mv):
    nb = [row[:] for row in b]; r0, c0, ch = mv; p = nb[r0][c0]; nb[r0][c0] = 0
    for r1, c1, cap in ch:
        if cap: nb[cap[0]][cap[1]] = 0
    rf, cf, _ = ch[-1]
    if (p == 1 and rf == 0) or (p == -1 and rf == 7): p *= 2
    nb[rf][cf] = p
    return nb

def eval_dames(b):
    sc = 0
    for r in range(8):
        for c in range(8):
            p = b[r][c]
            if p != 0:
                v = (35 if abs(p) == 2 else 10) + (2 if 2 <= r <= 5 and 2 <= c <= 5 else 0)
                sc += (-v if p < 0 else v)
    return sc
class Dames:
    def __init__(self, r):
        self.r = r; r.title("Jeu de Dames"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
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
            tk.Button(row, text=f"▶ {dt} | Pions {d['pj']}-{d['pia']} | {et} {nm}", font=("Arial", 10, "bold"), width=38, bg="#d97706", fg="white", anchor="w", padx=8, command=lambda i=idx: self.charger(i)).pack(side="left", padx=4, pady=4)
            tk.Button(row, text="🗑", font=("Arial", 11, "bold"), width=3, bg="#b91c1c", fg="white", command=lambda i=idx: self.confirm_suppr(i)).pack(side="right", padx=4, pady=4)
    def cfg(self):
        self.clr(); self.r.configure(bg="#5c3a21"); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="⛀ JEU DE DAMES ⛂", font=("Georgia", 30, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=14)
        tk.Label(box, text="Choisissez la difficulté :", font=("Arial", 12, "bold"), bg="#5c3a21", fg="#fef3c7").pack(pady=6)
        for n, (nm, et) in DIFF.items():
            tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=24, bg="#166534", fg="#facc15", command=lambda x=n: self.start(x)).pack(pady=4)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=16)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
    def sauver(self):
        lst = self.lire_saves()
        if self.sid is None: self.sid = int(datetime.now().timestamp() * 1000)
        pj = sum(1 for r in self.b for x in r if x > 0); pia = sum(1 for r in self.b for x in r if x < 0)
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "niv": self.niv, "b": self.b, "pj": pj, "pia": pia}
        lst = [x for x in lst if x.get("id") != self.sid]; lst.insert(0, data); self.ecrire_saves(lst)
    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id"); self.niv, (self.nd, self.ed) = d["niv"], DIFF[d["niv"]]
        self.b = [list(r) for r in d["b"]]; self.sel, self.cibles, self.dernier, self.lk = None, [], None, False
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="Partie reprise ! À vous (Blancs) !")
    def menu_pause(self):
        if self.lk or self.ov: return
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=340, height=340)
        tk.Label(self.ov, text="⏸ PAUSE", font=("Georgia", 18, "bold"), bg="#3b1f0e", fg="#facc15").pack(pady=14)
        tk.Button(self.ov, text="▶ Reprendre", font=("Arial", 11, "bold"), width=24, bg="#166534", fg="white", command=self.fermer_ov).pack(pady=4)
        tk.Button(self.ov, text="⛶ Plein écran / Fenêtre", font=("Arial", 11, "bold"), width=24, bg="#475569", fg="white", command=self.toggle_fs).pack(pady=4)
        tk.Button(self.ov, text="↻ Recommencer", font=("Arial", 11, "bold"), width=24, bg="#2563eb", fg="white", command=lambda: self.start(self.niv)).pack(pady=4)
        tk.Button(self.ov, text="💾 Quitter et sauvegarder", font=("Arial", 11, "bold"), width=24, bg="#d97706", fg="white", command=lambda: (self.sauver(), self.cfg())).pack(pady=4)
        tk.Button(self.ov, text="✖ Quitter sans sauvegarder", font=("Arial", 11, "bold"), width=24, bg="#b91c1c", fg="white", command=self.cfg).pack(pady=4)
    def start(self, niv):
        self.niv, (self.nd, self.ed) = niv, DIFF[niv]
        self.b = [[0] * 8 for _ in range(8)]
        for r in range(8):
            for c in range(8):
                if (r + c) % 2 == 1:
                    if r < 3: self.b[r][c] = -1
                    elif r > 4: self.b[r][c] = 1
        self.sel, self.cibles, self.dernier, self.lk = None, [], None, False
        self.init_plateau(); self.cv.itemconfig(self.msg, text="À vous de jouer (Blancs) !"); self.maj()
    def dims(self):
        w = max(540, self.r.winfo_width()); h = max(620, self.r.winfo_height())
        return w, h, max(0.8, min(1.35, h / 740))
    def geom(self):
        w, h, _ = self.dims(); sz = min(w - 260, h - 110) // 8
        return sz, (w - sz * 8) // 2, (h - sz * 8) // 2 + 18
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
        self.cv.create_rectangle(14, 14, 125, 190, fill="#3b1f0e", outline="#facc15", width=2, tags="bg")
        self.cv.create_line(24, 102, 115, 102, fill="#854d27", width=1, tags="bg")
        self.cv.create_text(70, 32, text=f"Ordi ({self.ed})", fill="#fca5a5", font=("Arial", 9, "bold"), tags="bg")
        self.tp_ia = self.cv.create_text(70, 68, text="12 pions", fill="#fef3c7", font=("Arial", 12, "bold"), tags="bg")
        self.cv.create_text(70, 120, text="Vous (Blancs)", fill="#86efac", font=("Arial", 9, "bold"), tags="bg")
        self.tp_j = self.cv.create_text(70, 156, text="12 pions", fill="#fef3c7", font=("Arial", 12, "bold"), tags="bg")
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w / 2, 28, text=cur_msg, fill="#fef08a", font=("Arial", 12, "bold"), tags=("bg", "msg"))
        self.maj()
    def maj(self):
        if not self.cv: return
        self.cv.delete("d"); sz, ox, oy = self.geom()
        pj = sum(1 for r in self.b for x in r if x > 0); pia = sum(1 for r in self.b for x in r if x < 0)
        self.cv.itemconfig(self.tp_j, text=f"{pj} pion(s)"); self.cv.itemconfig(self.tp_ia, text=f"{pia} pion(s)")
        for r in range(8):
            for c in range(8):
                x0, y0 = ox + c * sz, oy + r * sz; tg = f"sq_{r}_{c}"
                col = "#fef08a" if self.sel == (r, c) else ("#bae6fd" if self.dernier and (r, c) in self.dernier else ("#78350f" if (r + c) % 2 else "#fde68a"))
                self.cv.create_rectangle(x0, y0, x0 + sz, y0 + sz, fill=col, outline="#451a03", tags=("d", tg))
                if (r, c) in self.cibles:
                    self.cv.create_oval(x0 + sz * 0.35, y0 + sz * 0.35, x0 + sz * 0.65, y0 + sz * 0.65, fill="#16a34a", outline="", tags=("d", tg))
                p = self.b[r][c]
                if p != 0:
                    fill_p = "#f8fafc" if p > 0 else "#1e293b"
                    self.cv.create_oval(x0 + 8, y0 + 8, x0 + sz - 8, y0 + sz - 8, fill=fill_p, outline="#d97706", width=3, tags=("d", tg))
                    if abs(p) == 2:
                        self.cv.create_text(x0 + sz / 2, y0 + sz / 2, text="♛", fill="#d97706", font=("Arial", int(sz * 0.45), "bold"), tags=("d", tg))
                self.cv.tag_bind(tg, "<Button-1>", lambda e, rr=r, cc=c: self.clic(rr, cc))
        self.cv.tag_raise("msg")
    def anim_etape(self, p, r0, c0, r1, c1, cb, st=0):
        if st > 6: self.cv.delete("a"); return cb()
        sz, ox, oy = self.geom(); self.cv.delete("a"); t = st / 6
        cx = ox + (c0 + (c1 - c0) * t) * sz + sz / 2
        cy = oy + (r0 + (r1 - r0) * t) * sz + sz / 2
        rad = sz // 2 - 8
        self.cv.create_oval(cx - rad, cy - rad, cx + rad, cy + rad, fill="#f8fafc" if p > 0 else "#1e293b", outline="#facc15", width=3, tags="a")
        if abs(p) == 2:
            self.cv.create_text(cx, cy, text="♛", fill="#facc15", font=("Arial", int(sz * 0.45), "bold"), tags="a")
        self.r.after(18, lambda: self.anim_etape(p, r0, c0, r1, c1, cb, st + 1))
    def anim_chaine(self, r0, c0, p, ch, cb, idx=0):
        if idx >= len(ch):
            rf, cf, _ = ch[-1]
            if (p == 1 and rf == 0) or (p == -1 and rf == 7): p *= 2
            self.b[rf][cf] = p; self.maj(); return cb()
        r1, c1, cap = ch[idx]
        def apres_un():
            if cap: self.b[cap[0]][cap[1]] = 0
            self.maj(); self.anim_chaine(r1, c1, p, ch, cb, idx + 1)
        self.anim_etape(p, r0, c0, r1, c1, apres_un)
    def clic(self, r, c):
        if self.lk or self.ov: return
        leg = coups_dames(self.b, 1)
        if self.b[r][c] > 0:
            self.sel = (r, c)
            self.cibles = [mv[2][-1][:2] for mv in leg if (mv[0], mv[1]) == (r, c)]
            if not self.cibles and any(mv[2][0][2] is not None for mv in leg):
                self.cv.itemconfig(self.msg, text="⚠️ Prise obligatoire (et prise majoritaire) !")
            return self.maj()
        if self.sel:
            for mv in leg:
                if (mv[0], mv[1]) == self.sel and mv[2][-1][:2] == (r, c):
                    self.lk = True; r0, c0, ch = mv; p = self.b[r0][c0]; self.b[r0][c0] = 0
                    self.sel = None; self.cibles = []; self.maj()
                    def fin_j():
                        self.dernier = ((r0, c0), (r, c)); self.maj()
                        if not coups_dames(self.b, -1):
                            self.lk = False; messagebox.showinfo("Fin de partie", "VICTOIRE ! Vous avez gagné aux Dames !"); return self.cfg()
                        self.cv.itemconfig(self.msg, text="Tour de l'ordinateur..."); self.r.after(300, self.ia)
                    return self.anim_chaine(r0, c0, p, ch, fin_j)
    def ia(self):
        leg = coups_dames(self.b, -1)
        if not leg: self.lk = False; return
        if self.niv <= 2: mv = random.choice(leg)
        else:
            scored = []
            for m in leg:
                b1 = simuler_dame(self.b, m)
                sc = -eval_dames(b1) + len(m[2]) * 12
                if self.niv >= 5:
                    rep = coups_dames(b1, 1)
                    if rep: sc -= max(eval_dames(simuler_dame(b1, rm)) + eval_dames(b1) for rm in rep)
                scored.append((sc, m))
            scored.sort(key=lambda x: x[0], reverse=True)
            mv = scored[0][1]
        r0, c0, ch = mv; p = self.b[r0][c0]; self.b[r0][c0] = 0; self.maj()
        def fin_ia():
            self.dernier = ((r0, c0), ch[-1][:2]); self.lk = False; self.maj()
            if not coups_dames(self.b, 1):
                messagebox.showinfo("Fin de partie", "DÉFAITE ! L'ordinateur gagne aux Dames !"); return self.cfg()
            oblig = " (Prise obligatoire !)" if any(m[2][0][2] is not None for m in coups_dames(self.b, 1)) else ""
            self.cv.itemconfig(self.msg, text=f"À vous de jouer (Blancs) !{oblig}")
        self.anim_chaine(r0, c0, p, ch, fin_ia)

if __name__ == "__main__":
    r = tk.Tk(); Dames(r); r.mainloop()