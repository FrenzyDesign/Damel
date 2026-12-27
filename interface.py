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
        self.root.geometry("1240x760")
        self.root.minsize(1100, 660)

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

    # Couleurs fixes du « livre » (cuir, or, boutons)
    CUIR = "#2B1D0D"
    BTN_FOND, BTN_TEXTE, BTN_BORD = "#183222", "#E8DCB5", "#6B5820"
    OFF_FOND, OFF_TEXTE, OFF_BORD = "#0B1A10", "#4A5A4F", "#26382C"
    COULEUR_RELATION = {"Allié": "#2ECC71", "Confiant": "#7BD88F", "Neutre": "#9AA79F",
                        "Méfiant": "#D4AC0D", "Inconnu": "#6B7A70"}
    ORDRE_RELATION = {"Allié": 4, "Confiant": 3, "Neutre": 2, "Méfiant": 1, "Inconnu": 0}
    QUETES_PRINCIPALES = ("enquete_meurtre", "choisir_faction", "trouver_document", "trouver_gris_gris",
                          "acte3_ceddo", "acte3_marabout", "acte3_samba", "acte3_reconciliation", "nourrir_ibou")

    def _construire(self):
        self._cache = tk.Frame(self.root)            # widgets de compatibilité, jamais affichés
        self.label_barre = tk.Label(self._cache, text=BARRE_CMD)
        self.explo = False                           # True quand le jeu attend une commande d'exploration (le dock est actif)
        self._sorties = set()
        self._pnj_presents = None
        self._cache_txt = {}
        self._pv_val = (0, 1)
        self._xp_val = (0.0, "XP")
        self._monde_ref = None

        # ── Haut : titre, compte à rebours au centre, arme et or à droite
        barre = tk.Frame(self.root, bg=C["barre_fond"], height=44)
        barre.pack(fill=tk.X, side=tk.TOP)
        barre.pack_propagate(False)
        tk.Label(barre, text="✦ D A M E L ✦", bg=C["barre_fond"], fg=C["barre_or"],
                 font=(POLICE, 13, "bold")).pack(side=tk.LEFT, padx=(14, 6))

        # Outil de développement : copie tout le texte de la partie dans le presse-papiers
        try:
            from ui import MODE_DEV
        except Exception:
            MODE_DEV = False
        if MODE_DEV:
            tk.Button(barre, text="📋 Copier la partie", command=self.copier_session,
                      bg=C["fond_barre"], fg=C["or"], activebackground=C["or_dim"],
                      relief="flat", bd=0, font=(POLICE, 9), cursor="hand2").pack(side=tk.LEFT, padx=(8, 0))

        self._lbl = {}
        chips = tk.Frame(barre, bg=C["barre_fond"])
        chips.pack(side=tk.RIGHT, padx=(0, 12))
        for ic_cle, txt_cle, col in (("arme_ic", "arme", "#E8DCB5"), ("or_ic", "or", "#D4AC0D")):
            f = tk.Frame(chips, bg=C["barre_fond"], highlightthickness=1, highlightbackground=C["or_dim"])
            f.pack(side=tk.LEFT, padx=4)
            self._lbl[ic_cle] = tk.Label(f, text="", bg=C["barre_fond"], fg=col, font=("Segoe UI Emoji", 10))
            self._lbl[ic_cle].pack(side=tk.LEFT, padx=(8, 2))
            self._lbl[txt_cle] = tk.Label(f, text="", bg=C["barre_fond"], fg="#E8DCB5", font=(POLICE, 10))
            self._lbl[txt_cle].pack(side=tk.LEFT, padx=(0, 8), pady=3)

        # Bandeau du compte à rebours (jours avant le couronnement)
        self._bandeau_jours = tk.Label(barre, text="", bg="#2A1A05", fg="#FFD27A",
                                       font=(POLICE, 11, "bold"), pady=2)
        self._bandeau_jours.pack(side=tk.LEFT, expand=True, fill=tk.BOTH, padx=14, pady=6)

        # Séparateur or sous la barre titre
        tk.Frame(self.root, bg=C["or_dim"], height=1).pack(fill=tk.X, side=tk.TOP)

        # ── Bas (empilé de bas en haut) : dock de commandes, « parler à », saisie, frise du temps
        dock = tk.Frame(self.root, bg=C["fond_barre"])
        dock.pack(fill=tk.X, side=tk.BOTTOM)
        self._construire_dock(dock)

        ligne = tk.Frame(self.root, bg=C["fond_barre"])
        ligne.pack(fill=tk.X, side=tk.BOTTOM, padx=12, pady=(4, 0))
        tk.Label(ligne, text="PARLER À", bg=C["fond_barre"], fg=C["or_dim"],
                 font=(POLICE, 9, "bold")).pack(side=tk.LEFT, padx=(2, 8))
        self._chips = tk.Frame(ligne, bg=C["fond_barre"])
        self._chips.pack(side=tk.LEFT)
        self._lbl_objets = tk.Label(ligne, text="", bg=C["fond_barre"], fg=C["or_dim"], font=(POLICE, 9), anchor="e")
        self._lbl_objets.pack(side=tk.RIGHT)

        cadre_saisie = tk.Frame(self.root, bg=C["fond_saisie"], pady=6, highlightthickness=1,
                                highlightbackground=C["vert_dim"])
        cadre_saisie.pack(fill=tk.X, side=tk.BOTTOM, padx=12, pady=(6, 0))
        tk.Label(cadre_saisie, text=">", bg=C["fond_saisie"], fg=C["prompt"],
                 font=(POLICE, 13, "bold")).pack(side=tk.LEFT, padx=(8, 8))
        tk.Label(cadre_saisie, text="Entrée pour envoyer", bg=C["fond_saisie"], fg=C["or_dim"],
                 font=(POLICE, 9)).pack(side=tk.RIGHT, padx=10)
        self.saisie = tk.Entry(cadre_saisie, bg=C["fond_saisie"], fg=C["prompt"],
                               font=(POLICE, 12), insertbackground=C["curseur"],
                               bd=0, highlightthickness=0, relief="flat")
        self.saisie.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.saisie.bind("<Return>", self._soumettre)
        self.saisie.bind("<Up>",     self._hist_haut)
        self.saisie.bind("<Down>",   self._hist_bas)
        self.saisie.bind("<Key>",    self._touche)

        # frise du temps : les 7 jours, avancement et marqueur soleil / lune (sous le livre)
        self._chrono = tk.Canvas(self.root, height=9, bg="#1A1004", bd=0, highlightthickness=0)
        self._chrono.pack(fill=tk.X, side=tk.BOTTOM, padx=12, pady=(6, 0))
        self._chrono.bind("<Configure>", lambda e: self._dessiner_chrono())
        self._chrono_val = 0.0

        # ── Le livre : cuir, trois pages (joueur · récit · carte et quêtes)
        livre = tk.Frame(self.root, bg=self.CUIR)
        livre.pack(fill=tk.BOTH, expand=True, padx=12, pady=(8, 0))
        pages = tk.Frame(livre, bg=self.CUIR)
        pages.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        pg_g = tk.Frame(pages, bg=C["fond_barre"], width=260, highlightthickness=1, highlightbackground=C["or_dim"])
        pg_g.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 3))
        pg_g.pack_propagate(False)
        pg_g.grid_propagate(False)               # les éléments des pages sont en grille
        pg_d = tk.Frame(pages, bg=C["fond_barre"], width=340, highlightthickness=1, highlightbackground=C["or_dim"])
        pg_d.pack(side=tk.RIGHT, fill=tk.Y, padx=(3, 0))
        pg_d.pack_propagate(False)
        pg_d.grid_propagate(False)
        pg_c = tk.Frame(pages, bg=C["fond"], highlightthickness=1, highlightbackground=C["or_dim"])
        pg_c.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._pg_g, self._pg_d, self._panneau = pg_g, pg_d, pg_d
        self._charge = None
        self._charge_val = (0, 10)

        # signet rouge
        sig = tk.Canvas(livre, width=18, height=44, bg=self.CUIR, bd=0, highlightthickness=0)
        sig.create_polygon(0, 0, 18, 0, 18, 44, 9, 35, 0, 44, fill="#A82A2A", outline="")
        sig.place(x=8 + 260 - 10, y=0)               # sur la reliure, entre la page de gauche et le récit
        self._signet = sig

        # ── Page de gauche : profil, besoins, sac, relations
        pg_g.grid_columnconfigure(0, weight=1)
        prof = tk.Frame(pg_g, bg=C["fond_barre"])
        prof.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))
        self._lbl_nom = tk.Label(prof, text="", bg=C["fond_barre"], fg="#E8DCB5", font=(POLICE, 13, "bold"), anchor="center")
        self._lbl_nom.pack(fill=tk.X)
        self._lbl_classe = tk.Label(prof, text="", bg=C["fond_barre"], fg=C["or_dim"], font=(POLICE, 9), anchor="center")
        self._lbl_classe.pack(fill=tk.X, pady=(0, 6))
        self._barre_pv = tk.Canvas(prof, height=17, bg=C["fond_barre"], bd=0, highlightthickness=0)
        self._barre_pv.pack(fill=tk.X, pady=(0, 4))
        self._barre_xp = tk.Canvas(prof, height=15, bg=C["fond_barre"], bd=0, highlightthickness=0)
        self._barre_xp.pack(fill=tk.X)
        self._barre_pv.bind("<Configure>", lambda e: self._dessiner_barres())
        self._barre_xp.bind("<Configure>", lambda e: self._dessiner_barres())

        self._besoins = tk.Canvas(pg_g, height=196, bg=C["fond_barre"], bd=0, highlightthickness=0)
        self._besoins.grid(row=1, column=0, sticky="nsew", padx=6, pady=2)
        self._besoins.bind("<Configure>", lambda e: self._dessiner_besoins())
        self._besoins_val = (0, 0, 0)
        pg_g.grid_rowconfigure(1, weight=5)

        self._titre_section(pg_g, "SAC", 2)
        self._txt_sac = self._petit_texte(pg_g, 3, 3)
        self._titre_section(pg_g, "RELATIONS", 4)
        self._txt_rel = self._petit_texte(pg_g, 5, 3)
        pg_g.grid_rowconfigure(3, weight=2)
        pg_g.grid_rowconfigure(5, weight=2)

        # ── Page de droite : carte, quêtes
        pg_d.grid_columnconfigure(0, weight=1)
        self._mini = tk.Canvas(pg_d, height=210, bg=C["fond_barre"], bd=0, highlightthickness=0, cursor="hand2")
        self._mini.grid(row=0, column=0, sticky="nsew", padx=6, pady=(6, 2))
        self._mini.bind("<Configure>", lambda e: self._dessiner_mini())
        self._mini.bind("<Button-1>", lambda e: self._ouvrir_grande_carte())
        pg_d.grid_rowconfigure(0, weight=5)
        self._titre_section(pg_d, "QUÊTES", 1)
        self._txt_quetes = self._petit_texte(pg_d, 2, 5)
        pg_d.grid_rowconfigure(2, weight=3)
        self._donnees_mini = None
        self.root.after(200, self._boucle_carte)
        self.root.bind("<Configure>", self._ajuster_panneau, add="+")

        # ── Page du milieu : lieu et récit
        self._titre_lieu = tk.Label(pg_c, text="", bg=C["fond"], fg=C["or"], font=(POLICE, 12, "bold"), pady=6)
        self._titre_lieu.pack(fill=tk.X)
        tk.Frame(pg_c, bg=C["or_dim"], height=1).pack(fill=tk.X, padx=18)

        cadre_texte = tk.Frame(pg_c, bg=C["fond"])
        cadre_texte.pack(fill=tk.BOTH, expand=True)

        self.zone = tk.Text(
            cadre_texte, bg=C["fond"], fg=C["or"],
            font=(POLICE, 11), state="disabled", wrap=tk.WORD,
            bd=0, padx=18, pady=10, cursor="arrow",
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

        self.zone.bind("<Button-1>", lambda e: self.root.after(1, self.saisie.focus_set))
        self.saisie.focus_set()
        self._maj_dock()

    # ── Éléments du livre ───────────────────────────────────────────────────

    def _titre_section(self, parent, texte, ligne):
        f = tk.Frame(parent, bg=C["fond_barre"])
        f.grid(row=ligne, column=0, sticky="ew", padx=10, pady=(6, 0))
        tk.Frame(f, bg=C["or_dim"], height=1).pack(fill=tk.X)
        tk.Label(f, text=f"✦ {texte} ✦", bg=C["fond_barre"], fg=C["or"],
                 font=(POLICE, 9, "bold")).pack(pady=(3, 0))

    def _petit_texte(self, parent, ligne, hauteur):
        t = tk.Text(parent, bg=C["fond_barre"], fg=C["blanc"], font=(POLICE, 9), height=hauteur,
                    wrap=tk.WORD, bd=0, highlightthickness=0, relief="flat", cursor="arrow",
                    padx=4, pady=2, spacing1=2, state="disabled", selectbackground="#1A3A1A")
        t.grid(row=ligne, column=0, sticky="nsew", padx=10, pady=(0, 6))
        for tag, fg, style in (("titre", C["or"], "bold"), ("dim", "#8C8470", ""), ("blanc", C["blanc"], ""),
                               ("vert", C["vert"], ""), ("rouge", "#E0526A", ""), ("ambre", "#D4AC0D", ""),
                               ("gris", "#9AA79F", ""), ("fait", "#6B7A70", "")):
            t.tag_configure(tag, foreground=fg, font=(POLICE, 9, style) if style else (POLICE, 9))
        t.bind("<Button-1>", lambda e: (self.root.after(1, self.saisie.focus_set), "break")[1])
        return t

    def _remplir(self, widget, segments):
        """Réécrit un petit panneau de texte seulement si son contenu a changé (le défilement reste en place)."""
        if self._cache_txt.get(id(widget)) == segments:
            return
        self._cache_txt[id(widget)] = segments
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        for texte, tag in segments:
            widget.insert("end", texte, tag)
        widget.configure(state="disabled")

    def _construire_dock(self, dock):
        dk = tk.Frame(dock, bg=C["fond_barre"])
        dk.pack(fill=tk.X, padx=12, pady=7)
        tk.Label(dk, text="ALLER", bg=C["fond_barre"], fg=C["or_dim"], font=(POLICE, 9, "bold")).pack(side=tk.LEFT, padx=(2, 6))
        self._touches_dir = {}
        for lettre, direction in (("N", "nord"), ("O", "ouest"), ("E", "est"), ("S", "sud")):
            l = tk.Label(dk, text=lettre, width=3, font=(POLICE, 11, "bold"), bd=0, highlightthickness=1, pady=3)
            l.pack(side=tk.LEFT, padx=2)
            l.bind("<Button-1>", lambda e, c=lettre.lower(), d=direction: self._clic_dock(c, d))
            self._touches_dir[direction] = l
        tk.Frame(dk, bg=self.BTN_BORD, width=1).pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=2)
        self._boutons = []
        def bouton(parent, cote, glyphe, texte, touche, cmd):
            b = tk.Label(parent, text=f"{glyphe} {texte}  {touche}", font=(POLICE, 10), bd=0,
                         highlightthickness=1, padx=8, pady=4)
            b.pack(side=cote, padx=3)
            b.bind("<Button-1>", lambda e, c=cmd: self._clic_dock(c))
            b.bind("<Enter>", lambda e, w=b: self._survol(w, True))
            b.bind("<Leave>", lambda e, w=b: self._survol(w, False))
            self._boutons.append(b)
            return b
        for glyphe, texte, touche, cmd in (("◉", "Regarder", "R", "regarder"), ("❝", "Parler", "P", "parler"),
                                           ("▣", "Inventaire", "I", "inventaire"), ("❖", "Journal", "J", "journal"),
                                           ("✦", "Carte", "M", "carte")):
            bouton(dk, tk.LEFT, glyphe, texte, touche, cmd)
        bouton(dk, tk.RIGHT, "⏻", "Quitter", "Q", "quitter")
        bouton(dk, tk.RIGHT, "?", "Aide", "A", "aide")

    def _actif(self):
        return bool(self.explo and self._attend)

    def _survol(self, w, dans):
        if self._actif():
            w.configure(bg="#24452E" if dans else self.BTN_FOND)

    def _maj_dock(self):
        if self._ferme:
            return
        try:
            actif = self._actif()
            for b in self._boutons:
                if actif:
                    b.configure(bg=self.BTN_FOND, fg=self.BTN_TEXTE, highlightbackground=self.BTN_BORD, cursor="hand2")
                else:
                    b.configure(bg=self.OFF_FOND, fg=self.OFF_TEXTE, highlightbackground=self.OFF_BORD, cursor="arrow")
            for direction, l in self._touches_dir.items():
                if actif and direction in self._sorties:
                    l.configure(bg="#2A1A05", fg="#FFD27A", highlightbackground="#C8A830", cursor="hand2")
                else:
                    l.configure(bg=self.OFF_FOND, fg=self.OFF_TEXTE, highlightbackground=self.OFF_BORD, cursor="arrow")
            for l in self._chips.winfo_children():
                l.configure(fg=self.BTN_TEXTE if actif else self.OFF_TEXTE, cursor="hand2" if actif else "arrow")
        except Exception:
            pass

    def _clic_dock(self, cmd, direction=None):
        """Un clic équivaut à taper la commande : seulement quand le jeu attend une commande d'exploration."""
        if not self._actif():
            return
        if direction is not None and direction not in self._sorties:
            return
        if cmd == "parler":
            if self._pnj_presents and len(self._pnj_presents) == 1:
                cmd = "parler " + self._pnj_presents[0]
            else:
                self.saisie.delete(0, tk.END)
                self.saisie.insert(0, "parler ")
                self.saisie.focus_set()
                self.saisie.icursor(tk.END)
                return
        self.saisie.delete(0, tk.END)
        self.saisie.insert(0, cmd)
        self._soumettre()
        self.saisie.focus_set()

    def _maj_chips(self, noms):
        if noms == self._pnj_presents:
            return
        self._pnj_presents = noms
        for w in self._chips.winfo_children():
            w.destroy()
        if not noms:
            tk.Label(self._chips, text="personne ici", bg=C["fond_barre"], fg=C["or_dim"], font=(POLICE, 9)).pack(side=tk.LEFT)
        for n in noms:
            l = tk.Label(self._chips, text=n, bg=self.OFF_FOND, fg=self.OFF_TEXTE, font=(POLICE, 9), padx=9, pady=2,
                         highlightthickness=1, highlightbackground=self.BTN_BORD)
            l.pack(side=tk.LEFT, padx=3)
            l.bind("<Button-1>", lambda e, nom=n: self._clic_dock("parler " + nom))
        self._maj_dock()

    def _dessiner_barres(self):
        """Barres PV (rouge) et XP (vert), coins arrondis, valeur écrite dessus."""
        try:
            from theme import melange
            pal = self._couleurs()
            for cv, (frac, texte), c1, c2 in ((self._barre_pv, (self._pv_val[0] / max(1, self._pv_val[1]),
                                                                f"♥ {self._pv_val[0]}/{self._pv_val[1]}"), "#A82A2A", "#E0526A"),
                                              (self._barre_xp, self._xp_val, "#1E7A44", "#2ECC71")):
                cv.configure(bg=pal["panel"])
                cv.delete("all")
                L = max(cv.winfo_width(), 60); H = max(cv.winfo_height(), 10)
                self._rrect(cv, 1, 1, L - 1, H - 1, H / 2, fill="#050805", outline=melange(pal["panel"], pal["acc"], .35))
                frac = max(0.0, min(1.0, frac))
                if frac > 0:
                    w = max(H - 2, (L - 4) * frac)
                    self._rrect(cv, 2, 2, 2 + w, H - 2, (H - 4) / 2, fill=melange(c1, c2, .6), outline="")
                    cv.create_line(2 + (H - 4) / 2, 4, 2 + w - (H - 4) / 2, 4, fill=melange(c2, "#ffffff", .35))
                cv.create_text(L / 2, H / 2, text=texte, fill="#F2EBD0", font=self._F(POLICE, 8, "bold"))
        except Exception:
            pass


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
          try:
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
          except Exception:
            fini.set()

        try:
            self.root.after(0, _pas)
        except Exception:
            return
        # on attend la FIN réelle de la ligne (sinon, si Tk est occupé, les lignes suivantes se mélangent à celle-ci)
        self._lent = getattr(self, "_lent", 0) + 1                # la carte laisse la priorité au texte pendant ce temps
        try:
            while not fini.wait(0.25):
                if self._ferme:
                    return
        finally:
            self._lent = max(0, self._lent - 1)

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
        self.root.after(0, self._maj_dock)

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
            self.root.after(0, self._maj_dock)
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
        """Largeur des pages latérales : proportionnelle à la fenêtre (page de gauche 21 %, page de droite 27 %)."""
        if event is not None and event.widget is not self.root:
            return
        try:
            W = self.root.winfo_width()
            for pg, frac, mini, maxi in ((self._pg_g, 0.21, 235, 330), (self._pg_d, 0.27, 290, 520)):
                larg = int(max(mini, min(maxi, W * frac)))
                if abs(larg - int(pg.cget("width"))) > 2:
                    pg.configure(width=larg)
            self._signet.place(x=8 + int(self._pg_g.cget("width")) - 10, y=0)
        except Exception:
            pass

    def _F(self, famille, taille, style=""):
        """Polices en cache (créer une police par élément à chaque image était le principal coût de la carte)."""
        cache = self.__dict__.setdefault("_polices", {})
        cle = (famille, taille, style)
        f = cache.get(cle)
        if f is None:
            import tkinter.font as tkf
            f = cache[cle] = tkf.Font(root=self.root, family=famille, size=taille, weight="bold" if "bold" in style else "normal")
        return f

    @staticmethod
    def _rrect(cv, x0, y0, x1, y1, r, **kw):
        """Rectangle à coins arrondis."""
        r = max(1, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1,
               x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
        return cv.create_polygon(pts, smooth=True, **kw)

    @staticmethod
    def _coins(cv, L, H, col, n=14, ep=2):
        """Ornements d'angle dorés."""
        for (x, y, dx, dy) in ((3, 3, 1, 1), (L - 3, 3, -1, 1), (3, H - 3, 1, -1), (L - 3, H - 3, -1, -1)):
            cv.create_line(x, y + dy * n, x, y, x + dx * n, y, fill=col, width=ep)

    def _boucle_carte(self):
        """Une seule boucle ; la cadence s'adapte au temps de dessin (jamais plus de ~60 % du temps en dessin)."""
        if self._ferme:
            return
        t0 = time.time()
        try:
            self._dessiner_mini()
        except Exception:
            pass
        try:
            self._tic = getattr(self, "_tic", 0) + 1
            if self._tic % 4 == 0 and any(v >= 75 for v in self._besoins_val):
                self._dessiner_besoins()                  # pulsation des besoins critiques
        except Exception:
            pass
        duree = (time.time() - t0) * 1000.0
        cible = 24 if self._anim is not None else 40
        if getattr(self, "_lent", 0):
            cible = 60                                          # texte en cours d'écriture : la carte se calme
        delai = int(max(cible - duree, duree * 0.7, 8))
        try:
            self.root.after(delai, self._boucle_carte)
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
        """Mini-carte, fidèle à apercu_carte_fluide2 : zoom fixe, caméra qui suit en douceur, zones/liens en fondu,
        cercle de rayon, anneau qui pulse, piste rouge qui reste derrière soi, flèches de sortie."""
        cv = getattr(self, "_mini", None)
        F = self._F
        d = getattr(self, "_donnees_mini", None)
        if cv is None:
            return
        from theme import melange, facteur_nuit
        pal = self._couleurs()
        now = time.time()
        try:
            cv.configure(bg=pal["map"])
            cv.delete("dyn")
            L = max(cv.winfo_width(), 100); H = max(cv.winfo_height(), 100)
            ech = max(0.5, min(L / self.LARGEUR_VUE, H / 190.0))      # px par unité du monde (zoom fixe de l'aperçu)
            px_ = lambda u: -max(5, int(round(u * ech)))                # taille de police en pixels
            if not d:
                cv.create_text(L / 2, H / 2, text="(la carte apparaît\nau début de la partie)",
                               fill=pal["dim"], font=F(POLICE, px_(9)), justify="center")
                return
            noeuds = {n["cle"]: n for n in d["noeuds"]}
            actuelle = next((n for n in d["noeuds"] if n["etat"] == "actuelle"), None)
            if actuelle is None:
                return
            S = self.PAS_CARTE
            monde = lambda n: (n["x"] * S, n["y"] * S)
            liens = d["liens"]
            voisines = lambda k: [b if a == k else a for a, b in liens if k in (a, b)]
            st = self.__dict__.setdefault("_ms", {"t": now, "op": {}, "disc": {}, "pop": {}, "lop": {}, "lien": {},
                                                  "rad": 82.0, "cam": None, "trace": {}, "init": set()})
            dt = min(0.05, max(0.0, now - st["t"])); st["t"] = now
            kf = 1 - math.exp(-dt * 9); kc = 1 - math.exp(-dt * 5)
            lerp = lambda a, b, k: a + (b - a) * k
            # curseur : glisse entre l'ancienne et la nouvelle zone
            cx, cy = monde(actuelle)
            u = 1.0; prev = None; pos = actuelle["cle"]
            if self._anim:
                u = min(1.0, (now - self._anim["t0"]) / self._anim["dur"])
                e = 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2
                ax, ay = self._anim["de"]; bx, by = self._anim["vers"]
                cx, cy = ax + (bx - ax) * e, ay + (by - ay) * e
                prev = self._anim["de"]
                fini = u >= 1.0
            else:
                fini = False
            en_route = self._anim is not None and not fini
            ancienne = self._anim_depuis if self._anim is not None and getattr(self, "_anim_depuis", None) in noeuds else None
            # trace rouge : reste dessinée sur les liens déjà parcourus
            if self._anim is not None and ancienne:
                st["trace"][frozenset((ancienne, pos))] = (prev, monde(actuelle), e)
            if fini:
                self._anim = None
                st["onde"] = now
            # caméra
            if st["cam"] is None:
                st["cam"] = [cx, cy]
            k_cam = 1.0 if en_route else kc * 1.6
            st["cam"][0] = lerp(st["cam"][0], cx, k_cam); st["cam"][1] = lerp(st["cam"][1], cy, k_cam)
            camx, camy = st["cam"]
            ecran = lambda wx, wy: ((wx - camx) * ech + L / 2, (wy - camy) * ech + H / 2)
            mixe = lambda c, o: melange(pal["map"], c, max(0.0, min(1.0, o)))
            # ciel de nuit (couche à part, redessinée ~8 fois par seconde ou quand la caméra bouge)
            nf = facteur_nuit(self._heure)
            cle_ciel = (round(camx * ech), round(camy * ech), int(now * 8), round(nf, 2), L, H, pal["map"])
            if cle_ciel != st.get("cle_ciel"):
                st["cle_ciel"] = cle_ciel
                cv.delete("ciel")
                if nf > 0.02:
                    for (sx, sy, r, base, scint, per, ph) in self._champ_etoiles():
                        x, y = ecran(sx, sy)
                        if -2 <= x <= L + 2 and -2 <= y <= H + 2:
                            op = base * (0.55 + 0.45 * math.sin(now / per * 6.28 + ph)) if scint else base
                            rr = r * ech
                            cv.create_oval(x - rr, y - rr, x + rr, y + rr, fill=mixe("#e4ecff", op * nf), outline="", tags="ciel")
                    lx, ly = L * 0.88, H * 0.12
                    cv.create_oval(lx - 4 * ech, ly - 4 * ech, lx + 4 * ech, ly + 4 * ech, fill=mixe("#e8eeff", nf), outline="", tags="ciel")
                cv.tag_lower("ciel")
            # zones visibles : la zone actuelle, ses voisines (et celles de la zone quittée pendant le glissement)
            montre = {pos, *voisines(pos)}
            if ancienne:
                montre |= {ancienne, *voisines(ancienne)}
            # cercle de rayon (dégradé radial + contour pointillé), centré sur le curseur
            cible = max(40.0, *[math.hypot(noeuds[k]["x"] * S - actuelle["x"] * S, noeuds[k]["y"] * S - actuelle["y"] * S)
                                for k in voisines(pos)] or [0]) + 12
            st["rad"] = lerp(st["rad"], cible, kf)
            pcx, pcy = ecran(cx, cy)
            R = st["rad"] * ech
            for i in range(16, 0, -1):
                f = i / 16.0
                a_ = .07 * f / .7 if f < .7 else .07 + .15 * (f - .7) / .3
                rr = R * f
                cv.create_oval(pcx - rr, pcy - rr, pcx + rr, pcy + rr, fill=mixe(pal["ink"], a_), outline="")
            cv.create_oval(pcx - R, pcy - R, pcx + R, pcy + R, outline=mixe(pal["ink"], .6), dash=(2, 5))
            r0 = 15 * ech
            for fct, al in ((2.1, .05), (1.7, .08), (1.35, .12)):
                rg = r0 * fct
                cv.create_oval(pcx - rg, pcy - rg, pcx + rg, pcy + rg, fill=mixe("#d03030", al), outline="")
            # liens
            from temps import duree_trajet
            for a, b in liens:
                cle_l = (a, b)
                on = a in montre and b in montre
                connu = noeuds[a]["etat"] != "inconnue" and noeuds[b]["etat"] != "inconnue"
                st["lien"][cle_l] = lerp(st["lien"].get(cle_l, 0.0), (0.9 if connu else 0.3) if on else 0.0, kf)
                lon = on and connu and (pos in (a, b) or (ancienne and ancienne in (a, b)))
                st["lop"][cle_l] = lerp(st["lop"].get(cle_l, 0.0), 1.0 if lon else 0.0, kf)
                op = st["lien"][cle_l]
                if op < 0.02:
                    continue
                m = duree_trajet(a, b)
                x1, y1 = ecran(*monde(noeuds[a])); x2, y2 = ecran(*monde(noeuds[b]))
                cv.create_line(x1, y1, x2, y2, fill=mixe(pal["ink"], op), dash=(5, 4), dashoffset=int(now * 16) % 9,
                               width=max(1, (1 + m / 30.0) * ech * 0.8))
                tr = st["trace"].get(frozenset((a, b)))
                if tr and on:
                    (fx, fy), (tx, ty), pr = tr
                    X1, Y1 = ecran(fx, fy); X2, Y2 = ecran(fx + (tx - fx) * pr, fy + (ty - fy) * pr)
                    cv.create_line(X1, Y1, X2, Y2, fill=mixe("#d03030", .7), width=max(2, 2.5 * ech), capstyle="round")
                lo = st["lop"][cle_l]
                if lo > 0.05:
                    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                    vert = abs(x1 - x2) < 1
                    tx_, ty_ = mx + (8 * ech if vert else 0), my + (0 if vert else -9 * ech)
                    anc = "w" if vert else "center"
                    txt_m = f"{m} min"
                    lw = len(txt_m) * 4.3 * ech + 8
                    xa = tx_ if vert else tx_ - lw / 2
                    hh = 6.5 * ech
                    self._rrect(cv, xa - 3, ty_ - hh, xa + lw - 3, ty_ + hh, 5 * ech,
                                fill=mixe(pal["map"], 1.0 - 0.0), outline=mixe(pal["acc"], .35 * lo))
                    cv.create_text(xa + (lw - 6) / 2, ty_, text=txt_m, anchor="center", fill=mixe(pal["acc"], lo),
                                   font=F(POLICE, px_(7.5)))
            # zones
            for k, n in noeuds.items():
                on = k in montre
                connue = n["etat"] != "inconnue"
                if k == pos and en_route and u < .9:
                    connue = False                                   # le lieu d'arrivée se dévoile à la fin du pas
                if connue and k not in st["init"]:
                    st["init"].add(k)
                    if self._pos_prec is not None and getattr(self, "_demarre", False):
                        st["pop"][k] = 0.4; st["op"][k] = 0.0
                st["op"][k] = lerp(st["op"].get(k, 1.0 if k in montre else 0.0), 1.0 if on else 0.0, kf)
                st["disc"][k] = lerp(st["disc"].get(k, 1.0 if connue else 0.0), 1.0 if connue else 0.0, kf)
                st["pop"][k] = lerp(st["pop"].get(k, 1.0), 1.0, kf)
                op = st["op"][k]
                if op < 0.02:
                    continue
                x, y = ecran(*monde(n))
                sc = st["pop"][k] if on else 1.0
                dsc = st["disc"][k]
                if dsc < 0.98:
                    rq = 12 * ech
                    cv.create_oval(x - rq, y - rq, x + rq, y + rq, outline=mixe(pal["dim"], op * (1 - dsc) * .45), dash=(2, 3))
                    cv.create_text(x, y, text="?", fill=mixe(pal["dim"], op * (1 - dsc) * .75),
                                   font=F(POLICE, px_(15), "bold"))
                if dsc > 0.02:
                    col = mixe(pal["acc"], op * dsc)
                    if k != pos:
                        rd = 13 * ech * sc * (1 + 0.05 * math.sin(now * 2.6 + hash(k) % 7))
                        cv.create_oval(x - rd, y - rd, x + rd, y + rd, fill=mixe(pal["acc"], .10 * op * dsc),
                                       outline=mixe(pal["acc"], .5 * op * dsc), width=1)
                    cv.create_text(x, y, text=self.ICONES.get(k, "◆"), fill=col, font=F("Segoe UI Symbol", px_(17 * sc)))
                    nom = n.get("court", n["nom"])
                    cv.create_text(x + 1.5, y + 24 * ech * sc + 1.5, text=nom, fill=pal["map"], font=F(POLICE, px_(8)))
                    cv.create_text(x, y + 24 * ech * sc, text=nom, fill=col, font=F(POLICE, px_(8)))
            if now - st.get("onde", -9) < 1.1:
                ag = (now - st["onde"]) / 1.1
                ro = r0 * (0.8 + 3.2 * ag)
                cv.create_oval(pcx - ro, pcy - ro, pcx + ro, pcy + ro, outline=mixe(pal["acc"], .8 * (1 - ag)), width=max(2, 3 * ech * (1 - ag)))
            # curseur : halo, anneau plein, anneau qui pulse en s'élargissant, flèches de sortie
            ph = (now % 1.8) / 1.8
            rp = r0 * (0.7 + 1.3 * ph)
            cv.create_oval(pcx - rp, pcy - rp, pcx + rp, pcy + rp, outline=mixe("#d03030", .9 * (1 - ph)), width=max(2, 2 * ech))
            cv.create_oval(pcx - r0, pcy - r0, pcx + r0, pcy + r0, outline="#d03030", width=max(2, 1.8 * ech))
            if not en_route:
                dirs = {(0, -1): 0, (1, 0): 90, (0, 1): 180, (-1, 0): 270}
                for k in voisines(pos):
                    dx = noeuds[k]["x"] - actuelle["x"]; dy = noeuds[k]["y"] - actuelle["y"]
                    if (dx, dy) not in dirs:
                        continue
                    w, h1, h2 = 4 * ech, 17 * ech, 23 * ech
                    pts = {(0, -1): [-w, -h2, w, -h2, 0, -h1], (0, 1): [-w, h2, w, h2, 0, h1],
                           (1, 0): [h2, -w, h2, w, h1, 0], (-1, 0): [-h2, -w, -h2, w, -h1, 0]}[(dx, dy)]
                    cv.create_polygon(*[pcx + c if i % 2 == 0 else pcy + c for i, c in enumerate(pts)],
                                      fill=mixe("#d03030", .95), outline="")
            # cartouche : nom du lieu, entre deux filets
            nom_lieu = str(actuelle.get("nom", "")).upper()
            ty = 15 * min(ech, 1.4)
            lg = len(nom_lieu) * 6.4 * min(ech, 1.4) + 40
            for sgn in (-1, 1):
                cv.create_line(L / 2 + sgn * (lg / 2 + 6), ty, L / 2 + sgn * (lg / 2 + 6 + 44 * min(ech, 1.4)), ty,
                               fill=mixe(pal["acc"], .45))
            cv.create_text(L / 2 + 1.5, ty + 1.5, text="✦  " + nom_lieu + "  ✦", fill=pal["map"],
                           font=F(POLICE, -max(9, int(10 * min(ech, 1.4))), "bold"))
            cv.create_text(L / 2, ty, text="✦  " + nom_lieu + "  ✦", fill=pal["acc"],
                           font=F(POLICE, -max(9, int(10 * min(ech, 1.4))), "bold"))
            # cadre : bords qui s'assombrissent + ornements d'angle
            for i in range(7):
                cv.create_rectangle(i, i, L - 1 - i, H - 1 - i, outline=melange(pal["map"], "#000000", .55 * (1 - i / 7.0)))
            cv.create_rectangle(0, 0, L - 1, H - 1, outline=mixe(pal["acc"], .35))
            self._coins(cv, L, H, mixe(pal["acc"], .9))
            cv.create_text(L - 10, H - 9, anchor="e", text="⤢ clic · M", fill=mixe(pal["dim"], .8), font=F(POLICE, px_(7)))
        except Exception:
            pass
        finally:
            try:
                cv.addtag_withtag("dyn", "!ciel")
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
                self._anim_depuis = self._pos_prec
        if self._pos_prec != actuelle["cle"]:
            self._pos_prec = actuelle["cle"]
        self._demarre = True

    def _dessiner_chrono(self):
        cv = getattr(self, "_chrono", None)
        if cv is None:
            return
        try:
            from theme import melange
            cv.delete("all")
            L = max(cv.winfo_width(), 50); H = 9
            f = max(0.0, min(1.0, self._chrono_val))
            cv.create_rectangle(0, 0, L, H, fill="#140C03", outline="")
            n = 7
            for i in range(n):                                   # un segment par jour
                x0 = L * i / n + 2; x1 = L * (i + 1) / n - 2
                cv.create_rectangle(x0, 3, x1, H - 2, fill="#2A1A08", outline="")
                part = max(0.0, min(1.0, f * n - i))
                if part > 0:
                    couleur = melange("#D4AC0D", "#C0392B", (i + part) / n)
                    cv.create_rectangle(x0, 3, x0 + (x1 - x0) * part, H - 2, fill=couleur, outline="")
            xm = L * f
            nuit = self._heure % 24 < 5.5 or self._heure % 24 >= 20.5
            cv.create_oval(xm - 4, 0, xm + 4, 8, fill="#E8EEFF" if nuit else "#FFD27A", outline="#000000")
        except Exception:
            pass

    def _dessiner_besoins(self):
        cv = getattr(self, "_besoins", None)
        F = self._F
        if cv is None:
            return
        try:
            from theme import melange
            pal = self._couleurs()
            cv.configure(bg=pal["panel"])
            cv.delete("all")
            L = max(cv.winfo_width(), 160); H = max(cv.winfo_height(), 100)
            mix = lambda a, b, t: melange(a, b, t)
            fond = pal["panel"]
            # cadre : bords qui s'assombrissent + ornements
            for i in range(6):
                cv.create_rectangle(i, i, L - 1 - i, H - 1 - i, outline=mix(fond, "#000000", .5 * (1 - i / 6.0)))
            cv.create_rectangle(0, 0, L - 1, H - 1, outline=mix(fond, pal["acc"], .35))
            self._coins(cv, L, H, mix(fond, pal["acc"], .9))
            k = max(1.0, min(1.25, L / 400.0))
            # titre entre deux filets
            cv.create_text(L / 2, 16 * k, text="✦  TES BESOINS  ✦", fill=pal["acc"], font=F(POLICE, int(9 * k), "bold"))
            for sgn in (-1, 1):
                cv.create_line(L / 2 + sgn * 78 * k, 16 * k, L / 2 + sgn * (78 + 60) * k, 16 * k, fill=mix(fond, pal["acc"], .4))
            poids, maxi = self._charge_val
            maxi = max(1, int(maxi))
            def etat(niv, mots):
                return mots[0] if niv < 25 else mots[1] if niv < 50 else mots[2] if niv < 75 else mots[3]
            mots = ("Frais", "Correct", "Gêné", "Critique")
            mots_c = ("Léger", "Chargé", "Lourd", "Surchargé")
            lignes = [("💤", "Fatigue", self._besoins_val[0], f"{int(self._besoins_val[0])}/100", mots),
                      ("🍲", "Faim", self._besoins_val[1], f"{int(self._besoins_val[1])}/100", mots),
                      ("💧", "Soif", self._besoins_val[2], f"{int(self._besoins_val[2])}/100", mots),
                      ("🎒", "Charge", poids / maxi * 100, f"{poids}/{maxi}", mots_c)]
            haut0 = 34 * k
            dispo = H - haut0 - 10
            ch = min(52 * k, (dispo - 3 * 8) / 4)               # hauteur d'une carte
            ec = min(10, (dispo - 4 * ch) / 3) if dispo > 4 * ch else 6
            pulse = 0.5 + 0.5 * math.sin(time.time() * 5)
            for i, (ic, nom, v, txt, jeu_mots) in enumerate(lignes):
                y0 = haut0 + i * (ch + ec); y1 = y0 + ch
                niv = max(0.0, min(100.0, v))
                crit = niv >= 75
                col = "#C0392B" if crit else ("#D4AC0D" if niv >= 50 else "#2E9E4F")
                self._rrect(cv, 10, y0, L - 10, y1, 9 * k, fill=mix(fond, "#000000", .28),
                            outline=mix(fond, "#C0392B" if crit else pal["acc"], (.35 + .45 * pulse) if crit else .15))
                cv.create_text(24, (y0 + y1) / 2 - ch * .12, text=ic, font=F("Segoe UI Emoji", int(13 * k)), fill=pal["fg"])
                cv.create_text(44 * k, y0 + ch * .30, anchor="w", text=nom, fill=pal["fg"], font=F(POLICE, int(9 * k), "bold"))
                cv.create_text(L - 20, y0 + ch * .30, anchor="e", text=txt, fill=pal["dim"], font=F(POLICE, int(8 * k)))
                bx0, bx1 = 44 * k, L - 20
                by = y0 + ch * .68
                ep = max(4, ch * .13)
                cv.create_line(bx0, by, bx1, by, width=ep * 2, capstyle="round", fill="#050805")
                w = (bx1 - bx0) * niv / 100.0
                if w > 1:
                    n = max(2, int(w // 6))
                    for j in range(n):                            # dégradé vert → jaune → rouge selon la position
                        t0 = j / n; t1 = (j + 1) / n
                        pos0 = (niv * t0) / 100.0
                        c = mix("#2E9E4F", "#D4AC0D", min(1, pos0 / .5)) if pos0 < .5 else mix("#D4AC0D", "#C0392B", min(1, (pos0 - .5) / .5))
                        cv.create_line(bx0 + w * t0, by, bx0 + w * t1 + 1, by, width=ep * 2, fill=c, capstyle="butt")
                    cv.create_oval(bx0 - ep, by - ep, bx0 + ep, by + ep, fill="#2E9E4F", outline="")
                    cv.create_oval(bx0 + w - ep, by - ep, bx0 + w + ep, by + ep, fill=col, outline="")
                    cv.create_line(bx0 + 2, by - ep * .45, bx0 + w - 2, by - ep * .45, width=1, fill=mix(col, "#ffffff", .35))
                for q in (.25, .5, .75):                           # graduations
                    xq = bx0 + (bx1 - bx0) * q
                    cv.create_line(xq, by - ep, xq, by + ep, fill=mix("#050805", "#ffffff", .12))
                cv.create_text(bx1, y0 + ch * .30 + 0, anchor="e", text="", fill=col)
                cv.create_text(L - 20 - 52 * k, y0 + ch * .30, anchor="e", text=etat(niv, jeu_mots), fill=col,
                               font=F(POLICE, int(8 * k), "bold"))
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
        self._dessiner_barres()
        self._maj_dock()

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

    def _instantane(self, personnage, inventaire, monde):
        """(thread de jeu) Lit les données du livre : sorties, présents, objets, sac, relations, quêtes."""
        monde = monde or self._monde_ref
        if monde is not None:
            self._monde_ref = monde
        sess = (getattr(monde, "session", None) or {}) if monde is not None else {}
        gpnj = sess.get("gpnj") or getattr(personnage, "_gpnj", None)
        gq = sess.get("gq")
        inv = inventaire or sess.get("inventaire")
        d = {"sorties": None, "presents": None, "objets": None, "sac": None, "relations": None, "quetes": None}
        try:
            zone = monde.obtenir_zone(personnage.zone_actuelle)
            d["sorties"] = set(zone["sorties"].keys())
            d["presents"] = [n.replace(" (fermé)", "") for n in monde.presents_de(personnage.zone_actuelle)]
            cat = inv.catalogue if inv is not None else {}
            d["objets"] = [cat[c]["nom"] if c in cat else c for c in zone.get("objets", [])]
        except Exception:
            pass
        try:
            from collections import Counter
            noms = Counter(o["nom"] for o in inv.objets)
            d["sac"] = [(n, k, n == inv.arme_equipee, n == inv.armure_equipee) for n, k in noms.items()]
        except Exception:
            pass
        try:
            rel = [(p.nom, p.relation) for p in gpnj.pnj.values() if getattr(p, "_nb_discussions", 0) > 0]
            rel.sort(key=lambda x: (-self.ORDRE_RELATION.get(x[1], 0), x[0]))
            d["relations"] = rel
        except Exception:
            pass
        try:
            from quetes import objectifs_visibles
            q = []
            for cle, data in gq.quetes_actives.items():
                if data.get("statut") != "active":
                    continue
                quete = data["quete"]
                objs = [(o.get("texte", ""), bool(o.get("complete"))) for _, o in objectifs_visibles(quete)]
                cachees = len(quete.get("objectifs", [])) - len(objs)
                q.append((cle in self.QUETES_PRINCIPALES, quete["nom"], objs, cachees > 0))
            q.sort(key=lambda x: (not x[0]))
            d["quetes"] = q
        except Exception:
            pass
        return d

    def _appliquer_instantane(self, d):
        """(thread Tk) Affiche l'instantané dans les trois pages et le dock."""
        if d["sorties"] is not None:
            self._sorties = d["sorties"]
        if d["presents"] is not None:
            self._maj_chips(list(d["presents"]))
        if d["objets"] is not None:
            self._lbl_objets.configure(text="Objets ici : " + (", ".join(d["objets"]) if d["objets"] else "aucun"))
        if d["sac"] is not None:
            seg = []
            for n, k, arme, armure in d["sac"]:
                seg.append(("• " + n + (f" ×{k}" if k > 1 else ""), "blanc"))
                if arme or armure:
                    seg.append(("  (équipé)", "vert"))
                seg.append(("\n", "blanc"))
            self._remplir(self._txt_sac, seg or [("Le sac est vide.", "dim")])
        if d["relations"] is not None:
            seg = []
            for nom, rel in d["relations"]:
                tag = {"Allié": "vert", "Confiant": "vert", "Méfiant": "ambre"}.get(rel, "gris")
                seg += [(nom, "blanc"), ("  ·  ", "dim"), (rel, tag), ("\n", "blanc")]
            self._remplir(self._txt_rel, seg or [("Personne ne te connaît encore.", "dim")])
        if d["quetes"] is not None:
            seg = []
            for princ, nom, objs, plus in d["quetes"]:
                seg.append((("★ " if princ else "☆ ") + nom + "\n", "titre"))
                for texte, fait in objs:
                    seg.append((("   ● " if fait else "   ○ ") + texte + "\n", "fait" if fait else "blanc"))
                if plus:
                    seg.append(("   ○ …\n", "dim"))
            self._remplir(self._txt_quetes, seg or [("Aucune quête active.", "dim")])
        self._maj_dock()

    def mettre_a_jour_joueur(self, personnage, inventaire=None, monde=None):
        """Rafraîchit le livre (profil, besoins, sac, relations, quêtes, dock). Appelable depuis le thread de jeu."""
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
                xp_val = (frac, f"XP {personnage.xp}/{haut}")
            else:
                xp_val = (1.0, f"XP {personnage.xp} (niveau max)")
        except Exception:
            xp_val = (0.0, "XP")

        self._besoins_val = (getattr(personnage, "fatigue", 0), getattr(personnage, "faim", 0), getattr(personnage, "soif", 0))
        d = self._instantane(personnage, inventaire, monde)

        def _maj():
            self._pv_val = (personnage.pv, personnage.pv_max)
            self._xp_val = xp_val
            self._dessiner_barres()
            self._dessiner_charge()
            self._dessiner_besoins()
            self._lbl_nom.config(text=personnage.nom)
            self._lbl_classe.config(text=f"{personnage.classe} {personnage.race} · Niv.{personnage.niveau}")
            self._titre_lieu.config(text=f"✦  {zone_nom.upper()}  ✦")
            self._lbl["arme_ic"].config(text="🗡")
            if arme is not None:
                self._lbl["arme"].config(text=arme)
            self._lbl["or_ic"].config(text="◉")
            self._lbl["or"].config(text=f"{personnage.or_pieces} or")
            try:
                import temps as _t
                self._bandeau_jours.config(text=_t.texte_bandeau(personnage))
                if not self._clignote:
                    bg, fg = self._couleur_bandeau(personnage)
                    self._bandeau_jours.config(bg=bg, fg=fg)
                self._horloge_txt = f"J{_t.jour_de(personnage)} · {_t.texte_heure(personnage)}"
                self._chrono_val = (_t.minutes_de(personnage) - _t.DEBUT) / float(_t.FIN - _t.DEBUT)
                self._dessiner_chrono()
                h = (_t.minutes_de(personnage) % 1440) / 60.0
                mn = int(h * 60)
                if mn != self._minute_theme:
                    self._minute_theme = mn
                    self._appliquer_theme(h)
            except Exception:
                pass
            self._appliquer_instantane(d)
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
