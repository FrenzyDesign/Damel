import os
import sys

def chemin_ressource(chemin_relatif):
    """
    Résout un chemin vers les ressources.
    - En mode exe PyInstaller : utilise sys._MEIPASS
    - En mode développement  : utilise le dossier du fichier source
    IMPORTANT : appelé à chaque fois, jamais mis en cache au niveau module,
    pour que _MEIPASS soit bien disponible au moment de l'appel.
    """
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, chemin_relatif)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), chemin_relatif)


class FinDePartie(Exception):
    """Levée quand la partie se termine (mort permanente, victoire finale...).
    Remplace sys.exit(), qui ne fermait pas la fenêtre dans le thread de jeu."""
    def __init__(self, raison="mort"):
        super().__init__(raison)
        self.raison = raison


# ── Nom de la coupable : tenu secret jusqu'à la fin de l'Acte 2 ───────────
NOM_SOKHNA_CONNU = False
_FORMULE = "celle qu'on ne nomme pas"


def definir_nom_sokhna_connu(valeur):
    global NOM_SOKHNA_CONNU
    NOM_SOKHNA_CONNU = bool(valeur)


def synchroniser_nom_sokhna(personnage):
    """Le nom est connu à partir de l'Acte 3 (donc après les deux premiers actes)."""
    definir_nom_sokhna_connu(getattr(personnage, "acte", 1) >= 3)


def masquer_nom(texte):
    """Tant que le nom n'est pas révélé, toute mention de Sokhna Diaw devient une allusion."""
    if NOM_SOKHNA_CONNU:
        return texte
    return masquer_nom_force(texte)


def masquer_nom_force(texte):
    """Remplace Sokhna (Diaw) par « celle qu'on ne nomme pas », que le nom soit connu ou non (voix Acte 1-2)."""
    if not texte or "okhna" not in texte.lower():
        return texte
    import re

    def _rempl(m):
        brut = m.group(0)
        if brut.isupper():
            return _FORMULE.upper()
        avant = texte[:m.start()].rstrip(" \t\"«—-─═[(")
        majuscule = (not avant) or avant[-1] in ".!?:\n"
        return _FORMULE.capitalize() if majuscule else _FORMULE

    return re.sub(r"Sokhna(?:\s+Diaw)?", _rempl, texte, flags=re.IGNORECASE)


def chemin_donnees_utilisateur(nom_fichier):
    """Fichiers écrits par le joueur (réglages, journal de session) : à côté de l'exe / du projet."""
    if hasattr(sys, '_MEIPASS'):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, nom_fichier)


def journaliser_erreur(contexte=""):
    """Journal de bugs automatique : écrit l'erreur en cours dans damel_erreurs.log (à côté de l'exe)."""
    try:
        import os, sys, traceback, datetime
        base = os.path.dirname(sys.executable) if hasattr(sys, "_MEIPASS") else os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(base, "damel_erreurs.log"), "a", encoding="utf-8") as f:
            f.write(f"--- {datetime.datetime.now():%Y-%m-%d %H:%M:%S} · {contexte}\n{traceback.format_exc()}\n")
    except Exception:
        pass
