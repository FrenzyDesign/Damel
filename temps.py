"""temps.py — Horloge du Cayor : 24 h, sept jours avant le couronnement.

Le temps se compte en MINUTES (personnage.minutes, depuis minuit du jour 1).
La partie commence au Jour 1, 08h00 ; le couronnement a lieu au Jour 8, 08h00 (7 × 24 h).
Chaque action coûte du temps (voir COUT_ACTION et TRAJETS) ; le temps fait monter la fatigue,
la faim et la soif (besoins.py). Rien ne bloque ici : si le délai est dépassé, on lève un
drapeau que la boucle de jeu lit après chaque commande (temps_est_ecoule).
"""
import math
import json
from colorama import Fore
from ui import afficher_message, afficher_lent, afficher_separateur, demander_commande, pause
from utils import FinDePartie, chemin_ressource

DEBUT = 8 * 60                    # Jour 1, 08h00
FIN = 7 * 1440 + 8 * 60           # Jour 8, 08h00 : le couronnement
JOURS_TOTAL = 7

MOMENTS = [                       # (heure de début, nom)
    (5, "Fajar"), (7, "Matin"), (12, "Midi"), (15, "Après-midi"), (18, "Timis"), (20, "Nuit"),
]
ICONES_MOMENT = {"Fajar": "🌅", "Matin": "☀️", "Midi": "🌞", "Après-midi": "🌤️", "Timis": "🌄", "Nuit": "🌙"}

# ── Durées (minutes) ──────────────────────────────────────────────────────────
COUT_ACTION = {
    "parler_ligne": 1,     # une réplique de PNJ
    "examiner": 3,
    "prendre": 1,
    "objet": 1,
    "combat_tour": 1,
    "forger": 45,
    "acheter": 2,
}

TRAJETS = {                       # durée à pied entre deux zones voisines
    frozenset(("palais_royal", "appartements_damel")): 2,
    frozenset(("palais_royal", "prison_royale")): 2,
    frozenset(("palais_royal", "quartier_nobles")): 10,
    frozenset(("quartier_nobles", "place_marche")): 10,
    frozenset(("place_marche", "auberge")): 10,
    frozenset(("place_marche", "mosquee")): 10,
    frozenset(("place_marche", "quartier_forgerons")): 10,
    frozenset(("mosquee", "route_thies")): 20,
    frozenset(("route_thies", "foret_thies")): 60,
    frozenset(("foret_thies", "hautes_terres")): 90,
    frozenset(("hautes_terres", "bords_fleuve")): 60,
    frozenset(("quartier_forgerons", "port_dakar")): 60,
    frozenset(("port_dakar", "village_lebou")): 15,
    frozenset(("port_dakar", "falaises_dakar")): 45,
    frozenset(("falaises_dakar", "sanctuaire_sokhna")): 40,
}

# Zones « en ville » : sûres, avec auberge et marchands. Les autres : danger croissant.
VILLE = {"palais_royal", "appartements_damel", "prison_royale", "quartier_nobles",
         "place_marche", "auberge", "mosquee", "quartier_forgerons"}
DANGER_ZONE = {                   # multiplicateur de risque quand on s'effondre ou dort dehors
    "route_thies": 0.5, "port_dakar": 0.5, "village_lebou": 0.5,
    "hautes_terres": 1.0, "bords_fleuve": 1.0,
    "foret_thies": 1.5, "falaises_dakar": 1.5, "sanctuaire_sokhna": 2.0,
}

EVENEMENTS = {                    # annoncés à Fajar du jour indiqué
    3: ["  La rumeur gronde au Marché : la Guilde achète les vivres et les prix montent.",
        "  (Chez les marchands, tout coûte 10 % de plus à partir d'aujourd'hui.)"],
    5: ["  La Guilde sort de l'ombre : ses hommes frappent plus fort depuis l'aube.",
        "  (Les ennemis infligent 1 dégât de plus à partir d'aujourd'hui.)"],
    6: ["  Les griots répètent le nom du futur Damel dans les rues. Le palais se prépare à la cérémonie."],
    7: ["  ⚠  DERNIER JOUR. Demain, le couronnement aura lieu — avec ou sans la vérité."],
}


