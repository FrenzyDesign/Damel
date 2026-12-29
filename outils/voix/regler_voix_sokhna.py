"""Donne à chaque réplique de Sokhna le TON qui lui va (menace / rage / brisée) et ajoute les 2 lignes d'entrée en combat.
Idempotent : à relancer après extraire_repliques.py / extraire_combat.py, qui réécrivent les CSV.
    python regler_voix_sokhna.py
Écrit aussi a_refaire_sokhna.txt (identifiants à régénérer dans Colab)."""
import csv, os

ICI = os.path.dirname(os.path.abspath(__file__))
TON = {   # identifiant -> voix (tout ce qui n'est pas listé reste « sokhna »)
    # combat : cris et incantations en rage ; défis en menace ; fin du combat brisée
    "CB_T_tang_xol": "sokhna_rage", "CB_T_deret": "sokhna_rage", "CB_AR_01": "sokhna_rage", "CB_AR_02": "sokhna_rage",
    "CB_AR_03": "sokhna_rage", "CB_D_sokhna_diaw_boss_rab_mort_01": "sokhna_rage",
    "CB_D_sokhna_diaw_boss_25_01": "sokhna_brisee", "CB_D_sokhna_diaw_boss_mort_demba_01": "sokhna_brisee",
    "CB_D_sokhna_diaw_boss_mort_seul_01": "sokhna_brisee",
    # scènes : aveux, mort, prière, pardon = brisée ; sceau paniqué = rage ; le reste = menace
    "SC_armes_ceddos_01": "sokhna_brisee", "SC_armes_ceddos_03": "sokhna_brisee", "SC_armes_seul_02": "sokhna_brisee",
    "SC_armes_seul_03_h": "sokhna_brisee", "SC_armes_seul_03_f": "sokhna_brisee",
    "SC_parole_02": "sokhna_brisee", "SC_parole_04": "sokhna_brisee", "SC_sceller_01": "sokhna_rage",
    "SC_priere_05": "sokhna_brisee", "SC_priere_12": "sokhna_brisee", "SC_priere_18": "sokhna_brisee", "SC_priere_21": "sokhna_brisee",
    "SC_reconciliation_negocie_05": "sokhna_brisee", "SC_reconciliation_negocie_06": "sokhna_brisee",
    "SC_mariage_invitation_02": "sokhna_brisee", "SC_garde_invitation_02": "sokhna_brisee",
    "SC_ecouter_02": "sokhna_brisee", "SC_ecouter_08": "sokhna_brisee", "EP_sans_nom_07": "sokhna_brisee",
}
NOUVELLES = [   # lignes jouées dans jeu.py au début du combat final
    ("ENT_ceddos_demba", "Demba Watt", "demba", "0.5", "0.5", "Ngor. Je ne te laisserai pas seul avec elle."),
    ("ENT_armes_sokhna", "Sokhna Diaw", "sokhna_menace", "0.5", "0.5", "Alors meurs, soldat."),
]
a_refaire = []
for nom in ("repliques.csv", "repliques_combat.csv"):
    chemin = os.path.join(ICI, nom)
    with open(chemin, encoding="utf-8", newline="") as f:
        lecteur = csv.DictReader(f, delimiter=";")
        champs, lignes = lecteur.fieldnames, list(lecteur)
    for l in lignes:
        if l["voix"].startswith("sokhna") and not l["voix"].endswith("_cri"):
            l["voix"] = TON.get(l["id"], "sokhna_menace")
            a_refaire.append(l["id"])
        elif "Linguère" in l["texte"]:
            a_refaire.append(l["id"])           # prononciation « Lingaire »
    if nom == "repliques.csv":
        ids = {l["id"] for l in lignes}
        for n in NOUVELLES:
            if n[0] not in ids:
                lignes.append(dict(zip(champs, n)))
            a_refaire.append(n[0])
    with open(chemin, "w", encoding="utf-8", newline="") as f:
        e = csv.DictWriter(f, fieldnames=champs, delimiter=";", lineterminator="\r\n")
        e.writeheader()
        e.writerows(lignes)
a_refaire = sorted(set(a_refaire))
open(os.path.join(ICI, "a_refaire_sokhna.txt"), "w", encoding="utf-8").write("\n".join(a_refaire) + "\n")
print(len(a_refaire), "répliques à régénérer")
