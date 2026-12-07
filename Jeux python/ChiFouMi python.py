from datetime import datetime
import json, os, random, tkinter as tk
from tkinter import messagebox

SAVE_FILE = "pfc_save.json"
DIFF = {1: ("Paisible", "★"), 2: ("Facile", "★★"), 3: ("Moyen", "★★★"), 4: ("Difficile", "★★★★"), 5: ("Extrême", "★★★★★"), 6: ("Impossible", "★★★★★★")}
COUPS = {"P": ("Pierre", "✊", "#64748b"), "F": ("Feuille", "✋", "#2563eb"), "C": ("Ciseaux", "✌️", "#d97706")}
BAT = {"P": "C", "F": "P", "C": "F"}
PERD = {"P": "F", "F": "C", "C": "P"}

class PierreFeuilleCiseaux:
    def __init__(self, r):
        self.r = r; r.title("Pierre - Feuille - Ciseaux"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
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
            tk.Button(row, text=f"▶ {dt} | {d['sj']}-{d['sia']} (/{d['obj']}) | {et} {nm}", font=("Arial", 10, "bold"), width=38, bg="#d97706", fg="white", anchor="w", padx=8, command=lambda i=idx: self.charger(i)).pack(side="left", padx=4, pady=4)
            tk.Button(row, text="🗑", font=("Arial", 11, "bold"), width=3, bg="#b91c1c", fg="white", command=lambda i=idx: self.confirm_suppr(i)).pack(side="right", padx=4, pady=4)
    def cfg(self):
        self.clr(); self.r.configure(bg="#5c3a21"); self.cib = tk.IntVar(value=5); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="✊ PIERRE FEUILLE CISEAUX ✌️", font=("Georgia", 26, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=14)
        tk.Label(box, text="Score de victoire :", font=("Arial", 12, "bold"), bg="#5c3a21", fg="#fef3c7").pack()
        fo = tk.Frame(box, bg="#5c3a21"); fo.pack(pady=10)
        for p in (3, 5, 10):
            tk.Radiobutton(fo, text=f"{p} pts", variable=self.cib, value=p, indicatoron=0, width=8, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706").pack(side="left", padx=6)
        for n, (nm, et) in DIFF.items():
            tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=24, bg="#166534", fg="#facc15", command=lambda x=n: self.start(x)).pack(pady=4)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=16)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
    def sauver(self):
        lst = self.lire_saves()
        if self.sid is None: self.sid = int(datetime.now().timestamp() * 1000)
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "niv": self.niv, "obj": self.obj, "sj": self.sj, "sia": self.sia, "hist_j": self.hist_j, "manches": self.manches}
        lst = [x for x in lst if x.get("id") != self.sid]; lst.insert(0, data); self.ecrire_saves(lst)
    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id"); self.niv, (self.nd, self.ed) = d["niv"], DIFF[d["niv"]]
        self.obj, self.sj, self.sia = d["obj"], d["sj"], d["sia"]
        self.hist_j = list(d.get("hist_j", [])); self.manches = d.get("manches", 1)
        self.cj, self.cia, self.lk = None, None, False
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="Partie reprise ! Choisissez votre coup !")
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
        self.obj = self.cib.get(); self.sj, self.sia = 0, 0
        self.hist_j = []; self.manches = 1; self.cj, self.cia, self.lk = None, None, False
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="Choisissez Pierre, Feuille ou Ciseaux !")
    def dims(self):
        w = max(540, self.r.winfo_width()); h = max(620, self.r.winfo_height())
        sc = max(0.8, min(1.35, min(w / 1040, h / 740))); return w, h, sc
    def init_plateau(self):
        self.clr(); self.cv = tk.Canvas(self.r, bg="#854d27", highlightthickness=0); self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.redraw_all())
        tk.Button(self.r, text="⏸", font=("Arial", 14, "bold"), bg="#334155", fg="white", command=self.menu_pause).place(relx=0.985, y=14, anchor="ne", width=44, height=40)
        fb = tk.Frame(self.r, bg="#5c3a21"); fb.place(relx=0.5, rely=0.955, anchor="s")
        for code in ("P", "F", "C"):
            nom, ico, col = COUPS[code]
            tk.Button(fb, text=f"{ico}  {nom}", font=("Arial", 13, "bold"), width=13, pady=10, bg=col, fg="white", relief="ridge", bd=3, cursor="hand2", command=lambda c=code: self.jouer(c)).pack(side="left", padx=10, pady=6)
        self.r.update_idletasks(); self.redraw_all()
    def redraw_all(self):
        if not self.cv: return
        w, h, _ = self.dims(); self.cv.delete("bg")
        for i, x in enumerate(range(0, w + 70, 70)):
            self.cv.create_rectangle(x, 0, x + 70, h, fill="#8c5327" if i % 2 == 0 else "#7c4720", outline="#5c3314", width=2, tags="bg")
            for g in range(16, 62, 22): self.cv.create_line(x + g, 0, x + g + 4, h, fill="#6e3d19", dash=(18, 9), tags="bg")
        tx0, ty0, tx1, ty1 = w * 0.16, h * 0.18, w * 0.84, h * 0.76
        self.cv.create_rectangle(tx0, ty0, tx1, ty1, fill="#14532d", outline="#052e16", width=6, tags="bg")
        self.cv.create_rectangle(tx0 + 8, ty0 + 8, tx1 - 8, ty1 - 8, fill="#166534", outline="#86efac", dash=(8, 5), width=2, tags="bg")
        self.cv.create_rectangle(14, 14, 130, 220, fill="#3b1f0e", outline="#facc15", width=2, tags="bg")
        self.cv.create_line(24, 72, 120, 72, fill="#854d27", width=1, tags="bg")
        self.cv.create_line(24, 162, 120, 162, fill="#854d27", width=1, tags="bg")
        self.cv.create_text(72, 117, text=f"Obj: {self.obj} pts", fill="#fef3c7", font=("Arial", 10, "bold"), tags="bg")
        self.tsia = self.cv.create_text(72, 33, text=str(self.sia), fill="#facc15", font=("Arial", 18, "bold"), tags="bg")
        self.cv.create_text(72, 56, text=f"Ordi ({self.ed})", fill="#fca5a5", font=("Arial", 9, "bold"), tags="bg")
        self.tsj = self.cv.create_text(72, 181, text=str(self.sj), fill="#facc15", font=("Arial", 18, "bold"), tags="bg")
        self.cv.create_text(72, 204, text="Vous", fill="#86efac", font=("Arial", 9, "bold"), tags="bg")
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w / 2, h * 0.11, text=cur_msg, fill="#fef08a", font=("Arial", 14, "bold"), tags=("bg", "msg"))
        self.maj()
    def maj(self, anim_dy=0, show_hands=True):
        if not self.cv: return
        w, h, sc = self.dims(); self.cv.delete("d")
        self.cv.itemconfig(self.tsj, text=str(self.sj)); self.cv.itemconfig(self.tsia, text=str(self.sia))
        self.cv.create_text(w / 2, h * 0.23, text=f"MANCHE #{self.manches}", fill="#fef3c7", font=("Arial", 11, "bold"), tags="d")
        # Zone IA (haut) et Joueur (bas)
        for is_j, y_base, code, titre in [(False, h * 0.36, self.cia, "ORDINATEUR"), (True, h * 0.60, self.cj, "VOUS")]:
            cy = y_base + (anim_dy if not is_j else -anim_dy)
            r_c = 54 * sc
            if code and show_hands:
                nom, ico, col = COUPS[code]
                self.cv.create_oval(w / 2 - r_c, cy - r_c, w / 2 + r_c, cy + r_c, fill=col, outline="#facc15", width=4, tags="d")
                self.cv.create_text(w / 2, cy, text=ico, font=("Arial", int(44 * sc)), tags="d")
                self.cv.create_text(w / 2 + 125 * sc, cy, text=f"{titre}\n({nom})", fill="white", font=("Arial", 11, "bold"), tags="d")
            else:
                self.cv.create_oval(w / 2 - r_c, cy - r_c, w / 2 + r_c, cy + r_c, fill="#1e293b", outline="#86efac", width=3, tags="d")
                self.cv.create_text(w / 2, cy, text="✊" if not show_hands else "?", fill="#fef08a", font=("Arial", int(38 * sc)), tags="d")
                self.cv.create_text(w / 2 + 125 * sc, cy, text=titre, fill="#fef3c7", font=("Arial", 11, "bold"), tags="d")
        self.cv.create_text(w / 2, h * 0.48, text="VS", fill="#facc15", font=("Georgia", 20, "bold"), tags="d")
        self.cv.tag_raise("msg")
    def choix_ia(self, coup_joueur):
        if self.niv <= 2 or not self.hist_j:
            return random.choice(["P", "F", "C"])
        # Analyse de fréquence sur les coups précédents
        freq = {k: self.hist_j.count(k) for k in ("P", "F", "C")}
        plus_joue = max(freq, key=freq.get)
        contre_freq = PERD[plus_joue]
        if self.niv == 3:
            return contre_freq if random.random() < 0.45 else random.choice(["P", "F", "C"])
        if self.niv == 4:
            return contre_freq if random.random() < 0.65 else random.choice(["P", "F", "C"])
        if self.niv == 5:
            return PERD[coup_joueur] if random.random() < 0.55 else contre_freq
        # Niveau 6 (Impossible)
        return PERD[coup_joueur] if random.random() < 0.80 else contre_freq
    def jouer(self, coup_j):
        if self.lk or self.ov: return
        self.lk = True; self.cj = coup_j; self.cia = self.choix_ia(coup_j)
        self.hist_j.append(coup_j)
        self.cv.itemconfig(self.msg, text="Pierre... Feuille... Ciseaux...")
        def anim(step=0):
            if step < 6:
                dy = 18 if step % 2 == 0 else -10
                self.maj(anim_dy=dy, show_hands=False)
                self.r.after(95, lambda: anim(step + 1))
            else:
                self.resoudre()
        anim()
    def resoudre(self):
        self.maj(0, True)
        if self.cj == self.cia:
            txt = f"🤝 ÉGALITÉ ! ({COUPS[self.cj][0]} contre {COUPS[self.cia][0]})"
        elif BAT[self.cj] == self.cia:
            self.sj += 1
            txt = f"✅ VOUS GAGNEZ LA MANCHE ! {COUPS[self.cj][0]} bat {COUPS[self.cia][0]} !"
        else:
            self.sia += 1
            txt = f"❌ L'ORDI GAGNE LA MANCHE ! {COUPS[self.cia][0]} bat {COUPS[self.cj][0]} !"
        self.manches += 1; self.lk = False; self.maj()
        self.cv.itemconfig(self.msg, text=txt)
        if self.sj >= self.obj or self.sia >= self.obj:
            if self.sid is not None: self.ecrire_saves([x for x in self.lire_saves() if x.get("id") != self.sid])
            gagne = self.sj > self.sia
            titre = "🏆 VICTOIRE FINALE ! 🏆" if gagne else "💻 DÉFAITE FINALE !"
            msg = f"{titre}\n\nScore final : Vous {self.sj} - {self.sia} Ordi (Objectif : {self.obj} pts)\n\nVoulez-vous rejouer ?"
            if messagebox.askyesno("Fin de partie", msg): self.cfg()
            else: self.r.destroy()

if __name__ == "__main__":
    r = tk.Tk(); PierreFeuilleCiseaux(r); r.attributes("-fullscreen", False); r.state("zoomed"); r.mainloop()