# ── Lecture de l'heure ────────────────────────────────────────────────────────

def minutes_de(personnage):
    return getattr(personnage, "minutes", DEBUT)


def jour_de(personnage):
    return minutes_de(personnage) // 1440 + 1


def heure_de(personnage):
    m = minutes_de(personnage) % 1440
    return m // 60, m % 60


def texte_heure(personnage):
    h, m = heure_de(personnage)
    return f"{h}h{m:02d}"


def moment_de(personnage):
    h = heure_de(personnage)[0]
    nom = "Nuit"
    for debut, n in MOMENTS:
        if h >= debut:
            nom = n
    if h < 5:
        nom = "Nuit"
    return nom


def est_nuit(personnage):
    return moment_de(personnage) == "Nuit"


def en_ville(personnage):
    return personnage.zone_actuelle in VILLE


def jours_restants(personnage):
    """Jours restants, comptés au calendrier : Jour 1 → 7, Jour 2 → 6… Jour 7 → 1 (« dernier jour »).
    (Avant : arrondi au supérieur des 24 h, d'où « Jour 2 : il reste 7 jours » avant 8 h.)"""
    return max(0, JOURS_TOTAL - jour_de(personnage) + 1)


def temps_est_ecoule(personnage):
    return minutes_de(personnage) >= FIN


def annoncer_compte_a_rebours(personnage):
    """Active le bandeau au moment de « Vous avez sept jours. »"""
    personnage.compte_actif = True
    try:
        personnage._rafraichir_hud()
    except Exception:
        pass
    try:                                   # le bandeau clignote ~3 s sur « Vous avez sept jours. »
        from ui import get_interface
        itf = get_interface()
        if itf is not None and hasattr(itf, "clignoter_bandeau"):
            itf.clignoter_bandeau(personnage, 3.0)
    except Exception:
        pass


def texte_bandeau(personnage):
    if not getattr(personnage, "compte_actif", False):
        return ""
    r = jours_restants(personnage)
    j = jour_de(personnage)
    quand = "DERNIER JOUR avant le couronnement" if r <= 1 else f"Couronnement dans {r} jours"
    alertes = [n for b, n in (("fatigue", "fatigue"), ("faim", "faim"), ("soif", "soif"))
               if getattr(personnage, b, 0) >= 75]
    fin = ("  ·  ⚠ " + ", ".join(alertes) + " critique") if alertes else ""
    icone = ICONES_MOMENT.get(moment_de(personnage), "")
    return f"⏳  {quand}  ·  Jour {min(j, JOURS_TOTAL)}/{JOURS_TOTAL}  ·  {icone} {texte_heure(personnage)}{fin}"


# ── Durée d'un trajet, horaires ───────────────────────────────────────────────

def duree_trajet(zone_a, zone_b):
    return TRAJETS.get(frozenset((zone_a, zone_b)), 15)


_HORAIRES = None


def horaires():
    """{cle_pnj: (ouverture, fermeture)} lus dans data/pnj.json (champ « horaires »)."""
    global _HORAIRES
    if _HORAIRES is None:
        try:
            with open(chemin_ressource("data/pnj.json"), encoding="utf-8") as f:
                d = json.load(f)
            d = d.get("pnj", d)
            _HORAIRES = {k: tuple(v["horaires"]) for k, v in d.items() if v.get("horaires")}
        except Exception:
            _HORAIRES = {}
    return _HORAIRES


def est_ouvert(cle_pnj, personnage):
    h = horaires().get(cle_pnj)
    if not h:
        return True
    heure = heure_de(personnage)[0]
    return h[0] <= heure < h[1]


