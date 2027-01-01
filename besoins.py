"""besoins.py — Fatigue, faim, soif, sommeil et effondrements.

Chaque besoin va de 0 (bien) à 100. Il monte avec le temps (temps.avancer_minutes), plus vite
hors de la ville et plus vite aux difficultés élevées. Paliers : Gêné (50), Critique (75), 100.
  - fatigue ≥ 75 : -1 dégât ; fatigue = 100 : effondrement (traité par traiter()).
  - faim / soif ≥ 75 : perte de PV à chaque heure (on ne meurt jamais de faim : on s'évanouit à 1 PV).
"""
import random
from colorama import Fore
from ui import afficher_message, afficher_lent, afficher_separateur, demander_commande, pause

TAUX_HEURE = {"fatigue": 4.2, "faim": 4.0, "soif": 6.0}
VITESSE = {"Initié": 0.7, "Guerrier": 1.0, "Damel": 1.3}
HORS_VILLE = 1.3                                   # on se fatigue plus dehors
PV_PAR_HEURE = {"Initié": 1, "Guerrier": 2, "Damel": 3}
RECUP_DEHORS = {"Initié": 0.6, "Guerrier": 0.5, "Damel": 0.4}
RISQUE_OBJET = {"Initié": 0.10, "Guerrier": 0.25, "Damel": 0.40}
RISQUE_ENNEMI = {"Initié": 0.10, "Guerrier": 0.25, "Damel": 0.40}
PRIX_AUBERGE = {"Initié": 0, "Guerrier": 5, "Damel": 10}
RECUP_SOMMEIL_HEURE = 14.0                         # fatigue récupérée par heure de sommeil

GENE, CRITIQUE, MAXI = 50, 75, 100
NOMS = {"fatigue": "Fatigue", "faim": "Faim", "soif": "Soif"}
MSG_GENE = {
    "fatigue": "  Tu commences à sentir la fatigue dans tes jambes. Tape DORMIR : à l'auberge (lit de Mariama, gratuit en Initié, 5 ou 10 or ensuite) ou en camp dehors, plus risqué.",
    "faim": "  Ton ventre gronde. Tape MANGER (ou MANGER + nom d'un aliment) : il faut un aliment dans ton sac ; à l'auberge, Mariama te sert un repas directement (thiéboudienne 12 or, thiéré 3 or).",
    "soif": "  Ta gorge est sèche. Tape BOIRE : c'est gratuit en ville et aux points d'eau (marché, mosquée, forges, auberge, port, village Lébou, bords du fleuve) ; ailleurs, il te faut une calebasse d'eau dans ton sac.",
}
MSG_CRITIQUE = {
    "fatigue": "  ⚠  FATIGUE CRITIQUE : tes gestes ralentissent (-1 dégât) et tu t'effondreras à 100. Tape DORMIR (auberge de préférence) avant qu'il soit trop tard !",
    "faim": "  ⚠  FAIM CRITIQUE : tes PV baissent chaque heure. Tape MANGER (aliment du sac, ou repas chez Mariama à l'auberge) !",
    "soif": "  ⚠  SOIF CRITIQUE : tes PV baissent chaque heure. Tape BOIRE (gratuit en ville et aux points d'eau, sinon une calebasse d'eau) !",
}


def _diff(p):
    return getattr(p, "difficulte", "Guerrier")


def etat(p, besoin):
    v = getattr(p, besoin, 0)
    return 3 if v >= MAXI else 2 if v >= CRITIQUE else 1 if v >= GENE else 0


def fatigue_critique(p):
    return getattr(p, "fatigue", 0) >= CRITIQUE


def libelle(p, besoin):
    return ["Bien", "Gêné", "Critique", "Épuisé"][etat(p, besoin)]


def passer(p, minutes):
    """Appelé par temps.avancer_minutes (par tranche d'une heure au plus)."""
    from temps import en_ville
    h = minutes / 60.0
    mult = VITESSE.get(_diff(p), 1.0) * (1.0 if en_ville(p) else HORS_VILLE)
    dort = getattr(p, "_dort", False)
    for b, taux in TAUX_HEURE.items():
        f = mult * (0.5 if dort and b != "fatigue" else 1.0)
        if b == "fatigue" and dort:
            continue                               # le sommeil la réduit (voir dormir)
        setattr(p, b, min(MAXI, getattr(p, b, 0) + taux * h * f))
    # perte de PV par la faim ou la soif critiques
    perte = 0
    for b in ("faim", "soif"):
        if getattr(p, b, 0) >= CRITIQUE:
            perte += PV_PAR_HEURE.get(_diff(p), 2) * h
    if perte >= 0.5 and p.pv > 1:
        p.prendre_degats(min(int(round(perte)), p.pv - 1))
        afficher_message("  Tes forces déclinent (-PV : faim ou soif).", Fore.RED, mode="info")
    # récupération lente en ville : 1 PV toutes les 30 minutes (pas si faim ou soif critiques, pas pendant le sommeil qui soigne déjà)
    if en_ville(p) and not dort and perte == 0 and 0 < p.pv < p.pv_max:
        p._regen_frac = getattr(p, "_regen_frac", 0.0) + h * 2.0
        gain = int(p._regen_frac)
        if gain >= 1:
            p._regen_frac -= gain
            p.pv = min(p.pv_max, p.pv + gain)
    if perte > 0 and p.pv <= 1:
        p.pv = 1
        p._effondrement = getattr(p, "_effondrement", None) or "faim"
    _signaler(p)
    if getattr(p, "fatigue", 0) >= MAXI:
        p._effondrement = "fatigue"


