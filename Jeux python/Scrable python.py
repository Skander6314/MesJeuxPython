from datetime import datetime
import json, os, random, tkinter as tk
from tkinter import messagebox, simpledialog

SAVE_FILE = "scrabble_save.json"
DIFF = {1: ("Paisible", "★"), 2: ("Facile", "★★"), 3: ("Moyen", "★★★"), 4: ("Difficile", "★★★★"), 5: ("Extrême", "★★★★★"), 6: ("Impossible", "★★★★★★")}
PTS_L = {"A":1,"B":3,"C":3,"D":2,"E":1,"F":4,"G":2,"H":4,"I":1,"J":8,"K":10,"L":1,"M":2,"N":1,"O":1,"P":3,"Q":8,"R":1,"S":1,"T":1,"U":1,"V":4,"W":10,"X":10,"Y":10,"Z":10,"★":0}
DIST_L = {"A":9,"B":2,"C":2,"D":3,"E":15,"F":2,"G":2,"H":2,"I":8,"J":1,"K":1,"L":5,"M":3,"N":6,"O":6,"P":2,"Q":1,"R":6,"S":6,"T":6,"U":6,"V":2,"W":1,"X":1,"Y":1,"Z":1,"★":2}

BONUS = {}
for r, c in [(0,0),(0,7),(0,14),(7,0),(7,14),(14,0),(14,7),(14,14)]: BONUS[(r,c)] = "MT"
for i in range(1, 14): BONUS[(i,i)] = BONUS[(i,14-i)] = "MD"
BONUS[(7,7)] = "★"
for r, c in [(1,5),(1,9),(5,1),(5,5),(5,9),(5,13),(9,1),(9,5),(9,9),(9,13),(13,5),(13,9)]: BONUS[(r,c)] = "LT"
for r, c in [(0,3),(0,11),(2,6),(2,8),(3,0),(3,7),(3,14),(6,2),(6,6),(6,8),(6,12),(7,3),(7,11),(8,2),(8,6),(8,8),(8,12),(11,0),(11,7),(11,14),(12,6),(12,8),(14,3),(14,11)]: BONUS[(r,c)] = "LD"