# Où se trouvent certains PNJ selon l'heure : {cle_pnj: (zone_nuit, début_nuit, fin_nuit)}
PNJ_DE_NUIT = {"samba_laobe": ("auberge", 20, 7)}


def maj_presences(personnage, gpnj):
    """Déplace les PNJ qui changent de lieu la nuit (Samba dort à l'auberge)."""
    if gpnj is None:
        return
    h = heure_de(personnage)[0]
    for cle, (zone_nuit, d, f) in PNJ_DE_NUIT.items():
        p = gpnj.pnj.get(cle)
        if p is None:
            continue
        if not hasattr(p, "zone_jour"):
            p.zone_jour = p.zone
        nuit = h >= d or h < f
        cible = zone_nuit if nuit else p.zone_jour
        if p.zone != cible and p.zone in (p.zone_jour, zone_nuit):
            p.zone = cible


# ── Faire passer le temps ─────────────────────────────────────────────────────

def avancer_minutes(personnage, minutes, gpnj=None):
    """Fait passer `minutes` : besoins, annonces (Fajar, Timis, nuit), jours. Ne bloque jamais."""
    if minutes <= 0 or not getattr(personnage, "compte_actif", False):
        return                       # le tutoriel et le prologue ne font pas passer le temps
    t0 = minutes_de(personnage)
    t1 = t0 + int(minutes)
    # on avance par tranches d'une heure pour ne manquer aucune annonce ni aucun besoin
    t = t0
    while t < t1:
        pas = min(60, t1 - t)
        t_suiv = t + pas
        personnage.minutes = t_suiv
        try:
            import besoins
            besoins.passer(personnage, pas)
        except Exception:
            pass
        _annonces(personnage, t, t_suiv)
        t = t_suiv
    maj_presences(personnage, gpnj)
    try:
        personnage._rafraichir_hud()
    except Exception:
        pass