def _signaler(p):
    niv = getattr(p, "_niveau_besoin", None)
    if niv is None:
        niv = p._niveau_besoin = {"fatigue": 0, "faim": 0, "soif": 0}
    for b in ("fatigue", "faim", "soif"):
        n = min(2, etat(p, b))
        if n > niv.get(b, 0):
            afficher_message((MSG_CRITIQUE if n == 2 else MSG_GENE)[b], Fore.RED if n == 2 else Fore.YELLOW, mode="info")
            try:
                from music import jouer_son
                jouer_son("check")
            except Exception:
                pass
        niv[b] = n
    try:
        p._rafraichir_hud()
    except Exception:
        pass


def manger(p, valeur):
    p.faim = max(0, p.faim - valeur)
    _signaler(p)


def boire(p, valeur):
    p.soif = max(0, p.soif - valeur)
    _signaler(p)


def reposer(p, valeur):
    """Un peu de repos hors sommeil (Ataya…)."""
    p.fatigue = max(0, p.fatigue - valeur)
    _signaler(p)


# ── Sommeil ───────────────────────────────────────────────────────────────────

def _dormir(p, heures, recup_fatigue=1.0, recup_pv=1.0, gpnj=None):
    from temps import avancer_minutes
    p._dort = True
    try:
        avancer_minutes(p, int(heures * 60), gpnj)
    finally:
        p._dort = False
    p.fatigue = max(0, p.fatigue - RECUP_SOMMEIL_HEURE * heures * recup_fatigue)
    gain = int(p.pv_max * min(1.0, heures / 6.0) * recup_pv)
    p.soigner(gain) if gain > 0 else None
    p._effondrement = None
    _signaler(p)


def soigner_blessure(p, motif="auberge"):
    if getattr(p, "blessure", False):
        p.blessure = False
        afficher_lent("  Ta plaie est enfin refermée.", Fore.GREEN, delai=0.03)


def dormir_auberge(p, monde, inventaire, gpnj=None):
    """Commande DORMIR / REPOS à l'auberge : gratuit en Initié, payant ensuite."""
    from temps import texte_heure
    prix = PRIX_AUBERGE.get(_diff(p), 5)
    prix = p.prix_ajuste(prix) if prix else 0
    afficher_lent("  Mariama te montre un lit de nattes derrière le comptoir.", Fore.WHITE, delai=0.03)
    cout = "gratuit" if prix == 0 else f"{prix} or"
    afficher_message(f"  Combien de temps veux-tu dormir ? ({cout})  — il est {texte_heure(p)}", Fore.YELLOW, mode="info")
    afficher_message("  1. Une sieste de 3 heures", Fore.GREEN, mode="liste")
    afficher_message("  2. Une nuit de 8 heures", Fore.GREEN, mode="liste")
    afficher_message("  3. Jusqu'à l'aube (Fajar)", Fore.GREEN, mode="liste")
    afficher_message("  4. Finalement non", Fore.WHITE, mode="liste")
    while True:
        c = demander_commande().strip().lower()
        if c in ("1", "2", "3"):
            break
        if c in ("4", "non", "q", "n"):
            afficher_message("  Tu renonces à dormir.", Fore.WHITE)
            return False
        afficher_message("  Choix invalide.", Fore.RED)
    if prix and p.or_pieces < prix:
        afficher_message(f"  Mariama : \"Il me faut {prix} pièces, soldat. Les lits ne sont pas gratuits.\"", Fore.RED)
        return False
    if c == "1":
        h = 3
    elif c == "2":
        h = 8
    else:
        m = p.minutes % 1440
        delta = (5 * 60 - m) % 1440
        h = max(60, delta) / 60.0
    if prix:
        p.or_pieces -= prix
    _dormir(p, h, gpnj=gpnj)
    soigner_blessure(p)
    try:
        import compagnon
        compagnon.repos(p)
    except Exception:
        pass
    afficher_lent(f"  Tu te réveilles reposé. Il est {texte_heure(p)}. PV : {p.pv}/{p.pv_max}.", Fore.GREEN, delai=0.03)
    afficher_message("  (N'oublie pas SAUVEGARDER.)", Fore.YELLOW)
    return True


