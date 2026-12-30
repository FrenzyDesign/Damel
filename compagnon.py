"""compagnon.py — Compagnon de faction, solitude et appel d'un Rab.

Rejoindre une faction (hors son chef) permet d'emmener un compagnon de combat : il allège les combats
et n'a AUCUN effet sur les fins. Choisir de continuer seul donne +15 % d'XP. La faction des Rab (qui
exige d'être seul) donne l'Appel : un Rab combat pour toi 3 tours, une fois par combat, contre 8 PV.
Un compagnon mis à terre est indisponible jusqu'à une nuit à l'auberge.
"""
from colorama import Fore
from ui import afficher_lent, afficher_message, demander_commande

COMPAGNONS = {
    "ceddos": {"cle": "bakary", "nom": "Bakary Ndiaye", "pv_max": 40, "degats": 5,
               "desc": "un lancier ceddo au regard calme",
               "tech": ("Fer de lance", "Bakary plante sa lance dans la garde de {cible} : {n} dégâts.")},
    "marabouts": {"cle": "souleymane", "nom": "Souleymane Sy", "pv_max": 34, "degats": 3,
                  "desc": "un jeune talibé aux mains marquées d'encre et de poussière",
                  "tech": ("Bénédiction", "Souleymane récite : une chaleur te traverse (+4 PV).")},
    "sans_nom": {"cle": "yaya", "nom": "Yaya l'Ombre", "pv_max": 30, "degats": 4,
                 "desc": "un homme maigre qui connaît toutes les ruelles",
                 "tech": ("Croc-en-jambe", "Yaya glisse un pied : {cible} perd son prochain tour.")},
}


def proposer(personnage, faction):
    c = COMPAGNONS.get(faction)
    if not c:
        return
    afficher_message("", Fore.WHITE)
    afficher_lent(f"  Un membre de ta faction s'approche : {c['nom']}, {c['desc']}.", Fore.YELLOW, delai=0.03)
    afficher_lent(f"  « Je peux marcher avec toi, si tu veux. »", Fore.WHITE, delai=0.03)
    afficher_message(f"  1. L'emmener ({c['nom']} combattra à tes côtés)", Fore.GREEN)
    afficher_message("  2. Continuer seul (+15 % d'XP : le poids de la solitude se paie, et se récompense)", Fore.GREEN)
    while True:
        r = demander_commande().strip()
        if r in ("1", "2"):
            break
    if r == "1":
        personnage.compagnon = {"cle": c["cle"], "nom": c["nom"], "faction": faction, "pv": c["pv_max"],
                                "pv_max": c["pv_max"], "degats": c["degats"], "blesse": False}
        personnage.solitaire = False
        afficher_lent(f"  {c['nom']} hoche la tête et se met en marche derrière toi.", Fore.GREEN, delai=0.03)
    else:
        personnage.compagnon = None
        personnage.solitaire = True
        afficher_lent("  Tu continues seul. Le silence de la route est le tien.", Fore.YELLOW, delai=0.03)


def allie_pour_combat(personnage):
    """Dictionnaire d'allié de combat, ou None."""
    c = getattr(personnage, "compagnon", None)
    if not c or c.get("blesse"):
        return None
    return {"nom": c["nom"], "pv": c["pv"], "pv_max": c["pv_max"], "degats": c["degats"], "protege": False,
            "feyu": False, "bokk_fait": False, "tombe": False, "tour": 0, "n_tech": 0, "soins": 0, "soins_max": 0,
            "generique": True, "faction": c["faction"], "cle_comp": c["cle"]}


def allie_rab():
    return {"nom": "Rab sans nom", "pv": 30, "pv_max": 30, "degats": 8, "protege": False, "feyu": False,
            "bokk_fait": False, "tombe": False, "tour": 0, "n_tech": 0, "soins": 0, "soins_max": 0,
            "generique": True, "faction": "rab", "duree": 3}


def synchroniser(personnage, allies):
    """Après le combat : PV du compagnon sauvegardés ; à terre = indisponible jusqu'à l'auberge."""
    c = getattr(personnage, "compagnon", None)
    if not c:
        return
    for a in allies:
        if a.get("cle_comp") == c["cle"]:
            c["pv"] = max(1, a["pv"])
            if a["tombe"]:
                c["blesse"] = True
                afficher_lent(f"  {c['nom']} est à terre et ne pourra pas combattre avant une nuit à l'auberge.", Fore.YELLOW, delai=0.03)


def repos(personnage):
    c = getattr(personnage, "compagnon", None)
    if c:
        c["pv"] = c["pv_max"]
        if c.get("blesse"):
            c["blesse"] = False
            afficher_lent(f"  {c['nom']} est de nouveau sur pied.", Fore.GREEN, delai=0.03)