def _franchit(t0, t1, heure):
    """Vrai si on passe `heure` (en heures) entre t0 (exclu) et t1 (inclus)."""
    b = (t0 // 1440) * 1440 + heure * 60
    for k in (b, b + 1440):
        if t0 < k <= t1:
            return True
    return False


def _annonces(personnage, t0, t1):
    if _franchit(t0, t1, 5):
        afficher_message("  L'appel de Fajar monte des minarets : l'aube se lève sur Mbacké.", Fore.YELLOW, mode="info")
    if _franchit(t0, t1, 6):
        j = jour_de(personnage)
        if j > 1 and j <= JOURS_TOTAL + 1 and t1 < FIN:
            _annoncer_jour(personnage, j)
    if _franchit(t0, t1, 18):
        afficher_message("  Le soleil descend : l'appel du Timis résonne. Les étals se vident.", Fore.YELLOW, mode="info")
    if _franchit(t0, t1, 20):
        if personnage.zone_actuelle in VILLE:
            afficher_message("  La nuit tombe sur Mbacké. Les marchands ont fermé.", Fore.YELLOW, mode="info")
        else:
            afficher_message("  ⚠  La nuit tombe. Hors de la ville, bêtes, Rab, soldats et bandits rôdent.", Fore.RED, mode="info")


def _annoncer_jour(personnage, j):
    r = jours_restants(personnage)
    afficher_message("", Fore.WHITE)
    afficher_separateur()
    couleur = Fore.RED if r <= 2 else Fore.YELLOW
    if r <= 1:
        afficher_lent("  ══ UN NOUVEAU JOUR SE LÈVE — IL NE RESTE QUE CE JOUR AVANT LE COURONNEMENT ══", couleur, delai=0.03)
    else:
        afficher_lent(f"  ══ UN NOUVEAU JOUR SE LÈVE — Jour {j} : il reste {r} jours avant le couronnement ══",
                      couleur, delai=0.03)
    for ligne in EVENEMENTS.get(j, []):
        afficher_message(ligne, Fore.YELLOW, mode="lecture")
    afficher_separateur()
    try:
        from music import jouer_son
        jouer_son("act")
    except Exception:
        pass


def passer(personnage, action, n=1, gpnj=None):
    """Raccourci : passer(personnage, 'examiner') ou passer(personnage, 'parler_ligne', 3)."""
    avancer_minutes(personnage, COUT_ACTION.get(action, 1) * n, gpnj)


def avancer_jusqua(personnage, heure_cible, gpnj=None):
    """Passe le temps jusqu'à la prochaine occurrence de `heure_cible` (en heures)."""
    m = minutes_de(personnage) % 1440
    delta = (heure_cible * 60 - m) % 1440
    avancer_minutes(personnage, delta or 1440, gpnj)


# ── Prix et ennemis selon les jours ───────────────────────────────────────────

def facteur_prix_jour(personnage):
    return 0.10 if jour_de(personnage) >= 3 else 0.0


def bonus_degats_ennemis(personnage):
    b = 1 if jour_de(personnage) >= 5 else 0
    if est_nuit(personnage) and not en_ville(personnage):
        b += 1                                   # la nuit, hors de la ville, tout frappe plus fort
    return b


# ── Fin par le temps ──────────────────────────────────────────────────────────

def scene_couronnement(personnage, monde=None):
    """Fin si les sept jours s'écoulent sans que l'enquête ait abouti."""
    afficher_message("", Fore.WHITE)
    afficher_separateur()
    try:
        from music import arreter_musique, jouer_son
        arreter_musique(300)
        jouer_son("rire_demon", 0.9)
    except Exception:
        pass
    afficher_lent("  ✦ FIN — LE COURONNEMENT ✦", Fore.RED, delai=0.05)
    afficher_separateur()
    for l in [
        "  Le septième jour s'achève. Les tambours résonnent dans tout Mbacké.",
        "  Sans preuve, sans coupable, le conseil couronne celui que l'on lui désigne :",
        "  Noble Amadou, un Damel de paille, sans visage et sans volonté.",
        "  Dans la foule, une silhouette en boubou indigo sourit. Les cauris tintent dans ses cheveux.",
        "  Le Cayor a un nouveau Damel — et c'est elle, derrière lui, qui tient le pouvoir.",
    ]:
        afficher_message(l, Fore.WHITE, mode="lecture")
        pause(0.5)
    afficher_message("", Fore.WHITE)
    try:
        from jeu import _enregistrer_fin, _fins_vues, _fins_du_personnage
        _enregistrer_fin("couronnement")
        vues = _fins_vues()
        noms = [f"{n}. {t if c in vues else '???'}" for c, (n, t, _) in _fins_du_personnage(personnage)]
        noms.append("☠ Le Couronnement")
        afficher_message("  Fins découvertes : " + "  ·  ".join(noms), Fore.CYAN)
    except Exception:
        pass


def temps_ecoule(personnage, monde, inventaire, journal, gq, gpnj):
    """Gère la fin par le temps. Retourne 'recharge' si la partie est rechargée, sinon lève FinDePartie."""
    scene_couronnement(personnage, monde)
    diff = getattr(personnage, "difficulte", "Guerrier")
    if diff in ("Initié", "Guerrier"):
        try:
            import sauvegarde
            if sauvegarde.sauvegarde_existe():
                afficher_lent("  Recharger ta dernière sauvegarde pour reprendre l'enquête ? (O/N)", Fore.YELLOW, delai=0.03)
                if demander_commande().strip().lower() in ("o", "oui"):
                    if sauvegarde.recharger_en_place(personnage, monde, inventaire, journal, gq, gpnj):
                        afficher_message("  Le temps remonte. Il te reste de quoi enquêter.", Fore.GREEN)
                        return "recharge"
        except Exception:
            pass
    raise FinDePartie("couronnement")
