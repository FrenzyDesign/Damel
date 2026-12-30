"""enquete.py — Tableau de l'enquête : suspects, alibis, contradictions, accusation.

Le tableau ne montre que ce que tu as appris : un suspect n'apparaît qu'une fois interrogé.
Accuser sans preuve coûte (confiance, temps) mais ne ferme jamais la quête principale.
"""
from colorama import Fore
from ui import afficher_message, afficher_lent, afficher_separateur

SUSPECTS = {
    "samba_laobe": {
        "nom": "Samba Laobé",
        "mobile": "Il haïssait le Damel pour avoir fait fermer son atelier.",
        "alibi": "Il dit avoir tissé toute la nuit ; ses voisins ne l'ont pas vu.",
        "contradiction": {
            "ceddos": "Les Ceddos jurent qu'il n'oserait jamais lever la main sur un Damel.",
            "marabouts": "Les Marabouts le disent trop pieux pour une telle chose.",
            "sans_nom": "Chez les Sans-nom, on murmure qu'il a de l'argent d'origine douteuse.",
        },
    },
    "commandant_ibrahima": {
        "nom": "Commandant Ibrahima",
        "mobile": "Il commandait la garde ; une faute de sa part l'aurait déshonoré.",
        "alibi": "Il était aux portes de la ville ; plusieurs gardes le confirment.",
        "contradiction": {
            "ceddos": "Les Ceddos le respectent : il ne fuit jamais devant l'ennemi.",
            "marabouts": "Les Marabouts lui reprochent d'avoir laissé la clé à d'autres mains.",
            "sans_nom": "Les Sans-nom disent qu'il ferme les yeux sur beaucoup de choses.",
        },
    },
    "servante_rokhaya": {
        "nom": "Servante Rokhaya",
        "mobile": "Elle a servi le Damel jusqu'à la fin ; aucun mobile connu.",
        "alibi": "Elle dormait dans la cuisine, réveillée par un cri.",
        "contradiction": {
            "ceddos": "Les Ceddos la jugent trop craintive pour mentir.",
            "marabouts": "Les Marabouts disent qu'elle prie chaque nuit pour le Damel.",
            "sans_nom": "Les Sans-nom pensent qu'elle a vu plus qu'elle n'ose dire.",
        },
    },
    "noble_amadou": {
        "nom": "Noble Amadou",
        "mobile": "Il convoitait les terres du Damel.",
        "alibi": "Il prétend avoir passé la nuit chez des parents, hors des murs.",
        "contradiction": {
            "ceddos": "Les Ceddos disent qu'il n'a jamais tenu une lance.",
            "marabouts": "Les Marabouts l'accusent d'avoir acheté des protections.",
            "sans_nom": "Les Sans-nom l'ont vu à la porte nord après le coucher du soleil.",
        },
    },
    "prisonnier_ibou": {
        "nom": "Ibou",
        "mobile": "On l'accuse parce qu'il était là, enchaîné, à portée de main.",
        "alibi": "Il était en prison : un témoin plutôt qu'un coupable.",
        "contradiction": {},
    },
}


def _interroge(gpnj, cle):
    p = gpnj.pnj.get(cle) if gpnj else None
    return bool(p and getattr(p, "options_utilisees", None))


def interroges(gpnj):
    return [c for c in SUSPECTS if _interroge(gpnj, c)]


def afficher_tableau(personnage, gpnj):
    afficher_separateur()
    afficher_lent("  TABLEAU DE L'ENQUÊTE", Fore.YELLOW, delai=0.03)
    afficher_separateur()
    ints = interroges(gpnj)
    if not ints:
        afficher_message("  Rien encore : interroge d'abord ceux qui étaient au palais cette nuit-là.", Fore.WHITE)
        afficher_separateur()
        return
    fac = getattr(personnage, "faction", None)
    for c in ints:
        s = SUSPECTS[c]
        afficher_message(f"  ◆ {s['nom']}", Fore.YELLOW)
        afficher_message(f"      Mobile : {s['mobile']}", Fore.WHITE)
        afficher_message(f"      Alibi  : {s['alibi']}", Fore.WHITE)
        if fac and fac in s["contradiction"]:
            afficher_message(f"      Ton camp dit : {s['contradiction'][fac]}", Fore.GREEN)
        afficher_message("", Fore.WHITE)
    restants = len(SUSPECTS) - len(ints)
    if restants > 0:
        afficher_message(f"  ○ {restants} personne(s) pas encore interrogée(s).", Fore.WHITE)
    if len(ints) >= 3:
        afficher_message("  Tu peux ACCUSER [nom] — mais attention : sans preuve, cela se paie.", Fore.RED)
    afficher_separateur()


def accuser(nom_saisi, personnage, gpnj, gq):
    ints = interroges(gpnj)
    if len(ints) < 3:
        afficher_message("  Tu n'as pas assez d'éléments pour accuser qui que ce soit (3 personnes interrogées au moins).", Fore.RED)
        return
    cible = None
    for c in ints:
        if nom_saisi and (nom_saisi in SUSPECTS[c]["nom"].lower() or nom_saisi in c):
            cible = c
            break
    if not cible:
        afficher_message("  Accuser qui ? Exemple : ACCUSER SAMBA  (voir ENQUETE)", Fore.YELLOW)
        return
    if getattr(personnage, "_accuse", None) and cible in personnage._accuse:
        afficher_message("  Tu as déjà porté cette accusation : on ne te croira plus.", Fore.RED)
        return
    if not hasattr(personnage, "_accuse") or personnage._accuse is None:
        personnage._accuse = []
    personnage._accuse.append(cible)
    p = gpnj.pnj[cible]
    s = SUSPECTS[cible]
    afficher_message("", Fore.WHITE)
    afficher_lent(f"  Tu désignes {s['nom']} devant les témoins.", Fore.YELLOW, delai=0.03)
    afficher_lent("  Le silence tombe… mais aucune preuve ne soutient ta parole.", Fore.RED, delai=0.03)
    afficher_lent(f"  {s['nom']} te regarde avec un mélange de colère et de déception.", Fore.RED, delai=0.03)
    ordre = ["Inconnu", "Méfiant", "Neutre", "Confiant", "Allié"]
    if p.relation in ordre and ordre.index(p.relation) > 1:
        ancienne = p.relation
        p.relation = ordre[ordre.index(p.relation) - 1]
        afficher_lent(f"  → Relation avec {p.nom} : {ancienne} → {p.relation}", Fore.RED, delai=0.03)
    try:
        import temps
        temps.avancer_minutes(personnage, 90, gpnj)
        afficher_lent("  La dispute et les explications te prennent une heure et demie.", Fore.WHITE, delai=0.03)
    except Exception:
        pass
    afficher_lent("  Une certitude demeure : le vrai coupable est ailleurs. L'enquête continue.", Fore.YELLOW, delai=0.03)
