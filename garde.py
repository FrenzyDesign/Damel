"""garde.py — Statut « recherché » auprès de la garde, arrestation et évasion de la Prison Royale.

Niveaux : 0 (rien) à 3. Monte si tu fuis devant un garde ou que tu en abats un.
Baisse d'un niveau par jour. Si le Commandant Ibrahima est ton allié, sa garde ne te touche pas.
Une arrestation coûte du temps et de l'or, jamais l'accès à la quête principale.
"""
import random
from colorama import Fore
from ui import afficher_lent, afficher_message, demander_commande

GARDES = ("soldat_ronde", "garde_palais")
ZONES_CONTROLE = ("place_marche", "quartier_nobles", "quartier_forgerons", "mosquee", "auberge")


def _ibrahima_allie(gpnj):
    p = gpnj.pnj.get("commandant_ibrahima") if gpnj else None
    return bool(p and p.relation == "Allié")


def niveau(personnage):
    return int(getattr(personnage, "recherche", 0))


def monter(personnage, motif):
    n = niveau(personnage)
    if n >= 3:
        return
    personnage.recherche = n + 1
    personnage._recherche_jour = _jour(personnage)
    afficher_lent(f"  ⚠ Tu es désormais RECHERCHÉ par la garde ({personnage.recherche}/3) : {motif}.", Fore.RED, delai=0.03)


def _jour(personnage):
    try:
        import temps
        return temps.jour_de(personnage)
    except Exception:
        return 1


def decroitre(personnage):
    n = niveau(personnage)
    if n > 0 and _jour(personnage) > getattr(personnage, "_recherche_jour", 0):
        personnage.recherche = n - 1
        personnage._recherche_jour = _jour(personnage)
        if personnage.recherche == 0:
            afficher_lent("  La garde a fini par t'oublier : tu n'es plus recherché.", Fore.GREEN, delai=0.03)


def apres_combat(personnage, cle_monstre, resultat):
    suivi = getattr(personnage, "suivi", None)
    if suivi is None:
        suivi = personnage.suivi = {}
    suivi["combats"] = suivi.get("combats", 0) + 1
    if resultat == "victoire":
        suivi["victoires"] = suivi.get("victoires", 0) + 1
    elif resultat == "fuite":
        suivi["fuites"] = suivi.get("fuites", 0) + 1
    elif resultat in ("defaite", "evanoui"):
        suivi["defaites"] = suivi.get("defaites", 0) + 1
    if cle_monstre in GARDES and resultat in ("fuite", "victoire") and not getattr(personnage, "_defense_legitime", False):
        monter(personnage, "tu as fui la garde" if resultat == "fuite" else "tu as blessé des hommes du Damel")


def controle(personnage, monde, inventaire, gpnj, zone):
    """Appelé à l'arrivée dans une zone de la ville. Retourne un résultat de combat de défaite, sinon None."""
    decroitre(personnage)
    n = niveau(personnage)
    if n <= 0 or zone not in ZONES_CONTROLE:
        return None
    if _ibrahima_allie(gpnj):
        return None
    if random.random() > 0.25 * n:
        return None
    afficher_message("", Fore.WHITE)
    afficher_lent("  Une patrouille te barre la route : « Au nom du Damel, arrête-toi ! »", Fore.RED, delai=0.03)
    afficher_message("  1. Payer 8 or pour qu'ils ferment les yeux   2. Te battre   3. Tenter de leur échapper (DEX)   4. Te rendre", Fore.GREEN)
    while True:
        c = demander_commande().strip()
        if c in ("1", "2", "3", "4"):
            break
    if c == "1":
        if personnage.or_pieces >= 8:
            personnage.or_pieces -= 8
            afficher_lent("  Ils empochent sans un mot et se détournent. (−8 or)", Fore.YELLOW, delai=0.03)
            return None
        afficher_lent("  Tu n'as pas assez d'or : ils s'énervent.", Fore.RED, delai=0.03)
        c = "2"
    if c == "3":
        de = random.randint(1, 20) + personnage.calculer_modificateur("DEX")
        dd = 11 + n
        afficher_lent(f"  [DEX : {de} contre {dd}]", Fore.GREEN if de >= dd else Fore.RED, delai=0.02)
        if de >= dd:
            afficher_lent("  Tu t'engouffres dans une ruelle : ils perdent ta trace.", Fore.GREEN, delai=0.03)
            return None
        afficher_lent("  Ils te rattrapent.", Fore.RED, delai=0.03)
        return arrestation(personnage, monde, inventaire, gpnj)
    if c == "2":
        from combat import combat as lancer
        res = lancer(personnage, "soldat_ronde", inventaire)
        if res in ("defaite", "sauvegarde", "mort_permanente", "evanoui"):
            return res
        if res == "victoire":
            monter(personnage, "tu as abattu un garde")
            return None
        return None
    return arrestation(personnage, monde, inventaire, gpnj)


def arrestation(personnage, monde, inventaire, gpnj):
    import temps
    afficher_lent("  On te saisit, on te passe les fers. Le soldat te jette dans une cellule de la Prison Royale.", Fore.RED, delai=0.03)
    perte = min(personnage.or_pieces, 10)
    personnage.or_pieces -= perte
    if perte:
        afficher_lent(f"  On te prend {perte} or « pour les frais ».", Fore.RED, delai=0.03)
    personnage.zone_actuelle = "prison_royale"
    temps.avancer_minutes(personnage, 180, gpnj)
    afficher_lent("  Les heures passent dans le noir et l'humidité. Trois heures de moins sur ton délai.", Fore.YELLOW, delai=0.03)
    return evasion(personnage, monde, inventaire, gpnj)


def evasion(personnage, monde, inventaire, gpnj):
    import temps
    afficher_message("", Fore.WHITE)
    afficher_lent("  ✦ Comment sortir de là ?", Fore.YELLOW, delai=0.03)
    afficher_message("  1. Forcer la serrure (DEX)   2. Parler au geôlier (CHR)   3. Briser les fers (FOR)   4. Attendre qu'on te libère", Fore.GREEN)
    while True:
        c = demander_commande().strip()
        if c in ("1", "2", "3", "4"):
            break
    stat = {"1": "DEX", "2": "CHR", "3": "FOR"}.get(c)
    sortie = False
    if stat:
        de = random.randint(1, 20) + personnage.calculer_modificateur(stat)
        afficher_lent(f"  [{stat} : {de} contre 12]", Fore.GREEN if de >= 12 else Fore.RED, delai=0.02)
        sortie = de >= 12
    if sortie:
        afficher_lent("  Tu te glisses hors de la cellule avant l'aube. Personne ne t'arrête.", Fore.GREEN, delai=0.03)
        personnage.recherche = max(1, niveau(personnage))
        personnage._recherche_jour = _jour(personnage)
    else:
        afficher_lent("  Tu restes enfermé. On te libère au matin, avec une mise en garde sévère.", Fore.YELLOW, delai=0.03)
        temps.avancer_minutes(personnage, 240, gpnj)
        personnage.recherche = 0
    personnage.zone_actuelle = "palais_royal"
    afficher_lent("  Tu retrouves l'air libre devant le palais.", Fore.WHITE, delai=0.03)
    monde.afficher_zone("palais_royal")
    return None
