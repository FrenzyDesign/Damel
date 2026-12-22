from colorama import Fore, Style

from personnage import Personnage
from ui import *


CAPACITE = {
    "Ceddo":          {"Ngor", "Teudd"},
    "Griot":          {"Tasumay", "Xarala", "Waxtan"},
    "Marabout":       {"Safara", "Doua"},
    "Borom Xam-Xam":  {"Garrabou", "Dëkk bi"},
    "Gaïndé":         {"Simb", "Boppam", "Wàll"},
    "Tëgg":           {"Sëkël", "Tool"},
}

def choisir_nom():
    afficher_lent("Entrez le nom de votre personnage : ", Fore.YELLOW, delai=0.04, mode="lecture")
    afficher_lent("(Tapez votre nom puis Entrée. Entrée seul = 'Bamba Diop')", Fore.WHITE, delai=0.04)
    nom = demander_commande(">", garder_casse=True)  # ← garder la casse
    if nom.strip() == "":
        return "Bamba Diop"
    return nom.strip()

def choisir_genre():
    afficher_lent("Choisissez un genre", Fore.YELLOW, 0.04, mode="lecture")
    pause(0.5)
    afficher_message("1. Homme", Fore.GREEN, mode="instant")
    pause(0.3)
    afficher_message("2. Femme", Fore.GREEN, mode="instant")
    pause(0.3)
    afficher_message("   Le genre ne change aucune statistique : seuls quelques dialogues et réactions de PNJ diffèrent.", Fore.WHITE, mode="instant")
    pause(0.5)
    while True:
        genre = demander_commande().lower()
        match genre:
            case "1" | "homme":
                return "Homme"
            case "2" | "femme":
                return "Femme"
            case _:
                afficher_lent("Saisie invalide, Réessayez !", Fore.RED)

def choisir_race():
    afficher_lent("Choisissez une race", Fore.YELLOW, mode="lecture")
    pause(0.5)
    lignes = [
        ("1", "Wolof",     "CHR+2, SAG+1"),
        ("2", "Sérère",    "SAG+2, INT+1"),
        ("3", "Peul",      "DEX+2, CON+1"),
        ("4", "Mandingue", "FOR+2, CON+2"),
        ("5", "Lébou",     "INT+2, CHR+1"),
        ("6", "Soninké",   "INT+2, SAG+1"),
        ("7", "Diola",     "CON+2, DEX+1"),
    ]
    for num, nom, stats in lignes:
        t = Personnage.TRAITS_RACE[nom]
        afficher_message(f"{num}. {nom:<10} — {stats}", Fore.GREEN, mode="instant")
        afficher_message(f"      ＋ {t['pour']}", Fore.GREEN, mode="instant")
        afficher_message(f"      － {t['contre']}", Fore.RED, mode="instant")
        pause(0.35)
    while True:
        race = demander_commande().lower()
        match race:
            case "1" | "wolof":
                return "Wolof"
            case "2" | "sérère" | "serere":
                return "Sérère"
            case "3" | "peul":
                return "Peul"
            case "4" | "mandingue":
                return "Mandingue"
            case "5" | "lébou" | "lebou":
                return "Lébou"
            case "6" | "soninké" | "soninke":
                return "Soninké"
            case "7" | "diola":
                return "Diola"
            case _:
                afficher_lent("Saisie invalide, Réessayez !", Fore.RED)

def choisir_classe():
    afficher_lent("Choisissez une classe", Fore.YELLOW, mode="lecture")
    pause(0.5)
    lignes = [
        ("1", "Ceddo",         "d10  |  Ngor, Teudd"),
        ("2", "Griot",         "d8   |  Tasumay, Xarala, Waxtan"),
        ("3", "Marabout",      "d8   |  Safara, Doua"),
        ("4", "Borom Xam-Xam", "d6   |  Garrabou, Dëkk bi"),
        ("5", "Gaïndé",        "d10  |  Simb, Boppam, Wàll"),
        ("6", "Tëgg",          "d8   |  Sëkël, Tool"),
    ]
    for num, nom, desc in lignes:
        pour, contre = Personnage.TRAITS_CLASSE[nom]
        afficher_message(f"{num}. {nom:<14} — {desc}", Fore.GREEN, mode="instant")
        afficher_message(f"      ＋ {pour}", Fore.GREEN, mode="instant")
        afficher_message(f"      － {contre}", Fore.RED, mode="instant")
        pause(0.35)
    while True:
        classe = demander_commande().lower()
        match classe:
            case "1" | "ceddo":
                return "Ceddo"
            case "2" | "griot":
                return "Griot"
            case "3" | "marabout":
                return "Marabout"
            case "4" | "borom xam-xam" | "borom":
                return "Borom Xam-Xam"
            case "5" | "gaïndé" | "gainde":
                return "Gaïndé"
            case "6" | "tëgg" | "tegg":
                return "Tëgg"
            case _:
                afficher_lent("Saisie invalide, Réessayez !", Fore.RED)

