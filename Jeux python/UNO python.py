from datetime import datetime
import json, os, random, tkinter as tk
from tkinter import messagebox

SAVE_FILE = "uno_save.json"
COULS = ["R", "J", "V", "B"]
HEX_C = {"R": "#dc2626", "J": "#eab308", "V": "#16a34a", "B": "#2563eb", "N": "#1e293b"}
NOM_C = {"R": "Rouge", "J": "Jaune", "V": "Vert", "B": "Bleu"}
DIFF = {1: ("Paisible", "★"), 2: ("Facile", "★★"), 3: ("Moyen", "★★★"), 4: ("Difficile", "★★★★"), 5: ("Extrême", "★★★★★"), 6: ("Impossible", "★★★★★★")}

def pts_uno(c):
    _, val = c
    if val in ("JOK", "+4"): return 50
    if val in ("+2", "INV", "PAS"): return 20
    return int(val)

def jouable_uno(c, coul_act, val_act):
    cl, val = c
    return cl == "N" or cl == coul_act or val == val_act

def label_carte(val):
    return {"INV": "⇄", "PAS": "⊘", "JOK": "★"}.get(val, val)

def draw_uno(cv, cx, cy, c, face=True, tag="c", sc=1.0, sel=False):
    hw, hh = 36 * sc, 54 * sc
    x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
    cv.create_rectangle(x0 + 3 * sc, y0 + 4 * sc, x1 + 3 * sc, y1 + 4 * sc, fill="#162819", outline="", tags=tag)
    cv.create_rectangle(x0, y0, x1, y1, fill="#fff", outline="#facc15" if sel else "#111", width=max(2 if sel else 1, int((3 if sel else 2) * sc)), tags=tag)
    m = 4 * sc
    if not face:
        cv.create_rectangle(x0 + m, y0 + m, x1 - m, y1 - m, fill="#111827", outline="", tags=tag)
        cv.create_oval(x0 + 7 * sc, y0 + 18 * sc, x1 - 7 * sc, y1 - 18 * sc, fill="#dc2626", outline="#facc15", width=max(1, int(2 * sc)), tags=tag)
        cv.create_text(cx, cy, text="UNO", fill="#facc15", font=("Arial", max(8, int(13 * sc)), "bold"), angle=15, tags=tag)
        return
    cl, val = c
    bg = HEX_C[cl]
    cv.create_rectangle(x0 + m, y0 + m, x1 - m, y1 - m, fill=bg, outline="", tags=tag)
    cv.create_oval(x0 + 6 * sc, y0 + 14 * sc, x1 - 6 * sc, y1 - 14 * sc, fill="#fff", outline="", tags=tag)
    if cl == "N":
        for i, qcol in enumerate(("#dc2626", "#2563eb", "#eab308", "#16a34a")):
            cv.create_arc(x0 + 8 * sc, y0 + 16 * sc, x1 - 8 * sc, y1 - 16 * sc, start=i * 90, extent=90, fill=qcol, outline="", tags=tag)
    txt = label_carte(val)
    tcol = "#111" if cl == "N" else bg
    cv.create_text(cx, cy, text=txt, fill="white" if cl == "N" else tcol, font=("Arial", max(11, int(21 * sc)), "bold"), tags=tag)
    fs = ("Arial", max(7, int(10 * sc)), "bold")
    cv.create_text(x0 + 11 * sc, y0 + 13 * sc, text=txt, fill="white", font=fs, tags=tag)
    cv.create_text(x1 - 11 * sc, y1 - 13 * sc, text=txt, fill="white", font=fs, tags=tag)
