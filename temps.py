"""temps.py — Compte à rebours de 7 jours avant le couronnement."""
from colorama import Fore
from ui import afficher_message, afficher_lent, afficher_separateur, demander_commande, pause
from utils import FinDePartie

JOURS_TOTAL = 7
PAS_PAR_JOUR = {"Initié": 26, "Guerrier": 20, "Damel": 16}
COUT_REPOS = 6

EVENEMENTS = {
    3: ["  La rumeur gronde au Marché : la Guilde achète les vivres et les prix montent.",
        "  (Chez les marchands, tout coûte 10 % de plus à partir d'aujourd'hui.)"],
    5: ["  La Guilde sort de l'ombre : ses hommes frappent plus fort depuis l'aube.",
        "  (Les ennemis infligent 1 dégât de plus à partir d'aujourd'hui.)"],
    6: ["  Les griots répètent le nom du futur Damel dans les rues. Le palais se prépare à la cérémonie."],
    7: ["  ⚠  DERNIER JOUR. Demain, le couronnement aura lieu — avec ou sans la vérité."],
}


def jours_restants(personnage):
    return max(0, JOURS_TOTAL - getattr(personnage, "jour", 1) + 1)


def annoncer_compte_a_rebours(personnage):
    """Active le bandeau au moment de « Vous avez sept jours. »"""
    personnage.compte_actif = True
    try:
        personnage._rafraichir_hud()
    except Exception:
        pass


def texte_bandeau(personnage):
    if not getattr(personnage, "compte_actif", False):
        return ""
    j = min(JOURS_TOTAL, getattr(personnage, "jour", 1))
    r = jours_restants(personnage)
    seuil = PAS_PAR_JOUR.get(getattr(personnage, "difficulte", "Guerrier"), 20)
    pas = min(seuil, getattr(personnage, "pas_du_jour", 0))
    suite = f"  ·  {pas}/{seuil} pas avant l'aube"
    if r <= 1:
        return f"⏳  DERNIER JOUR avant le couronnement  ·  Jour {j}/{JOURS_TOTAL}{suite}"
    return f"⏳  Couronnement dans {r} jours  ·  Jour {j}/{JOURS_TOTAL}{suite}"


def avancer_temps(personnage, pas=1):
    """Fait passer le temps ; annonce chaque nouveau jour. Retourne True si le temps est écoulé."""
    seuil = PAS_PAR_JOUR.get(getattr(personnage, "difficulte", "Guerrier"), 20)
    personnage.pas_du_jour = getattr(personnage, "pas_du_jour", 0) + pas
    nouveau = False
    while personnage.pas_du_jour >= seuil:
        personnage.pas_du_jour -= seuil
        personnage.jour = getattr(personnage, "jour", 1) + 1
        nouveau = True
        if personnage.jour > JOURS_TOTAL:
            break
        _annoncer_jour(personnage)
    if nouveau:
        _rafraichir(personnage)
    return personnage.jour > JOURS_TOTAL


def _annoncer_jour(personnage):
    r = jours_restants(personnage)
    afficher_message("", Fore.WHITE)
    afficher_separateur()
    couleur = Fore.RED if r <= 2 else Fore.YELLOW
    if r <= 1:
        afficher_lent("  ══ UN NOUVEAU JOUR SE LÈVE — IL NE RESTE QUE CE JOUR AVANT LE COURONNEMENT ══", couleur, delai=0.03)
    else:
        afficher_lent(f"  ══ UN NOUVEAU JOUR SE LÈVE — Jour {personnage.jour}/{JOURS_TOTAL} : "
                      f"il reste {r} jours avant le couronnement ══", couleur, delai=0.03)
    for ligne in EVENEMENTS.get(personnage.jour, []):
        afficher_message(ligne, Fore.YELLOW, mode="lecture")
    afficher_separateur()
    try:
        from music import jouer_son
        jouer_son("act")
    except Exception:
        pass


def _rafraichir(personnage):
    personnage._rafraichir_hud()


def facteur_prix_jour(personnage):
    return 0.10 if getattr(personnage, "jour", 1) >= 3 else 0.0


def bonus_degats_ennemis(personnage):
    return 1 if getattr(personnage, "jour", 1) >= 5 else 0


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
        "  un Damel de paille, sans visage et sans volonté.",
        "  Dans la foule, une silhouette en boubou indigo sourit. Les cauris tintent dans ses cheveux.",
        "  Le Cayor a un nouveau Damel — et il appartient à celle qu'on ne nomme pas.",
    ]:
        afficher_message(l, Fore.WHITE, mode="lecture")
        pause(0.5)
    afficher_message("", Fore.WHITE)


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
