"""Voix du narrateur pour les quêtes, les objectifs et le tutoriel : identifiants stables calculés d'après le texte dit.

Fichier : voix/NV_<empreinte>.ogg, empreinte = sha1 du texte DIT (minuscules). Utilisé par quetes.py et tutoriel.py (lecture)
et par outils/voix/extraire_narration.py (CSV de génération). Une seule source de vérité : les fonctions phrase_* et parlable.
"""
import hashlib
import os
import re
import sys

_SYMBOLES = "─═━➤✓✔✗→★✦●○•▶► \t"      # retirés au début et à la fin de la ligne (les crochets et parenthèses restent)


def empreinte(texte):
    return hashlib.sha1(texte.strip().lower().encode("utf-8")).hexdigest()[:8]


def identifiant(parle, connu=None):
    """connu : nom de Sokhna révélé ? (None = état du jeu). Avant l'Acte 3 le texte dit contient « celle qu'on ne nomme pas »."""
    if "okhna" in parle.lower():
        import utils
        if connu is None:
            connu = utils.NOM_SOKHNA_CONNU
        if not connu:
            parle = utils.masquer_nom_force(parle)
    return "NV_" + empreinte(parle)


# ── Quêtes ──────────────────────────────────────────────────────────────────
def phrase_quete(nom, principale):
    return f"Nouvelle quête {'principale' if principale else 'secondaire'} : {nom}."


def phrase_objectif(texte):
    return f"Objectif : {texte}."


def phrase_accompli(texte):
    return f"Objectif accompli : {texte}."


def phrase_nouvel_objectif(texte):
    return f"Nouvel objectif : {texte}."


def phrase_quete_finie(nom):
    return f"Quête accomplie : {nom}."


# ── Annonce des actes ──────────────────────────────────────────────────────────
ACTES = {1: ("L'ENQUÊTE", "Tu as sept jours pour trouver le vrai coupable."),
         2: ("LA VÉRITÉ CACHÉE", "Tu connais le suspect. Maintenant, trouve les preuves."),
         3: ("LA CONFRONTATION", "Le moment de vérité approche. Marche sur le sanctuaire.")}
_NOMBRES = {1: "un", 2: "deux", 3: "trois"}


def phrase_acte(n):
    """Texte dit pour l'annonce d'un acte : « Acte un. L'enquête. Tu as sept jours… »"""
    titre, desc = ACTES.get(n, ACTES[1])
    return f"Acte {_NOMBRES.get(n, n)}. {titre.capitalize()}. {desc}"


# ── Tutoriel : ce qui est affiché -> ce qui est dit (None = pas de voix) ───────
def parlable(affiche):
    """Texte à dire pour une ligne du tutoriel, ou None : on saute les erreurs (✗), les listes de commandes en retrait,
    les séparateurs, les lignes trop courtes et les « Tape OK pour continuer »."""
    if not affiche:
        return None
    brut = affiche.rstrip()
    t = brut.strip()
    if t.startswith(("✗", "Erreur", "Numéro invalide")) or "pour continuer" in t.lower():
        return None
    if brut.startswith("    ") or "\n" in t:          # liste de commandes en retrait (ex. « N → Nord »)
        return None
    t = t.strip(_SYMBOLES).strip()
    t = re.sub(r"\s+", " ", t)
    if len(t) < 15 or len(t.split()) < 3:
        return None
    if not re.search(r"[A-Za-zÀ-ÿ]{3}", t):
        return None
    if t.isupper():
        t = t.capitalize()                            # « ÉTAPE 1 — SE DÉPLACER » -> « Étape 1 — se déplacer »
    return t if t[-1] in ".!?…:" else t + "."


# ── Lecture ──────────────────────────────────────────────────────────────────
def _fichier(ident):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "voix", ident + ".ogg")


def attendre(limite=25):
    """Attend la fin de la voix en cours (une touche du joueur la coupe). Sans effet en test ou dans le fil principal."""
    try:
        import music, ui as _ui, threading, time as _t
        if _ui.FAST or os.environ.get("HISTOIRE_AUTO") or threading.current_thread() is threading.main_thread():
            return
        fin = _t.time() + limite
        while music.voix_en_cours() and _t.time() < fin:
            if getattr(_ui._interface, "_skip", False):
                _ui._interface._skip = False
                music.couper_voix(150)
                return
            _t.sleep(0.05)
    except Exception:
        pass


def dire(parle, connu=None):
    """Joue la voix du texte dit si elle existe : attend d'abord que la phrase précédente soit finie."""
    try:
        if not parle or os.environ.get("HISTOIRE_AUTO") or os.environ.get("DAMEL_FAST"):
            return False
        chemin = _fichier(identifiant(parle, connu))
        if not os.path.exists(chemin):
            return False
        import music
        attendre()
        return bool(music.jouer_voix(chemin))
    except Exception:
        return False
