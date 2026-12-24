"""rencontres.py — Ennemis aléatoires : le jour (zones.json) et la nuit hors de la ville."""
import random

# Rencontres de nuit (probabilité de base, Initié) ; elles s'ajoutent à celles du jour.
NUIT = {
    "route_thies":    [("bandit", 0.15), ("hyene", 0.10), ("soldat_ronde", 0.08)],
    "foret_thies":    [("bandit", 0.10), ("hyene", 0.20), ("chien_errant", 0.15), ("rab_mauvais", 0.10)],
    "hautes_terres":  [("bandit", 0.12), ("hyene", 0.15), ("rab_mauvais", 0.15), ("chien_errant", 0.10)],
    "bords_fleuve":   [("bandit", 0.10), ("rab_fleuve", 0.08), ("hyene", 0.10)],
    "port_dakar":     [("bandit", 0.12), ("soldat_ronde", 0.10)],
    "village_lebou":  [("chien_errant", 0.10), ("bandit", 0.05)],
    "falaises_dakar": [("bandit", 0.08), ("rab_mauvais", 0.10), ("hyene", 0.10)],
}
# Hausse des rencontres de nuit hors de la ville, selon la difficulté
HAUSSE_NUIT = {"Initié": 0.25, "Guerrier": 0.50, "Damel": 1.00}


def _cle_diff(diff):
    return (diff or "Guerrier").lower().replace("é", "e").replace("è", "e")


def liste_possible(personnage, zone_data):
    """[(monstre, proba)] pour la zone actuelle, jour ou nuit."""
    import temps
    diff = getattr(personnage, "difficulte", "Guerrier")
    spawns = (zone_data or {}).get("ennemis_aleatoires", {})
    base = list(spawns.get(diff) or spawns.get(_cle_diff(diff)) or [])
    if not temps.est_nuit(personnage):               # le Loup-Garou ne sort que la nuit
        base = [(m, p) for m, p in base if m != "loup_garou"]
    hors_ville = personnage.zone_actuelle not in temps.VILLE
    if hors_ville and temps.est_nuit(personnage):
        hausse = 1.0 + HAUSSE_NUIT.get(diff, 0.5)
        base = [(m, min(0.95, p * hausse)) for m, p in base]
        base += [(m, min(0.95, p * hausse)) for m, p in NUIT.get(personnage.zone_actuelle, [])]
    return base


def tirer_ennemi(personnage, zone_data=None, force=False):
    """Retourne la clé d'un monstre qui surgit (ou None). force=True : tire toujours un ennemi s'il y en a."""
    if zone_data is None:
        try:
            from monde import Monde
            zone_data = Monde().obtenir_zone(personnage.zone_actuelle)
        except Exception:
            zone_data = {}
    liste = liste_possible(personnage, zone_data)
    if not liste and force:
        import temps
        liste = list(NUIT.get(personnage.zone_actuelle, [])) or [("bandit", 0.2)]
    if force and liste:
        return random.choices([m for m, _ in liste], weights=[max(p, 0.01) for _, p in liste])[0]
    for cle, proba in liste:
        if random.random() < proba:
            return cle
    return None
