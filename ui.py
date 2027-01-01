import os
import re
import time
from colorama import init, Fore, Back, Style
init()

_interface = None

# ── Réglages de fluidité ──────────────────────────────────────────────────
# DAMEL_FAST=1 (tests automatiques) : aucune attente.
FAST = bool(os.environ.get("DAMEL_FAST"))

# Console Windows classique (cmd) : sa police n'a pas ⚠ ⚔ ☠ ✦ ✔… On les remplace par des symboles qu'elle sait
# afficher. Windows Terminal (variable WT_SESSION) ou DAMEL_UNICODE=1 : on garde les vrais symboles.
SYMBOLES_SURS = (os.name == "nt" and not os.environ.get("WT_SESSION") and not os.environ.get("DAMEL_UNICODE"))
_TABLE_SYMBOLES = str.maketrans({"⚠": "▲", "⚔": "♦", "☠": "☻", "✦": "*", "✔": "√", "✓": "√", "✗": "×",
                                 "◈": "◊", "⛨": "◘", "⛓": "╪", "⇣": "↓", "↳": "└", "➤": ">", "★": "*", "✧": "*", "▶": "►", "✚": "+", "✖": "x"})


def symboles_surs(texte):
    """Texte adapté à la console Windows classique ; inchangé ailleurs (Tkinter, Windows Terminal, Linux)."""
    return texte.translate(_TABLE_SYMBOLES) if SYMBOLES_SURS else texte

# Outils de développement : bouton « Copier » + commande COPIER (à passer à False à la fin du dev).
MODE_DEV = True

# Vitesse du texte : (nom, facteur). « lecture » = ~22 caractères/seconde, pour lire pendant l'écriture.
_NIVEAUX_VITESSE = [("lecture", 1.0), ("normale", 0.6), ("rapide", 0.25), ("instantanée", 0.0)]
VITESSE_TEXTE = 1.0
CARACTERES_PAR_SECONDE = 16.0
DUREE_MAX_LIGNE = 8.0      # secondes, à vitesse « lecture »
PAUSE_FACTEUR = 1.5        # 0,7 s de pause demandée → ~0,4 s à vitesse « lecture »

def _fichier_reglages():
    from utils import chemin_donnees_utilisateur
    return chemin_donnees_utilisateur("reglages.json")

def charger_reglages():
    """Relit la vitesse choisie lors d'une partie précédente."""
    global VITESSE_TEXTE
    try:
        import json
        with open(_fichier_reglages(), encoding="utf-8") as f:
            d = json.load(f)
        v = float(d.get("vitesse", 1.0))
        if v in [n[1] for n in _NIVEAUX_VITESSE]:
            VITESSE_TEXTE = v
        import music
        music.VOIX_ACTIVES = bool(d.get("voix", True))
    except Exception:
        pass

def _sauver_reglages():
    try:
        import json
        with open(_fichier_reglages(), "w", encoding="utf-8") as f:
            import music
            json.dump({"vitesse": VITESSE_TEXTE, "voix": music.VOIX_ACTIVES}, f)
    except Exception:
        pass

def basculer_voix():
    """Active / coupe les voix des scènes de fin ; renvoie l'état."""
    import music
    music.VOIX_ACTIVES = not music.VOIX_ACTIVES
    if not music.VOIX_ACTIVES:
        music.couper_voix(50)
    _sauver_reglages()
    return music.VOIX_ACTIVES

def nom_vitesse():
    return next((n for n, v in _NIVEAUX_VITESSE if v == VITESSE_TEXTE), "lecture")

def basculer_vitesse():
    """Passe à la vitesse suivante (lecture → normale → rapide → instantanée) et la mémorise."""
    global VITESSE_TEXTE
    valeurs = [v for _, v in _NIVEAUX_VITESSE]
    i = valeurs.index(VITESSE_TEXTE) if VITESSE_TEXTE in valeurs else 0
    VITESSE_TEXTE = valeurs[(i + 1) % len(valeurs)]
    _sauver_reglages()
    return nom_vitesse()

if not FAST:
    charger_reglages()

def set_interface(interface):
    global _interface
    _interface = interface
    
def get_interface():
    return _interface

def effacer_ecran():
    os.system('cls' if os.name == 'nt' else 'clear')

