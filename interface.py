"""
interface.py — Interface graphique DAMEL, style Silverbrook
"""

import re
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


# ── Capsules dessinées (pastilles, boutons, touches) : coins arrondis, icône, texte, badge de touche ──

def _ic_epee(cv, x, y, col):
    k = 16 / 24.0
    p = lambda a, b: (x + a * k, y - 8 + b * k)
    for seg in (((5, 19), (15, 9)), ((15, 9), (20, 4), (20, 8), (17, 11)), ((8, 16), (5, 19)), ((7, 13), (11, 17))):
        cv.create_line(*[c for pt in seg for c in p(*pt)], fill=col, width=1.6, capstyle="round", joinstyle="round")
    return 16


def _ic_piece(cv, x, y, col):
    cv.create_oval(x + 1.5, y - 6.5, x + 14.5, y + 6.5, outline=col, width=1.6)
    cv.create_oval(x + 5.5, y - 2.5, x + 10.5, y + 2.5, outline=col, width=1.4)
    return 16


def _rrect(cv, x0, y0, x1, y1, r, **kw):
    r = max(1, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1,
           x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
    return cv.create_polygon(pts, smooth=True, **kw)


# ── Icônes dessinées (besoins, objets du sac) : couleurs du jeu, lisibles même sans emoji ──

def _ic_lune(cv, x, y, col, bg):
    cv.create_oval(x + 1, y - 7, x + 15, y + 7, fill=col, outline="")
    cv.create_oval(x + 6, y - 9, x + 20, y + 5, fill=bg, outline="")
    cv.create_oval(x + 11, y - 6, x + 13, y - 4, fill=col, outline="")


def _ic_bol(cv, x, y, col, bg):
    cv.create_arc(x + 1, y - 6, x + 15, y + 8, start=180, extent=180, fill=col, outline="")
    cv.create_line(x + 0.5, y + 1, x + 15.5, y + 1, fill=col, width=2, capstyle="round")
    for dx in (5, 10):
        cv.create_line(x + dx, y - 1, x + dx - 1, y - 4, x + dx + 1, y - 7, fill=col, smooth=True, width=1.2)


def _ic_goutte(cv, x, y, col, bg):
    cv.create_polygon(x + 8, y - 8, x + 13, y - 1, x + 13.5, y + 2, x + 11.5, y + 6, x + 8, y + 7.5,
                      x + 4.5, y + 6, x + 2.5, y + 2, x + 3, y - 1, smooth=True, fill=col, outline="")
    cv.create_line(x + 6, y + 3, x + 6.5, y + 5, fill=bg, width=1.2)


def _ic_sac(cv, x, y, col, bg):
    cv.create_arc(x + 4.5, y - 9, x + 11.5, y - 1, start=0, extent=180, style="arc", outline=col, width=1.6)
    _rrect(cv, x + 2, y - 4, x + 14, y + 8, 3, fill=col, outline="")
    cv.create_line(x + 3.5, y + 1, x + 12.5, y + 1, fill=bg, width=1)
    cv.create_rectangle(x + 6, y + 2.5, x + 10, y + 5.5, outline=bg, width=1)


def _categorie_objet(o):
    t, e = o.get("type"), o.get("effet")
    if t == "arme": return "arme"
    if t == "armure": return "armure"
    if e == "soin": return "soin"
    if e == "nourriture": return "nourriture"
    if e == "eau": return "eau"
    if e == "protection": return "amulette"
    if t == "consommable": return "potion"
    if t == "cle": return "cle"
    if t == "document": return "document"
    if t == "objet_quete": return "quete"
    if t == "indice": return "indice"
    return "materiau"


def _ic_objet(cv, x, y, cat, bg):
    """Petite icône d'objet (14 px) selon sa catégorie."""
    P = {"arme": "#C9CED6", "armure": "#8EA6B8", "soin": "#E0526A", "nourriture": "#E0A050", "eau": "#4DA3E0",
         "amulette": "#C8A830", "potion": "#B58CF0", "cle": "#D4AC0D", "document": "#E8DCB5",
         "quete": "#2ECC71", "indice": "#9AA79F", "materiau": "#B8814A"}
    c = P.get(cat, "#B8814A")
    if cat == "arme":                       # sabre : lame pointue, garde, poignée, pommeau
        cv.create_polygon(x + 5.2, y + 2.6, x + 11.6, y - 6.2, x + 13.8, y - 6.8, x + 13.2, y - 4.4, x + 7.0, y + 4.4,
                          fill=c, outline="")
        cv.create_line(x + 3.6, y + 1.6, x + 8.2, y + 5.8, fill="#D4AC0D", width=2, capstyle="round")
        cv.create_line(x + 5.6, y + 4.6, x + 2.8, y + 6.2, fill="#B8814A", width=2, capstyle="round")
        cv.create_oval(x + 1.2, y + 5.4, x + 3.4, y + 7.0, fill="#D4AC0D", outline="")
    elif cat == "armure":
        cv.create_polygon(x + 2, y - 6, x + 13, y - 6, x + 13, y + 1, x + 7.5, y + 7, x + 2, y + 1, fill=c, outline="")
        cv.create_line(x + 7.5, y - 5, x + 7.5, y + 5, fill=bg, width=1)
    elif cat == "soin":                     # fiole rouge marquée d'une croix
        cv.create_rectangle(x + 6, y - 7, x + 9, y - 3, fill="#C9CED6", outline="")
        cv.create_oval(x + 2, y - 4, x + 13, y + 7, fill=c, outline="")
        cv.create_line(x + 7.5, y - 1, x + 7.5, y + 5, fill="#F6E9D0", width=1.6)
        cv.create_line(x + 4.5, y + 2, x + 10.5, y + 2, fill="#F6E9D0", width=1.6)
    elif cat == "nourriture":
        _ic_bol(cv, x - 1, y, c, bg)
    elif cat == "eau":
        _ic_goutte(cv, x - 1, y, c, bg)
    elif cat == "amulette":
        cv.create_oval(x + 3, y - 3, x + 12, y + 6, outline=c, width=2)
        cv.create_line(x + 7.5, y - 3, x + 7.5, y - 7, fill=c, width=1.5)
    elif cat == "potion":
        cv.create_rectangle(x + 6, y - 7, x + 9, y - 3, fill="#C9CED6", outline="")
        cv.create_oval(x + 2, y - 4, x + 13, y + 7, fill=c, outline="")
        cv.create_oval(x + 4, y - 1, x + 6, y + 1, fill="#E6D5FA", outline="")
    elif cat == "cle":
        cv.create_oval(x + 2, y - 5, x + 8, y + 1, outline=c, width=2)
        cv.create_line(x + 8, y - 2, x + 14, y - 2, fill=c, width=2)
        cv.create_line(x + 12, y - 2, x + 12, y + 1, fill=c, width=2)
    elif cat == "document":
        cv.create_rectangle(x + 3, y - 6, x + 12, y + 6, fill=c, outline="")
        for dy in (-3, 0, 3):
            cv.create_line(x + 5, y + dy, x + 10, y + dy, fill=bg, width=1)
    elif cat == "quete":
        cv.create_polygon(x + 7.5, y - 7, x + 9.4, y - 2, x + 14, y - 2, x + 10.3, y + 1.3, x + 11.8, y + 6.5,
                          x + 7.5, y + 3.5, x + 3.2, y + 6.5, x + 4.7, y + 1.3, x + 1, y - 2, x + 5.6, y - 2, fill=c, outline="")
    elif cat == "indice":
        cv.create_oval(x + 2, y - 6, x + 10, y + 2, outline=c, width=2)
        cv.create_line(x + 9, y + 1, x + 13, y + 6, fill=c, width=2, capstyle="round")
    else:
        cv.create_polygon(x + 7.5, y - 6, x + 13, y - 1, x + 7.5, y + 7, x + 2, y - 1, fill=c, outline="")


class _Cap(tk.Canvas):
    """Capsule : fond arrondi + suite de segments.
    Segments : ("ic", fonction_icone, couleur) · ("t", texte, couleur, police) · ("badge", texte, couleur, police) · ("gap", px)."""

    def __init__(self, parent, fond_parent, h=26, rayon=13, off=("#0B1A10", "#26382C", "#4A5A4F")):
        super().__init__(parent, bg=fond_parent, bd=0, highlightthickness=0, height=h)
        self._h, self._r, self._off = h, rayon, off
        self._spec = None
        self._on = True

    def regler(self, segments, fill, bord, pad=10, larg_min=0):
        self._spec = (list(segments), fill, bord, pad, larg_min)
        self._redessiner()

    def actif(self, oui):
        if bool(oui) != self._on:
            self._on = bool(oui)
            self._redessiner()

    @staticmethod
    def _larg(s):
        if s[0] == "ic":
            return 16
        if s[0] == "gap":
            return s[1]
        return s[3].measure(s[1]) + (10 if s[0] == "badge" else 0)

    def _redessiner(self):
        if not self._spec:
            return
        segs, fill, bord, pad, larg_min = self._spec
        off_fill, off_bord, off_txt = self._off
        if not self._on:
            fill, bord = off_fill, off_bord
        reel = sum(self._larg(s) for s in segs)
        total = max(int(reel + 2 * pad), larg_min)
        self.delete("all")
        self.configure(width=total)
        _rrect(self, 1, 1, total - 1, self._h - 1, self._r, fill=fill, outline=bord)
        x = (total - reel) / 2
        cy = self._h / 2
        for s in segs:
            col = (s[2] if s[0] != "gap" else None) if self._on else off_txt
            if s[0] == "ic":
                s[1](self, x, cy, col)
            elif s[0] == "t":
                self.create_text(x, cy, anchor="w", text=s[1], fill=col, font=s[3])
            elif s[0] == "badge":
                w = self._larg(s)
                _rrect(self, x, cy - 8, x + w, cy + 8, 4, fill="", outline=col)
                self.create_text(x + w / 2, cy, text=s[1], fill=col, font=s[3])
            x += self._larg(s)



class InterfaceJeu:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("DAMEL — Le jeu de texte RPG du Cayor")
        self.root.configure(bg=C["fond"])
        self.root.geometry("1280x740")
        try:                                                     # toujours ouvert en plein écran (fenêtre maximisée)
            self.root.state("zoomed")                            # Windows
        except tk.TclError:
            try:
                self.root.attributes("-zoomed", True)            # Linux
            except tk.TclError:
                pass
        self.root.minsize(1240, 680)

        self.attente_saisie = threading.Event()      # conservé pour compatibilité
        self.commande_en_attente = None
        self._file = queue.Queue()                   # commandes validées par le joueur
        self._attend = False                         # True quand le jeu attend une saisie
        self._skip = False                           # une touche a été pressée : finir le texte
        self._transcript = []                        # outil de développement : tout le texte de la partie
        self._capture = None                         # liste (texte, tag) pendant qu'une commande écrit dans une fenêtre
        self._fenetres_texte = {}                    # titre -> fenêtre déjà ouverte (journal, inventaire, aide…)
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
        self._habiller_fenetre(self.root)
        self.root.protocol("WM_DELETE_WINDOW", self._fermer)

    # ── Construction : le « livre » du format 6 ─────────────────────────────

    FOND = "#1B1409"                                  # cadre brun de la fenêtre
    CUIR = "#2B1D0D"
    OR = "#C8A830"
    DIM = "#6FB58A"
    TEXTE = "#D0C9B8"
    COULEUR_RELATION = {"Allié": "#2ECC71", "Confiant": "#7BD88F", "Neutre": "#6FB58A",
                        "Méfiant": "#D4AC0D", "Inconnu": "#6B7A70"}
    ORDRE_RELATION = {"Allié": 4, "Confiant": 3, "Neutre": 2, "Méfiant": 1, "Inconnu": 0}
    QUETES_PRINCIPALES = ("enquete_meurtre", "choisir_faction", "trouver_document", "trouver_gris_gris",
                          "acte3_ceddo", "acte3_marabout", "acte3_samba", "acte3_reconciliation", "nourrir_ibou")

    @staticmethod
    def _esp(t, sep="\u2009"):
        """Lettres espacées (letter-spacing de la maquette)."""
        return sep.join(t)

    def _m(self, a, b, t):
        from theme import melange
        return melange(a, b, t)

    def _construire(self):
        F = self._F
        self.root.configure(bg=self.FOND)
        self._cache = tk.Frame(self.root)            # widgets de compatibilité, jamais affichés
        self.label_barre = tk.Label(self._cache, text=BARRE_CMD)
        self.explo = False                           # True quand le jeu attend une commande d'exploration (le dock est actif)
        self._sorties = []
        self._pnj_presents = None
        self._cache_txt = {}
        self._pv_val = (0, 1)
        self._xp_val = (0.0, "0/0")
        self._monde_ref = None
        self._orns = []
        self._lbl = {}
        OR, DIM, FOND = self.OR, self.DIM, self.FOND
        f9, f10, f11 = F(POLICE, 9), F(POLICE, 10), F(POLICE, 11)

        # ── Haut : titre à gauche, compte à rebours au centre, arme et or à droite
        barre = tk.Frame(self.root, bg=FOND, height=46)
        barre.pack(fill=tk.X, side=tk.TOP, padx=24)
        barre.pack_propagate(False)
        tk.Label(barre, text="✦  D A M E L  ✦", bg=FOND, fg=OR, font=(POLICE, 13, "bold")).pack(side=tk.LEFT)
        try:
            from ui import MODE_DEV
        except Exception:
            MODE_DEV = False
        if MODE_DEV:
            tk.Button(barre, text="📋 Copier la partie", command=self.copier_session,
                      bg=FOND, fg=OR, activebackground=C["or_dim"], relief="flat", bd=0,
                      font=(POLICE, 9), cursor="hand2").pack(side=tk.LEFT, padx=(12, 0))
        chips = tk.Frame(barre, bg=FOND)
        chips.pack(side=tk.RIGHT)
        bord_chip = self._m("#0B1A10", OR, .30)
        self._chip_acte = _Cap(chips, FOND, h=26, rayon=13)
        self._chip_acte.pack(side=tk.LEFT, padx=(0, 8))
        self._chip_arme = _Cap(chips, FOND, h=26, rayon=13)
        self._chip_arme.pack(side=tk.LEFT, padx=(0, 8))
        self._chip_or = _Cap(chips, FOND, h=26, rayon=13)
        self._chip_or.pack(side=tk.LEFT)
        self._chips_style = (bord_chip,)
        self._regler_chip_acte(1)
        self._regler_chip(self._chip_arme, _ic_epee, OR, "—")
        self._regler_chip(self._chip_or, _ic_piece, OR, "0 or")
        self._bandeau_jours = tk.Label(barre, text="", bg=FOND, fg="#FFD27A", font=(POLICE, 11, "bold"))
        self._bandeau_jours.pack(side=tk.LEFT, expand=True, fill=tk.X)

        # ── Bas (empilé de bas en haut) : dock, « parler à », saisie, frise du temps
        bas = tk.Frame(self.root, bg=FOND)
        bas.pack(fill=tk.X, side=tk.BOTTOM, padx=24, pady=(0, 8))
        self._construire_dock(bas)

        saisie_cadre = tk.Frame(self.root, bg="#08130C", highlightthickness=1,
                                highlightbackground=self._m("#08130C", C["vert"], .33))
        saisie_cadre.pack(fill=tk.X, side=tk.BOTTOM, padx=24, pady=(0, 8), ipady=7)
        tk.Label(saisie_cadre, text=">", bg="#08130C", fg=C["prompt"], font=(POLICE, 13)).pack(side=tk.LEFT, padx=(14, 8))
        tk.Label(saisie_cadre, text="Entrée pour envoyer", bg="#08130C", fg=DIM, font=(POLICE, 9)).pack(side=tk.RIGHT, padx=14)
        self.saisie = tk.Entry(saisie_cadre, bg="#08130C", fg=C["prompt"], font=(POLICE, 12),
                               insertbackground=C["curseur"], bd=0, highlightthickness=0, relief="flat")
        self.saisie.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.saisie.bind("<Return>", self._soumettre)
        self.saisie.bind("<Up>",     self._hist_haut)
        self.saisie.bind("<Down>",   self._hist_bas)
        self.saisie.bind("<Key>",    self._touche)

        self._chrono = tk.Canvas(self.root, height=9, bg="#140C03", bd=0, highlightthickness=0)
        self._chrono.pack(fill=tk.X, side=tk.BOTTOM, padx=24, pady=(0, 8))
        self._chrono.bind("<Configure>", lambda e: self._dessiner_chrono())
        self._chrono_val = 0.0

        # ── Le livre : cuir, trois pages séparées par une reliure sombre
        livre = tk.Canvas(self.root, bg=FOND, bd=0, highlightthickness=0)
        livre.pack(fill=tk.BOTH, expand=True, padx=24, pady=(0, 8))
        pages = tk.Frame(livre, bg=self.CUIR)
        fen_pages = livre.create_window(10, 10, window=pages, anchor="nw")

        def _cuir(e):
            livre.delete("cuir")
            _rrect(livre, 0, 0, e.width, e.height, 14, fill=self.CUIR, outline="", tags="cuir")
            livre.tag_lower("cuir")
            livre.itemconfigure(fen_pages, width=max(10, e.width - 20), height=max(10, e.height - 20))
        livre.bind("<Configure>", _cuir)
        reliure = "#0B1A10"
        pg_g = tk.Frame(pages, bg=C["fond_barre"], width=260)
        pg_g.pack(side=tk.LEFT, fill=tk.Y)
        tk.Frame(pages, bg=reliure, width=3).pack(side=tk.LEFT, fill=tk.Y)
        pg_d = tk.Frame(pages, bg=C["fond_barre"], width=330)
        pg_d.pack(side=tk.RIGHT, fill=tk.Y)
        tk.Frame(pages, bg=reliure, width=3).pack(side=tk.RIGHT, fill=tk.Y)
        pg_c = tk.Frame(pages, bg=C["fond_barre"])
        pg_c.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        for pg in (pg_g, pg_d):
            pg.pack_propagate(False)
            pg.grid_propagate(False)
            pg.grid_columnconfigure(0, weight=1)
        self._pg_g, self._pg_d, self._panneau = pg_g, pg_d, pg_d
        self._charge_val = (0, 10)
        # coins extérieurs des pages arrondis (gauche : haut-gauche et bas-gauche ; droite : haut-droit et bas-droit)
        self._masques = []
        for pg, coins in ((pg_g, ("nw", "sw")), (pg_d, ("ne", "se"))):
            for coin in coins:
                mk = tk.Canvas(pg, width=8, height=8, bg=self.CUIR, bd=0, highlightthickness=0)
                mk.place(relx=1.0 if "e" in coin else 0.0, rely=1.0 if "s" in coin else 0.0, anchor=coin)
                self._masques.append((mk, coin))
        self._dessiner_masques()

        sig = tk.Canvas(livre, width=18, height=46, bg=self.CUIR, bd=0, highlightthickness=0)
        sig.create_polygon(0, 0, 18, 0, 18, 46, 9, 37, 0, 46, fill="#A82A2A", outline="")
        sig.place(relx=1.0, x=-138, y=0)                  # signet : à 120 px du bord droit, comme la maquette

        # ── Page de gauche : profil · besoins · sac · relations
        r = 0
        prof = tk.Frame(pg_g, bg=C["fond_barre"])
        prof.grid(row=r, column=0, sticky="ew", padx=16, pady=(16, 0)); r += 1
        self._lbl_nom = tk.Label(prof, text="", bg=C["fond_barre"], fg="#E8DCB5", font=(POLICE, 12, "bold"))
        self._lbl_nom.pack(fill=tk.X)
        self._lbl_classe = tk.Label(prof, text="", bg=C["fond_barre"], fg=DIM, font=(POLICE, 9))
        self._lbl_classe.pack(fill=tk.X)
        self._barre_pv = tk.Canvas(prof, height=18, bg=C["fond_barre"], bd=0, highlightthickness=0)
        self._barre_pv.pack(fill=tk.X, pady=(10, 0))
        self._barre_xp = tk.Canvas(prof, height=18, bg=C["fond_barre"], bd=0, highlightthickness=0)
        self._barre_xp.pack(fill=tk.X, pady=(6, 0))
        self._barre_pv.bind("<Configure>", lambda e: self._dessiner_barres())
        self._barre_xp.bind("<Configure>", lambda e: self._dessiner_barres())
        r = self._orn(pg_g, r)
        r = self._titre_section(pg_g, "TES BESOINS", r)
        r = self._orn(pg_g, r)
        self._besoins = tk.Canvas(pg_g, height=88, bg=C["fond_barre"], bd=0, highlightthickness=0)
        self._besoins.grid(row=r, column=0, sticky="ew", padx=16, pady=(12, 0)); r += 1
        self._besoins.bind("<Configure>", lambda e: self._dessiner_besoins())
        self._lbl_etats = tk.Label(pg_g, text="États : aucun", anchor="w", justify="left", bd=0,
                                   bg=C["fond_barre"], fg="#8FA08F", font=(POLICE, 9))
        self._lbl_etats.grid(row=r, column=0, sticky="ew", padx=16, pady=(4, 0)); r += 1
        self._besoins_val = (0, 0, 0)
        r = self._orn(pg_g, r)
        r = self._titre_section(pg_g, "SAC", r)
        self._txt_sac = self._petit_texte(pg_g, r, 3, cap=7); r += 1
        r = self._orn(pg_g, r)
        r = self._titre_section(pg_g, "RELATIONS", r)
        self._txt_rel = self._petit_texte(pg_g, r, 2, cap=6); r += 1
        pg_g.grid_rowconfigure(r, weight=1)               # le reste de la page est vide, en bas, comme la maquette

        # ── Page de droite : carte · quêtes
        r = 0
        r = self._titre_section(pg_d, "CARTE", r, haut=16)
        self._mini = tk.Canvas(pg_d, height=200, bg=C["fond_barre"], bd=0, cursor="hand2", highlightthickness=1,
                               highlightbackground=self._m("#0A1A0A", OR, .40))
        self._mini.grid(row=r, column=0, sticky="nsew", padx=18, pady=(12, 0)); pg_d.grid_rowconfigure(r, weight=5); r += 1
        self._mini.bind("<Configure>", lambda e: self._dessiner_mini())
        self._mini.bind("<Button-1>", lambda e: self._ouvrir_grande_carte())
        r = self._orn(pg_d, r, haut=12)
        r = self._titre_section(pg_d, "QUÊTES", r)
        self._txt_quetes = self._petit_texte(pg_d, r, 5); pg_d.grid_rowconfigure(r, weight=3); r += 1
        self._donnees_mini = None
        self.root.after(200, self._boucle_carte)
        self.root.bind("<Configure>", self._ajuster_panneau, add="+")

        # ── Page du milieu : lieu · récit
        tk.Label(pg_c, text="", bg=C["fond_barre"]).pack()   # (marge)
        self._titre_lieu = tk.Label(pg_c, text="", bg=C["fond_barre"], fg=OR, font=(POLICE, 11, "bold"))
        self._titre_lieu.pack(fill=tk.X)
        self._zone_aff = "BIENVENUE DANS LE CAYOR"          # titre d'accueil : création du personnage et début du tuto
        self._titre_lieu.config(text="✦  " + self._zone_aff + "  ✦")
        o = tk.Canvas(pg_c, height=1, bg=C["fond_barre"], bd=0, highlightthickness=0)
        o.pack(fill=tk.X, padx=26, pady=(8, 8))
        o.bind("<Configure>", lambda e, c=o: self._dessiner_orn(c))
        self._orns.append(o)

        cadre_texte = tk.Frame(pg_c, bg=C["fond_barre"])
        cadre_texte.pack(fill=tk.BOTH, expand=True)
        self.zone = tk.Text(
            cadre_texte, bg=C["fond_barre"], fg=C["or"],
            font=(POLICE, 10), state="disabled", wrap=tk.WORD,
            bd=0, padx=26, pady=2, cursor="arrow",
            highlightthickness=0, relief="flat",
            selectbackground="#1A3A1A", spacing1=1, spacing3=1,
        )
        scroll = tk.Scrollbar(cadre_texte, command=self.zone.yview,
                              bg=C["fond_barre"], troughcolor=C["fond_barre"],
                              width=5, relief="flat", bd=0,
                              activebackground=C["vert_dim"])
        self.zone.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.zone.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        for tag, fg in [("or", C["or"]), ("vert", C["vert"]), ("rouge", C["rouge"]), ("blanc", C["blanc"]),
                        ("violet", "#B58CF0"), ("dim", C["or_dim"]), ("prompt", C["prompt"]), ("cadre", C["vert"])]:
            self.zone.tag_configure(tag, foreground=fg, font=(POLICE, 10))
        self.zone.tag_configure("sous_titre", foreground=C["or_dim"], font=(POLICE, 9))
        self.zone.bind("<Button-1>", lambda e: self.root.after(1, self.saisie.focus_set))
        self.saisie.focus_set()
        self._maj_dock()

    # ── Éléments du livre ───────────────────────────────────────────────────

    def mode_combat(self, nom=None):
        """Pendant un combat, le titre du lieu devient « COMBAT — adversaire » (rouge) ; None le rétablit."""
        self._combat_nom = nom
        try:
            self.root.after(0, self._maj_titre_lieu)
        except Exception:
            pass

    def definir_lieu(self, nom=None):
        """Titre du lieu imposé (scènes de fin) ; None le rétablit. Appelable depuis le thread de jeu."""
        self._lieu_force = (str(nom).upper() if nom else None)
        try:
            self.root.after(0, self._maj_titre_lieu)
        except Exception:
            pass

    def _maj_titre_lieu(self):
        nom = getattr(self, "_combat_nom", None)
        if nom:
            self._titre_lieu.config(text=f"⚔  COMBAT — {str(nom).upper()}  ⚔", fg="#E74C3C")
        else:
            lieu = getattr(self, "_lieu_force", None) or getattr(self, "_zone_aff", "")
            self._titre_lieu.config(text=f"✦  {lieu}  ✦", fg=self.OR)

    def _dessiner_masques(self):
        try:
            pal = self._couleurs()
            for mk, coin in self._masques:
                mk.delete("all")
                r = 8
                ox = 0 if "w" in coin else -r
                oy = 0 if "n" in coin else -r
                mk.create_oval(ox, oy, ox + 2 * r, oy + 2 * r, fill=pal["panel"], outline=pal["panel"])
                mk.lift()
        except Exception:
            pass

    def _orn(self, parent, ligne, haut=12):
        """Filet doré qui s'efface aux extrémités."""
        o = tk.Canvas(parent, height=1, bg=C["fond_barre"], bd=0, highlightthickness=0)
        o.grid(row=ligne, column=0, sticky="ew", padx=16, pady=(haut, 0))
        o.bind("<Configure>", lambda e, c=o: self._dessiner_orn(c))
        self._orns.append(o)
        return ligne + 1

    def _dessiner_orn(self, cv):
        try:
            pal = self._couleurs()
            cv.configure(bg=pal["panel"])
            cv.delete("all")
            L = max(cv.winfo_width(), 4)
            n = 28
            for i in range(n):
                t = 1 - abs((i + .5) / n * 2 - 1)               # 0 aux bords, 1 au centre
                cv.create_line(L * i / n, 0, L * (i + 1) / n + 1, 0, fill=self._m(pal["panel"], self.OR, .53 * t))
        except Exception:
            pass

    def _titre_section(self, parent, texte, ligne, haut=12):
        tk.Label(parent, text="✦  " + self._esp(texte) + "  ✦", bg=C["fond_barre"], fg=self.OR,
                 font=(POLICE, 9, "bold")).grid(row=ligne, column=0, sticky="ew", padx=16, pady=(haut, 0))
        return ligne + 1

    def _petit_texte(self, parent, ligne, hauteur, cap=None):
        t = tk.Text(parent, bg=C["fond_barre"], fg=self.TEXTE, font=(POLICE, 9), height=hauteur,
                    wrap=tk.WORD, bd=0, highlightthickness=0, relief="flat", cursor="arrow",
                    padx=0, pady=0, spacing1=3, state="disabled", selectbackground="#1A3A1A")
        t.grid(row=ligne, column=0, sticky="nsew", padx=16, pady=(12, 0))
        t._cap = cap                                     # hauteur ajustée au contenu (cap = lignes maximum)
        for tag, fg in (("blanc", self.TEXTE), ("dim", self.DIM), ("vert", "#2ECC71"), ("ambre", "#D4AC0D"),
                        ("gris", self.DIM), ("fait", "#6B7A70"), ("titre", self.TEXTE)):
            t.tag_configure(tag, foreground=fg, font=(POLICE, 9))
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
        self._ajuster_hauteur(widget)

    def _ajuster_hauteur(self, t):
        """Le panneau prend la hauteur de son contenu (espacements de 12 px de la maquette, pas d'étirement)."""
        cap = getattr(t, "_cap", None)
        if not cap:
            return
        try:
            t.update_idletasks()
            n = t.count("1.0", "end-1c", "displaylines")
            n = int(n[0]) + 1 if n else 1
            hl = max(10, self._F(POLICE, 9).metrics("linespace"))
            n += int(n * 3 / hl) + 1                    # l'interligne de 3 px compte aussi
            t.configure(height=max(1, min(cap, n)))
        except Exception:
            pass

    def _remplir_sac(self, objets):
        """Sac : une petite icône dessinée devant chaque objet, puis la charge."""
        cle = (tuple(objets), tuple(self._charge_val), str(self._txt_sac.cget("bg")))
        if self._cache_txt.get("sac") == cle:
            return
        self._cache_txt["sac"] = cle
        t = self._txt_sac
        for w in getattr(self, "_icones_sac", []):
            try:
                w.destroy()
            except Exception:
                pass
        self._icones_sac = []
        t.configure(state="normal")
        t.delete("1.0", "end")
        for nom, k, equipe, cat in objets:
            fond = str(t.cget("bg"))                    # même fond que le panneau (il change avec l'heure du jour)
            ic = tk.Canvas(t, width=16, height=14, bg=fond, bd=0, highlightthickness=0)
            _ic_objet(ic, 1, 7, cat, fond)
            self._icones_sac.append(ic)
            t.window_create("end", window=ic, padx=2, align="center")
            t.insert("end", " " + nom + (f" ×{k}" if k > 1 else "") + (" (équipé)" if equipe else "") + "\n", "blanc")
        if not objets:
            t.insert("end", "Le sac est vide.\n", "dim")
        t.insert("end", f"Charge {self._charge_val[0]} / {self._charge_val[1]}", "dim")
        t.configure(state="disabled")
        self._ajuster_hauteur(t)

    def _regler_chip(self, chip, icone, col, texte):
        chip.regler([("ic", icone, col), ("gap", 6), ("t", texte, "#E8DCB5", self._F(POLICE, 10))],
                    fill="#0B1A10", bord=self._chips_style[0], pad=11)

    def _regler_chip_acte(self, acte):
        self._chip_acte.regler([("t", f"ACTE {acte}", "#FFD27A", self._F(POLICE, 10, "bold"))],
                               fill="#0B1A10", bord=self._chips_style[0], pad=11)

    # ── Dock du bas ─────────────────────────────────────────────────────────

    def _construire_dock(self, bas):
        F = self._F
        OR, DIM = self.OR, self.DIM
        fond = self.FOND
        # Choix cliquables (dialogues, combat, « Continuer », Oui / Non) : visibles seulement quand le jeu les propose
        self._bas = bas
        self._choix_cadre = tk.Frame(bas, bg=fond)
        self._choix_vus = None
        self._dock_masque = False
        # « Parler à » + objets de la zone
        ligne = tk.Frame(bas, bg=fond)
        ligne.pack(fill=tk.X, pady=(0, 6))
        self._ligne_parler = ligne
        tk.Label(ligne, text="PARLER À", bg=fond, fg=DIM, font=(POLICE, 9)).pack(side=tk.LEFT, padx=(0, 8))
        self._chips = tk.Frame(ligne, bg=fond)
        self._chips.pack(side=tk.LEFT)
        self._objets_cadre = tk.Frame(ligne, bg=fond)
        self._objets_cadre.pack(side=tk.RIGHT)
        self._objets_noms = None
        self._menu_obj = None
        self._zone_cle = ""
        self.root.bind("<Button-1>", self._fermer_menu_obj, add="+")

        # dock : fond brun sombre, filet doré, coins arrondis
        dk = tk.Frame(bas, bg="#14100A", height=44, highlightthickness=1,
                      highlightbackground=self._m("#14100A", OR, .27))
        dk.pack(fill=tk.X)
        dk.pack_propagate(False)
        self._dock_cadre = dk
        tk.Label(dk, text="ALLER", bg="#14100A", fg=DIM, font=(POLICE, 9)).pack(side=tk.LEFT, padx=(12, 10))
        self._touches_dir = {}
        for lettre, direction in (("N", "nord"), ("O", "ouest"), ("E", "est"), ("S", "sud")):
            k = _Cap(dk, "#14100A", h=30, rayon=6, off=("#0B1A10", self._m("#0B1A10", "#4A5A4F", .6), "#4A5A4F"))
            k.regler([("t", lettre, "#FFD27A", F(POLICE, 11, "bold"))], fill="#2A1A05",
                     bord=self._m("#2A1A05", OR, .6), pad=0, larg_min=30)
            k.pack(side=tk.LEFT, padx=(0, 10))
            k.bind("<Button-1>", lambda e, c=lettre.lower(), d=direction: self._clic_dock(c, d))
            self._touches_dir[direction] = k
        self._lbl_sorties = tk.Label(dk, text="", bg="#14100A", fg=DIM, font=(POLICE, 9))
        self._lbl_sorties.pack(side=tk.LEFT, padx=(0, 12))
        tk.Frame(dk, bg=self._m("#14100A", OR, .27), width=1, height=26).pack(side=tk.LEFT, padx=(0, 10))
        self._boutons = []

        def bouton(cote, glyphe, texte, touche, cmd, chaud=False):
            b = _Cap(dk, "#14100A", h=34, rayon=7, off=("#0B1A10", "#26382C", "#4A5A4F"))
            b.regler([("t", glyphe, OR, F("Segoe UI Symbol", 11)), ("gap", 7), ("t", texte, "#E8DCB5", F(POLICE, 9)),
                      ("gap", 7), ("badge", touche, DIM, F(POLICE, 7))],
                     fill="#14291D", bord=OR if chaud else self._m("#14291D", OR, .33), pad=8)
            b.pack(side=cote, padx=(0, 7) if cote == tk.LEFT else (7, 7))
            b.bind("<Button-1>", lambda e, c=cmd: self._clic_dock(c))
            self._boutons.append(b)
        for glyphe, texte, touche, cmd, chaud in (("◉", "Regarder", "R", "regarder", False), ("❝", "Parler", "P", "parler", True),
                                                  ("▣", "Inventaire", "I", "inventaire", False), ("❖", "Journal", "J", "journal", False),
                                                  ("✦", "Carte", "M", "carte", False)):
            bouton(tk.LEFT, glyphe, texte, touche, cmd, chaud)
        bouton(tk.RIGHT, "⏻", "Quitter", "Q", "quitter")
        bouton(tk.RIGHT, "?", "Aide", "A", "aide")

    # ── Choix cliquables : le dock du bas suit ce que le jeu attend ─────────

    _RE_OPTION = re.compile(r"^\s+(\d+)\.\s+(.+?)\s*$")
    _RE_OPTIONS_LIGNE = re.compile(r"(\d+)\.\s+(.+?)(?=\s{2,}\d+\.\s|\s*$)")

    def _detecter_choix(self):
        """Lit la fin du texte affiché : renvoie (mode, [(valeur à envoyer, libellé)]) ou (None, [])."""
        lignes = []
        for bloc in self._transcript[-40:]:
            for l in str(bloc).split("\n"):
                if "\x1e" in l or "\x1f" in l:
                    l = "".join(m.split("\x1f", 1)[-1] for m in l.split("\x1e"))
                lignes.append(l.rstrip())
        while lignes and not lignes[-1].strip():
            lignes.pop()
        if not lignes:
            return None, []
        forces = getattr(self, "_choix_force", None)
        if forces:                                              # le jeu a donné ses choix (création, tutoriel…)
            return "ligne", list(forces)
        dern = lignes[-1]
        if "[ Entrée pour continuer ]" in dern or "Appuyez sur Entrée" in dern:
            return "ligne", [("", "Continuer")]
        if "(O/N)" in dern or "(o/n)" in dern:
            return "ligne", [("o", "Oui"), ("n", "Non")]
        if re.match(r"^\s*1\.\s", dern):                       # combat : toutes les actions sur une ligne
            trouves = self._RE_OPTIONS_LIGNE.findall(dern)
            if len(trouves) >= 2:
                return "ligne", [(n, f"{n}  {t.strip()}") for n, t in trouves]
        m = re.match(r"^\s*(.*?\?)\s+(1\.\s.*)$", dern)
        if m:                                                    # « Quelle cible ?  1. Sokhna Diaw  2. Rab bu Ñuul » : le nom, pas « Option N »
            trouves = self._RE_OPTIONS_LIGNE.findall(m.group(2))
            if len(trouves) >= 2:
                return "ligne", [(n, t.strip()) for n, t in trouves]
        opts = []
        for l in reversed(lignes[-12:]):
            m = self._RE_OPTION.match(l)
            if not m:
                break
            opts.append((m.group(1), m.group(2)))
        opts.reverse()
        retour = None
        if opts and opts[-1][0] == "0":                          # « 0. Retour » : bouton à part, en fin de rangée
            retour = opts.pop()
        if opts and opts[0][0] == "1" and all(int(o[0]) == i + 1 for i, o in enumerate(opts)):
            res = [(n, f"{n}.  {t}") for n, t in opts]
            if retour:
                res.append(("0", "Retour"))
            return "pile", res
        return None, []

    def _empiler_bas(self, choix_visible):
        """Bas de l'écran : exploration = « parler à / objets » puis dock ; dialogue ou combat = les options prennent la place de « parler à / objets » ; le dock reste dessous, grisé."""
        for w in (self._choix_cadre, self._ligne_parler, self._dock_cadre):
            w.pack_forget()
        if choix_visible:
            self._choix_cadre.pack(fill=tk.X, pady=(0, 6))
        else:
            self._ligne_parler.pack(fill=tk.X, pady=(0, 6))
        self._dock_cadre.pack(fill=tk.X)

    def _maj_choix(self):
        if self._ferme:
            return
        try:
            if self._attend and self.explo:                      # prompt d'exploration : le dock complet revient
                self._choix_vus = None
                for w in self._choix_cadre.winfo_children():
                    w.destroy()
                if self._dock_masque:
                    self._dock_masque = False
                    self._empiler_bas(False)
                return
            if not self._attend:                                  # le jeu écrit : on garde l'état, boutons éteints
                for w in self._choix_cadre.winfo_children():
                    w.configure(fg=self.DIM, cursor="arrow")
                return
            choix = self._detecter_choix()
            if choix == self._choix_vus:
                for w in self._choix_cadre.winfo_children():
                    w.configure(fg="#E8DCB5", cursor="hand2")
                return
            self._choix_vus = choix
            for w in self._choix_cadre.winfo_children():
                w.destroy()
            mode, opts = choix
            if not opts:
                return
            self._dock_masque = True
            self._empiler_bas(True)
            for val, lib in opts:
                if mode == "pile" and val != "0":
                    lib = f"Option {val}"
                b = tk.Label(self._choix_cadre, text=lib, bg="#14291D", fg="#E8DCB5", font=(POLICE, 10),
                             padx=14, pady=6, cursor="hand2",
                             highlightthickness=1, highlightbackground=self._m("#14291D", self.OR, .33))
                b.pack(side=tk.LEFT, padx=(0, 8))
                b.bind("<Enter>", lambda e, w=b: w.configure(bg="#1E3A2A", highlightbackground=self.OR))
                b.bind("<Leave>", lambda e, w=b: w.configure(bg="#14291D", highlightbackground=self._m("#14291D", self.OR, .33)))
                b.bind("<Button-1>", lambda e, v=val: self._clic_choix(v))
        except Exception:
            pass

    def _clic_choix(self, valeur):
        """Un clic équivaut à taper le numéro (ou Entrée) : seulement quand le jeu attend une réponse."""
        if not self._attend:
            return
        self.saisie.delete(0, tk.END)
        self.saisie.insert(0, valeur)
        self._soumettre()
        self.saisie.focus_set()

    def _actif(self):
        return bool(self.explo and self._attend)

    def _maj_dock(self):
        if self._ferme:
            return
        self._maj_choix()
        try:
            actif = self._actif()
            for b in self._boutons:
                b.actif(actif)
            for direction, k in self._touches_dir.items():
                k.actif(actif and direction in self._sorties)
            for c in list(self._chips.winfo_children()) + list(self._objets_cadre.winfo_children()):
                if isinstance(c, _Cap):
                    c.actif(actif)
            if not actif:
                self._fermer_menu_obj()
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

    def _maj_objets(self, noms):
        if noms == self._objets_noms:
            return
        self._objets_noms = noms
        self._fermer_menu_obj()
        for w in self._objets_cadre.winfo_children():
            w.destroy()
        tk.Label(self._objets_cadre, text="OBJETS ICI", bg=self.FOND, fg=self.DIM, font=(POLICE, 9)).pack(side=tk.LEFT, padx=(0, 8))
        if not noms:
            tk.Label(self._objets_cadre, text="aucun", bg=self.FOND, fg=self.DIM, font=(POLICE, 9)).pack(side=tk.LEFT)
        for n in noms:
            c = _Cap(self._objets_cadre, self.FOND, h=22, rayon=11)
            c.regler([("t", n, "#E8DCB5", self._F(POLICE, 9))], fill="#0B1A10",
                     bord=self._m("#0B1A10", self.OR, .40), pad=10)
            c.pack(side=tk.LEFT, padx=(8, 0))
            c.bind("<Button-1>", lambda e, nom=n, w=c: self._ouvrir_menu_obj(nom, w))
        self._maj_dock()

    def _fermer_menu_obj(self, event=None):
        m = self._menu_obj
        if m is None:
            return
        if event is not None:
            w = event.widget
            while w is not None:
                if w is m or w in getattr(self, "_menu_obj_chips", ()):
                    return                              # clic dans le menu ou sur sa pastille : géré ailleurs
                w = getattr(w, "master", None)
        try:
            m.destroy()
        except Exception:
            pass
        self._menu_obj = None

    def _ouvrir_menu_obj(self, nom, chip):
        """Clic sur un objet de la zone : petit menu Examiner / Prendre, seulement quand le jeu attend une commande d'exploration."""
        if not self._actif():
            return
        ouvert = self._menu_obj is not None
        self._fermer_menu_obj()
        if ouvert:
            return
        self._menu_obj_chips = list(self._objets_cadre.winfo_children())
        fond = "#14291D"
        m = tk.Frame(self.root, bg=fond, highlightthickness=1, highlightbackground=self.OR)
        tk.Label(m, text=nom, bg=fond, fg=self.DIM, font=(POLICE, 9), anchor="w", padx=12, pady=3).pack(fill=tk.X)
        mot = nom.split()[0].lower()
        for glyphe, lib, cmds in (("◉", "Examiner", [f"examiner {mot}"]), ("▣", "Prendre", [f"prendre {mot}"])):
            b = tk.Label(m, text=f"{glyphe}   {lib}", bg=fond, fg="#E8DCB5", font=(POLICE, 10), anchor="w",
                         padx=12, pady=3, cursor="hand2")
            b.pack(fill=tk.X)
            b.bind("<Enter>", lambda e, w=b: w.configure(bg="#1E3A2A"))
            b.bind("<Leave>", lambda e, w=b: w.configure(bg=fond))
            b.bind("<Button-1>", lambda e, c=cmds, l=lib: self._action_objet(l, c, mot))
        self._menu_obj = m
        self.root.update_idletasks()
        x = chip.winfo_rootx() - self.root.winfo_rootx() + chip.winfo_width() - m.winfo_reqwidth()
        y = chip.winfo_rooty() - self.root.winfo_rooty() - m.winfo_reqheight() - 6
        m.place(x=max(8, x), y=max(8, y))
        m.lift()

    def _action_objet(self, lib, cmds, mot):
        self._fermer_menu_obj()
        if not self._actif():
            return
        suite = list(cmds)
        if lib == "Prendre" and self._zone_cle == "appartements_damel":
            suite.insert(0, f"examiner {mot}")           # pièce à conviction : on l'examine d'abord, automatiquement
        self._envoyer_suite(suite)

    def _envoyer_suite(self, cmds, essais=0):
        """Envoie les commandes l'une après l'autre : la suivante part quand le jeu attend de nouveau une commande."""
        if not cmds:
            return
        if not self._actif():
            if essais < 80:
                self.root.after(150, lambda: self._envoyer_suite(cmds, essais + 1))
            return
        premiere, reste = cmds[0], cmds[1:]
        self.saisie.delete(0, tk.END)
        self.saisie.insert(0, premiere)
        self._soumettre()
        if reste:
            self.root.after(300, lambda: self._envoyer_suite(reste))

    def _maj_chips(self, noms):
        if noms == self._pnj_presents:
            return
        self._pnj_presents = noms
        for w in self._chips.winfo_children():
            w.destroy()
        if not noms:
            tk.Label(self._chips, text="personne ici", bg=self.FOND, fg=self.DIM, font=(POLICE, 9)).pack(side=tk.LEFT)
        for n in noms:
            c = _Cap(self._chips, self.FOND, h=22, rayon=11)
            c.regler([("t", n, "#E8DCB5", self._F(POLICE, 9))], fill="#0B1A10",
                     bord=self._m("#0B1A10", C["vert"], .33), pad=10)
            c.pack(side=tk.LEFT, padx=(0, 8))
            c.bind("<Button-1>", lambda e, nom=n: self._clic_dock("parler " + nom))
        self._maj_dock()

    def _dessiner_barres(self):
        """PV (cœur, rouge) et XP (étoile, verte) : icône, barre fine arrondie, valeur à droite."""
        try:
            pal = self._couleurs()
            coeur = [12, 21, 4.5, 14, 2.5, 9.5, 5, 6, 8.5, 6, 12, 9, 15.5, 6, 19, 6, 21.5, 9.5, 19.5, 14]
            etoile = [12, 3, 14.6, 8.6, 20.7, 9.3, 16.2, 13.5, 17.4, 19.5, 12, 16.5, 6.6, 19.5, 7.8, 13.5, 3.3, 9.3, 9.4, 8.6]
            for cv, frac, val, c1, c2, ic, cic in (
                    (self._barre_pv, self._pv_val[0] / max(1, self._pv_val[1]), f"{self._pv_val[0]}/{self._pv_val[1]}",
                     "#A82A2A", "#E0526A", coeur, "#E0526A"),
                    (self._barre_xp, self._xp_val[0], self._xp_val[1], "#1E7A44", "#2ECC71", etoile, "#2ECC71")):
                cv.configure(bg=pal["panel"])
                cv.delete("all")
                L = max(cv.winfo_width(), 80); H = max(cv.winfo_height(), 12)
                k = 16 / 24.0
                pts = [(c * k + 0) if i % 2 == 0 else (c * k + (H - 16) / 2) for i, c in enumerate(ic)]
                cv.create_polygon(pts, smooth=(ic is coeur), fill=self._m(pal["panel"], cic, .33), outline=cic, width=1.5)
                tw = self._F(POLICE, 8).measure(val)
                bx0, bx1 = 24, L - tw - 8
                by0, by1 = H / 2 - 4, H / 2 + 4
                _rrect(cv, bx0, by0, bx1, by1, 4, fill="#050805", outline="")
                frac = max(0.0, min(1.0, frac))
                if frac > 0:
                    wfill = max(8, (bx1 - bx0) * frac)
                    n = max(2, int(wfill // 5))
                    _rrect(cv, bx0, by0, bx0 + wfill, by1, 4, fill=self._m(c1, c2, .5), outline="")
                cv.create_text(L, H / 2, anchor="e", text=val, fill=self.DIM, font=self._F(POLICE, 8))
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
        if self._capture is not None:                # la commande écrit dans une fenêtre : rien dans la zone principale
            self._capture.append((texte, tag))
            return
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
        if self._capture is not None or threading.current_thread() is threading.main_thread() or duree <= 0.02 or self._skip:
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
                        self.zone.tag_configure(t, foreground=couleur, font=(POLICE, 10))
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

    def obtenir_commande(self, prompt="> ", purger=True, choix=None):
        self._choix_force = list(choix) if choix else None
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
        self._choix_force = None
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
        """Largeur des pages latérales, proportionnelle à la fenêtre (maquette : 260 et 330 px pour 1280)."""
        if event is not None and event.widget is not self.root:
            return
        try:
            W = self.root.winfo_width()
            for pg, frac, mini, maxi in ((self._pg_g, 260 / 1280.0, 235, 340), (self._pg_d, 330 / 1280.0, 290, 520)):
                larg = int(max(mini, min(maxi, W * frac)))
                if abs(larg - int(pg.cget("width"))) > 2:
                    pg.configure(width=larg)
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
            if getattr(self, "_combat_nom", None) and self._tic % 3 == 0:        # le titre de combat bat comme un cœur
                k = 0.5 + 0.5 * math.sin(time.time() * 5)
                self._titre_lieu.config(fg=self._m("#8A1C1C", "#FF6B5B", k))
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
                if k == pos and en_route and u < .9 and k not in st["init"]:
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
        """Besoins du format 6 : nom, barre fine arrondie, valeur. Vert, jaune dès 50, rouge dès 75."""
        cv = getattr(self, "_besoins", None)
        if cv is None:
            return
        try:
            pal = self._couleurs()
            cv.configure(bg=pal["panel"])
            cv.delete("all")
            L = max(cv.winfo_width(), 160); H = max(cv.winfo_height(), 60)
            poids, maxi = self._charge_val
            maxi = max(1, int(maxi))
            lignes = [("Fatigue", self._besoins_val[0], f"{int(self._besoins_val[0])}/100", _ic_lune, "#8EA6E8"),
                      ("Faim", self._besoins_val[1], f"{int(self._besoins_val[1])}/100", _ic_bol, "#E0A050"),
                      ("Soif", self._besoins_val[2], f"{int(self._besoins_val[2])}/100", _ic_goutte, "#4DA3E0"),
                      ("Charge", poids / maxi * 100, f"{poids}/{maxi}", _ic_sac, "#B8814A")]
            pas = H / 4.0
            fnt, fv = self._F(POLICE, 9), self._F(POLICE, 9)
            xv = L - max(fv.measure("100/100"), fv.measure(f"{poids}/{maxi}")) - 4
            bx0, bx1 = 84, xv - 8
            for i, (nom, v, txt, ico, cic) in enumerate(lignes):
                cy = pas * i + pas / 2
                niv = max(0.0, min(100.0, v))
                ico(cv, 0, cy, cic, pal["panel"])
                cv.create_text(22, cy, anchor="w", text=nom, fill=self.TEXTE, font=fnt)
                _rrect(cv, bx0, cy - 4, bx1, cy + 4, 4, fill="#050805", outline="")
                if niv > 0:
                    w = max(8, (bx1 - bx0) * niv / 100.0)
                    if nom == "Charge":                               # dégradé vert → jaune
                        n = max(2, int(w // 4))
                        for j in range(n):
                            c = self._m("#2E9E4F", "#D4AC0D", j / max(1, n - 1))
                            cv.create_rectangle(bx0 + w * j / n, cy - 3, bx0 + w * (j + 1) / n + 1, cy + 3, fill=c, outline="")
                    else:
                        col = "#C0392B" if niv >= 75 else ("#D4AC0D" if niv >= 50 else "#2E9E4F")
                        _rrect(cv, bx0, cy - 4, bx0 + w, cy + 4, 4, fill=col, outline="")
                cv.create_text(L, cy, anchor="e", text=txt, fill=self.DIM, font=fv)
        except Exception:
            pass

    def _maj_etats(self, personnage):
        """Ligne d'états sous les besoins : saignement, poison, blessure, recherché (en combat comme hors combat)."""
        try:
            etats = []
            if getattr(personnage, "_saigne", 0) > 0:
                etats.append(f"Saignement ({personnage._saigne})")
            if getattr(personnage, "_poison", 0) > 0:
                etats.append(f"Poison ({personnage._poison})")
            if getattr(personnage, "blessure", False):
                etats.append("Blessé")
            if int(getattr(personnage, "recherche", 0)) > 0:
                etats.append(f"Recherché {int(personnage.recherche)}/3")
            pal = self._couleurs()
            self._lbl_etats.config(text="États : " + (" · ".join(etats) if etats else "aucun"),
                                   bg=pal["panel"], fg="#E0604F" if etats else "#8FA08F")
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
        _parcours(self.root)
        try:
            self.zone.configure(bg=pal["panel"])
            for o in self._orns:
                self._dessiner_orn(o)
            self._dessiner_masques()
        except Exception:
            pass
        self._dessiner_besoins()
        self._dessiner_barres()
        self._maj_dock()

    def _couleur_bandeau(self, personnage):
        """Texte doré sur le cadre brun ; rouge sur bande rouge quand il reste deux jours ou moins."""
        try:
            from temps import jours_restants
            if getattr(personnage, "compte_actif", False) and jours_restants(personnage) <= 2:
                return "#4A0F0F", "#FFB0B0"
        except Exception:
            pass
        return self.FOND, "#FFD27A"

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
            d["sorties"] = list(zone["sorties"].keys())
            d["presents"] = [n.replace(" (fermé)", "") for n in monde.presents_de(personnage.zone_actuelle)]
            cat = inv.catalogue if inv is not None else {}
            d["objets"] = [cat[c]["nom"] if c in cat else c for c in zone.get("objets", [])]
        except Exception:
            pass
        try:
            from collections import Counter
            noms = Counter(o["nom"] for o in inv.objets)
            cat = {o["nom"]: _categorie_objet(o) for o in inv.objets}
            d["sac"] = [(n, k, n == inv.arme_equipee or n == inv.armure_equipee, cat.get(n, "materiau")) for n, k in noms.items()]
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
            self._lbl_sorties.config(text=" · ".join(x for x in ("nord", "ouest", "est", "sud") if x in self._sorties))
        if d["presents"] is not None:
            self._maj_chips(list(d["presents"]))
        if d["objets"] is not None:
            self._maj_objets(list(d["objets"]))
        if d["sac"] is not None:
            self._remplir_sac(d["sac"])
        if d["relations"] is not None:
            seg = []
            for nom, rel in d["relations"]:
                tag = {"Allié": "vert", "Confiant": "vert", "Méfiant": "ambre"}.get(rel, "gris")
                seg += [(nom + " · ", "blanc"), (rel, tag), ("\n", "blanc")]
            self._remplir(self._txt_rel, seg or [("Personne ne te connaît encore.", "dim")])
        if d["quetes"] is not None:
            seg = []
            for princ, nom, objs, plus in d["quetes"]:
                seg.append((("★ " if princ else "☆ ") + nom + "\n", "titre"))
                for texte, fait in objs:
                    seg.append((("   ● " if fait else "   ○ ") + texte + "\n", "fait" if fait else "dim"))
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
                xp_val = (frac, f"{personnage.xp}/{haut}")
            else:
                xp_val = (1.0, f"{personnage.xp} (max)")
        except Exception:
            xp_val = (0.0, "0")

        self._besoins_val = (getattr(personnage, "fatigue", 0), getattr(personnage, "faim", 0), getattr(personnage, "soif", 0))
        d = self._instantane(personnage, inventaire, monde)

        def _maj():
            self._pv_val = (personnage.pv, personnage.pv_max)
            self._xp_val = xp_val
            self._dessiner_barres()
            self._dessiner_charge()
            self._dessiner_besoins()
            self._maj_etats(personnage)
            self._lbl_nom.config(text=personnage.nom)
            self._lbl_classe.config(text=f"{personnage.classe} {personnage.race} · Niv.{personnage.niveau}")
            if getattr(self, "_zone_vue", None) != personnage.zone_actuelle:
                self._lieu_force = None            # on a vraiment changé de lieu : le titre imposé par une scène de fin tombe
                self._zone_vue = personnage.zone_actuelle
            self._zone_aff = zone_nom.upper()
            self._zone_cle = personnage.zone_actuelle
            self._maj_titre_lieu()
            self._regler_chip_acte(max(1, int(getattr(personnage, "acte", 1) or 1)))
            if arme is not None:
                self._regler_chip(self._chip_arme, _ic_epee, self.OR, arme)
            self._regler_chip(self._chip_or, _ic_piece, self.OR, f"{personnage.or_pieces} or")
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

    # ── Fenêtres de texte (journal, inventaire, aide, lexique…) ──────────────

    def debut_capture(self):
        """Tout ce que le jeu écrit à partir d'ici est mis de côté, pour une fenêtre (voir fin_capture)."""
        self._capture = []

    def fin_capture(self, titre):
        """Ouvre (ou met à jour) la fenêtre « titre » avec ce qui a été écrit depuis debut_capture."""
        lignes, self._capture = (self._capture or []), None
        for t, _ in lignes:
            self._noter(t)
        if not lignes:
            return
        try:
            self.root.after(0, lambda: self._afficher_fenetre_texte(titre, lignes))
        except Exception:
            pass

    def _afficher_fenetre_texte(self, titre, lignes):
        fen = self._fenetres_texte.get(titre)
        try:
            ok = fen is not None and fen.winfo_exists()
        except Exception:
            ok = False
        if not ok:
            fen = tk.Toplevel(self.root)
            fen.title("DAMEL — " + titre)
            fen.configure(bg=self.FOND)
            fen.geometry("860x700")
            fen.minsize(520, 360)
            self._habiller_fenetre(fen)
            cadre = tk.Frame(fen, bg=self.FOND)
            cadre.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
            ascenseur = tk.Scrollbar(cadre, width=9)
            ascenseur.pack(side=tk.RIGHT, fill=tk.Y)
            zone = tk.Text(cadre, bg=self.zone.cget("bg"), fg=self.zone.cget("fg"), wrap=tk.WORD, bd=0,
                           highlightthickness=0, padx=14, pady=10, font=(POLICE, 10), cursor="arrow",
                           yscrollcommand=ascenseur.set)
            ascenseur.config(command=zone.yview)
            zone.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            for tg in self.zone.tag_names():             # mêmes couleurs que la zone principale
                opts = {}
                for o in ("foreground", "background", "font", "justify", "lmargin1", "lmargin2", "spacing1", "spacing3"):
                    try:
                        v = self.zone.tag_cget(tg, o)
                    except Exception:
                        v = ""
                    if v not in ("", None):
                        opts[o] = v
                if opts:
                    zone.tag_configure(tg, **opts)
            fen._zone_texte = zone
            self._fenetres_texte[titre] = fen
            def _fermer(e=None, t=titre, f=fen):
                self._fenetres_texte.pop(t, None)
                try:
                    f.destroy()
                except Exception:
                    pass
                self.saisie.focus_set()
            fen.protocol("WM_DELETE_WINDOW", _fermer)
            fen.bind("<Escape>", _fermer)
        zone = fen._zone_texte
        zone.configure(state="normal")
        zone.delete("1.0", tk.END)
        for texte, tag in lignes:
            if "\x1e" in texte or "\x1f" in texte:
                for m in texte.split("\x1e"):
                    tg, tx = m.split("\x1f", 1) if "\x1f" in m else (tag, m)
                    zone.insert(tk.END, tx, tg)
                zone.insert(tk.END, "\n", tag)
            else:
                zone.insert(tk.END, texte + "\n", tag)
        zone.configure(state="disabled")
        zone.yview_moveto(0.0)
        fen.deiconify(); fen.lift()
        self.saisie.focus_set()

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

    def _habiller_fenetre(self, win):
        """Icône du jeu et barre de titre aux couleurs du jeu (Windows : mode sombre, couleur brune sur Windows 11)."""
        try:
            from utils import chemin_ressource
            win.iconbitmap(chemin_ressource("damel.ico"))
        except Exception:
            pass
        def _dwm():
            try:
                import sys
                if sys.platform != "win32":
                    return
                import ctypes
                win.update_idletasks()
                hwnd = ctypes.windll.user32.GetParent(win.winfo_id()) or win.winfo_id()
                dwm = ctypes.windll.dwmapi.DwmSetWindowAttribute
                for attr, val in ((20, 1), (19, 1), (35, 0x0009141B), (36, 0x0030A8C8), (34, 0x0020586B)):
                    v = ctypes.c_int(val)
                    dwm(hwnd, attr, ctypes.byref(v), 4)     # mode sombre · couleur, texte et filet de la barre de titre
            except Exception:
                pass
        try:
            win.after(80, _dwm)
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
        fen.configure(bg=self.FOND)
        fen.geometry("940x760")
        fen.minsize(640, 520)
        fen.protocol("WM_DELETE_WINDOW", self._fermer_carte)
        self._fenetre_carte = fen
        self._habiller_fenetre(fen)
        self._canvas_carte = tk.Canvas(fen, bg=self.FOND, highlightthickness=0)
        self._canvas_carte.pack(fill=tk.BOTH, expand=True)
        self._canvas_carte.bind("<Configure>", lambda e: self._dessiner_carte())
        fen.bind("<Escape>", lambda e: self._fermer_carte())
        self._dessiner_carte()
        self._boucle_grande_carte()
        self.saisie.focus_set()

    def _boucle_grande_carte(self):
        """Fait respirer la grande carte (anneau de la position) tant que la fenêtre existe."""
        fen = getattr(self, "_fenetre_carte", None)
        if self._ferme or fen is None:
            return
        try:
            if not fen.winfo_exists():
                return
            self._dessiner_carte()
            fen.after(90, self._boucle_grande_carte)
        except Exception:
            pass

    def _fermer_carte(self):
        fen = getattr(self, "_fenetre_carte", None)
        self._fenetre_carte = None
        if fen is not None:
            try:
                fen.destroy()
            except Exception:
                pass

    def _dessiner_carte(self):
        """Grande carte : même langage que l'interface (cadre de cuir, disques à icône, liens avec durées, brume des zones inconnues)."""
        cv = getattr(self, "_canvas_carte", None)
        d = getattr(self, "_donnees_carte", None)
        if cv is None or d is None or getattr(self, "_fenetre_carte", None) is None:
            return
        try:
            from temps import duree_trajet
        except Exception:
            duree_trajet = None
        try:
            F = self._F
            m = self._m
            OR, DIM = self.OR, self.DIM
            now = time.time()
            cv.delete("all")
            L = max(cv.winfo_width(), 400); H = max(cv.winfo_height(), 400)
            # cuir + panneau intérieur
            _rrect(cv, 6, 6, L - 6, H - 6, 14, fill=self.CUIR, outline="")
            x0, y0, x1, y1 = 20, 20, L - 20, H - 20
            _rrect(cv, x0, y0, x1, y1, 8, fill="#0A1A0A", outline=m("#0A1A0A", OR, .4))
            self._coins(cv, L, H, m("#0A1A0A", OR, .9), n=16, ep=2)
            # titre
            cv.create_text(L / 2, y0 + 26, text="✦  " + self._esp("CARTE DU CAYOR") + "  ✦", fill=OR, font=F(POLICE, 13, "bold"))
            cv.create_text(L / 2, y0 + 48, text=f"Acte {d['acte']}", fill=DIM, font=F(POLICE, 9))
            for i in range(28):
                t = 1 - abs((i + .5) / 28 * 2 - 1)
                cv.create_line(L * .15 + (L * .7) * i / 28, y0 + 62, L * .15 + (L * .7) * (i + 1) / 28 + 1, y0 + 62,
                               fill=m("#0A1A0A", OR, .53 * t))
            # zone de dessin
            gx0, gy0, gx1, gy1 = x0 + 40, y0 + 78, x1 - 40, y1 - 62
            noeuds = d["noeuds"]
            xs = [n["x"] for n in noeuds]; ys = [n["y"] for n in noeuds]
            nx = max(xs) - min(xs) + 1; ny = max(ys) - min(ys) + 1
            cw = (gx1 - gx0) / nx; ch = (gy1 - gy0) / ny
            rayon = max(18, min(cw * 0.20, ch * 0.22, 40))
            centre = lambda n: (gx0 + (n["x"] - min(xs) + 0.5) * cw, gy0 + (n["y"] - min(ys) + 0.5) * ch)
            par_cle = {n["cle"]: n for n in noeuds}
            connus = lambda n: n["etat"] != "inconnue"
            # brume autour des zones connues
            for n in noeuds:
                if connus(n):
                    cx, cy = centre(n)
                    for k in range(5, 0, -1):
                        rr = rayon * (1.3 + k * 0.42)
                        cv.create_oval(cx - rr, cy - rr, cx + rr, cy + rr, fill=m("#0A1A0A", "#2ECC71", 0.022 * (6 - k)), outline="")
            # liens
            for a, b in d["liens"]:
                na, nb = par_cle[a], par_cle[b]
                (xa, ya), (xb, yb) = centre(na), centre(nb)
                sur = connus(na) and connus(nb)
                cv.create_line(xa, ya, xb, yb, fill=m("#0A1A0A", "#2ECC71", .55 if sur else .22), width=2 if sur else 1,
                               dash=() if sur else (4, 5))
                if sur and duree_trajet:
                    try:
                        mn = duree_trajet(a, b)
                        mx, my = (xa + xb) / 2, (ya + yb) / 2
                        t = f"{mn} min"
                        w = F(POLICE, 8).measure(t) + 14
                        _rrect(cv, mx - w / 2, my - 9, mx + w / 2, my + 9, 8, fill="#0F2A18", outline=m("#0F2A18", OR, .5))
                        cv.create_text(mx, my, text=t, fill=OR, font=F(POLICE, 8))
                    except Exception:
                        pass
            # zones
            for n in noeuds:
                cx, cy = centre(n)
                etat = n["etat"]
                nom = n["nom"].replace("Palais Royal de Mbacké", "Palais Royal")
                verrou = n.get("acte", 0) > d["acte"]
                if etat == "inconnue":
                    cv.create_oval(cx - rayon, cy - rayon, cx + rayon, cy + rayon, outline=m("#0A1A0A", "#2ECC71", .35),
                                   dash=(3, 4), fill="#0A1A0A")
                    cv.create_text(cx, cy, text="?", fill=m("#0A1A0A", "#2ECC71", .5), font=F(POLICE, int(rayon * .8), "bold"))
                    cv.create_text(cx, cy + rayon + 12, text="non exploré", fill=m("#0A1A0A", DIM, .6), font=F(POLICE, 8))
                    continue
                if etat == "actuelle":
                    ph = (now % 1.8) / 1.8
                    rp = rayon * (1.0 + 0.7 * ph)
                    cv.create_oval(cx - rp, cy - rp, cx + rp, cy + rp, outline=m("#0A1A0A", "#D03030", .9 * (1 - ph)), width=2)
                    cv.create_oval(cx - rayon - 3, cy - rayon - 3, cx + rayon + 3, cy + rayon + 3, outline="#D03030", width=2)
                    cv.create_oval(cx - rayon, cy - rayon, cx + rayon, cy + rayon, fill="#2A1A05", outline=OR, width=2)
                else:
                    cv.create_oval(cx - rayon, cy - rayon, cx + rayon, cy + rayon, fill="#0F2A18",
                                   outline="#2ECC71", width=2)
                cv.create_text(cx, cy, text=self.ICONES.get(n["cle"], "●"), fill=OR if etat == "actuelle" else "#E8DCB5",
                               font=F("Segoe UI Symbol", int(rayon * .85)))
                cv.create_text(cx, cy + rayon + 14, text=nom, fill=OR if etat == "actuelle" else "#E8DCB5",
                               font=F(POLICE, 10, "bold"), width=cw * .9, justify="center")
                sous = "★ Vous êtes ici" if etat == "actuelle" else "✓ visité"
                if verrou:
                    sous = f"🔒 Acte {n['acte']}"
                if n.get("cle_requise"):
                    sous += "  🗝"
                cv.create_text(cx, cy + rayon + 31, text=sous, fill=OR if etat == "actuelle" else DIM, font=F(POLICE, 8))
            # légende
            leg = "★ position    ✓ visité    ? non exploré    🔒 pas encore accessible    🗝 clé de fer requise"
            cv.create_text(L / 2, y1 - 30, text=leg, fill=DIM, font=F(POLICE, 9))
            cv.create_text(L / 2, y1 - 12, text="Nord en haut · Est à droite   ·   Échap pour fermer", fill=m("#0A1A0A", DIM, .7), font=F(POLICE, 8))
        except Exception:
            pass

    # ── Cycle de vie ──────────────────────────────────────────────────────────

    def lancer(self, fonction_jeu):
        # Démarre le thread de jeu 400ms après Tkinter — laisse le temps
        # à la boucle principale d'être prête avant tout appel à root.after()
        def _depart():
            try:
                self._appliquer_theme(12.0)          # mêmes couleurs que pendant la partie, dès l'écran de départ
                self._maj_objets([])
                self._maj_chips([])
            except Exception:
                pass
        self.root.after(30, _depart)
        self.root.after(400, lambda: threading.Thread(
            target=fonction_jeu, daemon=True).start())
        self.root.mainloop()

    def _fermer(self):
        # Débloquer le thread de jeu s'il attend une saisie, puis fermer
        self._ferme = True
        self._attend = False
        self._file.put("quitter")
        self.root.after(150, self.root.destroy)