DICO_BASE = {
    "AA","AH","AI","AN","AS","AU","AY","BA","BE","BI","BU","CA","CE","CI","DA","DE","DO","DU","EH","EN","ES","ET","EU","EX","FA","FI","GO","HA","HE","HI","HO","IF","IL","IN","JE","KA","LA","LE","LI","LU","MA","ME","MI","MU","NA","NE","NI","NO","NU","OC","OH","ON","OR","OS","OU","PI","PU","RA","RE","RI","RU","SA","SE","SI","SU","TA","TE","TO","TU","UN","US","UT","VA","VE","VS","VU",
    "AGE","AID","AIL","AIR","AME","AMI","ANE","ANS","ARC","ART","AVE","AXE","BAC","BAL","BAN","BAS","BAT","BEC","BEL","BEN","BLE","BOF","BOL","BON","BOX","BRU","BUS","BUT","CAP","CAR","CAS","CLE","COL","COQ","COR","COU","CRI","CRU","DAM","DER","DES","DIX","DON","DOS","DOT","DRU","DUC","DUE","DUO","DUR","EAU","ECU","ELU","EMU","ERE","ERG","EST","ETE","EUX","FAC","FAN","FAR","FEE","FER","FEU","FIL","FIN","FOI","FOL","FOU","FUI","FUT","GAG","GAI","GAL","GARS","GAZ","GEL","GEN","GLU","GRE","GUE","GUI","HAI","HAL","HIC","HIER","HORS","ILE","ILS","IRE","JEU","JOIE","JUS","KIL","KIT","LAC","LAID","LAIT","LAME","LARD","LAS","LEGS","LENT","LEUR","LIE","LIEU","LION","LIRE","LIS","LIT","LOI","LONG","LOT","LOU","LUI","LUNE","LUT","LYS","MAI","MAIN","MAIS","MAL","MARC","MARE","MARI","MARS","MAT","MAUX","MECS","MER","MERE","MES","METS","MIEL","MIEN","MIEUX","MILLE","MINE","MISE","MODE","MOI","MOIS","MOL","MON","MONT","MORD","MORT","MOT","MOU","MUET","MUR","MUSE","NAGE","NAIN","NEF","NERF","NET","NEUF","NEZ","NID","NIER","NOEL","NOIR","NOIX","NOM","NON","NORD","NOS","NOTE","NOUS","NUIT","NUL","OEUF","OIE","OING","ONDE","ONZE","OR","ORGE","ORME","OSE","OTER","OURS","OUTIL","PAIN","PAIR","PAIX","PALE","PAPA","PAR","PARC","PARI","PART","PAS","PATE","PAYS","PEAU","PEINE","PELLE","PEND","PERE","PERI","PEU","PEUR","PIED","PILE","PIN","PIRE","PIS","PLAN","PLAT","PLEIN","PLI","PLUIE","PLUS","PNEU","POIDS","POIL","POING","POINT","POIRE","POIS","PONT","PORC","PORT","POSE","POT","POU","POUR","PRES","PRET","PRIX","PROIE","PUIS","PUR","QUAI","QUAND","QUART","QUE","QUEL","QUI","QUITTE","RACE","RADE","RAGE","RAIE","RAIL","RAISIN","RAME","RANG","RAPE","RARE","RAS","RAT","RATE","RAYON","REEL","REGLE","REINE","REIN","REND","RENTE","REPAS","RESTE","REVE","RICHE","RIDE","RIEN","RIRE","RIVE","RIZ","ROBE","ROC","ROI","ROLE","ROND","ROSE","ROTI","ROUE","ROUGE","ROUX","RUDE","RUE","RUSE","SABLE","SAC","SAGE","SAIN","SAINT","SAIS","SALE","SALLE","SALON","SANG","SANS","SAUCE","SAUF","SAUT","SAVOIR","SCENE","SEC","SEIN","SEL","SELLE","SEMAINE","SENS","SEPT","SERF","SERRE","SEUL","SIEN","SIGNE","SINGE","SOEUR","SOIF","SOIN","SOIR","SOL","SOLDAT","SOLEIL","SON","SORT","SOU","SOUPE","SOURD","SOUS","STADE","STYLE","SUCRE","SUD","SUEUR","SUITE","SUJET","SUR","TABLE","TACHE","TAILLE","TALON","TANTE","TAPIS","TARD","TAS","TASSE","TAUX","TEL","TEMPS","TENDRE","TENIR","TENTE","TERRE","TETE","THE","TIEN","TIERS","TIGE","TIGRE","TIRE","TITRE","TOILE","TOIT","TOMBE","TON","TORD","TORT","TOT","TOUR","TOUS","TOUT","TRAIN","TRAIT","TRES","TRIE","TROIS","TRONC","TROP","TROU","TUBE","TUER","TYPE","UNIR","URNE","USAGE","USINE","UTILE","VACHE","VAGUE","VAIN","VALEUR","VALLEE","VAPEUR","VASE","VASTE","VEAU","VEILLE","VEINE","VENDRE","VENT","VENTRE","VER","VERRE","VERS","VERT","VESTE","VEUF","VIANDE","VIDE","VIE","VIEUX","VIF","VIGNE","VILLE","VIN","VINGT","VOIE","VOILE","VOIR","VOISIN","VOIX","VOL","VOLE","VOTRE","VOULOIR","VRAI","VUE","WAGON","YACHT","YEUX","ZERO","ZONE"
}