def afficher_titre():
    print(f"{Fore.YELLOW} ════════════════════════════════════════════ {Style.RESET_ALL}")
    print(f"{Fore.YELLOW}   D A M E L {Style.RESET_ALL}")
    print(f"{Fore.YELLOW}   . . . . . . . . . . . {Style.RESET_ALL}")
    print(f"{Fore.YELLOW}   Le Cayor, 1670 {Style.RESET_ALL}")
    print(f"{Fore.YELLOW}   Une nuit. Un roi mort. Sept jours. {Style.RESET_ALL}")
    print()
    print(f"{Fore.YELLOW}   Céddos · Marabout · Esprits Rab {Style.RESET_ALL}")
    print(f"{Fore.YELLOW}   Xam sa dëkk. — Connais ton royaume. {Style.RESET_ALL}")
    print(f"{Fore.YELLOW} ════════════════════════════════════════════ {Style.RESET_ALL}")

_TAGS = {Fore.YELLOW: "or", Fore.GREEN: "vert", Fore.RED: "rouge", Fore.WHITE: "blanc", Fore.MAGENTA: "violet", None: "or"}

_RE_ENUM = re.compile(r"^\s*(\d+\s*[.\-)]|[-•▸►·]\s|x\d)")
_RE_STAT = re.compile(r"^\s*([A-Z]{3}\s+\d|PV\b|Or\s*:|Poids|Niveau|XP\b|Arme|Armure|Objets)")
_SYMBOLES = ("→", "+", "[", "(", "⚔", "✦", "✓", "✗", "➤", "⚠", "═", "─", "★", "✧", "▶")
_MARQUEURS = ("Tape ", "Tapez", "Commandes", "Astuce", "(O/N)", "Entrée", "introuvable",
              "inconnue", "invalide", "sauvegard", "Entrez ", "Choisissez", "Que voulez", "Que faites")


def classer_ligne(texte, couleur=None):
    """Décide comment une ligne est présentée.
       'lecture' : machine à écrire (narration, dialogues des personnages, épilogue)
       'info'    : ligne d'un coup puis pause de lecture (réponses, lignes importantes, statuts)
       'liste'   : ligne d'un coup, pause régulière (énumérations, menus)
       'fiche'   : ligne d'un coup, quasi sans pause (journal, inventaire : beaucoup d'infos)"""
    t = texte.strip()
    if not t:
        return "fiche"
    if _RE_ENUM.match(texte):
        return "liste"
    if _RE_STAT.match(texte):
        return "fiche"
    if t.startswith(_SYMBOLES) or any(m in t for m in _MARQUEURS):
        return "info"
    if len(t) < 20 or (t.upper() == t and len(t) < 70):
        return "info"
    if t.endswith("?") and len(t) < 80:
        return "info"
    if couleur == Fore.GREEN and ' : ' in t[:40]:
        return "reponse"       # réplique choisie par le joueur
    if couleur == Fore.GREEN and len(t) < 70:
        return "info"          # changement de statut, récompense
    if couleur == Fore.RED and len(t) < 60:
        return "info"          # avertissement, dégâts
    if '"' in t or '«' in t or t.endswith((".", "…", "!", ",")):
        return "lecture"
    return "info"


def _attendre(secondes):
    """Pause ignorée si le joueur tape une touche."""
    if secondes <= 0:
        return
    import threading
    if threading.current_thread() is threading.main_thread():
        return
    fin = time.time() + secondes
    while time.time() < fin:
        if getattr(_interface, "_skip", False):
            _interface._skip = False
            return
        time.sleep(0.03)


def _pause_apres(mode, texte, couleur):
    t = texte.strip()
    if mode == "instant":
        p = 0.0
    elif mode == "zone":
        p = 0.22              # REGARDER : ligne par ligne, rapidement
    elif mode == "fiche":
        p = 0.03
    elif mode == "reponse":
        p = 0.6               # la réplique s'écrit à la machine : courte respiration ensuite
    elif mode == "liste":
        p = 0.45
    elif mode == "lecture":
        p = 0.45
    else:  # info
        p = min(0.35 + len(t) / 45.0, 1.8)
        if couleur == Fore.RED or t.startswith(("⚠", "✦", "═")):
            p *= 1.4        # ligne importante
    return p * VITESSE_TEXTE


