"""
carte.py — Carte du Cayor générée automatiquement à partir de data/zones.json.
Aucune coordonnée à maintenir : la grille est déduite des sorties (nord/sud/est/ouest).
- Interface graphique : fenêtre « Carte du Cayor » qui se met à jour à chaque déplacement.
- Terminal / repli : carte en texte.
"""
from collections import deque
from colorama import Fore
from ui import afficher_message, get_interface

DIRS = {"nord": (0, -1), "sud": (0, 1), "est": (1, 0), "ouest": (-1, 0)}


def calculer_grille(zones, depart="palais_royal"):
    """Retourne {cle_zone: (x, y)}. Les sorties du jeu forment une grille cohérente."""
    pos = {depart: (0, 0)}
    file = deque([depart])
    while file:
        c = file.popleft()
        for d, t in zones[c]["sorties"].items():
            if t in pos or t not in zones:
                continue
            dx, dy = DIRS[d]
            pos[t] = (pos[c][0] + dx, pos[c][1] + dy)
            file.append(t)
    return pos


NOMS_COURTS = {
    "palais_royal": "Palais", "appartements_damel": "Appart.", "mosquee": "Mosquée",
    "quartier_nobles": "Nobles", "place_marche": "Marché", "auberge": "Auberge",
    "prison_royale": "Prison", "quartier_forgerons": "Forges", "route_thies": "Route",
    "foret_thies": "Forêt", "hautes_terres": "H. Terres", "bords_fleuve": "Fleuve",
    "port_dakar": "Port", "village_lebou": "Lébou", "falaises_dakar": "Falaises",
    "sanctuaire_sokhna": "Sanctuaire",
}


def donnees_carte(monde, personnage):
    """Carte sans spoiler : seules les zones visitées ou voisines d'une zone visitée
    apparaissent ; les voisines non visitées sont masquées (« ??? »)."""
    zones = monde.zones
    grille = calculer_grille(zones)
    connues = {c for c, z in zones.items() if z.get("visite") or c == personnage.zone_actuelle}
    visibles = set(connues)
    for c in connues:
        for t in zones[c]["sorties"].values():
            if t in zones:
                visibles.add(t)
    noeuds, liens = [], set()
    for cle, (x, y) in grille.items():
        if cle not in visibles:
            continue
        z = zones[cle]
        if cle == personnage.zone_actuelle:
            etat = "actuelle"
        elif z.get("visite"):
            etat = "visitee"
        else:
            etat = "inconnue"
        masque = etat == "inconnue"
        noeuds.append({
            "cle": cle, "nom": "???" if masque else z["nom"],
            "court": "?" if masque else NOMS_COURTS.get(cle, z["nom"][:10]),
            "x": x, "y": y, "etat": etat,
            "acte": 0 if masque else z.get("acte_requis", 1),
            "cle_requise": False if masque else bool(z.get("cle_requise")),
            "pnj": [] if masque else list(z.get("presents", [])),
        })
        for d, t in z["sorties"].items():
            if t in visibles:
                liens.add(tuple(sorted((cle, t))))
    return {"noeuds": noeuds, "liens": sorted(liens), "acte": personnage.acte}


def carte_ascii(donnees):
    noeuds = donnees["noeuds"]
    xs = [n["x"] for n in noeuds]; ys = [n["y"] for n in noeuds]
    par_pos = {(n["x"], n["y"]): n for n in noeuds}
    larg = 22
    lignes = []
    symbole = {"actuelle": "★", "visitee": "✓", "inconnue": " ", "acte": "✗"}
    for y in range(min(ys), max(ys) + 1):
        ligne = ""
        sous = ""
        for x in range(min(xs), max(xs) + 1):
            n = par_pos.get((x, y))
            if n:
                nom = n["nom"].replace("Palais Royal de Mbacké", "Palais Royal")
                txt = f"[{symbole[n['etat']]} {nom[:larg-5]}]"
                ligne += txt.ljust(larg)
                sous += ("  |".ljust(larg)) if (x, y + 1) in par_pos and tuple(sorted((n["cle"], par_pos[(x, y + 1)]["cle"]))) in [tuple(l) for l in donnees["liens"]] else " " * larg
            else:
                ligne += " " * larg
                sous += " " * larg
        lignes.append(ligne.rstrip())
        lignes.append(sous.rstrip())
    return lignes


def afficher_carte(monde, personnage):
    donnees = donnees_carte(monde, personnage)
    itf = get_interface()
    if itf is not None and hasattr(itf, "ouvrir_carte"):
        itf.ouvrir_carte(donnees)
        afficher_message("  [ Carte du Cayor ouverte dans une fenêtre — elle se met à jour toute seule ]", Fore.GREEN)
        return
    afficher_message("  ══ CARTE DU CAYOR ══   (★ ici · ✓ visité · ✗ pas encore accessible)", Fore.YELLOW)
    for l in carte_ascii(donnees):
        afficher_message(l, Fore.GREEN)
