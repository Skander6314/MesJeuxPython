from datetime import datetime
import json, os, random, tkinter as tk
from tkinter import messagebox

SAVE_FILE = "tekdheb_save.json"
COUL = ["♦", "♥", "♠", "♣"]
NOM_VAL = {1: "As", 11: "Valet", 12: "Dame", 13: "Roi"}
DIFF = {1: ("Paisible", "★"), 2: ("Facile", "★★"), 3: ("Moyen", "★★★"), 4: ("Difficile", "★★★★"), 5: ("Extrême", "★★★★★"), 6: ("Impossible", "★★★★★★")}
PIPS = {1: [(38, 56)], 2: [(38, 26), (38, 86)], 3: [(38, 22), (38, 56), (38, 90)], 4: [(23, 26), (53, 26), (23, 86), (53, 86)], 5: [(23, 26), (53, 26), (38, 56), (23, 86), (53, 86)], 6: [(23, 22), (53, 22), (23, 56), (53, 56), (23, 90), (53, 90)], 7: [(23, 22), (53, 22), (38, 39), (23, 56), (53, 56), (23, 90), (53, 90)], 8: [(23, 20), (53, 20), (38, 38), (23, 56), (53, 56), (38, 74), (23, 92), (53, 92)], 9: [(23, 20), (53, 20), (23, 44), (53, 44), (38, 56), (23, 68), (53, 68), (23, 92), (53, 92)], 10: [(23, 20), (53, 20), (38, 32), (23, 44), (53, 44), (23, 68), (53, 68), (38, 80), (23, 92), (53, 92)]}

def nom_v(v): return NOM_VAL.get(v, str(v))

