from datetime import datetime
import json, os, random, tkinter as tk
from tkinter import messagebox

SAVE_FILE = "echecs_save.json"
DIFF = {1: ("Paisible", "★"), 2: ("Facile", "★★"), 3: ("Moyen", "★★★"), 4: ("Difficile", "★★★★"), 5: ("Extrême", "★★★★★"), 6: ("Impossible", "★★★★★★")}
PIECES = {"R": "♔", "D": "♕", "T": "♖", "F": "♗", "C": "♘", "P": "♙", "r": "♚", "d": "♛", "t": "♜", "f": "♝", "c": "♞", "p": "♟"}
VAL_P = {"P": 10, "C": 30, "F": 32, "T": 50, "D": 90, "R": 900}

def pseudo_coups(b, r, c, roq, ep):
    p = b[r][c]
    if p == ".": return []
    bl = p.isupper(); u = p.upper(); res = []
    def gl(dirs, lim=8):
        for dr, dc in dirs:
            for k in range(1, lim + 1):
                nr, nc = r + dr * k, c + dc * k
                if not (0 <= nr < 8 and 0 <= nc < 8): break
                q = b[nr][nc]
                if q == ".": res.append((r, c, nr, nc, None))
                else:
                    if q.isupper() != bl: res.append((r, c, nr, nc, None))
                    break
    if u == "P":
        d = -1 if bl else 1; start = 6 if bl else 1; prom = 0 if bl else 7
        if 0 <= r + d < 8 and b[r + d][c] == ".":
            res.append((r, c, r + d, c, "prom" if r + d == prom else None))
            if r == start and b[r + 2 * d][c] == ".": res.append((r, c, r + 2 * d, c, "dbl"))
        for dc in (-1, 1):
            nr, nc = r + d, c + dc
            if 0 <= nr < 8 and 0 <= nc < 8:
                if b[nr][nc] != "." and b[nr][nc].isupper() != bl:
                    res.append((r, c, nr, nc, "prom" if nr == prom else None))
                elif ep == (nr, nc):
                    res.append((r, c, nr, nc, "ep"))
    elif u == "C":
        for dr, dc in [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < 8 and 0 <= nc < 8 and (b[nr][nc] == "." or b[nr][nc].isupper() != bl):
                res.append((r, c, nr, nc, None))
    elif u == "T": gl([(-1, 0), (1, 0), (0, -1), (0, 1)])
    elif u == "F": gl([(-1, -1), (-1, 1), (1, -1), (1, 1)])
    elif u == "D": gl([(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)])
    elif u == "R":
        gl([(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)], 1)
        row = 7 if bl else 0
        if r == row and c == 4:
            if ("K" if bl else "k") in roq and b[row][5] == "." and b[row][6] == "." and b[row][7] == ("T" if bl else "t"):
                res.append((row, 4, row, 6, "oo"))
            if ("Q" if bl else "q") in roq and b[row][3] == "." and b[row][2] == "." and b[row][1] == "." and b[row][0] == ("T" if bl else "t"):
                res.append((row, 4, row, 2, "ooo"))
    return res
def simuler(b, mv, prom_ch="D"):
    nb = [row[:] for row in b]; r0, c0, r1, c1, sp = mv; p = nb[r0][c0]; nb[r0][c0] = "."
    if sp == "ep": nb[r0][c1] = "."
    elif sp == "oo": nb[r0][5], nb[r0][7] = nb[r0][7], "."
    elif sp == "ooo": nb[r0][3], nb[r0][0] = nb[r0][0], "."
    nb[r1][c1] = (prom_ch if p.isupper() else prom_ch.lower()) if sp == "prom" else p
    return nb

def roi_pos(b, bl):
    roi = "R" if bl else "r"
    for r in range(8):
        for c in range(8):
            if b[r][c] == roi: return (r, c)
    return None

def en_echec(b, bl):
    kp = roi_pos(b, bl)
    if not kp: return True
    for r in range(8):
        for c in range(8):
            if b[r][c] != "." and b[r][c].isupper() != bl:
                for mv in pseudo_coups(b, r, c, "", None):
                    if (mv[2], mv[3]) == kp: return True
    return False

def coups_legaux(b, bl, roq, ep):
    res = []
    for r in range(8):
        for c in range(8):
            if b[r][c] != "." and b[r][c].isupper() == bl:
                for mv in pseudo_coups(b, r, c, roq, ep):
                    if mv[4] in ("oo", "ooo"):
                        if en_echec(b, bl): continue
                        mid_c = 5 if mv[4] == "oo" else 3
                        if en_echec(simuler(b, (mv[0], 4, mv[0], mid_c, None)), bl): continue
                    if not en_echec(simuler(b, mv), bl):
                        res.append(mv)
    return res

def eval_plateau(b):
    tot = 0
    for r in range(8):
        for c in range(8):
            p = b[r][c]
            if p != ".":
                v = VAL_P[p.upper()] + (2 if 2 <= r <= 5 and 2 <= c <= 5 else 0)
                tot += (-v if p.islower() else v)
    return tot
class Echecs:
    def __init__(self, r):
        self.r = r; r.title("Échecs"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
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
            camp = "♔" if d.get("j_blanc", True) else "♚"
            row = tk.Frame(fr, bg="#5c3a21", bd=2, relief="groove"); row.pack(fill="x", pady=4, padx=4)
            tk.Button(row, text=f"▶ {dt} {camp} | Coup #{d.get('coups', 1)} | {et} {nm}", font=("Arial", 10, "bold"), width=38, bg="#d97706", fg="white", anchor="w", padx=8, command=lambda i=idx: self.charger(i)).pack(side="left", padx=4, pady=4)
            tk.Button(row, text="🗑", font=("Arial", 11, "bold"), width=3, bg="#b91c1c", fg="white", command=lambda i=idx: self.confirm_suppr(i)).pack(side="right", padx=4, pady=4)
    def cfg(self):
        self.clr(); self.r.configure(bg="#5c3a21"); self.sid = None
        self.coul_joueur = tk.StringVar(value="B")
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="♔ ÉCHECS ♚", font=("Georgia", 30, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=14)
        tk.Label(box, text="Jouer avec les :", font=("Arial", 12, "bold"), bg="#5c3a21", fg="#fef3c7").pack(pady=(2, 4))
        fc = tk.Frame(box, bg="#5c3a21"); fc.pack(pady=(0, 10))
        tk.Radiobutton(fc, text="♔ Blancs", variable=self.coul_joueur, value="B", indicatoron=0, width=11, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706", pady=4).pack(side="left", padx=6)
        tk.Radiobutton(fc, text="♚ Noirs", variable=self.coul_joueur, value="N", indicatoron=0, width=11, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706", pady=4).pack(side="left", padx=6)
        tk.Label(box, text="Choisissez la difficulté :", font=("Arial", 12, "bold"), bg="#5c3a21", fg="#fef3c7").pack(pady=4)
        for n, (nm, et) in DIFF.items():
            tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=24, bg="#166534", fg="#facc15", command=lambda x=n: self.start(x)).pack(pady=4)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=16)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
    def sauver(self):
        lst = self.lire_saves()
        if self.sid is None: self.sid = int(datetime.now().timestamp() * 1000)
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "niv": self.niv, "j_blanc": self.j_blanc, "b": self.b, "roq": self.roq, "ep": self.ep, "cap_j": self.cap_j, "cap_ia": self.cap_ia, "coups": self.coups_n}
        lst = [x for x in lst if x.get("id") != self.sid]; lst.insert(0, data); self.ecrire_saves(lst)
    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id"); self.niv, (self.nd, self.ed) = d["niv"], DIFF[d["niv"]]
        self.j_blanc = d.get("j_blanc", True)
        self.b = [list(r) for r in d["b"]]; self.roq = d["roq"]
        self.ep = tuple(d["ep"]) if d["ep"] else None
        self.cap_j, self.cap_ia, self.coups_n = d["cap_j"], d["cap_ia"], d.get("coups", 1)
        self.sel, self.cibles, self.dernier, self.lk = None, [], None, False
        nom_c = "Blancs" if self.j_blanc else "Noirs"
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text=f"Partie reprise ! À vous ({nom_c}) !")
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
        self.j_blanc = (self.coul_joueur.get() == "B")
        self.b = [list("tcfdrfct"), list("pppppppp")] + [["."] * 8 for _ in range(4)] + [list("PPPPPPPP"), list("TCFDRFCT")]
        self.roq, self.ep, self.cap_j, self.cap_ia, self.coups_n = "KQkq", None, [], [], 1
        self.sel, self.cibles, self.dernier = None, [], None
        self.lk = not self.j_blanc
        self.init_plateau(); self.maj()
        if self.j_blanc:
            self.cv.itemconfig(self.msg, text="À vous de jouer (Blancs) !")
        else:
            self.cv.itemconfig(self.msg, text="L'ordinateur (Blancs) réfléchit...")
            self.r.after(400, self.ia)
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
        self.cv.create_rectangle(14, 14, 125, 220, fill="#3b1f0e", outline="#facc15", width=2, tags="bg")
        self.cv.create_line(24, 117, 115, 117, fill="#854d27", width=1, tags="bg")
        self.cv.create_text(70, 32, text=f"Ordi ({self.ed})", fill="#fca5a5", font=("Arial", 9, "bold"), tags="bg")
        self.tcap_ia = self.cv.create_text(70, 74, text="", fill="#fef3c7", font=("Arial", 13), width=95, tags="bg")
        nom_j = "Blancs" if self.j_blanc else "Noirs"
        self.cv.create_text(70, 134, text=f"Vous ({nom_j})", fill="#86efac", font=("Arial", 9, "bold"), tags="bg")
        self.tcap_j = self.cv.create_text(70, 176, text="", fill="#fef3c7", font=("Arial", 13), width=95, tags="bg")
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w / 2, 28, text=cur_msg, fill="#fef08a", font=("Arial", 12, "bold"), tags=("bg", "msg"))
        self.maj()
    def maj(self):
        if not self.cv: return
        self.cv.delete("d"); sz, ox, oy = self.geom()
        self.cv.itemconfig(self.tcap_j, text="".join(PIECES[p] for p in self.cap_j))
        self.cv.itemconfig(self.tcap_ia, text="".join(PIECES[p] for p in self.cap_ia))
        k_echec = roi_pos(self.b, True) if en_echec(self.b, True) else (roi_pos(self.b, False) if en_echec(self.b, False) else None)
        for r in range(8):
            for c in range(8):
                vr = r if self.j_blanc else 7 - r
                vc = c if self.j_blanc else 7 - c
                x0, y0 = ox + vc * sz, oy + vr * sz; tg = f"sq_{r}_{c}"
                col = "#fef08a" if self.sel == (r, c) else ("#dc2626" if k_echec == (r, c) else ("#bae6fd" if self.dernier and (r, c) in self.dernier else ("#78350f" if (r + c) % 2 else "#fde68a")))
                self.cv.create_rectangle(x0, y0, x0 + sz, y0 + sz, fill=col, outline="#451a03", tags=("d", tg))
                if (r, c) in self.cibles:
                    self.cv.create_oval(x0 + sz * 0.35, y0 + sz * 0.35, x0 + sz * 0.65, y0 + sz * 0.65, fill="#16a34a", outline="", tags=("d", tg))
                p = self.b[r][c]
                if p != ".":
                    self.cv.create_text(x0 + sz / 2, y0 + sz / 2, text=PIECES[p], fill="#111" if p.islower() else "#1e293b", font=("Arial", int(sz * 0.64)), tags=("d", tg))
                self.cv.tag_bind(tg, "<Button-1>", lambda e, rr=r, cc=c: self.clic(rr, cc))
        self.cv.tag_raise("msg")
    def anim_piece(self, p, r0, c0, r1, c1, cb, st=0):
        if st > 7: self.cv.delete("a"); return cb()
        sz, ox, oy = self.geom(); self.cv.delete("a"); t = st / 7
        vr0, vc0 = (r0, c0) if self.j_blanc else (7 - r0, 7 - c0)
        vr1, vc1 = (r1, c1) if self.j_blanc else (7 - r1, 7 - c1)
        cx = ox + (vc0 + (vc1 - vc0) * t) * sz + sz / 2
        cy = oy + (vr0 + (vr1 - vr0) * t) * sz + sz / 2
        self.cv.create_text(cx, cy, text=PIECES[p], font=("Arial", int(sz * 0.68)), tags="a")
        self.r.after(20, lambda: self.anim_piece(p, r0, c0, r1, c1, cb, st + 1))
    def choisir_prom(self, cb):
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=320, height=160)
        tk.Label(self.ov, text="Promotion du pion :", font=("Arial", 12, "bold"), bg="#3b1f0e", fg="#facc15").pack(pady=12)
        fb = tk.Frame(self.ov, bg="#3b1f0e"); fb.pack()
        for code in ("D", "T", "F", "C"):
            c_piece = code if self.j_blanc else code.lower()
            tk.Button(fb, text=PIECES[c_piece], font=("Arial", 22), bg="#166534", fg="#facc15", width=3, command=lambda x=c_piece: (self.fermer_ov(), cb(x))).pack(side="left", padx=6)
    def maj_droits(self, p, r0, c0, r1, c1):
        if p == "R": self.roq = self.roq.replace("K", "").replace("Q", "")
        elif p == "r": self.roq = self.roq.replace("k", "").replace("q", "")
        if (r0, c0) == (7, 7) or (r1, c1) == (7, 7): self.roq = self.roq.replace("K", "")
        if (r0, c0) == (7, 0) or (r1, c1) == (7, 0): self.roq = self.roq.replace("Q", "")
        if (r0, c0) == (0, 7) or (r1, c1) == (0, 7): self.roq = self.roq.replace("k", "")
        if (r0, c0) == (0, 0) or (r1, c1) == (0, 0): self.roq = self.roq.replace("q", "")
    def clic(self, r, c):
        if self.lk or self.ov: return
        leg = coups_legaux(self.b, self.j_blanc, self.roq, self.ep)
        piece = self.b[r][c]
        est_mienne = (piece != ".") and (piece.isupper() == self.j_blanc)
        if est_mienne:
            self.sel = (r, c)
            self.cibles = [(mv[2], mv[3]) for mv in leg if (mv[0], mv[1]) == (r, c)]
            return self.maj()
        if self.sel:
            for mv in leg:
                if mv[:4] == (*self.sel, r, c):
                    self.sel = None; self.cibles = []
                    def_prom = "D" if self.j_blanc else "d"
                    if mv[4] == "prom": return self.choisir_prom(lambda pr: self.exec_j(mv, pr))
                    return self.exec_j(mv, def_prom)
    def exec_j(self, mv, prom_ch):
        self.lk = True; r0, c0, r1, c1, sp = mv; p = self.b[r0][c0]
        cap = ("p" if self.j_blanc else "P") if sp == "ep" else (self.b[r1][c1] if self.b[r1][c1] != "." else None)
        self.b[r0][c0] = "."
        if sp == "ep": self.b[r0][c1] = "."
        self.maj()
        def fin_j():
            if cap: self.cap_j.append(cap)
            row_r = 7 if self.j_blanc else 0
            tour_j = "T" if self.j_blanc else "t"
            if sp == "oo": self.b[row_r][5], self.b[row_r][7] = tour_j, "."
            elif sp == "ooo": self.b[row_r][3], self.b[row_r][0] = tour_j, "."
            self.b[r1][c1] = prom_ch if sp == "prom" else p
            self.maj_droits(p, r0, c0, r1, c1)
            self.ep = (r0 + (-1 if self.j_blanc else 1), c0) if sp == "dbl" else None
            self.dernier = ((r0, c0), (r1, c1))
            if not self.j_blanc: self.coups_n += 1
            self.maj()
            ia_blanc = not self.j_blanc
            if not coups_legaux(self.b, ia_blanc, self.roq, self.ep):
                self.lk = False
                msg = "ÉCHEC ET MAT ! Vous avez gagné !" if en_echec(self.b, ia_blanc) else "PAT ! Match nul !"
                messagebox.showinfo("Fin de partie", msg); return self.cfg()
            self.cv.itemconfig(self.msg, text="Échec au Roi ! Tour de l'ordi..." if en_echec(self.b, ia_blanc) else "Tour de l'ordinateur...")
            self.r.after(300, self.ia)
        self.anim_piece(p, r0, c0, r1, c1, fin_j)
    def ia(self):
        ia_blanc = not self.j_blanc
        leg = coups_legaux(self.b, ia_blanc, self.roq, self.ep)
        if not leg: self.lk = False; return
        signe = 1 if ia_blanc else -1
        if self.niv <= 2: mv = random.choice(leg)
        else:
            scored = []
            for m in leg:
                b1 = simuler(self.b, m)
                sc = signe * eval_plateau(b1) + (5 if en_echec(b1, self.j_blanc) else 0)
                if self.niv >= 5:
                    rep = coups_legaux(b1, self.j_blanc, "", None)
                    if rep: sc -= max(signe * (eval_plateau(b1) - eval_plateau(simuler(b1, rm))) for rm in rep)
                scored.append((sc, m))
            scored.sort(key=lambda x: x[0], reverse=True)
            mv = scored[0][1]
        r0, c0, r1, c1, sp = mv; p = self.b[r0][c0]
        cap = ("P" if self.j_blanc else "p") if sp == "ep" else (self.b[r1][c1] if self.b[r1][c1] != "." else None)
        self.b[r0][c0] = "."
        if sp == "ep": self.b[r0][c1] = "."
        self.maj()
        def fin_ia():
            if cap: self.cap_ia.append(cap)
            row_r = 0 if self.j_blanc else 7
            tour_ia = "t" if self.j_blanc else "T"
            if sp == "oo": self.b[row_r][5], self.b[row_r][7] = tour_ia, "."
            elif sp == "ooo": self.b[row_r][3], self.b[row_r][0] = tour_ia, "."
            self.b[r1][c1] = ("D" if ia_blanc else "d") if sp == "prom" else p
            self.maj_droits(p, r0, c0, r1, c1)
            self.ep = (r0 + (1 if self.j_blanc else -1), c0) if sp == "dbl" else None
            self.dernier = ((r0, c0), (r1, c1))
            if self.j_blanc: self.coups_n += 1
            self.lk = False; self.maj()
            nom_j = "Blancs" if self.j_blanc else "Noirs"
            if not coups_legaux(self.b, self.j_blanc, self.roq, self.ep):
                msg = "ÉCHEC ET MAT ! L'ordinateur gagne !" if en_echec(self.b, self.j_blanc) else "PAT ! Match nul !"
                messagebox.showinfo("Fin de partie", msg); return self.cfg()
            self.cv.itemconfig(self.msg, text="⚠️ ÉCHEC ! Protégez votre Roi !" if en_echec(self.b, self.j_blanc) else f"À vous de jouer ({nom_j}) !")
        self.anim_piece(p, r0, c0, r1, c1, fin_ia)

if __name__ == "__main__":
    r = tk.Tk(); app = Echecs(r); app.fs = False; r.attributes("-fullscreen", False); r.state("zoomed"); r.mainloop()
