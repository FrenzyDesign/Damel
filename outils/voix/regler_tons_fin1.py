"""Règle exaggeration / cfg_weight des répliques de la Fin 1 (Ceddos) selon qui parle et la scène.
Plus exaggeration est haut, plus la voix joue ; plus cfg_weight est bas, plus le débit est lent et posé.
Usage : python regler_tons_fin1.py   (modifie repliques.csv sur place)"""
import csv

PREFIXES = ("OUV_ceddos", "SC_armes_ceddos", "EP_ceddos")
TONS = {                      # voix : (exaggeration, cfg_weight)
    "narrateur": (0.65, 0.40),    # conteur : vivant, rythme posé
    "sokhna": (0.75, 0.35),
    "demba": (0.70, 0.35),
    "ndeye": (0.75, 0.35),
    "thierno": (0.60, 0.40),
    "joueur_h": (0.65, 0.40),
    "joueur_f": (0.65, 0.40),
    "figurant_h": (0.55, 0.45),
}
SCENES = {                    # scène dramatique : mort de Sokhna (réglage plus fort)
    "SC_armes_ceddos": (0.15, -0.05),
}
with open("repliques.csv", encoding="utf-8", newline="") as f:
    lecteur = csv.DictReader(f, delimiter=";")
    champs = lecteur.fieldnames
    lignes = list(lecteur)
n = 0
for l in lignes:
    if l["id"].startswith(PREFIXES) and l["voix"] in TONS:
        e, c = TONS[l["voix"]]
        for pre, (de, dc) in SCENES.items():
            if l["id"].startswith(pre):
                e, c = e + de, c + dc
        l["exaggeration"], l["cfg_weight"] = f"{e:.2f}", f"{c:.2f}"
        n += 1
with open("repliques.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=champs, delimiter=";", quoting=csv.QUOTE_MINIMAL)
    w.writeheader()
    w.writerows(lignes)
print(n, "répliques réglées")
