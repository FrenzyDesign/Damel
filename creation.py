from colorama import Fore, Style

from personnage import Personnage
from ui import *


CAPACITE = {
    "Ceddo":          {"Dagg", "Rey", "Ngor"},
    "Griot":          {"Tagg", "Xas", "Waxtaan"},
    "Marabout":       {"Safara", "Ñaan", "Baraka"},
    "Borom Xam-Xam":  {"Garab", "Setlou", "Gëstu"},
    "Gaïndé":         {"Simb", "Khirou", "Jàmbaar"},
    "Tëgg":           {"Door", "Weñ", "Dëgër"},
}

def _dire(ident, attendre=False):
    """Voix du narrateur (voix/<ident>.ogg) : part avec la ligne affichée ; attendre=True laisse la voix finir (une touche la saute)."""
    try:
        import os, sys, music, threading, time as _t
        base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        c = os.path.join(base, "voix", ident + ".ogg")
        if not os.path.exists(c):
            return
        music.couper_voix(120)
        music.jouer_voix(c)
    except Exception:
        pass


def _fin_voix():
    """Attend la fin de la voix en cours ; une touche du joueur la coupe."""
    try:
        import music, ui as _ui, threading, time as _t
        if _ui.FAST or threading.current_thread() is threading.main_thread():
            return
        limite = _t.time() + 25
        while music.voix_en_cours() and _t.time() < limite:
            if getattr(_ui._interface, "_skip", False):
                _ui._interface._skip = False
                music.couper_voix(150)
                return
            _t.sleep(0.05)
    except Exception:
        pass


def choisir_nom():
    _dire("INT_p_nom")
    afficher_lent("Entrez le nom de votre personnage : ", Fore.YELLOW, delai=0.04, mode="lecture")
    afficher_lent("(Tapez votre nom puis Entrée. Entrée seul = 'Bamba Diop')", Fore.WHITE, delai=0.04)
    nom = demander_commande(">", garder_casse=True, choix=[("", "Bamba Diop (par défaut)")])  # ← garder la casse
    if nom.strip() == "":
        return "Bamba Diop"
    return nom.strip()

def choisir_genre():
    _dire("INT_p_genre")
    afficher_lent("Choisissez un genre", Fore.YELLOW, 0.04, mode="lecture")
    pause(0.5)
    _fin_voix()
    _dire("CR_genre_h")
    afficher_message("1. Homme", Fore.GREEN, mode="instant")
    _fin_voix()
    pause(0.3)
    _dire("CR_genre_f")
    afficher_message("2. Femme", Fore.GREEN, mode="instant")
    _fin_voix()
    pause(0.3)
    while True:
        genre = demander_commande(choix=[("1", "Homme"), ("2", "Femme")]).lower()
        match genre:
            case "1" | "homme":
                return "Homme"
            case "2" | "femme":
                return "Femme"
            case _:
                afficher_lent("Saisie invalide, Réessayez !", Fore.RED)


RACES_TABLEAU = [
    # nom,        stats,         atout,                          handicap
    ("Wolof",     "CHR+2 SAG+1", "prix -10 %",                   "PV -2"),
    ("Sérère",    "SAG+2 INT+1", "+2 dég. contre Rab/esprits",   "-1 dég. contre humains"),
    ("Peul",      "DEX+2 CON+1", "fuite +15 %, animaux -25 %",   "charge max -1"),
    ("Mandingue", "FOR+2 CON+2", "+1 dégât",                     "prix +10 %"),
    ("Lébou",     "INT+2 CHR+1", "-25 % dégâts des Rab",         "prix +10 %"),
    ("Soninké",   "INT+2 SAG+1", "potions de soin +50 %",        "PV -2"),
    ("Diola",     "CON+2 DEX+1", "-1 dégât reçu par coup",       "prix +10 %"),
]
CLASSES_TABLEAU = [
    # nom,            PV/dé,   actives,        passive,    handicap
    ("Ceddo",         "20 d10", "Dagg · Rey",   "Ngor",     "Marabouts hostiles"),
    ("Griot",         "16 d8",  "Tagg · Xas",   "Waxtaan",  "peu de PV"),
    ("Marabout",      "16 d8",  "Safara · Ñaan", "Baraka",  "Ceddos hostiles"),
    ("Borom Xam-Xam", "12 d6",  "Garab · Setlou", "Gëstu",  "le plus fragile"),
    ("Gaïndé",        "20 d10", "Simb · Khirou", "Jàmbaar", "peu de persuasion"),
    ("Tëgg",          "16 d8",  "Door · Weñ",   "Dëgër",    "1 frappe de forge/combat"),
]