def draw_tile(cv, cx, cy, l, pts, sz, tag="t", sel=False, bonus=None, placed=True):
    hw = sz / 2
    x0, y0, x1, y1 = cx - hw, cy - hw, cx + hw, cy + hw
    if placed:
        cv.create_rectangle(x0 + 2, y0 + 2, x1 + 2, y1 + 2, fill="#3b1f0e", outline="", tags=tag)
        bg = "#fef08a" if sel else "#fde68a"
        bd = "#dc2626" if sel else "#92400e"
        cv.create_rectangle(x0, y0, x1, y1, fill=bg, outline=bd, width=2 if sel else 1, tags=tag)
        if l:
            cv.create_text(cx - sz * 0.06, cy - sz * 0.04, text=l, fill="#1e293b", font=("Arial", max(8, int(sz * 0.48)), "bold"), tags=tag)
            if pts is not None and pts > 0:
                cv.create_text(x1 - sz * 0.18, y1 - sz * 0.17, text=str(pts), fill="#78350f", font=("Arial", max(6, int(sz * 0.24)), "bold"), tags=tag)
    else:
        cols_b = {"MT": ("#dc2626", "MT"), "MD": ("#f472b6", "MD"), "LT": ("#2563eb", "LT"), "LD": ("#38bdf8", "LD"), "★": ("#facc15", "★")}
        bg, txt = cols_b.get(bonus, ("#15803d", ""))
        cv.create_rectangle(x0, y0, x1, y1, fill=bg, outline="#052e16", width=1, tags=tag)
        if txt:
            cv.create_text(cx, cy, text=txt, fill="#111" if bonus == "★" else "white", font=("Arial", max(6, int(sz * 0.28)), "bold"), tags=tag)
