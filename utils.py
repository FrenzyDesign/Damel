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


def chemin_donnees_utilisateur(nom_fichier):
    """Fichiers écrits par le joueur (réglages, journal de session) : à côté de l'exe / du projet."""
    if hasattr(sys, '_MEIPASS'):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, nom_fichier)
