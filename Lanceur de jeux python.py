import json, os, runpy, sys, tkinter as tk

if getattr(sys, "frozen", False):
    DOSSIER_SCRIPT = os.path.dirname(sys.executable)
    DOSSIER_JEUX = os.path.join(sys._MEIPASS, "Jeux python")
else:
    DOSSIER_SCRIPT = os.path.dirname(os.path.abspath(__file__))
    DOSSIER_JEUX = os.path.join(DOSSIER_SCRIPT, "Jeux python")

FICHIER_CONFIG = os.path.join(DOSSIER_SCRIPT, "config_lanceur.json")

class _FenetreJeuIntegree:
    def __init__(self, root_unique, on_retour, btn_back=None):
        self._r = root_unique
        self._on_retour = on_retour
        self._btn_back = btn_back
        self._pret = False
        for w in self._r.winfo_children():
            if w != self._btn_back:
                w.destroy()
        if self._btn_back:
            self._btn_back.lift()

    def after(self, ms, func=None, *args):
        if isinstance(ms, int) and 10 <= ms <= 35:
            ms = 8
        return self._r.after(ms, func, *args)

    def title(self, *a, **kw): return self._r.title(*a, **kw)
    def geometry(self, *a, **kw): return None
    def minsize(self, *a, **kw): return self._r.minsize(*a, **kw)
    def state(self, *a, **kw): return None if (a and a[0] == "zoomed") else self._r.state(*a, **kw)

    def attributes(self, *a, **kw):
        if a == ("-fullscreen", True) and not self._pret:
            return None
        return self._r.attributes(*a, **kw)

    def protocol(self, name, func=None): return None if name == "WM_DELETE_WINDOW" else self._r.protocol(name, func)
    def winfo_children(self): return [w for w in self._r.winfo_children() if w != self._btn_back]
    def destroy(self): self._on_retour()
    def quit(self): self._on_retour()

    def mainloop(self, *a, **kw):
        self._pret = True
        if self._btn_back:
            self._btn_back.lift()
        return None

    def __getattr__(self, item): return getattr(self._r, item)