def choisir_race():
    _dire("INT_p_race")
    afficher_lent("Choisissez une race", Fore.YELLOW, mode="lecture")
    _fin_voix()
    pause(0.5)
    afficher_message(f"  {'#':<2} {'Race':<10} {'Stats':<12} {'Atout':<29} Handicap", Fore.YELLOW, mode="instant")
    for i, (nom, stats, atout, hand) in enumerate(RACES_TABLEAU, 1):
        _dire(f"CR_race_{i}")
        afficher_segments([(f"  {i:<2} {nom:<10} {stats:<12} ", Fore.GREEN),
                           (f"+ {atout}".ljust(29) + " ", Fore.GREEN),
                           (f"- {hand}", Fore.RED)], mode="instant")
        _fin_voix()
        pause(0.15)
    noms = [r[0] for r in RACES_TABLEAU]
    while True:
        race = demander_commande(choix=[(str(i), n) for i, n in enumerate(noms, 1)]).lower()
        if race.isdigit() and 1 <= int(race) <= len(noms):
            return noms[int(race) - 1]
        for n in noms:
            if race == n.lower() or race == n.lower().replace("é", "e").replace("è", "e"):
                return n
        afficher_lent("Saisie invalide, Réessayez !", Fore.RED)


def choisir_classe():
    _dire("INT_p_classe")
    afficher_lent("Choisissez une classe", Fore.YELLOW, mode="lecture")
    _fin_voix()
    pause(0.5)
    afficher_message(f"  {'#':<2} {'Classe':<14} {'PV':<7} {'Actives':<14} {'Passive':<8} Handicap", Fore.YELLOW, mode="instant")
    for i, (nom, pv, act, pas, hand) in enumerate(CLASSES_TABLEAU, 1):
        _dire(f"CR_classe_{i}")
        afficher_segments([(f"  {i:<2} {nom:<14} {pv:<7} {act:<14} {pas:<8} ", Fore.GREEN),
                           (f"- {hand}", Fore.RED)], mode="instant")
        _fin_voix()
        pause(0.15)
    noms = [c[0] for c in CLASSES_TABLEAU]
    while True:
        classe = demander_commande(choix=[(str(i), n) for i, n in enumerate(noms, 1)]).lower()
        if classe.isdigit() and 1 <= int(classe) <= len(noms):
            return noms[int(classe) - 1]
        alias = {"borom": "Borom Xam-Xam", "gainde": "Gaïndé", "tegg": "Tëgg"}
        for n in noms:
            if classe == n.lower():
                return n
        if classe in alias:
            return alias[classe]
        afficher_lent("Saisie invalide, Réessayez !", Fore.RED)


def choisir_difficulte():
    _dire("INT_p_diff")
    afficher_lent("Choisissez la difficulté : ", Fore.YELLOW, mode="lecture")
    _fin_voix()
    pause(0.7)
    _dire("CR_diff_1")
    afficher_message("1. Initié   — Mort = évanoui (retour au lieu sûr). Fuite toujours garantie.", Fore.GREEN)
    afficher_message("           Le plus accessible pour découvrir le jeu.", Fore.WHITE)
    _fin_voix()
    pause(0.7)
    _dire("CR_diff_2")
    afficher_message("2. Guerrier — Mort = retour à la sauvegarde. Fuite : 65% de réussite.", Fore.GREEN)
    afficher_message("           Parfois un second ennemi apparaît après une victoire.", Fore.WHITE)
    _fin_voix()
    pause(0.7)
    _dire("CR_diff_3")
    afficher_message("3. Damel    — Mort permanente. Fuite : 35% seulement.", Fore.GREEN)
    afficher_message("           Ennemis renforcés. Spawn fréquents.", Fore.WHITE)
    _fin_voix()
    pause(0.7)
    _dire("CR_diff_alerte")
    afficher_message("⚠  Quel que soit le mode : fuite IMPOSSIBLE contre le boss final.", Fore.RED)
    _fin_voix()
    pause(0.7)
    while True:
        choix = demander_commande(choix=[("1", "Initié"), ("2", "Guerrier"), ("3", "Damel")]).lower()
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
    _dire("CR_confirm")
    afficher_lent("Ces informations sont-elles correctes ? (O/N)", Fore.YELLOW)
    _fin_voix()

