"""Construit repliques_narration.csv : voix du narrateur pour les quêtes (nouvelle quête, objectifs, fin de quête) et le tutoriel.
Les phrases viennent de voix_texte.py (même code que le jeu) ; l'identifiant est NV_<sha1 du texte dit>.
    python outils/voix/extraire_narration.py
Format : id;personnage;voix;exaggeration;cfg_weight;texte  (comme repliques.csv)."""
import ast, csv, json, os, sys

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, RACINE)
import voix_texte as VT
import utils

lignes, vus = [], set()


def ajouter(parle):
    """Ajoute la phrase ; si elle cite Sokhna : deux voix (nom caché avant l'Acte 3, nom connu ensuite)."""
    variantes = {parle}
    if "okhna" in parle.lower():
        variantes = {utils.masquer_nom_force(parle), parle}
    for v in variantes:
        ident = "NV_" + VT.empreinte(v)
        if ident not in vus:
            vus.add(ident)
            lignes.append((ident, "Narrateur", "narrateur", "0.5", "0.5", v))


# ── Quêtes ──
with open(os.path.join(RACINE, "quetes.py"), encoding="utf-8") as f:
    src = f.read()
principales = set(ast.literal_eval(src.split("PRINCIPALES = ")[1].split("]")[0] + "]"))
with open(os.path.join(RACINE, "data", "quetes.json"), encoding="utf-8") as f:
    quetes = json.load(f)
for cle, q in quetes.items():
    ajouter(VT.phrase_quete(q["nom"], cle in principales))
    ajouter(VT.phrase_quete_finie(q["nom"]))
    for o in q["objectifs"]:
        ajouter(VT.phrase_objectif(o["texte"]))
        ajouter(VT.phrase_accompli(o["texte"]))
        ajouter(VT.phrase_nouvel_objectif(o["texte"]))
for _n in VT.ACTES:
    ajouter(VT.phrase_acte(_n))
n_quetes = len(lignes)

# ── Tutoriel : chaînes constantes passées à afficher_lent / afficher_message / titre_etape ──
with open(os.path.join(RACINE, "tutoriel.py"), encoding="utf-8") as f:
    arbre = ast.parse(f.read())
for noeud in ast.walk(arbre):
    if isinstance(noeud, ast.Call) and getattr(noeud.func, "id", None) in ("afficher_lent", "afficher_message", "titre_etape") and noeud.args:
        a = noeud.args[0]
        if isinstance(a, ast.Constant) and isinstance(a.value, str):
            texte = ("  " + a.value) if noeud.func.id == "titre_etape" else a.value
            p = VT.parlable(texte)
            if p:
                ajouter(p)

chemin = os.path.join(os.path.dirname(__file__), "repliques_narration.csv")
with open(chemin, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter=";", lineterminator="\r\n")
    w.writerow(["id", "personnage", "voix", "exaggeration", "cfg_weight", "texte"])
    w.writerows(lignes)
print(f"{len(lignes)} lignes ({n_quetes} de quêtes, {len(lignes) - n_quetes} de tutoriel) -> {chemin}")