class LanceurJeux:
    def __init__(self, root):
        self.root = root
        self.btn_back = None
        self._timer_save = None
        self.config = self.charger_config()
        self.plein_ecran = False
        self.root.attributes("-fullscreen", False)

        geo = self.config.get("geometrie", "1040x740+100+60")
        if "+-" in geo or geo.endswith("-0"):
            geo = "1040x740+100+60"
        self.root.geometry(geo)
        if self.config.get("maximise", False):
            try: self.root.state("zoomed")
            except Exception: pass

        self.root.bind("<Configure>", self.sur_changement_fenetre)
        self.root.protocol("WM_DELETE_WINDOW", self.quitter_application)
        self.afficher_menu_principal()

    def afficher_menu_principal(self):
        os.chdir(DOSSIER_SCRIPT)
        self.btn_back = None
        for w in self.root.winfo_children(): w.destroy()

        self.root.title("Mes Jeux Python")
        self.root.configure(bg="#5c3a21")
        self.root.protocol("WM_DELETE_WINDOW", self.quitter_application)
        self.root.bind("<F11>", self.basculer_plein_ecran)
        self.root.bind("<Escape>", self.quitter_plein_ecran)

        tk.Button(
            self.root, text="⛶ Plein écran (F11)", font=("Arial", 10, "bold"),
            bg="#2b4c5e", fg="white", relief="ridge", bd=2, padx=10, pady=4, cursor="hand2",
            command=self.basculer_plein_ecran
        ).place(relx=0.985, rely=0.02, anchor="ne")

        self.cadre_central = tk.Frame(self.root, bg="#5c3a21")
        self.cadre_central.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(self.cadre_central, text="MES JEUX PYTHON", font=("Georgia", 30, "bold"), bg="#5c3a21", fg="#f1c40f").pack(pady=(0, 8))
        tk.Label(self.cadre_central, text="Choisissez un jeu pour jouer :", font=("Arial", 12, "bold"), bg="#5c3a21", fg="white").pack(pady=(0, 20))

        self.cadre_grille = tk.Frame(self.cadre_central, bg="#5c3a21")
        self.cadre_grille.pack()
        self.generer_boutons_jeux()

        tk.Button(
            self.cadre_central, text="Quitter", font=("Arial", 12, "bold"),
            bg="#8b261d", fg="#f1c40f", width=22, pady=6, relief="ridge", bd=3, cursor="hand2",
            command=self.quitter_application
        ).pack(pady=(25, 0))

    def charger_config(self):
        if os.path.exists(FICHIER_CONFIG):
            try:
                with open(FICHIER_CONFIG, "r", encoding="utf-8") as f: return json.load(f)
            except Exception: pass
        return {}

    def sauvegarder_config(self):
        try:
            with open(FICHIER_CONFIG, "w", encoding="utf-8") as f: json.dump(self.config, f, ensure_ascii=False, indent=4)
        except Exception: pass

    def sur_changement_fenetre(self, event):
        if event.widget != self.root or self.root.state() == "withdrawn": return
        if self._timer_save: self.root.after_cancel(self._timer_save)
        self._timer_save = self.root.after(500, self._enregistrer_etat_fenetre)

    def _enregistrer_etat_fenetre(self):
        self._timer_save = None
        etat = self.root.state()
        self.config["maximise"] = (etat == "zoomed")
        if etat == "normal" and not self.plein_ecran: self.config["geometrie"] = self.root.geometry()
        self.sauvegarder_config()

    def quitter_application(self):
        self.sauvegarder_config()
        self.root.destroy()
        sys.exit(0)

    def basculer_plein_ecran(self, event=None):
        self.plein_ecran = not self.plein_ecran
        self.root.attributes("-fullscreen", self.plein_ecran)

    def quitter_plein_ecran(self, event=None):
        self.plein_ecran = False
        self.root.attributes("-fullscreen", False)

    def lister_jeux(self):
        if not os.path.exists(DOSSIER_JEUX): return []
        nom_lanceur = os.path.basename(__file__)
        jeux = []
        for fichier in sorted(os.listdir(DOSSIER_JEUX)):
            if fichier.endswith(".py") and fichier != nom_lanceur:
                nom_affiche = fichier[:-3]
                if nom_affiche.lower().endswith(" python"): nom_affiche = nom_affiche[:-7]
                jeux.append((nom_affiche.replace("_", " ").strip(), os.path.join(DOSSIER_JEUX, fichier)))
        return jeux

    def creer_bouton_back(self):
        self.btn_back = tk.Button(
            self.root, text="⬅ Back", font=("Arial", 11, "bold"),
            bg="#dc2626", fg="#fef08a", relief="ridge", bd=3, padx=12, pady=5, cursor="hand2",
            command=self.afficher_menu_principal
        )
        self.btn_back.place(x=14, y=14, anchor="nw", height=40)
        self.btn_back.lift()

    def lancer_jeu(self, chemin_jeu):
        os.makedirs(DOSSIER_SCRIPT, exist_ok=True)
        os.chdir(DOSSIER_SCRIPT)
        if DOSSIER_JEUX not in sys.path: sys.path.insert(0, DOSSIER_JEUX)
        for w in self.root.winfo_children(): w.destroy()

        self.root.protocol("WM_DELETE_WINDOW", self.quitter_application)
        self.root.unbind("<F11>")
        self.root.unbind("<Escape>")
        self.creer_bouton_back()

        orig_tk = tk.Tk
        tk.Tk = lambda *a, **kw: _FenetreJeuIntegree(self.root, self.afficher_menu_principal, self.btn_back)
        try:
            runpy.run_path(chemin_jeu, run_name="__main__")
        except Exception as err:
            tk.Tk = orig_tk
            from tkinter import messagebox
            messagebox.showerror("Erreur dans le jeu", f"Le jeu a rencontré une erreur :\n{err}")
            self.afficher_menu_principal()
        finally:
            tk.Tk = orig_tk
            if self.btn_back and self.btn_back.winfo_exists(): self.btn_back.lift()

    def generer_boutons_jeux(self):
        jeux = self.lister_jeux()
        colonnes = 2 if len(jeux) > 6 else 1
        for index, (nom_affiche, chemin) in enumerate(jeux):
            tk.Button(
                self.cadre_grille, text=f"★  {nom_affiche}", font=("Arial", 13, "bold"),
                bg="#1e6b34", fg="#f1c40f", width=24, pady=7, relief="ridge", bd=3, cursor="hand2",
                command=lambda c=chemin: self.lancer_jeu(c)
            ).grid(row=index // colonnes, column=index % colonnes, padx=10, pady=6)

    def quitter_application(self):
        self.sauvegarder_config()
        try:
            self.root.destroy()
        except Exception:
            pass

if __name__ == "__main__":
    fenetre = tk.Tk()
    app = LanceurJeux(fenetre)
    fenetre.mainloop()