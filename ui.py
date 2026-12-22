import os
import time
from colorama import init, Fore, Back, Style
init()

_interface = None

# ── Réglages de fluidité ──────────────────────────────────────────────────
# DAMEL_FAST=1 (tests automatiques) : aucune attente.
FAST = bool(os.environ.get("DAMEL_FAST"))
# Outils de développement : bouton « Copier » + commande COPIER (à passer à False à la fin du dev).
MODE_DEV = True

# Vitesse du texte : (nom, facteur). « lecture » = ~22 caractères/seconde, pour lire pendant l'écriture.
_NIVEAUX_VITESSE = [("lecture", 1.0), ("normale", 0.6), ("rapide", 0.25), ("instantanée", 0.0)]
VITESSE_TEXTE = 1.0
CARACTERES_PAR_SECONDE = 14.0
DUREE_MAX_LIGNE = 8.0      # secondes, à vitesse « lecture »
CARACTERES_PAR_SECONDE_MSG = 30.0   # lignes « normales » (menus, descriptions) : machine à écrire plus vive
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
            v = float(json.load(f).get("vitesse", 1.0))
        if v in [n[1] for n in _NIVEAUX_VITESSE]:
            VITESSE_TEXTE = v
    except Exception:
        pass

def _sauver_reglages():
    try:
        import json
        with open(_fichier_reglages(), "w", encoding="utf-8") as f:
            json.dump({"vitesse": VITESSE_TEXTE}, f)
    except Exception:
        pass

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

def _laisser_lire(texte):
    """Temps de lecture après une ligne affichée d'un coup : les blocs n'arrivent plus tous
    en même temps. Proportionnel à la longueur, réglé par « vitesse », coupé si on tape une touche."""
    import threading
    if FAST or VITESSE_TEXTE <= 0 or not texte.strip():
        return
    if threading.current_thread() is threading.main_thread():
        return
    attente = min(0.25 + len(texte) / 60.0, 1.6) * VITESSE_TEXTE
    fin = time.time() + attente
    while time.time() < fin:
        if getattr(_interface, "_skip", False):
            _interface._skip = False
            return
        time.sleep(0.03)

def afficher_message(texte, couleur=None):
    if _interface:
        mapping = {
            Fore.YELLOW: "or",
            Fore.GREEN:  "vert",
            Fore.RED:    "rouge",
            Fore.WHITE:  "blanc",
            None:        "or",
        }
        tag = mapping.get(couleur, "or")
        if (FAST or VITESSE_TEXTE <= 0 or not texte.strip() or len(texte) < 12
                or not hasattr(_interface, "ecrire_lent")):
            _interface.ecrire(texte, tag=tag)
        else:
            _interface.ecrire_lent(
                texte, tag=tag,
                duree=min(len(texte) / CARACTERES_PAR_SECONDE_MSG, 4.0) * VITESSE_TEXTE)
        _laisser_lire(texte)
    else:
        if couleur:
            print(f"{couleur}{texte}{Style.RESET_ALL}")
        else:
            print(texte)

def afficher_rapide(texte, couleur=None):
    """Ligne instantanée (compatibilité v6)."""
    afficher_message(texte, couleur)

def afficher_lent(texte, couleur=Fore.WHITE, delai=0.025):
    """
    Interface graphique : effet « machine à écrire » rendu par Tkinter
    (aucune attente bloquante, durée plafonnée, ignorable en tapant une touche).
    Terminal : lettre par lettre comme avant.
    """
    if _interface:
        mapping = {
            Fore.YELLOW: "or",
            Fore.GREEN:  "vert",
            Fore.RED:    "rouge",
            Fore.WHITE:  "blanc",
        }
        tag = mapping.get(couleur, "or")
        if FAST or VITESSE_TEXTE <= 0 or delai <= 0 or not hasattr(_interface, "ecrire_lent"):
            _interface.ecrire(texte, tag=tag)
        else:
            duree = min(len(texte) / CARACTERES_PAR_SECONDE, DUREE_MAX_LIGNE) * VITESSE_TEXTE
            _interface.ecrire_lent(texte, tag=tag, duree=duree)
    else:
        print(couleur, end="", flush=True)
        for lettre in texte:
            print(lettre, end="", flush=True)
            if not FAST:
                time.sleep(delai)
        print(Style.RESET_ALL, flush=True)

def demander_commande(prompt="> ", garder_casse=False):
    if _interface:
        commande = _interface.obtenir_commande(prompt)
        return commande if garder_casse else commande.lower().strip()
    else:
        commande = input(f"{Fore.GREEN}{prompt}{Style.RESET_ALL}")
        return commande.strip() if garder_casse else commande.strip().lower()

def pause(secondes=0.5):
    """Petite respiration narrative — raccourcie et ignorée en mode FAST."""
    if FAST or VITESSE_TEXTE <= 0:
        return
    time.sleep(min(secondes, 1.5) * PAUSE_FACTEUR * VITESSE_TEXTE)

def afficher_separateur():
    if _interface:
        _interface.ecrire("════════════════════════════════════════════", tag="or")
    else:
        print(f"{Fore.YELLOW}════════════════════════════════════════════{Style.RESET_ALL}")

def barre_pv(nom, pv, pv_max):
    largeur = 16
    rempli = int((pv / pv_max) * largeur)
    vide = largeur - rempli
    barre = "■" * rempli + " " * vide
    texte = f"{nom:<20} PV {barre}  {pv}/{pv_max}"
    afficher_lent(texte, Fore.WHITE, delai=0.01)

def afficher_zone(nom_zone, description, sorties, presents, objets):
    afficher_separateur()
    afficher_lent(f"[ {nom_zone.upper()} ]", Fore.YELLOW, delai=0.05)
    afficher_lent(f"{description}", Fore.YELLOW, delai=0.03)
    afficher_message("", Fore.WHITE)
    afficher_lent(f"Sorties               : {', '.join(sorties.keys())}", Fore.YELLOW, delai=0.02)
    afficher_lent(f"Présents dans la zone : {', '.join(presents) if presents else 'Personne.'}", Fore.YELLOW, delai=0.02)
    afficher_lent(f"Objets                : {', '.join(objets) if objets else 'Rien.'}", Fore.YELLOW, delai=0.02)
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
    afficher_message("  Personnage   : STATS                — affiche tes statistiques", Fore.GREEN)
    afficher_message("                 JOURNAL (ou J)       — indices et quêtes", Fore.GREEN)
    afficher_message("                 LEXIQUE (ou L)       — mots wolof", Fore.GREEN)
    afficher_message("                 REPOS                — (à l'Auberge) regagne tous tes PV", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    afficher_message("  Discussion   : PARLER [nom]         — parle à un personnage (3 lettres mini pour un texte libre)", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    afficher_message("  Combat       : 1 = Attaquer  2 = Capacité  3 = Objet  4 = Fuir", Fore.GREEN)
    afficher_message("                 (ou tape le mot : ATTAQUER, FUIR, etc.)", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    afficher_message("  Général      : SAUVEGARDER  AIDE  QUITTER", Fore.GREEN)
    afficher_message("                 VITESSE              — vitesse du texte : lecture / normale / rapide / instantanée", Fore.GREEN)
    afficher_message("                 (taper une touche pendant l'affichage d'un texte l'affiche tout de suite)", Fore.GREEN)
    afficher_separateur()