def afficher_intro_creation():
    """Écran d'accueil avant la création : ambiance + aperçu des étapes."""
    afficher_separateur()
    afficher_message("", Fore.WHITE)
    _dire("INT_titre")
    afficher_lent("  LE CAYOR, 1670", Fore.YELLOW, delai=0.04)
    _fin_voix()
    afficher_message("", Fore.WHITE)
    pause(0.8)
    _dire("INT_01")
    afficher_lent("  Sous le soleil de Mbacké, un roi vient de mourir.", Fore.WHITE, delai=0.03)
    _fin_voix()
    pause(0.6)
    _dire("INT_02")
    afficher_lent("  Tu es soldat de la garde royale. Tu étais de faction cette nuit-là.", Fore.WHITE, delai=0.03)
    _fin_voix()
    pause(0.6)
    _dire("INT_03")
    afficher_lent("  Les Ceddos, les Marabouts et les esprits Rab se disputent déjà son héritage,", Fore.WHITE, delai=0.03)
    afficher_lent("  et tous les regards se tournent vers toi.", Fore.WHITE, delai=0.03)
    _fin_voix()
    pause(0.8)
    afficher_message("", Fore.WHITE)
    _dire("INT_04")
    afficher_lent("  Avant d'enquêter, il faut savoir qui tu es. Cinq choix à faire :", Fore.YELLOW, delai=0.03)
    _fin_voix()
    pause(0.5)
    for k, ligne in enumerate((
                  "  1. Ton nom",
                  "  2. Ton genre",
                  "  3. Ton peuple (race) — il donne des bonus de caractéristiques",
                  "  4. Ta classe — elle décide de ta façon de combattre et de parler",
                  "  5. La difficulté — elle décide de ce que coûte une défaite"), 1):
        _dire(f"INT_c{k}")
        afficher_message(ligne, Fore.GREEN)
        _fin_voix()
        pause(0.3)
    afficher_message("", Fore.WHITE)
    _dire("INT_05")
    afficher_lent("  Tu pourras tout modifier avant de confirmer.", Fore.WHITE, delai=0.03)
    _fin_voix()
    afficher_message("", Fore.WHITE)
    _dire("INT_06")
    afficher_lent("  ─── Tape OK pour commencer ───", Fore.YELLOW, delai=0.02)
    while demander_commande(choix=[("ok", "OK, commencer")]).lower() not in ("ok", "o", "oui", ""):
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
        choix = demander_commande(choix=[("o", "Oui, c'est bon"), ("n", "Non, modifier")]).lower()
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
                    modif = demander_commande(choix=[("1", "Nom"), ("2", "Genre"), ("3", "Race"), ("4", "Classe"), ("5", "Difficulté")]).lower()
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
    """Scène d'ouverture : la musique monte jusqu'à « …est mort. » (le coup tombe à 10 s)."""
    import time
    from ui import CARACTERES_PAR_SECONDE, VITESSE_TEXTE, FAST
    try:
        from music import jouer_musique, jouer_son, jouer_son_canal
    except Exception:
        jouer_musique = jouer_son = jouer_son_canal = lambda *a, **k: None
    t0 = time.time()

    def _jusqua(t):
        """Attend (si le texte est à vitesse normale) que t secondes se soient écoulées."""
        if FAST or VITESSE_TEXTE <= 0:
            return
        reste = t - (time.time() - t0)
        if reste > 0:
            import ui
            ui._attendre(reste)             # une touche saute l'attente

    def _duree(texte):
        return len(texte) / CARACTERES_PAR_SECONDE * VITESSE_TEXTE

    def _respirer(sec):
        if FAST or VITESSE_TEXTE <= 0:
            return
        import ui
        ui._attendre(sec)

    afficher_separateur()
    afficher_message("", Fore.WHITE)
    jouer_musique("scene_mort", volume=0.6, boucle=False, fondu=0, force=True)
    t0 = time.time()
    _dire("INT_f1")
    afficher_lent(f"Le Cayor vous attend, {personnage.nom}.", Fore.YELLOW, delai=0.04)
    afficher_message("", Fore.WHITE)
    _jusqua(3.2)
    _dire("INT_f2")
    afficher_lent("Cette nuit-là, vous étiez de garde.", Fore.YELLOW, delai=0.04)
    ligne = "Cette nuit-là, le Damel Lat Soukabé est mort."
    _jusqua(10.0 - _duree(ligne))          # la fin de la phrase tombe sur le coup de la musique
    # le coup de couteau part sur les derniers mots (« …est mort. »), pas après la phrase
    import threading
    threading.Timer(max(0.0, _duree(ligne) - 0.7), lambda: jouer_son_canal("couteau", canal=2, volume=1.0)).start()
    _dire("INT_f3")
    afficher_lent(ligne, Fore.YELLOW, delai=0.04)
    _respirer(1.8)                           # silence : on laisse l'impact retomber
    _dire("INT_f4")
    afficher_lent("Et tous les regards se sont tournés vers vous.", Fore.YELLOW, delai=0.04)
    afficher_message("", Fore.WHITE)
    _respirer(0.8)
    try:                                     # la musique s'efface un instant : le coup sombre domine
        from music import volume_musique
        volume_musique(0.15)
        threading.Timer(3.0, lambda: volume_musique(0.6)).start()
    except Exception:
        pass
    jouer_son_canal("impact_sombre", canal=3, volume=1.0)
    _dire("INT_f5")
    afficher_lent("Vous avez sept jours.", Fore.YELLOW, delai=0.04)
    try:
        import temps
        temps.annoncer_compte_a_rebours(personnage)
    except Exception:
        pass
    afficher_message("", Fore.WHITE)
    _jusqua(17.0)
    jouer_musique("sombre", volume=0.5, fondu=1500)
    # ── FIX EXE : input() bloque silencieusement en mode GUI sans console.
    afficher_lent("[ Appuyez sur Entrée pour commencer ]", Fore.GREEN, delai=0.04)
    afficher_message("", Fore.WHITE)
    demander_commande(choix=[("", "Commencer l'aventure")])
    afficher_separateur()


if __name__ == "__main__":
    from personnage import Personnage
    p = creer_personnage()
    print(p)
    afficher_prologue(p)