def _presenter(texte, couleur, mode, cps=None):
    """Affichage dans la fenêtre selon le mode ; terminal : comportement historique."""
    tag = _TAGS.get(couleur, "or")
    if FAST or VITESSE_TEXTE <= 0 or getattr(_interface, "_capture", None) is not None:      # capture : pas de pause ni de machine à écrire
        _interface.ecrire(texte, tag=tag)
        return
    if mode in ("lecture", "reponse") and hasattr(_interface, "ecrire_lent"):      # la réplique choisie par le joueur s'écrit aussi
        duree = min(len(texte) / (cps or CARACTERES_PAR_SECONDE), DUREE_MAX_LIGNE) * VITESSE_TEXTE
        try:                                   # une voix parle : le texte s'écrit à son rythme, pour qu'ils finissent ensemble
            import music as _m
            reste = _m.voix_restante()
            if reste:
                duree = min(reste * 0.95, 40.0)
        except Exception:
            pass
        _interface.ecrire_lent(texte, tag=tag, duree=duree)
    else:
        _interface.ecrire(texte, tag=tag)
    _attendre(_pause_apres(mode, texte, couleur))


def pause_annonce(secondes=2.6):
    """Longue pause pour qu'une annonce (objectif, quête) soit remarquée. Une touche la saute ; ignorée en FAST ou texte instantané."""
    if FAST or VITESSE_TEXTE <= 0:
        return
    if _interface:
        _attendre(secondes * max(VITESSE_TEXTE, 0.6))
    else:
        time.sleep(secondes)


def definir_lieu(nom):
    """Change le titre du lieu affiché (épilogues : la scène quitte le sanctuaire). None : retour au lieu réel."""
    if _interface and hasattr(_interface, "definir_lieu"):
        _interface.definir_lieu(nom)
    elif nom:
        print(f"{Fore.YELLOW}── {nom} ──{Style.RESET_ALL}")


def afficher_message(texte, couleur=None, mode=None):
    """Ligne affichée d'un coup, suivie d'une pause de lecture (jamais en machine à écrire)."""
    if _interface:
        m = mode or classer_ligne(texte, couleur)
        if m == "lecture" and not mode:
            m = "info"
        _presenter(texte, couleur, m)
    else:
        texte = symboles_surs(texte)
        print(f"{couleur}{texte}{Style.RESET_ALL}" if couleur else texte)


def afficher_segments(segments, mode="liste"):
    """Une ligne en plusieurs couleurs : segments = [(texte, couleur), ...]."""
    plain = "".join(t for t, _ in segments)
    if _interface:
        payload = "\x1e".join(f"{_TAGS.get(c, 'or')}\x1f{t}" for t, c in segments)
        _interface.ecrire(payload, tag="or")
        if getattr(_interface, "_capture", None) is None:
            _attendre(_pause_apres(mode, plain, segments[0][1]))
    else:
        print("".join(f"{c or ''}{symboles_surs(t)}{Style.RESET_ALL}" for t, c in segments))


def afficher_rapide(texte, couleur=None):
    """Ligne affichée d'un coup, presque sans pause (journal, inventaire…)."""
    afficher_message(texte, couleur, mode="fiche")


def afficher_fiche(texte, couleur=Fore.WHITE, delai=0.0):
    """Même chose, avec la signature d'afficher_lent (pour journal, inventaire, fiches)."""
    afficher_message(texte, couleur, mode="fiche")


def _est_consigne(t):
    return bool(_RE_ENUM.match(t) or _RE_STAT.match(t) or t.strip().startswith(_SYMBOLES)
                or any(m in t for m in _MARQUEURS))


def afficher_statut(texte, couleur=Fore.WHITE, delai=0.025, mode=None, cps=None):
    """Comme afficher_lent, mais la machine à écrire est réservée aux paroles (guillemets) :
    combat, tutoriel, statuts et consignes s'affichent d'un coup avec une pause de lecture."""
    if _interface:
        m = mode or ("fiche" if delai <= 0 else classer_ligne(texte, couleur))
        if not mode:
            if m == "lecture" and '"' not in texte and couleur != Fore.WHITE:
                m = "info"
            # tutoriel : les explications en blanc se lisent à la machine à écrire
            elif (m == "info" and couleur == Fore.WHITE and len(texte.strip()) >= 20
                    and not _est_consigne(texte)):
                m = "lecture"
        _presenter(texte, couleur, m, cps)
    else:
        afficher_lent(texte, couleur, delai)