class Uno:
    def __init__(self, r):
        self.r = r; r.title("UNO"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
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
        self.clr(); self.r.configure(bg="#5c3a21"); self.cib = tk.IntVar(value=250); self.nbj_var = tk.IntVar(value=4); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="UNO", font=("Georgia", 32, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=8)
        tk.Label(box, text="Nombre de joueurs (2 à 10) :", font=("Arial", 11, "bold"), bg="#5c3a21", fg="#fef3c7").pack()
        fj = tk.Frame(box, bg="#5c3a21"); fj.pack(pady=6)
        for j in range(2, 11):
            tk.Radiobutton(fj, text=f"{j}J", variable=self.nbj_var, value=j, indicatoron=0, width=4, font=("Arial", 10, "bold"), bg="#166534", fg="white", selectcolor="#d97706").pack(side="left", padx=2)
        tk.Label(box, text="Score de victoire :", font=("Arial", 11, "bold"), bg="#5c3a21", fg="#fef3c7").pack(pady=(4, 0))
        fo = tk.Frame(box, bg="#5c3a21"); fo.pack(pady=6)
        for p in (150, 250, 500):
            tk.Radiobutton(fo, text=f"{p} pts", variable=self.cib, value=p, indicatoron=0, width=8, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706").pack(side="left", padx=6)
        for n, (nm, et) in DIFF.items():
            tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=24, bg="#166534", fg="#facc15", command=lambda x=n: self.match(x)).pack(pady=3)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=10)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
    def sauver(self):
        lst = self.lire_saves()
        if self.sid is None: self.sid = int(datetime.now().timestamp() * 1000)
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "niv": self.niv, "nb_j": self.nb_j, "obj": self.obj, "scores": self.scores, "paq": self.paq, "defausse": self.defausse, "mains": self.mains, "coul_act": self.coul_act, "sens": self.sens, "uno_dit": self.uno_dit}
        lst = [x for x in lst if x.get("id") != self.sid]; lst.insert(0, data); self.ecrire_saves(lst)

    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id"); self.niv, (self.nd, self.ed) = d["niv"], DIFF[d["niv"]]
        self.nb_j = d.get("nb_j", 2); self.obj = d["obj"]
        self.scores = list(d["scores"]); self.paq = [tuple(c) for c in d["paq"]]
        self.defausse = [tuple(c) for c in d["defausse"]]
        self.mains = [[tuple(c) for c in m] for m in d["mains"]]
        self.coul_act = d["coul_act"]; self.sens = d.get("sens", 1); self.uno_dit = d.get("uno_dit", False)
        self.a_pioche = False; self.lk = False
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

    def creer_paquet(self):
        nb_jeux = 2 if self.nb_j >= 5 else 1
        paq = []
        for _ in range(nb_jeux):
            for cl in COULS:
                paq.append((cl, "0"))
                for v in ["1","2","3","4","5","6","7","8","9","+2","INV","PAS"]:
                    paq.extend([(cl, v), (cl, v)])
            for _ in range(4):
                paq.extend([("N", "JOK"), ("N", "+4")])
        random.shuffle(paq)
        return paq

    def manche(self):
        self.paq = self.creer_paquet()
        self.mains = [[self.paq.pop() for _ in range(7)] for _ in range(self.nb_j)]
        c_init = self.paq.pop()
        while c_init[0] == "N":
            self.paq.insert(0, c_init); random.shuffle(self.paq); c_init = self.paq.pop()
        self.defausse = [c_init]; self.coul_act = c_init[0]
        self.sens = 1; self.uno_dit = False; self.a_pioche = False; self.lk = False
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="À vous de jouer ! Posez une carte ou piochez.")
    def dims(self):
        w = max(540, self.r.winfo_width()); h = max(620, self.r.winfo_height())
        sc = max(0.78, min(1.3, h / 760)); return w, h, sc

    def init_plateau(self):
        self.clr(); self.cv = tk.Canvas(self.r, bg="#854d27", highlightthickness=0); self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.redraw_all())
        tk.Button(self.r, text="⏸", font=("Arial", 14, "bold"), bg="#334155", fg="white", command=self.menu_pause).place(relx=0.985, y=14, anchor="ne", width=44, height=40)
        fb = tk.Frame(self.r, bg="#5c3a21"); fb.place(relx=0.5, rely=0.985, anchor="s")
        for txt, bg, cmd in [("📣 DIRE UNO !", "#dc2626", self.dire_uno), ("⏭ Passer", "#d97706", self.passer_tour_j), ("🎨 Trier", "#334155", self.trier)]:
            tk.Button(fb, text=txt, font=("Arial", 10, "bold"), bg=bg, fg="white", padx=12, pady=4, command=cmd).pack(side="left", padx=5)
        self.r.update_idletasks(); self.redraw_all()

    def redraw_all(self):
        if not self.cv: return
        w, h, _ = self.dims(); self.cv.delete("bg")
        for i, x in enumerate(range(0, w + 70, 70)):
            self.cv.create_rectangle(x, 0, x + 70, h, fill="#8c5327" if i % 2 == 0 else "#7c4720", outline="#5c3314", width=2, tags="bg")
            for g in range(16, 62, 22): self.cv.create_line(x + g, 0, x + g + 4, h, fill="#6e3d19", dash=(18, 9), tags="bg")
        tx0, ty0, tx1, ty1 = w * 0.16, h * 0.25, w * 0.84, h * 0.70
        self.cv.create_rectangle(tx0, ty0, tx1, ty1, fill="#14532d", outline="#052e16", width=6, tags="bg")
        self.cv.create_rectangle(tx0 + 8, ty0 + 8, tx1 - 8, ty1 - 8, fill="#166534", outline="#86efac", dash=(8, 5), width=2, tags="bg")
        h_box = 42 + min(self.nb_j, 6) * 20 + (20 if self.nb_j > 6 else 0)
        self.cv.create_rectangle(14, 14, 152, h_box, fill="#3b1f0e", outline="#facc15", width=2, tags="bg")
        self.cv.create_text(83, 27, text=f"Obj : {self.obj} pts", fill="#fef3c7", font=("Arial", 9, "bold"), tags="bg")
        self.lbl_sc = []
        for i in range(min(self.nb_j, 6)):
            self.lbl_sc.append(self.cv.create_text(83, 46 + i * 19, text="", fill="#86efac" if i == 0 else "#fca5a5", font=("Arial", 8, "bold"), tags="bg"))
        if self.nb_j > 6:
            self.lbl_extra = self.cv.create_text(83, 46 + 6 * 19, text=f"+ {self.nb_j - 6} autres joueurs", fill="#fef08a", font=("Arial", 8, "italic"), tags="bg")
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w / 2, h * 0.285, text=cur_msg, fill="#fef08a", font=("Arial", 11, "bold"), tags=("bg", "msg"))
        self.maj()

    def pos_robot(self, ia_i):
        w, h, _ = self.dims()
        nb_ia = self.nb_j - 1
        zone_w = (w * 0.72) / nb_ia
        cx = w * 0.17 + zone_w * (ia_i - 0.5)
        return cx, h * 0.11

    def anim_uno(self, c, x0, y0, x1, y1, face, sc_a, cb, st=0):
        if st > 7: self.cv.delete("anim"); return cb()
        self.cv.delete("anim"); p = 1 - (1 - st / 7) ** 2
        draw_uno(self.cv, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, c, face, "anim", sc_a, False)
        self.cv.tag_raise("msg")
        self.r.after(18, lambda: self.anim_uno(c, x0, y0, x1, y1, face, sc_a, cb, st + 1))

    def maj(self):
        if not self.cv: return
        w, h, sc = self.dims(); self.cv.delete("d")
        for i, tid in enumerate(self.lbl_sc):
            nom = "Vous" if i == 0 else f"Ordi {i}"
            self.cv.itemconfig(tid, text=f"{nom} ({len(self.mains[i])}) : {self.scores[i]}")
        # Indicateur de couleur active + sens de rotation
        cx_c, cy_c = w * 0.63, h * 0.48
        self.cv.create_oval(cx_c - 34 * sc, cy_c - 34 * sc, cx_c + 34 * sc, cy_c + 34 * sc, fill=HEX_C[self.coul_act], outline="#facc15", width=3, tags="d")
        self.cv.create_text(cx_c, cy_c, text="↻" if self.sens == 1 else "↺", fill="white", font=("Arial", int(20 * sc), "bold"), tags="d")
        self.cv.create_text(cx_c, cy_c + 44 * sc, text=NOM_C[self.coul_act], fill="#fef08a", font=("Arial", 9, "bold"), tags="d")
        # Pioche à gauche du centre
        px, py = w * 0.39, h * 0.48
        draw_uno(self.cv, px, py, None, False, ("d", "pio"), sc * 0.9)
        self.cv.create_text(px, py + 58 * sc, text=f"Pioche ({len(self.paq)})", fill="#fef3c7", font=("Arial", 9, "bold"), tags=("d", "pio"))
        self.cv.tag_bind("pio", "<Button-1>", lambda e: self.piocher_j())
        # Défausse au centre
        dx, dy = w * 0.50, h * 0.48
        top_c = self.defausse[-1]
        draw_uno(self.cv, dx, dy, top_c, True, "d", sc * 0.95)
        # Adversaires (1 à nb_j - 1) répartis proprement en haut
        sc_ia = 0.42 if self.nb_j >= 7 else (0.52 if self.nb_j >= 5 else 0.62)
        for ia_i in range(1, self.nb_j):
            bx, by = self.pos_robot(ia_i)
            n = len(self.mains[ia_i])
            draw_uno(self.cv, bx, by, None, False, "d", sc * sc_ia)
            self.cv.create_oval(bx - 13, by - 13, bx + 13, by + 13, fill="#111827", outline="#facc15", width=2, tags="d")
            self.cv.create_text(bx, by, text=str(n), fill="#facc15", font=("Arial", 9, "bold"), tags="d")
            self.cv.create_text(bx, by + 40 * sc * sc_ia + 10, text=f"Ordi {ia_i}", fill="#fef3c7", font=("Arial", 8, "bold"), tags="d")
        # Main du joueur (cartes jouables montées/agrandies + survol jaune clair transparent)
        nj = len(self.mains[0]); val_act = top_c[1]
        for i, c in enumerate(self.mains[0]):
            jouable = (not self.lk) and jouable_uno(c, self.coul_act, val_act)
            sc_c = sc * (0.96 if jouable else 0.85)
            cx = w / 2 + (i - (nj - 1) / 2) * min(46 * sc, (w * 0.80) / max(1, nj))
            cy = h * 0.81 - (14 * sc if jouable else 0)
            tg = f"mj_{i}"
            draw_uno(self.cv, cx, cy, c, True, ("d", tg), sc_c, False)
            hw, hh = 36 * sc_c, 54 * sc_c
            hov = self.cv.create_rectangle(cx - hw, cy - hh, cx + hw, cy + hh, fill="#fef08a", stipple="gray25", outline="#fef08a", width=2, state="hidden", tags=("d", tg))
            self.cv.tag_bind(tg, "<Enter>", lambda e, hid=hov: self.cv.itemconfig(hid, state="normal"))
            self.cv.tag_bind(tg, "<Leave>", lambda e, hid=hov: self.cv.itemconfig(hid, state="hidden"))
            self.cv.tag_bind(tg, "<Button-1>", lambda e, x=i: self.clic_j(x))
        self.cv.tag_raise("msg")
    def trier(self):
        if self.lk or self.ov: return
        self.mains[0].sort(key=lambda c: (COULS.index(c[0]) if c[0] in COULS else 9, c[1]))
        self.maj()

    def dire_uno(self):
        if self.ov: return
        if len(self.mains[0]) <= 2:
            self.uno_dit = True
            self.cv.itemconfig(self.msg, text="📣 VOUS AVEZ CRIÉ UNO !")
        else:
            self.cv.itemconfig(self.msg, text="Vous ne pouvez crier UNO qu'avec 1 ou 2 cartes !")

    def piocher_une(self):
        if not self.paq:
            if len(self.defausse) <= 1: return None
            top = self.defausse.pop()
            self.paq = list(self.defausse); self.defausse = [top]
            random.shuffle(self.paq)
        return self.paq.pop()

    def choisir_couleur_ov(self, cb):
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=340, height=180)
        tk.Label(self.ov, text="Choisissez la nouvelle couleur :", font=("Arial", 12, "bold"), bg="#3b1f0e", fg="#facc15").pack(pady=14)
        fb = tk.Frame(self.ov, bg="#3b1f0e"); fb.pack(pady=6)
        for cl in COULS:
            tk.Button(fb, text=NOM_C[cl], font=("Arial", 11, "bold"), width=7, bg=HEX_C[cl], fg="white", command=lambda x=cl: (self.fermer_ov(), cb(x))).pack(side="left", padx=5)

    def clic_j(self, i):
        if self.lk or self.ov: return
        c = self.mains[0][i]; top_c = self.defausse[-1]
        if not jouable_uno(c, self.coul_act, top_c[1]):
            self.cv.itemconfig(self.msg, text="Cette carte ne correspond ni à la couleur ni au symbole !"); return
        w, h, sc = self.dims(); nj = len(self.mains[0])
        x0 = w / 2 + (i - (nj - 1) / 2) * min(46 * sc, (w * 0.80) / max(1, nj))
        y0 = h * 0.81 - 14 * sc
        self.lk = True; self.mains[0].pop(i); self.maj()
        def fin_pose():
            self.defausse.append(c); self.a_pioche = False
            if len(self.mains[0]) > 1: self.uno_dit = False
            if c[0] == "N":
                self.choisir_couleur_ov(lambda cl_ch: self.resoudre_carte(0, c, cl_ch))
            else:
                self.resoudre_carte(0, c, c[0])
        self.anim_uno(c, x0, y0, w * 0.50, h * 0.48, True, sc * 0.95, fin_pose)

    def piocher_j(self):
        if self.lk or self.ov: return
        if self.a_pioche:
            self.cv.itemconfig(self.msg, text="Vous avez déjà pioché ! Jouez la carte ou cliquez sur '⏭ Passer'."); return
        c = self.piocher_une()
        if not c: return self.fin_manche(None)
        self.lk = True; w, h, sc = self.dims()
        nj = len(self.mains[0]) + 1
        tx = w / 2 + ((nj - 1) / 2) * min(46 * sc, (w * 0.80) / max(1, nj))
        def fin_pio():
            self.mains[0].append(c); self.a_pioche = True; self.uno_dit = False; self.lk = False; self.maj()
            if jouable_uno(c, self.coul_act, self.defausse[-1][1]):
                self.cv.itemconfig(self.msg, text="Carte piochée jouable ! Vous pouvez la poser ou Passer.")
            else:
                self.cv.itemconfig(self.msg, text="Carte non jouable, tour passé automatiquement...")
                self.lk = True; self.r.after(700, lambda: self.suivant(0, 1))
        self.anim_uno(c, w * 0.39, h * 0.48, tx, h * 0.81, True, sc * 0.9, fin_pio)

    def passer_tour_j(self):
        if self.lk or self.ov: return
        if not self.a_pioche:
            self.cv.itemconfig(self.msg, text="Vous devez d'abord piocher une carte avant de passer !"); return
        self.a_pioche = False; self.lk = True
        self.suivant(0, 1)

    def resoudre_carte(self, joueur, c, nouv_coul):
        self.coul_act = nouv_coul
        if len(self.mains[joueur]) == 1 and joueur == 0 and not self.uno_dit:
            for _ in range(2):
                p = self.piocher_une()
                if p: self.mains[0].append(p)
            messagebox.showwarning("Contre-UNO !", "Vous avez oublié de crier UNO ! +2 cartes de pénalité.")
        self.maj()
        if not self.mains[joueur]:
            return self.fin_manche(joueur)
        val = c[1]; saut = 1
        if val == "INV":
            if self.nb_j == 2: saut = 2
            else: self.sens *= -1
        elif val == "PAS":
            saut = 2
        elif val in ("+2", "+4"):
            nb_p = 4 if val == "+4" else 2
            cible = (joueur + self.sens) % self.nb_j
            for _ in range(nb_p):
                p = self.piocher_une()
                if p: self.mains[cible].append(p)
            if cible == 0: self.uno_dit = False
            saut = 2
        self.maj()
        self.suivant(joueur, saut)

    def suivant(self, joueur, saut):
        prochain = (joueur + self.sens * saut) % self.nb_j
        if prochain == 0:
            self.lk = False; self.a_pioche = False
            self.cv.itemconfig(self.msg, text=f"À vous de jouer ! (Couleur : {NOM_C[self.coul_act]})")
            self.maj()
        else:
            self.lk = True
            self.cv.itemconfig(self.msg, text=f"Tour de Ordi {prochain}...")
            self.r.after(450, lambda: self.tour_ia(prochain))

    def tour_ia(self, ia_i):
        w, h, sc = self.dims(); bx, by = self.pos_robot(ia_i)
        main = self.mains[ia_i]; top_c = self.defausse[-1]
        jouables = [(idx, c) for idx, c in enumerate(main) if jouable_uno(c, self.coul_act, top_c[1])]
        if not jouables:
            c_p = self.piocher_une()
            if not c_p: return self.fin_manche(None)
            self.cv.itemconfig(self.msg, text=f"Ordi {ia_i} pioche...")
            def fin_pio_ia():
                main.append(c_p); self.maj()
                if jouable_uno(c_p, self.coul_act, self.defausse[-1][1]):
                    self.r.after(250, lambda: self.tour_ia(ia_i))
                else:
                    self.suivant(ia_i, 1)
            return self.anim_uno(None, w * 0.39, h * 0.48, bx, by, False, sc * 0.65, fin_pio_ia)
        if self.niv <= 2: idx, c_ia = random.choice(jouables)
        else: idx, c_ia = max(jouables, key=lambda x: pts_uno(x[1]))
        main.pop(idx); self.maj()
        coul_choisie = c_ia[0]
        if c_ia[0] == "N":
            freqs = {cl: sum(1 for x in main if x[0] == cl) for cl in COULS}
            coul_choisie = max(freqs, key=freqs.get)
        def fin_pose_ia():
            self.defausse.append(c_ia)
            uno_txt = " — 📣 UNO !" if len(main) == 1 else ""
            self.cv.itemconfig(self.msg, text=f"Ordi {ia_i} joue {label_carte(c_ia[1])} ({NOM_C[coul_choisie]}){uno_txt}")
            self.resoudre_carte(ia_i, c_ia, coul_choisie)
        self.anim_uno(c_ia, bx, by, w * 0.50, h * 0.48, True, sc * 0.95, fin_pose_ia)

    def fin_manche(self, gagnant):
        self.lk = False; self.maj()
        if gagnant is not None:
            gain = sum(pts_uno(c) for i, m in enumerate(self.mains) if i != gagnant for c in m)
            self.scores[gagnant] += gain
            nom_g = "Vous gagnez" if gagnant == 0 else f"Ordi {gagnant} gagne"
            tit = f"🎉 {nom_g} la manche (+{gain} pts) !"
        else:
            tit = "Paquet épuisé ! Manche nulle."
        self.maj()
        recap = "\n".join(f"{'Vous' if i == 0 else f'Ordi {i}'} : {self.scores[i]} pts" for i in range(self.nb_j))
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
    r = tk.Tk(); app = Uno(r); app.fs = False; r.attributes("-fullscreen", False); r.state("zoomed"); r.mainloop()
