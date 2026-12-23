"""
interface.py — Interface graphique DAMEL, style Silverbrook
"""

import tkinter as tk
import threading
from utils import masquer_nom
import time
import queue

# ── Palette ────────────────────────────────────────────────────────────────
C = {
    "fond":        "#0A0A0A",
    "or":          "#C8A830",
    "or_dim":      "#6B5820",
    "vert":        "#2ECC71",
    "vert_dim":    "#196B3A",
    "rouge":       "#E74C3C",
    "blanc":       "#D0C9B8",
    "prompt":      "#2ECC71",
    "fond_saisie": "#060606",
    "fond_barre":  "#0A1A0A",
    "curseur":     "#2ECC71",
    "barre_fond":  "#0E0E1A",
    "barre_or":    "#C8A830",
    "barre_dim":   "#4A4060",
}

POLICE = "Consolas"

CADRE_TITRE = [
    "╔══════════════════════════════════════════════╗",
    "║                                              ║",
    "║   🏇  D  A  M  E  L  🏇                      ║",
    "║      · · · · · · · · · · · ·                 ║",
    "║      Le Cayor, 1670                          ║",
    "║      Une nuit. Un roi mort. Sept jours.      ║",
    "║                                              ║",
    "║      7 Races  ·  6 Classes                   ║",
    "║      Xam sa dëkk. — Connais ton royaume.     ║",
    "║                                              ║",
    "╚══════════════════════════════════════════════╝",
]

SOUS_TITRE = [
    "7 Races  ·  6 Classes  ·  Monde Ouvert",
    "Pas de graphismes. Pas de pitié. Des Rab bien réels.",
    "Ouvrez la carte intégrée du jeu afin d'avoir une meilleure expérience du jeu"
]

BARRE_CMD = "aide  |  n s e o  |  regarder  |  parler [nom]  |  inventaire  |  journal  |  carte  |  quitter"