def afficher_lent(texte, couleur=Fore.WHITE, delai=0.025, mode=None, cps=None):
    """
    Choisit automatiquement la présentation (voir classer_ligne) :
    machine à écrire pour la narration et les dialogues, apparition + pause pour le reste.
    `mode` force un choix : "lecture", "info", "liste" ou "fiche".
    Terminal : lettre par lettre comme avant.
    """
    if _interface:
        m = mode or ("fiche" if delai <= 0 else classer_ligne(texte, couleur))
        _presenter(texte, couleur, m, cps)      # cps : débit de la machine à écrire (défaut 16 car/s)
    else:
        print(couleur, end="", flush=True)
        for lettre in symboles_surs(texte):
            print(lettre, end="", flush=True)
            if not FAST:
                time.sleep(delai)
        print(Style.RESET_ALL, flush=True)

def vider_clavier():
    """Jette les touches tapées pendant l'animation : elles ne doivent pas partir comme commande."""
    try:
        if os.name == "nt":
            import msvcrt
            while msvcrt.kbhit():
                msvcrt.getwch()
        else:
            import sys, termios
            termios.tcflush(sys.stdin, termios.TCIFLUSH)
    except Exception:
        pass


def demander_commande(prompt="> ", garder_casse=False, purger=True, choix=None):
    """choix : liste [(valeur envoyée, libellé)] → l'interface en fait des boutons cliquables."""
    if _interface:
        try:
            commande = _interface.obtenir_commande(prompt, purger, choix)
        except TypeError:                      # interface qui ne connaît pas « purger » / « choix »
            try:
                commande = _interface.obtenir_commande(prompt, purger)
            except TypeError:
                commande = _interface.obtenir_commande(prompt)
        return commande if garder_casse else commande.lower().strip()
    else:
        if purger:
            vider_clavier()
        commande = input(f"{Fore.GREEN}{prompt}{Style.RESET_ALL}")
        return commande.strip() if garder_casse else commande.strip().lower()

def pause(secondes=0.5):
    """Petite respiration narrative — raccourcie et ignorée en mode FAST."""
    if FAST or VITESSE_TEXTE <= 0:
        return
    _attendre(min(secondes, 1.5) * PAUSE_FACTEUR * VITESSE_TEXTE)      # une touche saute la pause

def impact(secondes=0.25):
    """Courte respiration juste après un coup, pour sentir l'impact. Indépendante de la vitesse du texte
    (même à « instantanée »), sautée par une touche, ignorée en mode FAST."""
    if FAST:
        return
    _attendre(min(secondes, 0.5))


def afficher_separateur():
    if _interface:
        _interface.ecrire("════════════════════════════════════════════", tag="or")
    else:
        print(f"{Fore.YELLOW}════════════════════════════════════════════{Style.RESET_ALL}")

def barre_pv(nom, pv, pv_max, mode=None, largeur_nom=20, chiffres=True, couleur=Fore.WHITE, suffixe=""):
    largeur = 16
    rempli = max(0, min(largeur, int((pv / pv_max) * largeur)))
    if pv > 0:
        rempli = max(1, rempli)               # tant que l'on vit, il reste au moins un carré
    vide = largeur - rempli
    barre = "■" * rempli + " " * vide
    texte = f"{nom:<{largeur_nom}} PV {barre}" + (f"  {pv}/{pv_max}" if chiffres else "") + suffixe
    afficher_lent(texte, couleur, delai=0.01, mode=mode)

def afficher_zone(nom_zone, description, sorties, presents, objets, narratif=False):
    afficher_separateur()
    afficher_message(f"[ {nom_zone.upper()} ]", Fore.YELLOW, mode="zone")
    # En déplacement, la description s'écrit à la machine ; REGARDER l'affiche ligne par ligne, vite.
    afficher_message(f"{description}", Fore.YELLOW, mode="lecture" if narratif else "zone")
    afficher_message("", Fore.WHITE, mode="instant")
    afficher_message(f"Sorties               : {', '.join(sorties.keys())}", Fore.YELLOW, mode="zone")
    afficher_message(f"Présents dans la zone : {', '.join(presents) if presents else 'Personne.'}", Fore.YELLOW, mode="zone")
    afficher_message(f"Objets                : {', '.join(objets) if objets else 'Rien.'}", Fore.YELLOW, mode="zone")
    afficher_separateur()