def draw_card(cv, cx, cy, c, face=True, tag="c", sc=1.0, sel=False):
    hw, hh = 38 * sc, 56 * sc
    if sel: cy -= 15 * sc
    x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
    P = lambda x, y: (x0 + x * sc, y0 + y * sc)
    cv.create_rectangle(x0 + 4 * sc, y0 + 5 * sc, x1 + 4 * sc, y1 + 5 * sc, fill="#162819", outline="", tags=tag)
    cv.create_rectangle(x0, y0, x1, y1, fill="#fff", outline="#facc15" if sel else "#111", width=max(2 if sel else 1, int((3 if sel else 2) * sc)), tags=tag)
    if not face:
        cv.create_rectangle(*P(5, 5), *P(71, 107), fill="#b91c1c", outline="#7f1d1d", tags=tag)
        for d in range(10, 105, 10): cv.create_line(*P(6, d), *P(70, d), fill="#fca5a5", dash=(2, 3), tags=tag)
        cv.create_oval(cx - 11 * sc, cy - 11 * sc, cx + 11 * sc, cy + 11 * sc, fill="#fef2f2", outline="#991b1b", width=max(1, int(2 * sc)), tags=tag)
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
class Tekdheb:
    def __init__(self, r):
        self.r = r; r.title("Tekdheb (Le Menteur)"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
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
            tk.Button(row, text=f"▶ {dt} | Vous {len(d['mj'])}-{len(d['mia'])} Ordi | {et} {nm}", font=("Arial", 10, "bold"), width=38, bg="#d97706", fg="white", anchor="w", padx=8, command=lambda i=idx: self.charger(i)).pack(side="left", padx=4, pady=4)
            tk.Button(row, text="🗑", font=("Arial", 11, "bold"), width=3, bg="#b91c1c", fg="white", command=lambda i=idx: self.confirm_suppr(i)).pack(side="right", padx=4, pady=4)
    def cfg(self):
        self.clr(); self.r.configure(bg="#5c3a21"); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="TEKDHEB (LE MENTEUR)", font=("Georgia", 26, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=14)
        tk.Label(box, text="Choisissez la difficulté :", font=("Arial", 12, "bold"), bg="#5c3a21", fg="#fef3c7").pack(pady=6)
        for n, (nm, et) in DIFF.items():
            tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=24, bg="#166534", fg="#facc15", command=lambda x=n: self.start(x)).pack(pady=4)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=16)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
    def sauver(self):
        lst = self.lire_saves()
        if self.sid is None: self.sid = int(datetime.now().timestamp() * 1000)
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "niv": self.niv, "mj": self.mj, "mia": self.mia, "tas": self.tas, "cible": self.cible}
        lst = [x for x in lst if x.get("id") != self.sid]; lst.insert(0, data); self.ecrire_saves(lst)
    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id"); self.niv, (self.nd, self.ed) = d["niv"], DIFF[d["niv"]]
        self.mj, self.mia, self.tas = [tuple(x) for x in d["mj"]], [tuple(x) for x in d["mia"]], [tuple(x) for x in d["tas"]]
        self.cible, self.sel, self.der, self.lk = d["cible"], set(), None, False
        self.init_plateau(); self.maj()
        txt = f"Annonce : {nom_v(self.cible)}" if self.cible else "Tas vide : annonce libre !"
        self.cv.itemconfig(self.msg, text=f"Partie reprise ! {txt}")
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
        paq = [(v, c) for v in range(1, 14) for c in COUL]; random.shuffle(paq)
        self.mj = sorted(paq[:26], key=lambda c: (c[0], COUL.index(c[1])))
        self.mia = paq[26:]
        self.tas, self.sel, self.cible, self.der, self.lk = [], set(), None, None, False
        self.init_plateau(); self.cv.itemconfig(self.msg, text="Tas vide : choisissez des cartes et annoncez ce que vous voulez !"); self.maj()
    def dims(self):
        w = max(540, self.r.winfo_width()); h = max(620, self.r.winfo_height())
        return w, h, max(0.8, min(1.35, h / 740))
    def trier(self):
        if self.lk or self.ov: return
        self.sel.clear(); self.mj.sort(key=lambda c: (c[0], COUL.index(c[1]))); self.maj()
    def init_plateau(self):
        self.clr(); self.cv = tk.Canvas(self.r, bg="#854d27", highlightthickness=0); self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.redraw_all())
        tk.Button(self.r, text="⏸", font=("Arial", 14, "bold"), bg="#334155", fg="white", command=self.menu_pause).place(relx=0.985, y=14, anchor="ne", width=44, height=40)
        fb = tk.Frame(self.r, bg="#5c3a21"); fb.place(relx=0.5, rely=0.985, anchor="s")
        tk.Button(fb, text="123 Trier", font=("Arial", 10, "bold"), bg="#334155", fg="white", padx=8, pady=4, command=self.trier).pack(side="left", padx=5)
        tk.Button(fb, text="▲ Poser face cachée", font=("Arial", 10, "bold"), bg="#166534", fg="white", padx=10, pady=4, command=self.jouer).pack(side="left", padx=5)
        self.btn_tek = tk.Button(fb, text="🚨 TEKDHEB !", font=("Arial", 10, "bold"), bg="#b91c1c", fg="white", padx=10, pady=4, command=self.crier_tekdheb)
        self.btn_tek.pack(side="left", padx=5)
        self.r.update_idletasks(); self.redraw_all()
    def redraw_all(self):
        if not self.cv: return
        w, h, _ = self.dims(); self.cv.delete("bg")
        for i, x in enumerate(range(0, w + 70, 70)):
            self.cv.create_rectangle(x, 0, x + 70, h, fill="#8c5327" if i % 2 == 0 else "#7c4720", outline="#5c3314", width=2, tags="bg")
            for g in range(16, 62, 22): self.cv.create_line(x + g, 0, x + g + 4, h, fill="#6e3d19", dash=(18, 9), tags="bg")
        tx0, ty0, tx1, ty1 = w * 0.16, h * 0.285, w * 0.84, h * 0.695
        self.cv.create_rectangle(tx0, ty0, tx1, ty1, fill="#14532d", outline="#052e16", width=6, tags="bg")
        self.cv.create_rectangle(tx0 + 8, ty0 + 8, tx1 - 8, ty1 - 8, fill="#166534", outline="#86efac", dash=(8, 5), width=2, tags="bg")
        self.cv.create_rectangle(14, 14, 122, 195, fill="#3b1f0e", outline="#facc15", width=2, tags="bg")
        self.cv.create_line(24, 104, 112, 104, fill="#854d27", width=1, tags="bg")
        self.cv.create_text(68, 32, text=f"Ordi ({self.ed})", fill="#fca5a5", font=("Arial", 9, "bold"), tags="bg")
        self.tc_ia = self.cv.create_text(68, 68, text="26 cartes", fill="#fef3c7", font=("Arial", 12, "bold"), tags="bg")
        self.cv.create_text(68, 122, text="Vous", fill="#86efac", font=("Arial", 9, "bold"), tags="bg")
        self.tc_j = self.cv.create_text(68, 158, text="26 cartes", fill="#fef3c7", font=("Arial", 12, "bold"), tags="bg")
        for y, ic in [(h * 0.045, "🤖"), (h * 0.915, "🧑")]:
            self.cv.create_oval(w / 2 - 28, y - 28, w / 2 + 28, y + 28, fill="#38bdf8", outline="#e0f2fe", width=2, tags="bg")
            self.cv.create_oval(w / 2 - 22, y - 22, w / 2 + 22, y + 22, fill="white", outline="#0284c7", width=2, tags="bg")
            self.cv.create_text(w / 2, y, text=ic, font=("Arial", 20), tags="bg")
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w / 2, h * 0.252, text=cur_msg, fill="#fef08a", font=("Arial", 11, "bold"), tags=("bg", "msg"))
        self.maj()
    def pos_main(self, idx, tot, joueur=True):
        w, h, _ = self.dims(); span = min(w * 0.78, max(1, tot - 1) * 32)
        dx = span / max(1, tot - 1) if tot > 1 else 0
        return w / 2 - span / 2 + idx * dx, (h * 0.795 if joueur else h * 0.14)
    def maj(self):
        if not self.cv: return
        w, h, sc = self.dims(); self.cv.delete("d")
        self.cv.itemconfig(self.tc_j, text=f"{len(self.mj)} cartes"); self.cv.itemconfig(self.tc_ia, text=f"{len(self.mia)} cartes")
        self.btn_tek.configure(state="normal" if (self.der and self.der[0] == "ia" and not self.lk) else "disabled")
        if self.tas:
            for k in range(min(4, len(self.tas))): draw_card(self.cv, w / 2 + k * 4, h * 0.49 - k * 3, None, False, "d", sc * 0.9)
            self.cv.create_oval(w / 2 - 20, h * 0.49 - 20, w / 2 + 20, h * 0.49 + 20, fill="#d97706", outline="white", width=2, tags="d")
            self.cv.create_text(w / 2, h * 0.49, text=str(len(self.tas)), fill="white", font=("Arial", 12, "bold"), tags="d")
        for i in range(len(self.mia)): draw_card(self.cv, *self.pos_main(i, len(self.mia), False), None, False, "d", sc * 0.72)
        for i, c in enumerate(self.mj):
            tg = f"m{i}"; draw_card(self.cv, *self.pos_main(i, len(self.mj), True), c, True, ("d", tg), sc * 0.85, i in self.sel)
            self.cv.tag_bind(tg, "<Button-1>", lambda e, x=i: self.toggle_sel(x))
        self.cv.tag_raise("msg")
    def toggle_sel(self, i):
        if self.lk or self.ov: return
        if i in self.sel: self.sel.remove(i)
        elif len(self.sel) < 4: self.sel.add(i)
        self.maj()
    def anim_mouv(self, items, cb, st=0):
        if st > 7: self.cv.delete("a"); return cb()
        _, _, sc = self.dims(); self.cv.delete("a"); t = st / 7
        for c, x0, y0, x1, y1, f in items: draw_card(self.cv, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, c, f, "a", sc * 0.85)
        self.cv.tag_raise("msg"); self.r.after(20, lambda: self.anim_mouv(items, cb, st + 1))
    def choisir_annonce(self, cb):
        self.ov = tk.Frame(self.r, bg="#3b1f0e", bd=4, relief="ridge", highlightbackground="#facc15", highlightthickness=2)
        self.ov.place(relx=0.5, rely=0.5, anchor="center", width=440, height=230)
        tk.Label(self.ov, text="Que voulez-vous annoncer ?", font=("Arial", 12, "bold"), bg="#3b1f0e", fg="#facc15").pack(pady=10)
        grid = tk.Frame(self.ov, bg="#3b1f0e"); grid.pack(pady=4)
        for idx, v in enumerate(range(1, 14)):
            tk.Button(grid, text=nom_v(v), font=("Arial", 10, "bold"), width=6, bg="#166534", fg="white", command=lambda val=v: (self.fermer_ov(), cb(val))).grid(row=idx // 5, column=idx % 5, padx=4, pady=4)
        tk.Button(self.ov, text="Annuler", font=("Arial", 9, "bold"), bg="#b91c1c", fg="white", command=self.fermer_ov).pack(pady=6)
    def jouer(self):
        if self.lk or self.ov or not self.sel: return
        if self.cible is None: self.choisir_annonce(self.exec_jouer)
        else: self.exec_jouer(self.cible)
    def exec_jouer(self, annonce):
        self.lk = True; self.cible = annonce; idxs = sorted(self.sel); cs = [self.mj[i] for i in idxs]
        w, h, _ = self.dims(); mvs = [(None, *self.pos_main(i, len(self.mj), True), w / 2, h * 0.49, False) for i in idxs]
        for i in reversed(idxs): self.mj.pop(i)
        self.sel.clear(); self.maj()
        def fin_j():
            self.tas.extend(cs); self.der = ("j", cs, self.cible)
            menti = any(c[0] != self.cible for c in cs)
            prob = {1: 0.1, 2: 0.2, 3: 0.35, 4: 0.5, 5: 0.65, 6: 0.8}[self.niv]
            if (menti and random.random() < prob) or (not menti and random.random() < 0.08):
                if menti:
                    messagebox.showinfo("🚨 TEKDHEB !", f"L'ordi crie TEKDHEB !\nVous avez menti ({', '.join(nom_v(c[0])+c[1] for c in cs)}) !\nVous ramassez les {len(self.tas)} cartes !")
                    self.mj.extend(self.tas)
                else:
                    messagebox.showinfo("🚨 TEKDHEB !", f"L'ordi crie TEKDHEB à tort !\nVous aviez bien posé {len(cs)}x {nom_v(self.cible)} !\nL'ordi ramasse les {len(self.tas)} cartes !")
                    self.mia.extend(self.tas)
                self.tas.clear(); self.der = None; self.cible = None
            if not self.mj: return self.fin("j")
            txt = f"Tour de l'ordi (Annonce : {nom_v(self.cible)})..." if self.cible else "Tas vide : l'ordi entame..."
            self.cv.itemconfig(self.msg, text=txt); self.maj(); self.r.after(550, self.ia)
        self.anim_mouv(mvs, fin_j)
    def crier_tekdheb(self):
        if self.lk or self.ov or not self.der or self.der[0] != "ia": return
        _, cs, ann = self.der; menti = any(c[0] != ann for c in cs)
        txt = ", ".join(f"{nom_v(c[0])}{c[1]}" for c in cs)
        if menti:
            messagebox.showinfo("🚨 BIEN VU !", f"L'ordi mentait ({txt} au lieu de {nom_v(ann)}) !\nIl ramasse les {len(self.tas)} cartes !"); self.mia.extend(self.tas)
        else:
            messagebox.showinfo("🚨 RATÉ !", f"L'ordi disait vrai ({txt}) !\nVous ramassez les {len(self.tas)} cartes !"); self.mj.extend(self.tas)
        self.tas.clear(); self.der = None; self.cible = None
        self.cv.itemconfig(self.msg, text="Tas vide : à vous d'annoncer ce que vous voulez !"); self.maj()
    def ia(self):
        if self.cible is None:
            self.cible = random.choice([c[0] for c in self.mia])
        vrais = [c for c in self.mia if c[0] == self.cible]
        cs = vrais[:random.randint(1, len(vrais))] if vrais else random.sample(self.mia, min(len(self.mia), random.choice([1, 1, 2])))
        w, h, _ = self.dims(); mvs = [(None, w / 2, h * 0.14, w / 2, h * 0.49, False) for _ in cs]
        for c in cs: self.mia.remove(c)
        self.maj()
        def fin_ia():
            self.tas.extend(cs); self.der = ("ia", cs, self.cible)
            if not self.mia: return self.fin("ia")
            ann = nom_v(self.cible); self.lk = False
            self.cv.itemconfig(self.msg, text=f"Ordi annonce {len(cs)}x {ann} ! (Cliquez TEKDHEB ou posez des {ann})"); self.maj()
        self.anim_mouv(mvs, fin_ia)
    def fin(self, g):
        self.lk = False; self.maj()
        if self.sid is not None: self.ecrire_saves([x for x in self.lire_saves() if x.get("id") != self.sid])
        if messagebox.askyesno("Fin de partie", f"{'VICTOIRE ! Vous avez vidé votre main !' if g == 'j' else 'DÉFAITE ! L ordinateur a vidé sa main !'}\n\nNouvelle partie ?"): self.cfg()
        else: self.r.destroy()
_t_cfg0, _t_st0, _t_maj0, _t_ex0, _t_cr0, _t_ia0 = Tekdheb.cfg, Tekdheb.start, Tekdheb.maj, Tekdheb.exec_jouer, Tekdheb.crier_tekdheb, Tekdheb.ia

def _tek_cfg_n(self):
    _t_cfg0(self); self.nb_j = tk.IntVar(value=getattr(self, "_nb", 2)); b = self.r.winfo_children()[0]
    f = tk.Frame(b, bg="#5c3a21"); f.pack(before=b.winfo_children()[2], pady=4)
    tk.Label(f, text="Joueurs :", font=("Arial", 10, "bold"), bg="#5c3a21", fg="#fef3c7").pack(side="left", padx=4)
    for n in range(2, 9):
        tk.Radiobutton(f, text=f"{n}J", variable=self.nb_j, value=n, indicatoron=0, width=4, font=("Arial", 10, "bold"), bg="#1e3a8a", fg="white", selectcolor="#d97706").pack(side="left", padx=2)

def _tek_pos_adv(self, idx, total_adv):
    w, h, _ = self.dims()
    if total_adv == 1: return w * 0.5, h * 0.14
    if idx == 0: return w * 0.08, h * 0.49
    if idx == total_adv - 1: return w * 0.92, h * 0.49
    top_n = total_adv - 2
    t_idx = idx - 1
    x = w * (0.24 + 0.52 * (t_idx / max(1, top_n - 1))) if top_n > 1 else w * 0.5
    return x, h * 0.14

def _tek_st_n(self, niv):
    self._nb = self.nb_j.get()
    if self._nb == 2: return _t_st0(self, niv)
    self.niv, (self.nd, self.ed) = niv, DIFF[niv]
    paq = [(v, c) for _ in range(2 if self._nb >= 6 else 1) for v in range(1, 14) for c in COUL]
    random.shuffle(paq)
    part = len(paq) // self._nb
    self.mains_t = [paq[i * part:(i + 1) * part] for i in range(self._nb)]
    self.mj = sorted(self.mains_t[0], key=lambda c: (c[0], COUL.index(c[1])))
    self.mains_t[0] = self.mj
    self.mia = self.mains_t[1]
    self.tas, self.sel, self.cible, self.der, self.lk = [], set(), None, None, False
    self.init_plateau()
    self.cv.itemconfig(self.msg, text=f"Tekdheb ({self._nb} joueurs) — Tas vide : choisissez vos cartes et annoncez !")
    self.maj()

def _tek_maj_n(self):
    n = getattr(self, "_nb", 2)
    if n == 2 or not hasattr(self, "mains_t"): return _t_maj0(self)
    w, h, sc = self.dims(); self.cv.delete("d")
    self.cv.itemconfig(self.tc_j, text=f"{len(self.mj)} cartes")
    self.cv.itemconfig(self.tc_ia, text=f"{n - 1} adversaires")
    self.btn_tek.configure(state="normal" if (self.der and self.der[0] != 0 and not self.lk) else "disabled")
    if self.tas:
        for k in range(min(4, len(self.tas))): draw_card(self.cv, w / 2 + k * 4, h * 0.49 - k * 3, None, False, "d", sc * 0.88)
        self.cv.create_oval(w / 2 - 20, h * 0.49 - 20, w / 2 + 20, h * 0.49 + 20, fill="#d97706", outline="white", width=2, tags="d")
        self.cv.create_text(w / 2, h * 0.49, text=str(len(self.tas)), fill="white", font=("Arial", 12, "bold"), tags="d")
    for s in range(1, n):
        ax, ay = _tek_pos_adv(self, s - 1, n - 1)
        nb_c = len(self.mains_t[s])
        if nb_c > 0:
            draw_card(self.cv, ax, ay, None, False, "d", sc * 0.62)
            self.cv.create_oval(ax - 15, ay - 15, ax + 15, ay + 15, fill="#1e3a8a", outline="#facc15", width=2, tags="d")
            self.cv.create_text(ax, ay, text=str(nb_c), fill="white", font=("Arial", 10, "bold"), tags="d")
        self.cv.create_text(ax, ay - 44 * sc, text=f"Joueur {s + 1}", fill="#fef08a", font=("Arial", 9, "bold"), tags="d")
    for i, c in enumerate(self.mj):
        tg = f"m{i}"; draw_card(self.cv, *self.pos_main(i, len(self.mj), True), c, True, ("d", tg), sc * 0.85, i in self.sel)
        self.cv.tag_bind(tg, "<Button-1>", lambda e, x=i: self.toggle_sel(x))
    self.cv.tag_raise("msg")

def _tek_ex_n(self, annonce):
    n = getattr(self, "_nb", 2)
    if n == 2: return _t_ex0(self, annonce)
    self.lk = True; self.cible = annonce; idxs = sorted(self.sel); cs = [self.mj[i] for i in idxs]
    w, h, _ = self.dims(); mvs = [(None, *self.pos_main(i, len(self.mj), True), w / 2, h * 0.49, False) for i in idxs]
    for i in reversed(idxs): self.mj.pop(i)
    self.mains_t[0] = self.mj; self.sel.clear(); self.maj()
    def fin_j():
        self.tas.extend(cs); self.der = (0, cs, self.cible)
        menti = any(c[0] != self.cible for c in cs)
        prob = {1: 0.12, 2: 0.22, 3: 0.35, 4: 0.5, 5: 0.65, 6: 0.8}[self.niv]
        if (menti and random.random() < prob) or (not menti and random.random() < 0.08):
            acc = random.randint(2, n)
            if menti:
                messagebox.showinfo("🚨 TEKDHEB !", f"Joueur {acc} crie TEKDHEB !\nVous avez menti ({', '.join(nom_v(c[0])+c[1] for c in cs)}) !\nVous ramassez les {len(self.tas)} cartes !")
                self.mj.extend(self.tas)
            else:
                messagebox.showinfo("🚨 TEKDHEB !", f"Joueur {acc} crie TEKDHEB à tort !\nVous aviez bien posé {len(cs)}x {nom_v(self.cible)} !\nJoueur {acc} ramasse les {len(self.tas)} cartes !")
                self.mains_t[acc - 1].extend(self.tas)
            self.tas.clear(); self.der = None; self.cible = None
        if not self.mj: return self.fin("j")
        self.maj(); self.r.after(450, lambda: _tek_tour_n(self, 1))
    self.anim_mouv(mvs, fin_j)

def _tek_tour_n(self, seat):
    n = getattr(self, "_nb", 2)
    if seat >= n:
        self.lk = False
        txt = f"Joueur {self.der[0] + 1} a annoncé {len(self.der[1])}x {nom_v(self.cible)} — Cliquez TEKDHEB ou posez des {nom_v(self.cible)} !" if self.der else "Tas vide : à vous d'annoncer ce que vous voulez !"
        self.cv.itemconfig(self.msg, text=txt); return self.maj()
    m = self.mains_t[seat]
    if not m: return _tek_tour_n(self, seat + 1)
    if self.cible is None: self.cible = random.choice([c[0] for c in m])
    vrais = [c for c in m if c[0] == self.cible]
    cs = vrais[:random.randint(1, len(vrais))] if vrais else random.sample(m, min(len(m), random.choice([1, 1, 2])))
    ax, ay = _tek_pos_adv(self, seat - 1, n - 1); w, h, _ = self.dims()
    for c in cs: m.remove(c)
    self.maj()
    def fin_s():
        self.tas.extend(cs); self.der = (seat, cs, self.cible)
        menti = any(c[0] != self.cible for c in cs)
        autres = [x for x in range(1, n) if x != seat]
        if autres and ((menti and random.random() < 0.22) or (not menti and random.random() < 0.05)):
            acc = random.choice(autres)
            if menti:
                self.cv.itemconfig(self.msg, text=f"🚨 Joueur {acc + 1} démasque Joueur {seat + 1} ! Joueur {seat + 1} ramasse tout !")
                self.mains_t[seat].extend(self.tas)
            else:
                self.cv.itemconfig(self.msg, text=f"🚨 Joueur {acc + 1} accuse Joueur {seat + 1} à tort ! Joueur {acc + 1} ramasse tout !")
                self.mains_t[acc].extend(self.tas)
            self.tas.clear(); self.der = None; self.cible = None; self.maj()
            return self.r.after(900, lambda: _tek_tour_n(self, seat + 1))
        if not m:
            self.lk = False; self.maj()
            messagebox.showinfo("Fin de partie", f"DÉFAITE ! Joueur {seat + 1} a vidé sa main !")
            return self.cfg()
        self.cv.itemconfig(self.msg, text=f"Joueur {seat + 1} annonce {len(cs)}x {nom_v(self.cible)}...")
        self.maj(); self.r.after(550, lambda: _tek_tour_n(self, seat + 1))
    self.anim_mouv([(None, ax, ay, w / 2, h * 0.49, False)], fin_s)

def _tek_crier_n(self):
    n = getattr(self, "_nb", 2)
    if n == 2: return _t_cr0(self)
    if self.lk or self.ov or not self.der or self.der[0] == 0: return
    seat, cs, ann = self.der; menti = any(c[0] != ann for c in cs)
    txt = ", ".join(f"{nom_v(c[0])}{c[1]}" for c in cs)
    if menti:
        messagebox.showinfo("🚨 BIEN VU !", f"Joueur {seat + 1} mentait ({txt} au lieu de {nom_v(ann)}) !\nIl ramasse les {len(self.tas)} cartes !")
        self.mains_t[seat].extend(self.tas)
    else:
        messagebox.showinfo("🚨 RATÉ !", f"Joueur {seat + 1} disait vrai ({txt}) !\nVous ramassez les {len(self.tas)} cartes !")
        self.mj.extend(self.tas)
    self.tas.clear(); self.der = None; self.cible = None
    self.cv.itemconfig(self.msg, text="Tas vide : à vous d'annoncer ce que vous voulez !"); self.maj()

Tekdheb.cfg, Tekdheb.start, Tekdheb.maj, Tekdheb.exec_jouer, Tekdheb.crier_tekdheb = _tek_cfg_n, _tek_st_n, _tek_maj_n, _tek_ex_n, _tek_crier_n

if __name__ == "__main__":
    r = tk.Tk(); Tekdheb(r); r.attributes("-fullscreen", False); r.state("zoomed"); r.mainloop()