class InterfaceJeu:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("DAMEL — Le jeu de texte RPG du Cayor")
        self.root.configure(bg=C["fond"])
        self.root.geometry("1200x740")
        self.root.minsize(980, 600)

        self.attente_saisie = threading.Event()      # conservé pour compatibilité
        self.commande_en_attente = None
        self._file = queue.Queue()                   # commandes validées par le joueur
        self._attend = False                         # True quand le jeu attend une saisie
        self._skip = False                           # une touche a été pressée : finir le texte
        self._transcript = []                        # outil de développement : tout le texte de la partie
        self.etat_dev = None                         # fonction fournie par le jeu : résumé de l'état
        self._ferme = False
        self.historique = []
        self.index_historique = -1

        self._construire()
        self.root.protocol("WM_DELETE_WINDOW", self._fermer)

    # ── Construction ────────────────────────────────────────────────────────

    def _construire(self):
        # Barre titre haut (style Silverbrook)
        barre = tk.Frame(self.root, bg=C["barre_fond"], height=36)
        barre.pack(fill=tk.X, side=tk.TOP)
        barre.pack_propagate(False)

        tk.Label(barre, text=" ✦", bg=C["barre_fond"], fg=C["barre_or"],
                 font=(POLICE, 13, "bold")).pack(side=tk.LEFT, padx=(10, 4))
        tk.Label(barre, text="D A M E L", bg=C["barre_fond"], fg=C["barre_or"],
                 font=(POLICE, 13, "bold")).pack(side=tk.LEFT, padx=(0, 8))
        tk.Label(barre, text="✦", bg=C["barre_fond"], fg=C["barre_or"],
                 font=(POLICE, 13, "bold")).pack(side=tk.LEFT, padx=(0, 12))
        tk.Label(barre, text="Chroniques du Cayor", bg=C["barre_fond"], fg=C["barre_dim"],
                 font=(POLICE, 10)).pack(side=tk.LEFT)

        # Outil de développement : copie tout le texte de la partie dans le presse-papiers
        try:
            from ui import MODE_DEV
        except Exception:
            MODE_DEV = False
        if MODE_DEV:
            tk.Button(barre, text="📋 Copier la partie", command=self.copier_session,
                      bg=C["fond_barre"], fg=C["or"], activebackground=C["or_dim"],
                      relief="flat", bd=0, font=(POLICE, 9), cursor="hand2").pack(side=tk.LEFT, padx=(16, 0))

        # Barre joueur (nom, PV, arme, or, zone) à droite du bandeau
        self.frame_joueur = tk.Frame(barre, bg=C["barre_fond"])
        self.frame_joueur.pack(side=tk.RIGHT, padx=12)
        self._lbl = {}
        for cle in ["nom", "xp", "pv_ic", "pv", "arme_ic", "arme", "or_ic", "or", "zone"]:
            police_cle = ("Segoe UI Emoji", 10) if cle.endswith("_ic") else (POLICE, 10)
            self._lbl[cle] = tk.Label(self.frame_joueur, text="", bg=C["barre_fond"],
                                      fg=C["barre_or"], font=police_cle)
            self._lbl[cle].pack(side=tk.LEFT)

        # Séparateur or sous la barre titre
        tk.Frame(self.root, bg=C["or_dim"], height=1).pack(fill=tk.X)

        # Bandeau du compte à rebours (jours avant le couronnement)
        self._bandeau_jours = tk.Label(self.root, text="", bg="#2A1A05", fg="#FFD27A",
                                       font=(POLICE, 11, "bold"), pady=3)
        self._bandeau_jours.pack(fill=tk.X)

        # Zone texte principale
        corps = tk.Frame(self.root, bg=C["fond"])
        corps.pack(fill=tk.BOTH, expand=True)

        # Colonne de droite : mini-carte (silhouette complète, noms des zones visitées seulement)
        panneau = tk.Frame(corps, bg=C["fond_barre"], width=270)
        panneau.pack(side=tk.RIGHT, fill=tk.Y)
        panneau.pack_propagate(False)
        # Jauge de charge, toujours visible en bas de la colonne
        self._charge = tk.Canvas(panneau, bg=C["fond_barre"], bd=0, highlightthickness=0, height=46)
        self._charge.pack(side=tk.BOTTOM, fill=tk.X)
        self._charge.bind("<Configure>", lambda e: self._dessiner_charge())
        self._charge_val = (0, 10)
        # Besoins (fatigue, faim, soif), juste au-dessus de la charge
        self._besoins = tk.Canvas(panneau, bg=C["fond_barre"], bd=0, highlightthickness=0, height=58)
        self._besoins.pack(side=tk.BOTTOM, fill=tk.X)
        self._besoins.bind("<Configure>", lambda e: self._dessiner_besoins())
        self._besoins_val = (0, 0, 0)
        self._mini = tk.Canvas(panneau, bg=C["fond_barre"], bd=0, highlightthickness=0, cursor="hand2")
        self._mini.pack(fill=tk.BOTH, expand=True)
        self._mini.bind("<Configure>", lambda e: self._dessiner_mini())
        self._mini.bind("<Button-1>", lambda e: self._ouvrir_grande_carte())
        self._donnees_mini = None

        cadre_texte = tk.Frame(corps, bg=C["fond"])
        cadre_texte.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.zone = tk.Text(
            cadre_texte, bg=C["fond"], fg=C["or"],
            font=(POLICE, 11), state="disabled", wrap=tk.WORD,
            bd=0, padx=18, pady=14, cursor="arrow",
            highlightthickness=0, relief="flat",
            selectbackground="#1A3A1A", spacing1=1, spacing3=1,
        )
        scroll = tk.Scrollbar(cadre_texte, command=self.zone.yview,
                              bg=C["fond_barre"], troughcolor=C["fond"],
                              width=5, relief="flat", bd=0,
                              activebackground=C["vert_dim"])
        self.zone.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.zone.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Tags couleur
        for tag, fg, style in [
            ("or",          C["or"],      ""),
            ("vert",        C["vert"],    ""),
            ("rouge",       C["rouge"],   ""),
            ("blanc",       C["blanc"],   ""),
            ("dim",         C["or_dim"],  ""),
            ("prompt",      C["prompt"],  ""),
            ("cadre",       C["vert"],    ""),
            ("sous_titre",  C["or_dim"],  ""),
        ]:
            kw = {"foreground": fg, "font": (POLICE, 11)}
            self.zone.tag_configure(tag, **kw)
        self.zone.tag_configure("sous_titre", foreground=C["or_dim"],
                                font=(POLICE, 10))

        # Séparateur + barre commandes (bas)
        tk.Frame(self.root, bg=C["vert_dim"], height=1).pack(fill=tk.X)

        cadre_barre = tk.Frame(self.root, bg=C["fond_barre"])
        cadre_barre.pack(fill=tk.X, side=tk.BOTTOM)
        self.label_barre = tk.Label(cadre_barre, text=BARRE_CMD,
                                    bg=C["fond_barre"], fg=C["or"],
                                    font=(POLICE, 9), pady=5)
        self.label_barre.pack()

        tk.Frame(self.root, bg=C["vert_dim"], height=1).pack(
            fill=tk.X, side=tk.BOTTOM)

        # Zone saisie
        cadre_saisie = tk.Frame(self.root, bg=C["fond_saisie"], pady=7)
        cadre_saisie.pack(fill=tk.X, side=tk.BOTTOM, padx=10)

        tk.Label(cadre_saisie, text=">", bg=C["fond_saisie"], fg=C["prompt"],
                 font=(POLICE, 13, "bold")).pack(side=tk.LEFT, padx=(4, 8))

        self.saisie = tk.Entry(cadre_saisie, bg=C["fond_saisie"], fg=C["prompt"],
                               font=(POLICE, 12), insertbackground=C["curseur"],
                               bd=0, highlightthickness=0, relief="flat")
        self.saisie.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.saisie.bind("<Return>", self._soumettre)
        self.saisie.bind("<Up>",     self._hist_haut)
        self.saisie.bind("<Down>",   self._hist_bas)
        self.saisie.bind("<Key>",    self._touche)
        self.zone.bind("<Button-1>", lambda e: self.root.after(1, self.saisie.focus_set))
        self.saisie.focus_set()

    # ── Animation titre ──────────────────────────────────────────────────────

    def _animer_titre(self, apres=None):
        """Anime le cadre-titre PUIS lance `apres` : le jeu ne doit jamais écrire
        en même temps que l'animation (les lignes se mélangeaient)."""
        def _anim():
            time.sleep(0.15)
            for ligne in CADRE_TITRE:
                self._ecrire_sync(ligne, "cadre")
                time.sleep(0.05)
            self._ecrire_sync("", "blanc")
            for s in SOUS_TITRE:
                self._ecrire_sync(s, "sous_titre")
                time.sleep(0.03)
            self._ecrire_sync("", "blanc")
            if apres:
                apres()
        threading.Thread(target=_anim, daemon=True).start()

    # ── Écriture thread-safe ─────────────────────────────────────────────────

    def _ecrire_sync(self, texte, tag="or"):
        """Écriture thread-safe.
        Appelée depuis le thread Tk → écriture directe (sinon gel de 2 s : le
        thread Tk attendait un événement qu'il devait lui-même déclencher).
        Appelée depuis le thread de jeu → planifiée puis attendue brièvement."""
        texte = masquer_nom(texte)
        # Ligne multicolore : « tag\x1ftexte » séparés par \x1e (voir ui.afficher_segments)
        morceaux = None
        if "\x1e" in texte or "\x1f" in texte:
            morceaux = [m.split("\x1f", 1) if "\x1f" in m else [tag, m] for m in texte.split("\x1e")]
            texte = "".join(m[1] for m in morceaux)
        def _f(rendu=None):
            self.zone.configure(state="normal")
            if morceaux:
                for tg, tx in morceaux:
                    self.zone.insert(tk.END, tx, tg)
                self.zone.insert(tk.END, "\n", tag)
            else:
                self.zone.insert(tk.END, texte + "\n", tag)
            self.zone.configure(state="disabled")
            self.zone.see(tk.END)
            if rendu:
                rendu.set()
        self._noter(texte)
        if threading.current_thread() is threading.main_thread():
            _f()
            return
        if self._ferme:
            return
        rendu = threading.Event()
        try:
            self.root.after(0, lambda: _f(rendu))
        except Exception:
            return
        rendu.wait(timeout=2.0)

    @staticmethod
    def _rythme(nb_car, duree, pas_min=12):
        """(délai en ms entre deux étapes, caractères par étape) pour écrire nb_car en `duree` secondes.
        Correctif : avant, 1 caractère toutes les 12 ms était un plancher (~80 car/s) qui
        ignorait les vitesses plus lentes."""
        nb_car = max(1, nb_car)
        delai_car = duree * 1000.0 / nb_car          # ms par caractère
        if delai_car >= pas_min:
            return int(delai_car), 1
        nb_pas = max(1, int(duree * 1000 / pas_min))
        return pas_min, max(1, -(-nb_car // nb_pas))

    def ecrire_lent(self, texte, tag="or", duree=0.3):
        """Effet machine à écrire : la ligne s'écrit progressivement (rendu par Tk)."""
        if self._ferme:
            return
        texte = masquer_nom(texte)
        if threading.current_thread() is threading.main_thread() or duree <= 0.02 or self._skip:
            self._skip = False
            self._ecrire_sync(texte, tag)
            return
        self._noter(texte)
        fini = threading.Event()
        etat = {"i": 0}
        pas_ms, taille = self._rythme(len(texte), duree)

        def _pas():
            if self._skip or etat["i"] >= len(texte):
                reste = texte[etat["i"]:]
                self.zone.configure(state="normal")
                self.zone.insert(tk.END, reste + "\n", tag)
                self.zone.configure(state="disabled")
                self.zone.see(tk.END)
                self._skip = False
                fini.set()
                return
            morceau = texte[etat["i"]:etat["i"] + taille]
            etat["i"] += taille
            self.zone.configure(state="normal")
            self.zone.insert(tk.END, morceau, tag)
            self.zone.configure(state="disabled")
            self.zone.see(tk.END)
            self.root.after(pas_ms, _pas)

        try:
            self.root.after(0, _pas)
        except Exception:
            return
        fini.wait(timeout=duree + 2.0)

    def _noter(self, texte):
        if len(self._transcript) < 30000:
            self._transcript.append(texte)

    def _touche(self, event=None):
        """Toute touche pressée pendant l'écriture d'un texte l'affiche immédiatement."""
        self._skip = True

    def ecrire(self, texte, couleur=None, tag=None):
        t = tag
        if t is None:
            mapping = {"or": "or", "vert": "vert", "rouge": "rouge",
                    "blanc": "blanc", "dim": "dim", None: "or"}
            t = mapping.get(couleur, "or")
            if couleur and couleur.startswith("#"):
                t = f"hex_{couleur[1:]}"
                def _conf():
                    if t not in self.zone.tag_names():
                        self.zone.tag_configure(t, foreground=couleur, font=(POLICE, 11))
                self.root.after(0, _conf)
        self._ecrire_sync(texte, t)
        # PAS de time.sleep() ici — _ecrire_sync bloque déjà


    def effacer(self):
        def _f():
            self.zone.configure(state="normal")
            self.zone.delete("1.0", tk.END)
            self.zone.configure(state="disabled")
        self.root.after(0, _f)

    def mettre_a_jour_barre(self, texte):
        self.root.after(0, lambda: self.label_barre.configure(text=texte))

    # ── Saisie ───────────────────────────────────────────────────────────────

    def _soumettre(self, event=None):
        # Le jeu n'attend pas de saisie (texte en cours d'affichage) : on garde
        # ce qui est tapé dans le champ, sans rien perdre ni envoyer par erreur.
        if not self._attend:
            self._skip = True
            return
        cmd = self.saisie.get().strip()
        self.saisie.delete(0, tk.END)

        self._ecrire_sync(f"> {cmd}" if cmd else "> (Entrée)", "prompt")

        if cmd and (not self.historique or self.historique[-1] != cmd):
            self.historique.append(cmd)
        self.index_historique = len(self.historique)

        self._attend = False
        self._file.put(cmd)

    def obtenir_commande(self, prompt="> "):
        self._attend = True
        try:
            self.root.after(0, self.saisie.focus_set)
        except Exception:
            pass
        cmd = self._file.get()
        self._attend = False
        return cmd

    def _hist_haut(self, event):
        if self.historique and self.index_historique > 0:
            self.index_historique -= 1
            self.saisie.delete(0, tk.END)
            self.saisie.insert(0, self.historique[self.index_historique])

    def _hist_bas(self, event):
        if self.index_historique < len(self.historique) - 1:
            self.index_historique += 1
            self.saisie.delete(0, tk.END)
            self.saisie.insert(0, self.historique[self.index_historique])
        else:
            self.index_historique = len(self.historique)
            self.saisie.delete(0, tk.END)


    # ── Outil de développement : copie de la session ──────────────────────

    def contenu_session(self):
        entete = ""
        if self.etat_dev:
            try:
                entete = self.etat_dev()
            except Exception as e:
                entete = f"(état indisponible : {e})"
        else:
            entete = "(personnage pas encore créé)"
        return entete + "\n\n════════ TEXTE DE LA PARTIE ════════\n" + "\n".join(self._transcript)

    def copier_session(self):
        """Presse-papiers + fichier session_dev.txt. Appelable depuis n'importe quel thread."""
        def _faire():
            texte = self.contenu_session()
            try:
                self.root.clipboard_clear()
                self.root.clipboard_append(texte)
                self.root.update()
                copie = True
            except Exception:
                copie = False
            fichier = ""
            try:
                from utils import chemin_donnees_utilisateur
                chemin = chemin_donnees_utilisateur("session_dev.txt")
                with open(chemin, "w", encoding="utf-8") as f:
                    f.write(texte)
                fichier = chemin
            except Exception:
                pass
            msg = f"[DEV] Partie copiée ({len(self._transcript)} lignes)"
            msg += " dans le presse-papiers" if copie else " (presse-papiers indisponible)"
            if fichier:
                msg += f" et dans {fichier}"
            self._ecrire_sync(msg + " — colle-la dans la conversation.", "vert")
        if threading.current_thread() is threading.main_thread():
            _faire()
        else:
            self.root.after(0, _faire)

    # ── Mini-carte (colonne de droite) ───────────────────────────────────

    def _ouvrir_grande_carte(self):
        if getattr(self, "_donnees_mini", None):
            self._donnees_carte = self._donnees_mini
            self._afficher_fenetre_carte()

    def _dessiner_mini(self):
        cv = getattr(self, "_mini", None)
        d = getattr(self, "_donnees_mini", None)
        if cv is None:
            return
        try:
            cv.delete("all")
            L = max(cv.winfo_width(), 100); H = max(cv.winfo_height(), 100)
            cv.create_text(L / 2, 14, text="CARTE  ·  clic ou M = agrandir", fill=C["or_dim"], font=(POLICE, 8))
            if not d:
                cv.create_text(L / 2, H / 2, text="(la carte apparaît\nau début de la partie)",
                               fill=C["or_dim"], font=(POLICE, 9), justify="center")
                return
            noeuds = d["noeuds"]
            xs = [n["x"] for n in noeuds]; ys = [n["y"] for n in noeuds]
            nx = max(xs) - min(xs) + 1; ny = max(ys) - min(ys) + 1
            marge_h, marge_b = 28, 24
            cw = (L - 12) / nx; ch = (H - marge_h - marge_b) / ny
            bw = cw * 0.88; bh = min(ch * 0.7, 30)
            def centre(n):
                return (6 + (n["x"] - min(xs) + 0.5) * cw, marge_h + (n["y"] - min(ys) + 0.5) * ch)
            par_cle = {n["cle"]: n for n in noeuds}
            connu = lambda n: n["etat"] in ("actuelle", "visitee")
            for a, b in d["liens"]:
                na, nb = par_cle[a], par_cle[b]
                if connu(na) or connu(nb):               # pas de route révélée vers l'inconnu lointain
                    (x1, y1), (x2, y2) = centre(na), centre(nb)
                    cv.create_line(x1, y1, x2, y2, fill=C["vert_dim"], width=1)
            couleurs = {"actuelle": (C["or"], "#2A2410", C["or"]), "visitee": (C["vert"], "#0D1A0D", C["blanc"])}
            for n in noeuds:
                x, y = centre(n)
                if connu(n):
                    bord, fond, txt = couleurs[n["etat"]]
                    cv.create_rectangle(x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2,
                                        outline=bord, fill=fond, width=2 if n["etat"] == "actuelle" else 1)
                    cv.create_text(x, y, text=n.get("court", n["nom"]), fill=txt, width=bw - 2,
                                   font=(POLICE, 7, "bold" if n["etat"] == "actuelle" else "normal"))
                else:                                     # zone inconnue : simple point (grisé si verrouillé)
                    col = "#3A2222" if n["etat"] == "acte" else "#555555"
                    cv.create_oval(x - 3, y - 3, x + 3, y + 3, outline=col, fill=col)
            cv.create_text(L / 2, H - 12, text=f"Acte {d['acte']}  ·  ★ = vous", fill=C["or_dim"], font=(POLICE, 8))
        except Exception:
            pass

    def _dessiner_besoins(self):
        cv = getattr(self, "_besoins", None)
        if cv is None:
            return
        try:
            cv.delete("all")
            L = max(cv.winfo_width(), 120)
            for i, (nom, v) in enumerate(zip(("Fatigue", "Faim", "Soif"), self._besoins_val)):
                y = 8 + i * 17
                col = "#C0392B" if v >= 75 else ("#D4AC0D" if v >= 50 else "#2E9E4F")
                cv.create_text(10, y, anchor="w", text=nom, fill=C["or"], font=(POLICE, 8, "bold"))
                x0, x1 = 70, L - 12
                cv.create_rectangle(x0, y - 5, x1, y + 5, outline="#444444", fill="#1A1A1A")
                cv.create_rectangle(x0, y - 5, x0 + (x1 - x0) * min(100, v) / 100.0, y + 5, outline=col, fill=col)
        except Exception:
            pass

    def maj_charge(self, poids, maxi):
        """Appelée par l'inventaire à chaque changement de poids."""
        self._charge_val = (poids, maxi)
        try:
            self.root.after(0, self._dessiner_charge)
        except Exception:
            pass

    def _dessiner_charge(self):
        cv = getattr(self, "_charge", None)
        if cv is None:
            return
        try:
            cv.delete("all")
            poids, maxi = self._charge_val
            maxi = max(1, int(maxi))
            L = max(cv.winfo_width(), 120)
            ratio = poids / maxi
            couleur = "#C0392B" if ratio > 0.8 else ("#D4AC0D" if ratio > 0.5 else "#2E9E4F")
            cv.create_text(10, 12, anchor="w", text=f"Charge : {poids}/{maxi}", fill=C["or"], font=(POLICE, 9, "bold"))
            marge = 10
            larg = (L - 2 * marge) / maxi
            for i in range(maxi):
                x0 = marge + i * larg + 1
                x1 = marge + (i + 1) * larg - 2
                plein = i < poids
                cv.create_rectangle(x0, 24, x1, 38, outline=couleur if plein else C["or_dim"],
                                    fill=couleur if plein else C["fond_barre"], width=1)
        except Exception:
            pass

    def mettre_a_jour_joueur(self, personnage, inventaire=None, monde=None):
        """Rafraîchit la barre joueur. Appelable depuis le thread de jeu."""
        if self._ferme or not personnage or not hasattr(self, "_lbl"):
            return
        arme = None
        if inventaire is not None:
            arme = getattr(inventaire, "arme_equipee", None) or "—"
        zone_nom = personnage.zone_actuelle
        try:
            from journal import nom_zone_affichable
            zone_nom = nom_zone_affichable(personnage.zone_actuelle)
        except Exception:
            pass

        if inventaire is not None:
            self._charge_val = (getattr(inventaire, "poids_actuel", 0), getattr(inventaire, "poids_max", 10))
        try:
            seuils = personnage.XP_PAR_NIVEAU
            haut = seuils.get(personnage.niveau)
            bas = seuils.get(personnage.niveau - 1, 0)
            if haut:
                frac = max(0.0, min(1.0, (personnage.xp - bas) / max(1, haut - bas)))
                pleins = int(round(frac * 8))
                texte_xp = f"XP {personnage.xp}/{haut} " + "▮" * pleins + "▯" * (8 - pleins) + "  "
            else:
                texte_xp = f"XP {personnage.xp} (niveau max)  "
        except Exception:
            texte_xp = ""

        self._besoins_val = (getattr(personnage, "fatigue", 0), getattr(personnage, "faim", 0), getattr(personnage, "soif", 0))

        def _maj():
            self._lbl["xp"].config(text=texte_xp)
            self._dessiner_charge()
            self._dessiner_besoins()
            sep = "  "
            self._lbl["nom"].config(text=f"{personnage.nom}{sep}{personnage.classe} {personnage.race} Niv.{personnage.niveau}{sep}")
            self._lbl["pv_ic"].config(text="💖")
            self._lbl["pv"].config(text=f"{personnage.pv}/{personnage.pv_max}{sep}")
            self._lbl["arme_ic"].config(text="🗡")
            if arme is not None:
                self._lbl["arme"].config(text=f"{arme}{sep}")
            try:
                from temps import texte_bandeau, jours_restants
                self._bandeau_jours.config(text=texte_bandeau(personnage))
                if not getattr(personnage, "compte_actif", False):
                    self._bandeau_jours.config(bg="#2A1A05", fg="#FFD27A")
                elif jours_restants(personnage) <= 2:
                    self._bandeau_jours.config(bg="#4A0F0F", fg="#FFB0B0")
                elif __import__("temps").est_nuit(personnage):
                    self._bandeau_jours.config(bg="#10182E", fg="#B8C8FF")
                else:
                    self._bandeau_jours.config(bg="#2A1A05", fg="#FFD27A")
            except Exception:
                pass
            self._lbl["or_ic"].config(text="◉")
            self._lbl["or"].config(text=f"{personnage.or_pieces} or{sep}")
            self._lbl["zone"].config(text="")
        try:
            self.root.after(0, _maj)
        except Exception:
            pass

    # ── Carte du Cayor (fenêtre séparée, mise à jour automatique) ───────────

    def ouvrir_carte(self, donnees):
        self._donnees_carte = donnees
        try:
            self.root.after(0, self._afficher_fenetre_carte)
        except Exception:
            pass

    def rafraichir_carte(self, monde, personnage):
        """Appelée après chaque commande / déplacement : mini-carte toujours, grande carte si ouverte."""
        try:
            from carte import donnees_carte
            d = donnees_carte(monde, personnage)
            self._donnees_mini = d
            self.root.after(0, self._dessiner_mini)
            if getattr(self, "_fenetre_carte", None) is not None:
                self._donnees_carte = d
                self.root.after(0, self._dessiner_carte)
        except Exception:
            pass

    def _afficher_fenetre_carte(self):
        fen = getattr(self, "_fenetre_carte", None)
        try:
            if fen is not None and fen.winfo_exists():
                fen.deiconify(); fen.lift()
                self._dessiner_carte()
                return
        except Exception:
            pass
        fen = tk.Toplevel(self.root)
        fen.title("DAMEL — Carte du Cayor")
        fen.configure(bg=C["fond"])
        fen.geometry("820x760")
        fen.protocol("WM_DELETE_WINDOW", self._fermer_carte)
        self._fenetre_carte = fen
        self._canvas_carte = tk.Canvas(fen, bg=C["fond"], highlightthickness=0)
        self._canvas_carte.pack(fill=tk.BOTH, expand=True)
        self._canvas_carte.bind("<Configure>", lambda e: self._dessiner_carte())
        self._dessiner_carte()
        self.saisie.focus_set()

    def _fermer_carte(self):
        fen = getattr(self, "_fenetre_carte", None)
        self._fenetre_carte = None
        if fen is not None:
            try:
                fen.destroy()
            except Exception:
                pass

    def _dessiner_carte(self):
        cv = getattr(self, "_canvas_carte", None)
        d = getattr(self, "_donnees_carte", None)
        if cv is None or d is None or getattr(self, "_fenetre_carte", None) is None:
            return
        try:
            cv.delete("all")
            noeuds = d["noeuds"]
            xs = [n["x"] for n in noeuds]; ys = [n["y"] for n in noeuds]
            nx = max(xs) - min(xs) + 1; ny = max(ys) - min(ys) + 1
            L = max(cv.winfo_width(), 400); H = max(cv.winfo_height(), 400)
            marge_h, marge_b = 46, 52
            cw = (L - 20) / nx; ch = (H - marge_h - marge_b) / ny
            bw = min(cw * 0.82, 170); bh = min(ch * 0.62, 64)
            def centre(n):
                return (10 + (n["x"] - min(xs) + 0.5) * cw, marge_h + (n["y"] - min(ys) + 0.5) * ch)
            par_cle = {n["cle"]: n for n in noeuds}
            cv.create_text(L / 2, 20, text=f"CARTE DU CAYOR — Acte {d['acte']}",
                           fill=C["or"], font=(POLICE, 13, "bold"))
            for a, b in d["liens"]:
                (x1, y1), (x2, y2) = centre(par_cle[a]), centre(par_cle[b])
                cv.create_line(x1, y1, x2, y2, fill=C["vert_dim"], width=2)
            couleurs = {
                "actuelle": (C["or"], "#2A2410", C["or"]),
                "visitee":  (C["vert"], "#0D1A0D", C["blanc"]),
                "inconnue": ("#555555", "#111111", "#888888"),
                "acte":     ("#552222", "#150A0A", "#775555"),
            }
            for n in noeuds:
                x, y = centre(n)
                bord, fond, txt = couleurs[n["etat"]]
                cv.create_rectangle(x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2,
                                    outline=bord, fill=fond, width=3 if n["etat"] == "actuelle" else 2)
                nom = n["nom"].replace("Palais Royal de Mbacké", "Palais Royal")
                cv.create_text(x, y - 8, text=nom, fill=txt, width=bw - 8,
                               font=(POLICE, 9, "bold"), justify="center")
                sous = {"actuelle": "★ Vous êtes ici", "visitee": "✓ visité",
                        "inconnue": "non exploré", "acte": f"🔒 Acte {n['acte']}"}[n["etat"]]
                if n["cle_requise"]:
                    sous += "  🗝"
                cv.create_text(x, y + bh / 2 - 12, text=sous, fill=bord, font=(POLICE, 8))
            cv.create_text(L / 2, H - 28,
                           text="★ position   ✓ visité   🔒 pas encore accessible   🗝 clé de fer requise",
                           fill=C["or_dim"], font=(POLICE, 9))
            cv.create_text(L / 2, H - 10, text="Nord en haut · Est à droite", fill=C["or_dim"], font=(POLICE, 8))
        except Exception:
            pass

    # ── Cycle de vie ──────────────────────────────────────────────────────────

    def lancer(self, fonction_jeu):
        # La boucle Tk démarre d'abord ; le titre s'anime ; ensuite seulement le thread de jeu.
        def _demarrer():
            self._animer_titre(lambda: threading.Thread(target=fonction_jeu, daemon=True).start())
        self.root.after(300, _demarrer)
        self.root.mainloop()

    def _fermer_carte(self):
        fen = getattr(self, "_fenetre_carte", None)
        self._fenetre_carte = None
        if fen is not None:
            try:
                fen.destroy()
            except Exception:
                pass

    def _dessiner_carte(self):
        cv = getattr(self, "_canvas_carte", None)
        d = getattr(self, "_donnees_carte", None)
        if cv is None or d is None or getattr(self, "_fenetre_carte", None) is None:
            return
        try:
            cv.delete("all")
            noeuds = d["noeuds"]
            xs = [n["x"] for n in noeuds]; ys = [n["y"] for n in noeuds]
            nx = max(xs) - min(xs) + 1; ny = max(ys) - min(ys) + 1
            L = max(cv.winfo_width(), 400); H = max(cv.winfo_height(), 400)
            marge_h, marge_b = 46, 52
            cw = (L - 20) / nx; ch = (H - marge_h - marge_b) / ny
            bw = min(cw * 0.82, 170); bh = min(ch * 0.62, 64)
            def centre(n):
                return (10 + (n["x"] - min(xs) + 0.5) * cw, marge_h + (n["y"] - min(ys) + 0.5) * ch)
            par_cle = {n["cle"]: n for n in noeuds}
            cv.create_text(L / 2, 20, text=f"CARTE DU CAYOR — Acte {d['acte']}",
                           fill=C["or"], font=(POLICE, 13, "bold"))
            for a, b in d["liens"]:
                (x1, y1), (x2, y2) = centre(par_cle[a]), centre(par_cle[b])
                cv.create_line(x1, y1, x2, y2, fill=C["vert_dim"], width=2)
            couleurs = {
                "actuelle": (C["or"], "#2A2410", C["or"]),
                "visitee":  (C["vert"], "#0D1A0D", C["blanc"]),
                "inconnue": ("#555555", "#111111", "#888888"),
                "acte":     ("#552222", "#150A0A", "#775555"),
            }
            for n in noeuds:
                x, y = centre(n)
                bord, fond, txt = couleurs[n["etat"]]
                cv.create_rectangle(x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2,
                                    outline=bord, fill=fond, width=3 if n["etat"] == "actuelle" else 2)
                nom = n["nom"].replace("Palais Royal de Mbacké", "Palais Royal")
                cv.create_text(x, y - 8, text=nom, fill=txt, width=bw - 8,
                               font=(POLICE, 9, "bold"), justify="center")
                sous = {"actuelle": "★ Vous êtes ici", "visitee": "✓ visité",
                        "inconnue": "non exploré", "acte": f"🔒 Acte {n['acte']}"}[n["etat"]]
                if n["cle_requise"]:
                    sous += "  🗝"
                cv.create_text(x, y + bh / 2 - 12, text=sous, fill=bord, font=(POLICE, 8))
            cv.create_text(L / 2, H - 28,
                           text="★ position   ✓ visité   🔒 pas encore accessible   🗝 clé de fer requise",
                           fill=C["or_dim"], font=(POLICE, 9))
            cv.create_text(L / 2, H - 10, text="Nord en haut · Est à droite", fill=C["or_dim"], font=(POLICE, 8))
        except Exception:
            pass

    # ── Cycle de vie ──────────────────────────────────────────────────────────

    def lancer(self, fonction_jeu):
        # Démarre le thread de jeu 400ms après Tkinter — laisse le temps
        # à la boucle principale d'être prête avant tout appel à root.after()
        self.root.after(400, lambda: threading.Thread(
            target=fonction_jeu, daemon=True).start())
        self.root.mainloop()

    def _fermer(self):
        # Débloquer le thread de jeu s'il attend une saisie, puis fermer
        self._ferme = True
        self._attend = False
        self._file.put("quitter")
        self.root.after(150, self.root.destroy)