class Scrabble:
    def __init__(self, r):
        self.r = r; r.title("Scrabble"); r.geometry("1040x740"); r.minsize(540, 720); self.fs = False; r.state("zoomed")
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
        self.clr(); self.r.configure(bg="#5c3a21"); self.cib = tk.IntVar(value=150); self.nbj_var = tk.IntVar(value=2); self.sid = None
        box = tk.Frame(self.r, bg="#5c3a21"); box.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(box, text="SCRABBLE", font=("Georgia", 30, "bold"), bg="#5c3a21", fg="#facc15").pack(pady=10)
        tk.Label(box, text="Nombre de joueurs :", font=("Arial", 11, "bold"), bg="#5c3a21", fg="#fef3c7").pack()
        fj = tk.Frame(box, bg="#5c3a21"); fj.pack(pady=6)
        for j in (2, 3, 4):
            tk.Radiobutton(fj, text=f"{j} Joueurs", variable=self.nbj_var, value=j, indicatoron=0, width=9, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706").pack(side="left", padx=5)
        tk.Label(box, text="Score de victoire :", font=("Arial", 11, "bold"), bg="#5c3a21", fg="#fef3c7").pack(pady=(4, 0))
        fo = tk.Frame(box, bg="#5c3a21"); fo.pack(pady=6)
        for p in (100, 150, 250):
            tk.Radiobutton(fo, text=f"{p} pts", variable=self.cib, value=p, indicatoron=0, width=8, font=("Arial", 11, "bold"), bg="#166534", fg="white", selectcolor="#d97706").pack(side="left", padx=6)
        for n, (nm, et) in DIFF.items():
            tk.Button(box, text=f"{et}  {nm}", font=("Arial", 12, "bold"), width=24, bg="#166534", fg="#facc15", command=lambda x=n: self.start(x)).pack(pady=3)
        lst = self.lire_saves()
        if lst: tk.Button(box, text=f"📂 Parties sauvegardées ({len(lst)})", font=("Arial", 12, "bold"), width=28, bg="#d97706", fg="white", command=self.liste_saves).pack(pady=12)
        tk.Button(self.r, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"), bg="#334155", fg="white", command=self.toggle_fs).place(relx=0.98, rely=0.02, anchor="ne")
    def sauver(self):
        lst = self.lire_saves()
        if self.sid is None: self.sid = int(datetime.now().timestamp() * 1000)
        data = {"id": self.sid, "date": datetime.now().strftime("%d/%m %H:%M"), "niv": self.niv, "nb_j": self.nb_j, "obj": self.obj, "scores": self.scores, "sac": self.sac, "grille": self.grille, "mains": self.mains, "passes": self.passes}
        lst = [x for x in lst if x.get("id") != self.sid]; lst.insert(0, data); self.ecrire_saves(lst)

    def charger(self, idx):
        lst = self.lire_saves()
        if not (0 <= idx < len(lst)): return
        d = lst[idx]; self.sid = d.get("id"); self.niv, (self.nd, self.ed) = d["niv"], DIFF[d["niv"]]
        self.nb_j = d.get("nb_j", 2); self.obj = d["obj"]
        self.scores = list(d["scores"]); self.sac = list(d["sac"])
        self.grille = [[tuple(cell) if cell else None for cell in row] for row in d["grille"]]
        self.mains = [list(m) for m in d["mains"]]; self.passes = d.get("passes", 0)
        self.poses = {}; self.sel_idx = None; self.lk = False
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="Partie reprise ! Placez vos lettres ou validez !")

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
        self.niv, (self.nd, self.ed), self.obj, self.nb_j = niv, DIFF[niv], self.cib.get(), self.nbj_var.get()
        self.scores = [0] * self.nb_j
        self.sac = [l for l, q in DIST_L.items() for _ in range(q)]
        random.shuffle(self.sac)
        self.mains = [[self.sac.pop() for _ in range(7)] for _ in range(self.nb_j)]
        self.grille = [[None] * 15 for _ in range(15)]
        self.poses = {}; self.sel_idx = None; self.passes = 0; self.lk = False
        self.init_plateau(); self.maj(); self.cv.itemconfig(self.msg, text="Cliquez sur une lettre de votre chevalet puis sur une case !")

    def dims(self):
        w = max(540, self.r.winfo_width()); h = max(620, self.r.winfo_height())
        sz = min((w - 280) // 15, (h - 145) // 15)
        sz = max(22, sz)
        return w, h, sz, (w - sz * 15) // 2, (h - sz * 15) // 2 - 18

    def init_plateau(self):
        self.clr(); self.cv = tk.Canvas(self.r, bg="#854d27", highlightthickness=0); self.cv.pack(fill="both", expand=True)
        self.cv.bind("<Configure>", lambda e: self.redraw_all())
        tk.Button(self.r, text="⏸", font=("Arial", 14, "bold"), bg="#334155", fg="white", command=self.menu_pause).place(relx=0.985, y=14, anchor="ne", width=44, height=40)
        fb = tk.Frame(self.r, bg="#5c3a21"); fb.place(relx=0.5, rely=0.99, anchor="s")
        for txt, bg, cmd in [("✅ Valider mot", "#166534", self.valider_mot), ("↺ Rappeler", "#d97706", self.rappeler), ("🔀 Mélanger", "#334155", self.melanger), ("⏭ Passer / Échanger", "#b91c1c", self.passer_j)]:
            tk.Button(fb, text=txt, font=("Arial", 9, "bold"), bg=bg, fg="white", padx=9, pady=4, command=cmd).pack(side="left", padx=3)
        self.r.update_idletasks(); self.redraw_all()
    def redraw_all(self):
        if not self.cv: return
        w, h, sz, ox, oy = self.dims(); self.cv.delete("bg")
        for i, x in enumerate(range(0, w + 70, 70)):
            self.cv.create_rectangle(x, 0, x + 70, h, fill="#8c5327" if i % 2 == 0 else "#7c4720", outline="#5c3314", width=2, tags="bg")
            for g in range(16, 62, 22): self.cv.create_line(x + g, 0, x + g + 4, h, fill="#6e3d19", dash=(18, 9), tags="bg")
        self.cv.create_rectangle(ox - 8, oy - 8, ox + sz * 15 + 8, oy + sz * 15 + 8, fill="#052e16", outline="#facc15", width=3, tags="bg")
        self.cv.create_rectangle(14, 14, 148, 46 + self.nb_j * 25, fill="#3b1f0e", outline="#facc15", width=2, tags="bg")
        self.tsac = self.cv.create_text(81, 28, text=f"Sac : {len(self.sac)} | Obj : {self.obj}", fill="#fef3c7", font=("Arial", 9, "bold"), tags="bg")
        self.lbl_sc = [self.cv.create_text(81, 48 + i * 24, text="", fill="#86efac" if i == 0 else "#fca5a5", font=("Arial", 9, "bold"), tags="bg") for i in range(self.nb_j)]
        cur_msg = self.cv.itemcget(self.msg, "text") if hasattr(self, "msg") and self.cv.find_withtag(self.msg) else ""
        self.msg = self.cv.create_text(w / 2, 16, text=cur_msg, fill="#fef08a", font=("Arial", 11, "bold"), tags=("bg", "msg"))
        self.maj()

    def anim_jetons(self, items, sz, cb, st=0):
        if st > 7: self.cv.delete("anim"); return cb()
        self.cv.delete("anim"); p = 1 - (1 - st / 7) ** 2
        for l, pts, x0, y0, x1, y1 in items:
            draw_tile(self.cv, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p, l, pts, sz, "anim", True, None, True)
        self.cv.tag_raise("msg")
        self.r.after(18, lambda: self.anim_jetons(items, sz, cb, st + 1))

    def maj(self):
        if not self.cv: return
        w, h, sz, ox, oy = self.dims(); self.cv.delete("d")
        self.cv.itemconfig(self.tsac, text=f"Sac : {len(self.sac)} | Obj : {self.obj}")
        for i, tid in enumerate(self.lbl_sc):
            nom = "Vous" if i == 0 else f"Ordi {i}"
            self.cv.itemconfig(tid, text=f"{nom} ({len(self.mains[i])}) : {self.scores[i]} pts")
        for r in range(15):
            for c in range(15):
                cx, cy = ox + c * sz + sz / 2, oy + r * sz + sz / 2
                tg = f"sq_{r}_{c}"
                if (r, c) in self.poses:
                    l, pts, _ = self.poses[(r, c)]
                    draw_tile(self.cv, cx, cy, l, pts, sz - 1, ("d", tg), True, None, True)
                elif self.grille[r][c]:
                    l, pts = self.grille[r][c]
                    draw_tile(self.cv, cx, cy, l, pts, sz - 1, ("d", tg), False, None, True)
                else:
                    draw_tile(self.cv, cx, cy, None, None, sz - 1, ("d", tg), False, BONUS.get((r, c)), False)
                self.cv.tag_bind(tg, "<Button-1>", lambda e, rr=r, cc=c: self.clic_case(rr, cc))
        # Chevalet du joueur
        sz_r = max(36, int(sz * 1.18))
        ry = oy + sz * 15 + sz_r * 0.72
        self.cv.create_rectangle(w / 2 - sz_r * 3.8, ry + sz_r * 0.35, w / 2 + sz_r * 3.8, ry + sz_r * 0.55, fill="#3b1f0e", outline="#facc15", width=2, tags="d")
        utilises = {v[2] for v in self.poses.values()}
        for i, l in enumerate(self.mains[0]):
            if i in utilises: continue
            cx = w / 2 + (i - 3) * (sz_r + 6)
            est_sel = (self.sel_idx == i)
            cy = ry - (10 if est_sel else 0)
            tg = f"rk_{i}"
            draw_tile(self.cv, cx, cy, l, PTS_L[l], sz_r, ("d", tg), est_sel, None, True)
            hw = sz_r / 2
            hov = self.cv.create_rectangle(cx - hw, cy - hw, cx + hw, cy + hw, fill="#fef08a", stipple="gray25", outline="#fef08a", width=2, state="hidden", tags=("d", tg))
            self.cv.tag_bind(tg, "<Enter>", lambda e, hid=hov: self.cv.itemconfig(hid, state="normal"))
            self.cv.tag_bind(tg, "<Leave>", lambda e, hid=hov: self.cv.itemconfig(hid, state="hidden"))
            self.cv.tag_bind(tg, "<Button-1>", lambda e, x=i: self.clic_chevalet(x))
        self.cv.tag_raise("msg")
    def clic_chevalet(self, i):
        if self.lk or self.ov: return
        self.sel_idx = None if self.sel_idx == i else i
        self.maj()

    def rappeler(self):
        if self.lk or self.ov: return
        self.poses.clear(); self.sel_idx = None
        self.cv.itemconfig(self.msg, text="Jetons rappelés sur votre chevalet."); self.maj()

    def melanger(self):
        if self.lk or self.ov or self.poses: return
        random.shuffle(self.mains[0]); self.sel_idx = None; self.maj()

    def clic_case(self, r, c):
        if self.lk or self.ov: return
        if (r, c) in self.poses:
            del self.poses[(r, c)]
            return self.maj()
        if self.grille[r][c] is not None or self.sel_idx is None: return
        l = self.mains[0][self.sel_idx]
        pts = PTS_L[l]
        if l == "★":
            ch = simpledialog.askstring("Joker", "Quelle lettre représente ce Joker (A-Z) ?", parent=self.r)
            if not ch or not ch.strip().isalpha(): return
            l = ch.strip().upper()[0]
        self.poses[(r, c)] = (l, pts, self.sel_idx)
        self.sel_idx = None
        utilises = {v[2] for v in self.poses.values()}
        for idx in range(len(self.mains[0])):
            if idx not in utilises:
                self.sel_idx = idx; break
        self.maj()

    def evaluer_coup(self, poses_dict):
        if not poses_dict: return None, "Posez au moins une lettre sur le plateau !"
        coords = list(poses_dict.keys())
        rs = {r for r, _ in coords}; cs = {c for _, c in coords}
        if len(rs) > 1 and len(cs) > 1:
            return None, "Les lettres doivent être alignées sur une même ligne ou colonne !"
        vide = all(self.grille[r][c] is None for r in range(15) for c in range(15))
        if vide:
            if (7, 7) not in poses_dict: return None, "Le premier mot doit passer par l'étoile centrale (★) !"
            if len(poses_dict) < 2: return None, "Le premier mot doit comporter au moins 2 lettres !"
        else:
            touche = False
            for r, c in coords:
                for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < 15 and 0 <= nc < 15 and self.grille[nr][nc] is not None:
                        touche = True
            if not touche: return None, "Votre mot doit être relié aux lettres déjà posées !"

        horiz = (len(rs) == 1) if len(coords) > 1 else True
        if len(coords) == 1:
            r0, c0 = coords[0]
            if (c0 > 0 and self.grille[r0][c0-1]) or (c0 < 14 and self.grille[r0][c0+1]): horiz = True
            elif (r0 > 0 and self.grille[r0-1][c0]) or (r0 < 14 and self.grille[r0+1][c0]): horiz = False
        def get_cell(r, c):
            if (r, c) in poses_dict: return (poses_dict[(r, c)][0], poses_dict[(r, c)][1], True)
            if self.grille[r][c]: return (self.grille[r][c][0], self.grille[r][c][1], False)
            return None

        r_ref, c_ref = coords[0]
        if horiz:
            c_min, c_max = min(cs), max(cs)
            for c in range(c_min, c_max + 1):
                if get_cell(r_ref, c) is None: return None, "Il ne doit pas y avoir d'espace vide dans votre mot !"
        else:
            r_min, r_max = min(rs), max(rs)
            for r in range(r_min, r_max + 1):
                if get_cell(r, c_ref) is None: return None, "Il ne doit pas y avoir d'espace vide dans votre mot !"

        mots_formes = []; total_pts = 0
        def lire_mot(r, c, dr, dc):
            while 0 <= r - dr < 15 and 0 <= c - dc < 15 and get_cell(r - dr, c - dc):
                r -= dr; c -= dc
            mot, sc_m, mult = "", 0, 1
            while 0 <= r < 15 and 0 <= c < 15 and get_cell(r, c):
                l, pts, nouv = get_cell(r, c)
                mot += l
                if nouv:
                    b = BONUS.get((r, c))
                    sc_m += pts * (3 if b == "LT" else (2 if b == "LD" else 1))
                    if b == "MT": mult *= 3
                    elif b in ("MD", "★"): mult *= 2
                else:
                    sc_m += pts
                r += dr; c += dc
            return mot, sc_m * mult

        dr_p, dc_p = (0, 1) if horiz else (1, 0)
        m_prin, p_prin = lire_mot(r_ref, c_ref, dr_p, dc_p)
        if len(m_prin) >= 2:
            mots_formes.append(m_prin); total_pts += p_prin
        for r, c in coords:
            m_crois, p_crois = lire_mot(r, c, dc_p, dr_p)
            if len(m_crois) >= 2:
                mots_formes.append(m_crois); total_pts += p_crois

        if not mots_formes: return None, "Aucun mot valide formé !"
        if len(poses_dict) == 7: total_pts += 50
        return (mots_formes, total_pts), None

    def valider_mot(self):
        if self.lk or self.ov: return
        res, err = self.evaluer_coup(self.poses)
        if err:
            self.cv.itemconfig(self.msg, text=err); return
        mots, pts = res
        inconnus = [m for m in mots if m not in DICO_BASE]
        if inconnus and self.niv >= 3:
            if not messagebox.askyesno("Vérification du mot", f"Mot(s) formé(s) : {', '.join(mots)}\n\nConfirmez-vous que ce mot existe en français ?"):
                return
        for (r, c), (l, p, _) in self.poses.items():
            self.grille[r][c] = (l, p)
        utilises = sorted([v[2] for v in self.poses.values()], reverse=True)
        for idx in utilises: self.mains[0].pop(idx)
        while len(self.mains[0]) < 7 and self.sac: self.mains[0].append(self.sac.pop())
        self.poses.clear(); self.sel_idx = None; self.passes = 0
        self.scores[0] += pts
        bonus_txt = " (SCRABBLE +50 !)" if len(utilises) == 7 else ""
        self.cv.itemconfig(self.msg, text=f"Mot(s) {', '.join(mots)} : +{pts} pts{bonus_txt} !")
        self.apres_tour(0)
    def passer_j(self):
        if self.lk or self.ov: return
        self.rappeler()
        if self.sac and messagebox.askyesno("Échanger / Passer", "Voulez-vous échanger toutes vos lettres contre de nouvelles du sac ?"):
            anc = list(self.mains[0]); self.mains[0].clear()
            for _ in range(min(len(anc), len(self.sac))): self.mains[0].append(self.sac.pop())
            self.sac.extend(anc); random.shuffle(self.sac)
            self.cv.itemconfig(self.msg, text="Lettres échangées !")
        else:
            self.cv.itemconfig(self.msg, text="Vous passez votre tour.")
        self.passes += 1
        self.apres_tour(0)

    def apres_tour(self, j_idx):
        self.maj()
        if (not self.sac and not self.mains[j_idx]) or self.passes >= self.nb_j * 2 or any(s >= self.obj for s in self.scores):
            return self.fin_partie()
        suiv = (j_idx + 1) % self.nb_j
        if suiv == 0:
            self.lk = False; self.cv.itemconfig(self.msg, text="À vous de jouer !")
        else:
            self.lk = True; self.cv.itemconfig(self.msg, text=f"Ordi {suiv} réfléchit...")
            self.r.after(550, lambda: self.tour_ia(suiv))

    def tour_ia(self, ia_i):
        w, h, sz, ox, oy = self.dims()
        main = self.mains[ia_i]
        lettres_dispo = [l for l in main if l != "★"]; jokers = main.count("★")
        vide = all(self.grille[r][c] is None for r in range(15) for c in range(15))
        candidats = []
        for mot in DICO_BASE:
            if len(mot) > 7: continue
            temp = list(lettres_dispo); jk = jokers; ok = True
            for ch in mot:
                if ch in temp: temp.remove(ch)
                elif jk > 0: jk -= 1
                else: ok = False; break
            if ok: candidats.append(mot)
        meilleur = None
        if candidats:
            random.shuffle(candidats)
            limite = 25 if self.niv <= 2 else (80 if self.niv <= 4 else 250)
            for mot in candidats[:limite]:
                if vide:
                    c_deb = max(0, 7 - len(mot) // 2)
                    if c_deb + len(mot) <= 15:
                        test_p = {(7, c_deb + k): (mot[k], PTS_L.get(mot[k], 1), k) for k in range(len(mot))}
                        res, err = self.evaluer_coup(test_p)
                        if not err and (not meilleur or res[1] > meilleur[1]): meilleur = (test_p, res[1], mot)
                else:
                    for r in range(15):
                        for c in range(15):
                            if self.grille[r][c] and self.grille[r][c][0] in mot:
                                idx_anc = mot.index(self.grille[r][c][0])
                                for horiz in (True, False):
                                    r0, c0 = (r, c - idx_anc) if horiz else (r - idx_anc, c)
                                    if not (0 <= r0 and 0 <= c0 and (c0 + len(mot) <= 15 if horiz else r0 + len(mot) <= 15)): continue
                                    test_p = {}; valide = True
                                    for k, ch in enumerate(mot):
                                        rr, cc = (r0, c0 + k) if horiz else (r0 + k, c0)
                                        if self.grille[rr][cc] is None: test_p[(rr, cc)] = (ch, PTS_L.get(ch, 1), k)
                                        elif self.grille[rr][cc][0] != ch: valide = False; break
                                    if valide and test_p:
                                        res, err = self.evaluer_coup(test_p)
                                        if not err and (not meilleur or res[1] > meilleur[1]): meilleur = (test_p, res[1], mot)
                if meilleur and self.niv <= 2: break
        if not meilleur:
            if self.sac:
                anc = list(main); main.clear()
                for _ in range(min(len(anc), len(self.sac))): main.append(self.sac.pop())
                self.sac.extend(anc); random.shuffle(self.sac)
            self.passes += 1; self.cv.itemconfig(self.msg, text=f"Ordi {ia_i} passe son tour.")
            return self.apres_tour(ia_i)
        poses_ia, pts_ia, mot_ia = meilleur; anim_items = []
        xd = w * 0.5 if ia_i == 2 or self.nb_j == 2 else (w * 0.06 if ia_i == 1 else w * 0.94)
        yd = h * 0.05 if ia_i == 2 or self.nb_j == 2 else h * 0.50
        for (rr, cc), (l, pts, _) in poses_ia.items():
            if l in main: main.remove(l)
            elif "★" in main: main.remove("★"); pts = 0
            anim_items.append((l, pts, xd, yd, ox + cc * sz + sz / 2, oy + rr * sz + sz / 2))
        def fin_ia():
            for (rr, cc), (l, pts, _) in poses_ia.items(): self.grille[rr][cc] = (l, pts)
            while len(main) < 7 and self.sac: main.append(self.sac.pop())
            self.passes = 0; self.scores[ia_i] += pts_ia
            self.cv.itemconfig(self.msg, text=f"Ordi {ia_i} joue {mot_ia} (+{pts_ia} pts) !")
            self.apres_tour(ia_i)
        self.anim_jetons(anim_items, sz - 1, fin_ia)

    def fin_partie(self):
        self.lk = False; self.maj()
        for i in range(self.nb_j): self.scores[i] = max(0, self.scores[i] - sum(PTS_L[l] for l in self.mains[i]))
        self.maj()
        if self.sid is not None: self.ecrire_saves([x for x in self.lire_saves() if x.get("id") != self.sid])
        g_fin = max(range(self.nb_j), key=lambda i: self.scores[i])
        recap = "\n".join(f"{'Vous' if i == 0 else f'Ordi {i}'} : {self.scores[i]} pts" for i in range(self.nb_j))
        titre = "🏆 VICTOIRE FINALE ! 🏆" if g_fin == 0 else f"💻 Ordi {g_fin} remporte la partie !"
        if messagebox.askyesno("Fin de partie", f"{titre}\n\n{recap}\n\nNouvelle partie ?"): self.cfg()
        else: self.r.destroy()
def _fix_dims(self):
    w = max(540, self.r.winfo_width()); h = max(620, self.r.winfo_height())
    sz = max(20, min((w - 280) // 15, (h - 205) // 15))
    return w, h, sz, (w - sz * 15) // 2, (h - sz * 15) // 2 - 45
Scrabble.dims = _fix_dims

if __name__ == "__main__":
    r = tk.Tk(); app = Scrabble(r); app.fs = False; r.attributes("-fullscreen", False); r.state("zoomed"); r.mainloop()