def dormir_dehors(p, monde, inventaire, gpnj=None, heures=5, volontaire=False, journal=None, gq=None):
    """Sommeil hors de l'auberge : mauvais repos, risque de vol et de mauvaise rencontre."""
    from temps import DANGER_ZONE, texte_heure
    d = _diff(p)
    danger = DANGER_ZONE.get(p.zone_actuelle, 1.0)
    afficher_lent("  Tu t'écroules dans l'herbe, la tête sur ton sac..." if not volontaire
                  else "  Tu t'étends à même le sol, une main sur ton arme.", Fore.WHITE, delai=0.03)
    _dormir(p, heures, recup_fatigue=RECUP_DEHORS.get(d, 0.5), recup_pv=RECUP_DEHORS.get(d, 0.5), gpnj=gpnj)
    afficher_lent(f"  Tu te réveilles courbaturé. Il est {texte_heure(p)}.", Fore.YELLOW, delai=0.03)
    if random.random() < RISQUE_OBJET.get(d, 0.25) * danger:
        _vol_pendant_sommeil(p, inventaire)
    if random.random() < RISQUE_ENNEMI.get(d, 0.25) * danger:
        return _reveil_en_danger(p, monde, inventaire)
    return "ok"


def _vol_pendant_sommeil(p, inventaire):
    candidats = [o for o in inventaire.objets if not o.get("objet_quete") and o["nom"] not in
                 (inventaire.arme_equipee, inventaire.armure_equipee)]
    if not candidats:
        return
    o = random.choice(candidats)
    inventaire.objets.remove(o)
    inventaire.poids_actuel = max(0, inventaire.poids_actuel - o["poids"])
    afficher_message(f"  ⚠  Pendant ton sommeil, quelqu'un t'a volé : {o['nom']} !", Fore.RED, mode="info")
    try:
        from music import jouer_son
        jouer_son("drop")
    except Exception:
        pass


def _reveil_en_danger(p, monde, inventaire):
    from temps import est_nuit
    import rencontres
    cle = rencontres.tirer_ennemi(p, force=True)
    if not cle:
        return "ok"
    afficher_message("  ⚠  Un bruit t'arrache au sommeil : un ennemi est sur toi !", Fore.RED, mode="info")
    from combat import combat as lancer_combat
    res = lancer_combat(p, cle, inventaire)
    if res in ("defaite", "sauvegarde", "mort_permanente", "evanoui"):
        monde.gerer_defaite(p, res)
    return res


# ── Effondrement ──────────────────────────────────────────────────────────────

def effondrement(p, monde, inventaire, journal=None, gq=None, gpnj=None):
    from temps import en_ville, texte_heure
    cause = getattr(p, "_effondrement", None) or "fatigue"
    p._effondrement = None
    try:
        from music import jouer_son, arreter_musique
        arreter_musique(300)
        jouer_son("ecroulement_joueur", 0.9)
    except Exception:
        pass
    afficher_message("", Fore.WHITE)
    afficher_separateur()
    afficher_lent("  ✦ TU T'ÉCROULES ✦", Fore.RED, delai=0.05)
    raison = {"fatigue": "L'épuisement te fauche : tes jambes cèdent.",
              "faim": "La faim et la soif te vident : tout devient noir."}[cause if cause in ("fatigue", "faim") else "fatigue"]
    afficher_lent("  " + raison.strip(), Fore.WHITE, delai=0.03)
    if en_ville(p):
        afficher_lent("  Des passants te reconnaissent et te portent jusqu'à l'auberge de Mariama.", Fore.WHITE, delai=0.03)
        p.zone_actuelle = "auberge"
        prix = PRIX_AUBERGE.get(_diff(p), 5)
        if prix:
            pris = min(prix, p.or_pieces)
            p.or_pieces -= pris
            afficher_message(f"  Mariama prend {pris} pièces pour le lit et la soupe.", Fore.YELLOW, mode="info")
        _dormir(p, 6, gpnj=gpnj)
        p.faim = min(p.faim, 55)
        p.soif = min(p.soif, 45)
        try:
            from music import musique_de_zone
            musique_de_zone("auberge")
        except Exception:
            pass
        afficher_lent(f"  Tu rouvres les yeux dans un lit. Il est {texte_heure(p)}.", Fore.GREEN, delai=0.03)
        res = "ok"
    else:
        res = dormir_dehors(p, monde, inventaire, gpnj, heures=5, volontaire=False, journal=journal, gq=gq)
        p.faim = min(p.faim, 70)
        p.soif = min(p.soif, 60)
    afficher_separateur()
    try:
        monde.afficher_zone(p.zone_actuelle)
    except Exception:
        pass
    return res


def traiter(p, monde, inventaire, journal, gq, gpnj):
    """À appeler après chaque commande : fin du temps, effondrement. Retourne 'recharge' si la partie est rechargée."""
    import temps
    if temps.temps_est_ecoule(p):
        r = temps.temps_ecoule(p, monde, inventaire, journal, gq, gpnj)
        if r == "recharge":
            monde.afficher_zone(p.zone_actuelle)
            return "recharge"
    if getattr(p, "_effondrement", None):
        effondrement(p, monde, inventaire, journal, gq, gpnj)
        if temps.temps_est_ecoule(p):
            return traiter(p, monde, inventaire, journal, gq, gpnj)
    return "ok"
