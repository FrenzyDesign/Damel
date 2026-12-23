"""theme.py — palette progressive selon l'heure du jeu (sans Tk : testable).

Jour = vert sombre de l'interface, aube/crépuscule = intermédiaires, nuit = noir.
Clés : bg (zone de texte), panel (barres et colonnes), fg (texte discret), dim, map (fond de carte),
       ink (lignes/anneaux, vert), acc (jaune de l'interface : icônes, noms, durées).
"""
CLES = ("bg", "panel", "fg", "dim", "map", "ink", "acc")
NUIT = ("#000000", "#070907", "#9db3a5", "#4e6657", "#000000", "#1f9d57", "#8a7526")
AUBE = ("#08130c", "#0e2016", "#c0bfae", "#5f9a78", "#07120a", "#27b564", "#a88e2a")
JOUR = ("#0f2415", "#143020", "#d0c9b8", "#6fb58a", "#0a1a0a", "#2ecc71", "#c8a830")
IMAGES = [(0, NUIT), (5, NUIT), (6.5, AUBE), (9, JOUR), (16, JOUR), (18.5, AUBE), (20.5, NUIT), (24, NUIT)]


def _rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def melange(a, b, t):
    """Couleur intermédiaire entre a et b (t de 0 à 1)."""
    t = max(0.0, min(1.0, t))
    ra, rb = _rgb(a), _rgb(b)
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ra, rb))


def palette(heure):
    """Palette (dict) pour une heure 0 <= h < 24."""
    h = heure % 24
    i = 0
    while IMAGES[i + 1][0] < h:
        i += 1
    (h0, a), (h1, b) = IMAGES[i], IMAGES[i + 1]
    t = (h - h0) / (h1 - h0)
    return {k: melange(a[j], b[j], t) for j, k in enumerate(CLES)}


def facteur_nuit(heure):
    """1 en pleine nuit, 0 en plein jour (pour les étoiles)."""
    h = heure % 24
    if h < 5.5 or h >= 20.5:
        return 1.0
    if h < 7:
        return 1 - (h - 5.5) / 1.5
    if h >= 19:
        return (h - 19) / 1.5
    return 0.0
