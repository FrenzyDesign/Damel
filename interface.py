"""
interface.py — Interface graphique DAMEL, style Silverbrook
"""

import tkinter as tk
import math
import random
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
        # carte minimale, thème selon l'heure, bandeau
        self._pal = None                     # palette courante (theme.palette) ; None = couleurs de départ
        self._heure = 9.0
        self._minute_theme = None
        self._horloge_txt = ""
        self._anim = None                    # glissement du curseur : {"de":(x,y), "vers":(x,y), "t0":s, "dur":s}
        self._pos_prec = None
        self._decouverte = {}                # cle -> instant de découverte (apparition en fondu)
        self._vus = set()
        self._boucle_active = False
        self._clignote = False
        self._etoiles = None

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
        # Panneau « Tes besoins » (fatigue, faim, soif, charge), en bas à droite
        self._charge = None
        self._charge_val = (0, 10)
        self._panneau = panneau
        self._besoins = tk.Canvas(panneau, bg=C["fond_barre"], bd=0, highlightthickness=0, height=124)
        self._besoins.pack(side=tk.BOTTOM, fill=tk.X)
        self._besoins.bind("<Configure>", lambda e: self._dessiner_besoins())
        self._besoins_val = (0, 0, 0)
        self._mini = tk.Canvas(panneau, bg=C["fond_barre"], bd=0, highlightthickness=0, cursor="hand2")
        self._mini.pack(fill=tk.BOTH, expand=True)
        self._mini.bind("<Configure>", lambda e: self._dessiner_mini())
        self.root.after(200, self._boucle_carte)
        self.root.bind("<Configure>", self._ajuster_panneau, add="+")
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
            ("violet",      "#B58CF0",    ""),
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
                    "blanc": "blanc", "dim": "dim", "violet": "violet", None: "or"}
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

    def obtenir_commande(self, prompt="> ", purger=True):
        while purger and not self._file.empty():     # touches validées pendant l'animation : jetées
            try:
                self._file.get_nowait()
            except Exception:
                break
        if purger:
            try:
                self.root.after(0, lambda: self.saisie.delete(0, tk.END))
            except Exception:
                pass
        self._skip = False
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

    # Icône de chaque zone (police symboles)
    ICONES = {"palais_royal": "♛", "appartements_damel": "●", "prison_royale": "⛓", "quartier_nobles": "♜",
              "place_marche": "✦", "auberge": "⌂", "mosquee": "☪", "route_thies": "≈", "foret_thies": "♣",
              "hautes_terres": "▲", "bords_fleuve": "≋", "quartier_forgerons": "⚒", "port_dakar": "⚓",
              "village_lebou": "⌂", "falaises_dakar": "▲", "sanctuaire_sokhna": "☠"}
    PAS_CARTE = 70.0                  # distance entre deux zones (unités du monde)
    LARGEUR_VUE = 264.0               # largeur du monde visible : zoom FIXE de la carte minimale
    DUREE_GLISSE = 1.8                # secondes : calé sur le bruit de pas

    def _couleurs(self):
        if self._pal is None:
            from theme import palette
            return palette(self._heure)
        return self._pal

    def _ajuster_panneau(self, event=None):
        """Colonne de droite : ~28 % de la largeur ; carte en haut (60 %), besoins en bas (40 %), les deux à l'échelle."""
        if event is not None and event.widget is not self.root:
            return
        try:
            L = self.root.winfo_width(); H = self.root.winfo_height()
            larg = int(max(270, min(640, L * 0.28)))
            haut = max(124, int((H - 190) * 0.40))
            if abs(larg - int(self._panneau.cget("width"))) > 2:
                self._panneau.configure(width=larg)
            if abs(haut - int(self._besoins.cget("height"))) > 2:
                self._besoins.configure(height=haut)
        except Exception:
            pass

    def _boucle_carte(self):
        """Une seule boucle : anneau qui pulse, glissement du curseur, étoiles. Rythme lent au repos."""
        if self._ferme:
            return
        try:
            self._dessiner_mini()
        except Exception:
            pass
        actif = self._anim is not None
        try:
            self.root.after(33 if actif else 110, self._boucle_carte)
        except Exception:
            pass

    def _champ_etoiles(self):
        if self._etoiles is None:
            rnd = random.Random(20260101)
            self._etoiles = [(-140 + rnd.random() * 500, -140 + rnd.random() * 860, 0.4 + rnd.random() * 0.6,
                              0.25 + rnd.random() * 0.55, rnd.random() < 0.18, 2.5 + rnd.random() * 3.5,
                              rnd.random() * 6.28) for _ in range(520)]
        return self._etoiles

    def _dessiner_mini(self):
        cv = getattr(self, "_mini", None)
        d = getattr(self, "_donnees_mini", None)
        if cv is None:
            return
        from theme import melange, facteur_nuit
        pal = self._couleurs()
        now = time.time()
        try:
            cv.configure(bg=pal["map"])
            cv.delete("all")
            L = max(cv.winfo_width(), 100); H = max(cv.winfo_height(), 100)
            ech = max(0.5, min(L / self.LARGEUR_VUE, H / 200.0))     # la carte remplit sa zone, sans déborder
            fk = lambda base: max(base, int(round(base * ech * 1.0)))
            if not d:
                cv.create_text(L / 2, H / 2, text="(la carte apparaît\nau début de la partie)",
                               fill=pal["dim"], font=(POLICE, fk(9)), justify="center")
                return
            noeuds = {n["cle"]: n for n in d["noeuds"]}
            actuelle = next((n for n in d["noeuds"] if n["etat"] == "actuelle"), None)
            if actuelle is None:
                return
            S = self.PAS_CARTE
            monde = lambda n: (n["x"] * S, n["y"] * S)
            # curseur (glissement) et caméra
            cx, cy = monde(actuelle)
            prev = None
            if self._anim:
                u = min(1.0, (now - self._anim["t0"]) / self._anim["dur"])
                e = 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
                ax, ay = self._anim["de"]; bx, by = self._anim["vers"]
                cx, cy = ax + (bx - ax) * e, ay + (by - ay) * e
                prev = self._anim["de"]
                if u >= 1.0:
                    self._anim = None
            else:
                u = 1.0
            ecran = lambda wx, wy: ((wx - cx) * ech + L / 2, (wy - cy) * ech + H / 2)
            # ciel de nuit : étoiles fixes dans le monde + lune
            nf = facteur_nuit(self._heure)
            if nf > 0.02:
                for (sx, sy, r, base, scint, per, ph) in self._champ_etoiles():
                    x, y = ecran(sx, sy)
                    if -2 <= x <= L + 2 and -2 <= y <= H + 2:
                        op = base * (0.55 + 0.45 * math.sin(now / per * 6.28 + ph)) if scint else base
                        col = melange(pal["map"], "#e4ecff", op * nf)
                        rr = r * ech
                        cv.create_oval(x - rr, y - rr, x + rr, y + rr, fill=col, outline="")
                lx, ly = L * 0.88, H * 0.12
                cv.create_oval(lx - 4 * ech, ly - 4 * ech, lx + 4 * ech, ly + 4 * ech, fill=melange(pal["map"], "#aab4cc", nf), outline="")
            # zones montrées : la zone actuelle, ses voisines, et celle d'où l'on vient pendant le glissement
            liens = d["liens"]
            def voisines(k):
                return [b if a == k else a for a, b in liens if k in (a, b)]
            montre = {actuelle["cle"], *voisines(actuelle["cle"])}
            if self._anim and self._pos_prec in noeuds:
                montre |= {self._pos_prec, *voisines(self._pos_prec)}
            # liens
            from temps import duree_trajet
            for a, b in liens:
                if a in montre and b in montre:
                    x1, y1 = ecran(*monde(noeuds[a])); x2, y2 = ecran(*monde(noeuds[b]))
                    connu = noeuds[a]["etat"] != "inconnue" and noeuds[b]["etat"] != "inconnue"
                    cv.create_line(x1, y1, x2, y2, fill=pal["ink"] if connu else pal["dim"], dash=(5, 4), width=1)
                    if connu and (actuelle["cle"] in (a, b) or (self._anim and self._pos_prec in (a, b))):
                        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                        vert = abs(x1 - x2) < 1
                        txt = f"{duree_trajet(a, b)} min"
                        cv.create_text(mx + (6 if vert else 0) * ech, my + (3 if vert else -8) * ech, text=txt,
                                       anchor="w" if vert else "center", fill=pal["acc"], font=(POLICE, fk(7)))
            # trace rouge derrière le curseur pendant le glissement
            if self._anim and prev:
                x1, y1 = ecran(*prev); x2, y2 = ecran(cx, cy)
                cv.create_line(x1, y1, x2, y2, fill="#d03030", width=max(2, int(2 * ech)))
            # zones
            for k in montre:
                n = noeuds[k]
                x, y = ecran(*monde(n))
                if n["etat"] == "inconnue":
                    cv.create_text(x, y, text="?", fill=pal["dim"], font=(POLICE, fk(13), "bold"))
                    continue
                t0 = self._decouverte.get(k)
                alpha = 1.0 if t0 is None else max(0.0, min(1.0, (now - t0) / 0.6))
                col = melange(pal["map"], pal["acc"], alpha)
                cv.create_text(x, y - 1, text=self.ICONES.get(k, "◆"), fill=col, font=("Segoe UI Symbol", fk(15)))
                cv.create_text(x, y + 17 * ech, text=n.get("court", n["nom"]), fill=col, font=(POLICE, fk(7)))
            # curseur : anneau rouge qui pulse, centré sur l'icône + flèches de sortie
            px, py = ecran(cx, cy)
            r = (15 + 2.5 * (0.5 + 0.5 * math.sin(now * 3.5))) * ech
            cv.create_oval(px - r, py - r, px + r, py + r, outline="#d03030", width=max(2, int(2 * ech)))
            if not self._anim:
                for k in voisines(actuelle["cle"]):
                    dx, dy = noeuds[k]["x"] - actuelle["x"], noeuds[k]["y"] - actuelle["y"]
                    ax, ay = px + dx * 24 * ech, py + dy * 24 * ech
                    a4, a6 = 4 * ech, 6 * ech
                    if dx:
                        pts = [ax, ay - a4, ax, ay + a4, ax + a6 * dx, ay]
                    else:
                        pts = [ax - a4, ay, ax + a4, ay, ax, ay + a6 * dy]
                    cv.create_polygon(*pts, fill="#d03030", outline="")
            cv.create_text(L / 2, H - 8, text="clic ou M : carte complète", fill=pal["dim"], font=(POLICE, fk(7)))
        except Exception:
            pass

    def _noter_deplacement(self, d):
        """(thread Tk) Détecte un changement de zone : lance le glissement et les apparitions en fondu."""
        actuelle = next((n for n in d["noeuds"] if n["etat"] == "actuelle"), None)
        if actuelle is None:
            return
        S = self.PAS_CARTE
        par = {n["cle"]: n for n in d["noeuds"]}
        for n in d["noeuds"]:
            if n["etat"] != "inconnue" and n["cle"] not in self._vus:
                self._vus.add(n["cle"])
                if self._pos_prec is not None:
                    self._decouverte[n["cle"]] = time.time() + self.DUREE_GLISSE * 0.8
        if self._pos_prec and self._pos_prec != actuelle["cle"] and self._pos_prec in par:
            a = par[self._pos_prec]
            if abs(a["x"] - actuelle["x"]) + abs(a["y"] - actuelle["y"]) == 1:          # zones voisines
                self._anim = {"de": (a["x"] * S, a["y"] * S), "vers": (actuelle["x"] * S, actuelle["y"] * S),
                              "t0": time.time(), "dur": self.DUREE_GLISSE}
        if self._pos_prec != actuelle["cle"]:
            self._pos_prec = actuelle["cle"]

    def _dessiner_besoins(self):
        cv = getattr(self, "_besoins", None)
        if cv is None:
            return
        try:
            pal = self._couleurs()
            cv.configure(bg=pal["panel"])
            cv.delete("all")
            L = max(cv.winfo_width(), 120); H = max(cv.winfo_height(), 100)
            k = max(1.0, min(L / 270.0, H / 124.0))            # tout grandit avec la zone
            fp = lambda base: max(base, int(round(base * k)))
            cv.create_text(10 * k, 12 * k, anchor="w", text="TES BESOINS", fill=pal["acc"], font=(POLICE, fp(8), "bold"))
            poids, maxi = self._charge_val
            maxi = max(1, int(maxi))
            lignes = [(n, v, f"{int(v)}/100", v) for n, v in zip(("Fatigue", "Faim", "Soif"), self._besoins_val)]
            lignes.append(("Charge", poids / maxi * 100, f"{poids}/{maxi}", poids / maxi * 100))
            haut_titre = 26 * k
            pas = (H - haut_titre - 6) / len(lignes)
            ep = max(5, min(pas * 0.28, 11 * k))
            for i, (nom, v, txt, niveau) in enumerate(lignes):
                y = haut_titre + pas * (i + 0.5)
                col = "#C0392B" if niveau >= 75 else ("#D4AC0D" if niveau >= 50 else "#2E9E4F")
                cv.create_text(10 * k, y, anchor="w", text=nom, fill=pal["fg"], font=(POLICE, fp(8)))
                x0, x1 = 66 * k, L - 50 * k
                cv.create_rectangle(x0, y - ep, x1, y + ep, outline="#2a2a2a", fill="#000000")
                cv.create_rectangle(x0, y - ep, x0 + (x1 - x0) * min(100, v) / 100.0, y + ep, outline=col, fill=col)
                cv.create_text(L - 8 * k, y, anchor="e", text=txt, fill=pal["dim"], font=(POLICE, fp(8)))
        except Exception:
            pass

    def maj_charge(self, poids, maxi):
        """Appelée par l'inventaire à chaque changement de poids."""
        self._charge_val = (poids, maxi)
        try:
            self.root.after(0, self._dessiner_besoins)
        except Exception:
            pass

    def _dessiner_charge(self):
        self._dessiner_besoins()

    # ── Thème selon l'heure ─────────────────────────────────────────────────

    def _appliquer_theme(self, heure):
        """(thread Tk) Recolore l'interface : vert sombre le jour, noir la nuit, transitions douces."""
        from theme import palette, melange
        self._heure = heure
        pal = palette(heure)
        self._pal = pal
        bases = {C["fond"]: pal["bg"], C["fond_saisie"]: melange(pal["bg"], "#000000", 0.45),
                 C["fond_barre"]: pal["panel"], C["barre_fond"]: melange(pal["panel"], "#000000", 0.3)}
        def _parcours(w):
            for opt in ("bg", "troughcolor"):
                try:
                    cur = str(w.cget(opt))
                except Exception:
                    continue
                if opt == "bg" and w is getattr(self, "_mini", None):
                    continue
                for base, neuf in bases.items():
                    if cur.lower() == base.lower() or getattr(w, "_theme_base_" + opt, None) == base:
                        setattr(w, "_theme_base_" + opt, base)
                        try:
                            w.configure(**{opt: neuf})
                        except Exception:
                            pass
                        break
            for e in w.winfo_children():
                _parcours(e)
        self.root.configure(bg=pal["bg"])
        _parcours(self.root)
        try:
            self.zone.configure(bg=pal["bg"])
        except Exception:
            pass
        self._dessiner_besoins()

    def _couleur_bandeau(self, personnage):
        pal = self._couleurs()
        try:
            from theme import melange
            from temps import jours_restants
            if getattr(personnage, "compte_actif", False) and jours_restants(personnage) <= 2:
                return "#4A0F0F", "#FFB0B0"
            return melange(pal["panel"], "#000000", 0.25), pal["acc"]
        except Exception:
            return "#2A1A05", "#FFD27A"

    def clignoter_bandeau(self, personnage, duree=3.0):
        """Le bandeau clignote (rouge) sur « Vous avez sept jours. »"""
        def _go():
            fin = time.time() + duree
            self._clignote = True
            def _pas(on=True):
                if self._ferme:
                    return
                if time.time() >= fin:
                    self._clignote = False
                    bg, fg = self._couleur_bandeau(personnage)
                    self._bandeau_jours.config(bg=bg, fg=fg)
                    return
                if on:
                    self._bandeau_jours.config(bg="#8A1C1C", fg="#FFFFFF")
                else:
                    bg, fg = self._couleur_bandeau(personnage)
                    self._bandeau_jours.config(bg=bg, fg=fg)
                self.root.after(280, lambda: _pas(not on))
            _pas(True)
        try:
            self.root.after(250, _go)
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
                import temps as _t
                self._bandeau_jours.config(text=_t.texte_bandeau(personnage))
                if not self._clignote:
                    bg, fg = self._couleur_bandeau(personnage)
                    self._bandeau_jours.config(bg=bg, fg=fg)
                self._horloge_txt = f"J{_t.jour_de(personnage)} · {_t.texte_heure(personnage)}"
                h = (_t.minutes_de(personnage) % 1440) / 60.0
                mn = int(h * 60)
                if mn != self._minute_theme:
                    self._minute_theme = mn
                    self._appliquer_theme(h)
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
            self.root.after(0, lambda: self._noter_deplacement(d))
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