def choisir_difficulte():
    afficher_lent("Choisissez la difficulté : ", Fore.YELLOW, mode="lecture")
    pause(0.7)
    afficher_message("1. Initié   — Mort = évanoui (retour au lieu sûr). Fuite toujours garantie.", Fore.GREEN)
    afficher_message("           Tutoriel disponible au démarrage.", Fore.WHITE)
    pause(0.7)
    afficher_message("2. Guerrier — Mort = retour à la sauvegarde. Fuite : 65% de réussite.", Fore.GREEN)
    afficher_message("           Parfois un second ennemi apparaît après une victoire.", Fore.WHITE)
    pause(0.7)
    afficher_message("3. Damel    — Mort permanente. Fuite : 35% seulement.", Fore.GREEN)
    afficher_message("           Ennemis renforcés. Spawn fréquents.", Fore.WHITE)
    pause(0.7)
    afficher_message("⚠  Quel que soit le mode : fuite IMPOSSIBLE contre le boss final.", Fore.RED)
    pause(0.7)
    while True:
        choix = demander_commande().lower()
        match choix:
            case "1" | "initié" | "initie":
                return "Initié"
            case "2" | "guerrier":
                return "Guerrier"
            case "3" | "damel":
                return "Damel"
            case _:
                afficher_lent("Saisie invalide, Réessayez !", Fore.RED)

def afficher_recapitulatif(nom, genre, race, classe, difficulte):
    personnage = Personnage(nom, genre, race, classe, difficulte)
    afficher_separateur()
    afficher_lent("RÉCAPITULATIF", Fore.YELLOW)
    afficher_separateur()

    pause(0.7)
    afficher_message(f"  Nom        : {nom}", Fore.GREEN)
    pause(0.7)
    afficher_message(f"  Genre      : {genre}", Fore.GREEN)
    pause(0.7)
    afficher_message(f"  Race       : {race}", Fore.GREEN)
    pause(0.7)
    afficher_message(f"  Classe     : {classe}", Fore.GREEN)
    pause(0.7)
    afficher_message(f"  Difficulté : {difficulte}", Fore.GREEN)
    t = Personnage.TRAITS_RACE.get(race, {})
    if t:
        afficher_message(f"  Atout race : {t['pour']}", Fore.GREEN)
        afficher_message(f"  Handicap   : {t['contre']}", Fore.RED)
    afficher_message("", Fore.WHITE)
    pause(0.7)

    afficher_lent(f"  DEX  {personnage.stats.get('DEX', 0)}  (+{personnage.BONUS_RACE.get(personnage.race, {}).get('DEX', 0)})       PV    {personnage.pv}/{personnage.pv_max}", Fore.GREEN)
    afficher_lent(f"  FOR  {personnage.stats.get('FOR', 0)}  (+{personnage.BONUS_RACE.get(personnage.race, {}).get('FOR', 0)})       Or    {personnage.or_pieces} pièces", Fore.GREEN)
    afficher_lent(f"  CON  {personnage.stats.get('CON', 0)}  (+{personnage.BONUS_RACE.get(personnage.race, {}).get('CON', 0)})", Fore.GREEN)
    afficher_lent(f"  INT  {personnage.stats.get('INT', 0)}  (+{personnage.BONUS_RACE.get(personnage.race, {}).get('INT', 0)})       Capacités  {', '.join(CAPACITE.get(classe, set()))}", Fore.GREEN)
    afficher_lent(f"  SAG  {personnage.stats.get('SAG', 0)}  (+{personnage.BONUS_RACE.get(personnage.race, {}).get('SAG', 0)})", Fore.GREEN)
    afficher_lent(f"  CHR  {personnage.stats.get('CHR', 0)}  (+{personnage.BONUS_RACE.get(personnage.race, {}).get('CHR', 0)})", Fore.GREEN)
    afficher_separateur()
    afficher_lent("Ces informations sont-elles correctes ? (O/N)", Fore.YELLOW)

