"""Voix des conversations avec les PNJ : identifiants stables calculés d'après le texte de la réplique.

Réplique d'un PNJ : voix/PN_<cle_pnj>_<empreinte>.ogg ; réplique du joueur : voix/PN_J_<empreinte>_h|_f.ogg (partagée entre PNJ).
Empreinte = sha1 du texte cité (sans guillemets, minuscules). Utilisé par pnj.py (lecture) et outils/voix/extraire_pnj.py (CSV).
"""
import hashlib


def citation(texte):
    """Texte entre le premier et le dernier guillemet droit d'une ligne, ou None."""
    i, j = texte.find('"'), texte.rfind('"')
    if i < 0 or j <= i:
        return None
    return texte[i + 1:j].strip() or None


def empreinte(inner):
    return hashlib.sha1(inner.strip().lower().encode("utf-8")).hexdigest()[:8]


def identifiant(cle_pnj, inner, joueur=False, connu=None):
    """connu : le nom de Sokhna est-il révélé ? (None = état du jeu). Avant l'Acte 3, la réplique est dite avec
    « celle qu'on ne nomme pas » : c'est ce texte-là qui donne l'empreinte (donc une autre voix que celle de l'Acte 3)."""
    if "okhna" in inner.lower():
        import utils
        if connu is None:
            connu = utils.NOM_SOKHNA_CONNU
        if not connu:
            inner = utils.masquer_nom_force(inner)
    return f"PN_J_{empreinte(inner)}" if joueur else f"PN_{cle_pnj}_{empreinte(inner)}"