def afficher_aide():
    afficher_separateur()
    afficher_lent("  COMMANDES DISPONIBLES", Fore.YELLOW)
    afficher_separateur()
    afficher_message("  Déplacement  : N  S  E  O   (ou NORD, SUD, EST, OUEST)", Fore.GREEN)
    afficher_message("                 CARTE (ou M)         — ouvre la carte du Cayor (mise à jour automatique)", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    afficher_message("  Exploration  : REGARDER (ou R)      — réaffiche la zone", Fore.GREEN)
    afficher_message("                 EXAMINER [objet]     — examine un objet de la zone", Fore.GREEN)
    afficher_message("                 PRENDRE [objet]      — ramasse un objet de la zone", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    afficher_message("  Inventaire   : INVENTAIRE (ou I)    — voir ton inventaire", Fore.GREEN)
    afficher_message("                 EQUIPER [nom]        — équipe une arme ou armure", Fore.GREEN)
    afficher_message("                 UTILISER [nom]       — utilise un consommable", Fore.GREEN)
    afficher_message("                 LAISSER [nom]        — abandonne un objet (⚠ définitif)", Fore.GREEN)
    afficher_message("                 FORGER               — chez Tëgg Moussa : Glaive sacré, Lame de l'Ancêtre", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    afficher_message("  Personnage   : FACTIONS             — avantages et inconvénients des camps du Cayor", Fore.GREEN)
    afficher_message("  Personnage   : STATS                — affiche tes statistiques", Fore.GREEN)
    afficher_message("                 JOURNAL (ou J)       — indices et quêtes", Fore.GREEN)
    afficher_message("                 OÙ (ou BILAN)       — où j'en suis : jour, mission, prochain pas", Fore.GREEN)
    afficher_message("                 ENQUETE              — tableau des suspects, alibis et contradictions ; ACCUSER [nom]", Fore.GREEN)
    afficher_message("                 LEXIQUE (ou L)       — mots wolof", Fore.GREEN)
    afficher_message("                 BESOINS (ou ETAT)    — fatigue, faim et soif", Fore.GREEN)
    afficher_message("                 MANGER / BOIRE       — vivres ; l'eau est libre au fleuve et aux puits", Fore.GREEN)
    afficher_message("                 DORMIR (ou REPOS)    — Auberge : 3 h, 8 h ou jusqu'à l'aube ; dehors : camp de 5 h, risqué", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    afficher_message("  Discussion   : PARLER [nom]         — parle à un personnage (3 lettres mini pour un texte libre)", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    afficher_message("  Combat       : 1 = Attaquer  2 = Capacité 1  3 = Capacité 2  4 = Objet  5 = Fuir  6 = Garde", Fore.GREEN)
    afficher_message("                 (ou tape le mot : ATTAQUER, FUIR, etc.)", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    afficher_message("  Général      : SAUVEGARDER  AIDE  QUITTER", Fore.GREEN)
    afficher_message("                 VITESSE              — vitesse du texte : lecture / normale / rapide / instantanée", Fore.GREEN)
    afficher_message("                 (taper une touche pendant l'affichage d'un texte l'affiche tout de suite)", Fore.GREEN)
    afficher_separateur()


def entree_pour_continuer():
    """Pause de lecture : ·  ·  ·   [ Entrée pour continuer ]   ·  ·  ·  (muette en test automatique ou texte instantané)."""
    if FAST or VITESSE_TEXTE <= 0 or os.environ.get("HISTOIRE_AUTO"):
        return
    afficher_message("", Fore.WHITE, mode="instant")
    afficher_message("      ·  ·  ·   [ Entrée pour continuer ]   ·  ·  ·", Fore.GREEN, mode="instant")
    try:
        demander_commande("")
    except Exception:
        pass


def dans_fenetre(titre, fonction):
    """Exécute `fonction` (une commande qui écrit du texte : journal, inventaire, aide…) et montre son texte dans une
    fenêtre séparée, comme la carte. Sans interface graphique (terminal, tests) : la commande écrit comme avant."""
    itf = _interface
    if itf is None or not hasattr(itf, "debut_capture"):
        fonction()
        return
    itf.debut_capture()
    try:
        fonction()
    finally:
        itf.fin_capture(titre)
