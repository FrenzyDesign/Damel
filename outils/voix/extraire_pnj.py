"""Extrait les répliques parlées d'une conversation avec un PNJ vers repliques_pnj.csv (mêmes colonnes que repliques.csv).

Usage (racine du projet) :  python outils/voix/extraire_pnj.py commandant_ibrahima [autre_pnj ...]
Les identifiants viennent de voix_pnj.py (empreinte du texte) : le jeu retrouve la voix sans table de correspondance.
"""
import csv, json, os, re, sys
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, RACINE)
import voix_pnj as V

VOIX_PNJ = {"commandant_ibrahima": ("Commandant Ibrahima", "ibrahima"),
            "samba_laobe": ("Samba Laobé", "samba"), "prisonnier_ibou": ("Prisonnier Ibou", "ibou"),
            "ndeye_fatou": ("Ndéye Fatou", "ndeye"), "thierno_kounta": ("Thierno Kounta", "thierno"),
            "demba_watt": ("Demba Watt", "demba"),
            "servante_rokhaya": ("Servante Rokhaya", "rokhaya"), "marchande_fatou": ("Marchande Mame Diarra", "mame_diarra"),
            "aubergiste_mariama": ("Aubergiste Mariama", "mariama"), "noble_amadou": ("Noble Amadou", "amadou"),
            "tegg_moussa": ("Tëgg Moussa", "moussa"),
            "gardien_oumar": ("Gardien Oumar", "oumar"), "vieux_temoin_abdou": ("Vieux Témoin Abdou", "abdou"),
            "guerisseuse_ndeye": ("Guérisseuse Coumba", "guerisseuse"), "pecheur_alioune": ("Pêcheur Alioune", "alioune"),
            "birane": ("Birane", "birane"), "mourtada": ("Mourtada", "mourtada"), "baye_ibou": ("Marchand Baye Mor", "baye"),
            "marchand_kofi": ("Marchand Pape Samb", "kofi"), "serigne_modou": ("Serigne Modou", "serigne"),
            "talibe_moussa": ("Talibé Ousmane", "talibe"), "capitaine_ngagne": ("Capitaine Ngagne Sarr", "ngagne"),
            "biram_seck": ("Meïssa Seck", "meissa"), "awa_gueye": ("Awa Gueye", "awa"), "khady_mbaye": ("Khady Mbaye", "khady")}
# Répliques écrites dans le code (pnj.py) : (qui, texte)
EN_DUR = {"commandant_ibrahima": [
    ("pnj", "Le libérer ? Un homme qui sème des rumeurs en pleine crise… Pourquoi prendrais-je ce risque ? Donne-moi une raison."),
    ("pnj", "Ibou ? S'il a coopéré avec ton enquête... soit. Je lèverai l'ordre de détention, mais avant, j'aimerais que tu fasses quelque chose pour moi."),
    ("joueur", "Quoi exactement ?"),
    ("pnj", "J'ai eu vent d'une autre personne suspecte qui répand des rumeurs et sème le désordre dans le royaume."),
    ("joueur", "As-tu une idée de l'endroit où il peut se trouver ?"),
    ("pnj", "D'après mes sources, les rumeurs auraient commencé à se propager au Quartier des Forgerons. Tu devrais commencer par là-bas."),
    ("joueur", "Baxna, je vais voir ce que je peux faire."),
    ("pnj", "Démal. Si tu l'arrêtes, à ton retour, je libérerai Ibou."),
    ("pnj", "Birane est arrêté ? Bien. Un agitateur de moins. Tu as tenu parole : je lève l'ordre de détention d'Ibou. Il est libre."),
]}


# Répliques écrites en dur dans pnj.py (discours de Samba, duel de Demba, chefs de faction…), relevées par outils/voix/repliques_pnj_code.json
CODE = json.load(open(os.path.join(os.path.dirname(__file__), "repliques_pnj_code.json"), encoding="utf-8"))


def citations(chaine):
    return V.citation(chaine) if '"' in chaine else None


def _versions(texte, nom_seul=False):
    """Une réplique qui nomme Sokhna existe en deux versions : nom connu (Acte 3) et « celle qu'on ne nomme pas » (avant)."""
    if "okhna" not in texte.lower():
        return [(None, texte)]
    if nom_seul:                        # scène réservée à l'Acte 3 (nom déjà révélé) : une seule version
        return [(True, texte)]
    import utils
    return [(True, texte), (False, utils.masquer_nom_force(texte))]


def principal():
    cles = sys.argv[1:] or ["commandant_ibrahima"]
    donnees = json.load(open(os.path.join(RACINE, "data", "pnj.json"), encoding="utf-8"))
    lignes, vus = [], set()

    def ajouter(ident, perso, voix, texte):
        if ident in vus:
            return
        vus.add(ident)
        lignes.append([ident, perso, voix, "0.5", "0.5", texte])

    def joueur(texte, nom_seul=False):
        for connu, t in _versions(texte, nom_seul):
            ident = V.identifiant("", texte, joueur=True, connu=connu)
            ajouter(ident + "_h", "Joueur", "joueur_h", t)
            ajouter(ident + "_f", "Joueur", "joueur_f", t)

    for cle in cles:
        nom, voix = VOIX_PNJ[cle]
        p = donnees[cle]

        def pnj(texte, nom_seul=False):
            for connu, t in _versions(texte, nom_seul):
                ajouter(V.identifiant(cle, texte, connu=connu), nom, voix, t)
        def option(o):
            c = citations(o.get("texte", ""))
            if c and not o["texte"].lstrip().startswith("("):
                joueur(c)
            if o.get("info"):                      # « info » est dit quel que soit l'effet (info, quete…)
                pnj(o["info"])
            if o.get("reaction"):
                pnj(o["reaction"])
        for classe, t in p.get("dialogue_classe_hostile", {}).items():       # accueil des classes hostiles
            c = citations(t)
            if c:
                pnj(c)
        for rel, d in p["dialogues"].items():
            for o in d.get("options_exclusives", {}).values():                 # options propres à une classe / race / genre
                option(o)
            for t in [d.get("texte")] + [a.get("texte") for a in d.get("textes_alt", [])]:
                c = citations(t or "")
                if c:
                    pnj(c)
            for o in d.get("options", []):
                option(o)
        for qui, texte in EN_DUR.get(cle, []):
            (pnj if qui == "pnj" else joueur)(texte)
        for qui, texte, nom_seul in CODE.get(cle, []):
            (pnj if qui == "pnj" else joueur)(texte, nom_seul)
    for qui, texte, nom_seul in CODE.get("*", []):                             # répliques du joueur écrites dans le code
        joueur(texte, nom_seul)
    sortie = os.path.join(os.path.dirname(__file__), "repliques_pnj.csv")
    with open(sortie, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";", lineterminator="\r\n")
        w.writerow(["id", "personnage", "voix", "exaggeration", "cfg_weight", "texte"])
        w.writerows(lignes)
    print(len(lignes), "lignes ->", sortie)


if __name__ == "__main__":
    principal()