def afficher_intro_creation():
    """Écran d'accueil avant la création : ambiance + aperçu des étapes."""
    afficher_separateur()
    afficher_message("", Fore.WHITE)
    afficher_lent("  LE CAYOR, 1670", Fore.YELLOW, delai=0.04)
    afficher_message("", Fore.WHITE)
    pause(0.8)
    afficher_lent("  Sous le soleil de Mbacké, un roi vient de mourir.", Fore.WHITE, delai=0.03)
    pause(0.6)
    afficher_lent("  Tu es soldat de la garde royale. Tu étais de faction cette nuit-là.", Fore.WHITE, delai=0.03)
    pause(0.6)
    afficher_lent("  Les Ceddos, les Marabouts et les esprits Rab se disputent déjà son héritage,", Fore.WHITE, delai=0.03)
    afficher_lent("  et tous les regards se tournent vers toi.", Fore.WHITE, delai=0.03)
    pause(0.8)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Avant d'enquêter, il faut savoir qui tu es. Cinq choix à faire :", Fore.YELLOW, delai=0.03)
    pause(0.5)
    for ligne in ("  1. Ton nom",
                  "  2. Ton genre",
                  "  3. Ton peuple (race) — il donne des bonus de caractéristiques",
                  "  4. Ta classe — elle décide de ta façon de combattre et de parler",
                  "  5. La difficulté — elle décide de ce que coûte une défaite"):
        afficher_message(ligne, Fore.GREEN)
        pause(0.6)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Tu pourras tout modifier avant de confirmer.", Fore.WHITE, delai=0.03)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ─── Tape OK pour commencer ───", Fore.YELLOW, delai=0.02)
    while demander_commande().lower() not in ("ok", "o", "oui", ""):
        afficher_message("  Tape OK pour continuer.", Fore.RED)
    afficher_separateur()

def creer_personnage():
    afficher_intro_creation()
    nom = choisir_nom()
    genre = choisir_genre()
    race = choisir_race()
    classe = choisir_classe()
    difficulte = choisir_difficulte()
    while True:
        afficher_recapitulatif(nom, genre, race, classe, difficulte)
        choix = demander_commande().lower()
        match choix:
            case "o":
                return Personnage(nom, genre, race, classe, difficulte)
            case "n":
                afficher_lent("Que voulez-vous modifier ?", Fore.YELLOW, delai=0.025)
                afficher_lent("  1. Le nom ?", Fore.GREEN, delai=0.025)
                afficher_lent("  2. Le genre ?", Fore.GREEN, delai=0.025)
                afficher_lent("  3. La race ?", Fore.GREEN, delai=0.025)
                afficher_lent("  4. La classe ?", Fore.GREEN, delai=0.025)
                afficher_lent("  5. La difficulté ?", Fore.GREEN, delai=0.025)
                while True:
                    modif = demander_commande().lower()
                    match modif:
                        case "1" | "nom":
                            nom = choisir_nom()
                            break
                        case "2" | "genre":
                            genre = choisir_genre()
                            break
                        case "3" | "race":
                            race = choisir_race()
                            break
                        case "4" | "classe":
                            classe = choisir_classe()
                            break
                        case "5" | "difficulté" | "difficulte":
                            difficulte = choisir_difficulte()
                            break
                        case _:
                            afficher_message("Saisie invalide, Réessayez !", Fore.RED)
            case _:
                afficher_message("Tapez O pour confirmer ou N pour modifier.", Fore.RED)

def afficher_prologue(personnage):
    afficher_separateur()
    afficher_message("", Fore.WHITE)
    afficher_lent(f"Le Cayor vous attend, {personnage.nom}.", Fore.YELLOW, delai=0.04)
    afficher_message("", Fore.WHITE)
    afficher_lent("Cette nuit-là, vous étiez de garde.", Fore.YELLOW, delai=0.04)
    afficher_lent("Cette nuit-là, le Damel Lat Soukabé est mort.", Fore.YELLOW, delai=0.04)
    afficher_lent("Et tous les regards se sont tournés vers vous.", Fore.YELLOW, delai=0.04)
    afficher_message("", Fore.WHITE)
    afficher_lent("Vous avez sept jours.", Fore.YELLOW, delai=0.04)
    afficher_message("", Fore.WHITE)
    # ── FIX EXE : input() bloque silencieusement en mode GUI sans console.
    # On passe par demander_commande() qui utilise l'interface Tkinter.
    afficher_lent("[ Appuyez sur Entrée pour commencer ]", Fore.GREEN, delai=0.04)
    afficher_message("", Fore.WHITE)
    demander_commande()   # ← remplace input()
    afficher_separateur()


if __name__ == "__main__":
    from personnage import Personnage
    p = creer_personnage()
    print(p)
    afficher_prologue(p)