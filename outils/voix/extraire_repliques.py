"""Extrait toutes les répliques parlées de textes_fins.py dans repliques.csv (une ligne par réplique et par variante de genre).

Usage (depuis la racine du projet) :  python outils/voix/extraire_repliques.py

Identifiant d'une réplique : <section>_<NN>[_h|_f]
  section : OUV_<voie> (ouverture de Sokhna), SC_<scène>, EP_<fin>
  NN      : rang de la réplique parmi les répliques de la section (conditions ignorées)
  _h / _f : version homme / femme quand le texte change (terminaisons, « guerrière »…)
Narration : <section>_N<NNN> (voix « narrateur »). Joueur ({nom}) : <section>_<NN>_h / _f (voix joueur_h / joueur_f). Le prénom du joueur est retiré des textes lus.
"""
import csv, os, re, sys
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, RACINE)
import textes_fins as T

GENRE = {"soldat": ("soldat", "guerrière"), "protecteur": ("protecteur", "protectrice"),
         "Gardien": ("Gardien", "Gardienne"), "le_seul": ("le seul", "la seule")}

# Voix : fichier de référence attendu dans voix_refs/<voix>.wav
VOIX = {
    "Sokhna Diaw": "sokhna",        # femme mûre, voix rauque, fatiguée
    "Thierno Kounta": "thierno",    # homme âgé, voix grave et posée
    "Ndéye Fatou": "ndeye",         # jeune femme, voix claire et tendue
    "Demba Watt": "demba",          # homme grave, puissant
    "Samba Laobé": "samba",         # homme, voix de griot
    "Ibou": "ibou",                 # homme
    "Voix du Damel": "damel_mort",  # la lettre lue : le roi mort parle (écho, voix lointaine)
    "Voix des Rab": "rab",          # voix caverneuse (ralentie / grave)
    "Garde": "figurant_h",
    "Conseil de Mbacké": "ancien",  # voix d'ancien (posée, grave) : distincte de la garde
    "L'ancien du conseil": "ancien",
    "Une tante de Ndéye": "tante",
    "Commandant Ibrahima": "ibrahima",
}


def variantes(texte):
    """Retourne (texte_homme, texte_femme) avec les marques de genre résolues et le prénom du joueur retiré."""
    def resolu(t, femme):
        t = t.replace("{e}", "e" if femme else "")
        for k, (h, f) in GENRE.items():
            t = t.replace("{" + k + "}", f if femme else h)
        t = re.sub(r"\{nom\}\s*,\s*", "", t)          # « {nom}, tiens la lampe » -> « tiens la lampe »
        t = re.sub(r"\s*,\s*\{nom\}", "", t)          # « n'oublie pas, {nom} : » -> « n'oublie pas : »
        t = t.replace("{nom}", "")
        t = re.sub(r"\s+", " ", t).strip()
        return t[:1].upper() + t[1:]
    return resolu(texte, False), resolu(texte, True)


def sections():
    for voie, items in T.OUVERTURE.items():
        if items:
            yield f"OUV_{voie or 'sans_camp'}", items
    yield "OUV_pacte", T.OUVERTURE_PACTE
    for cle, items in T.SCENES.items():
        yield f"SC_{cle}", items
    for cle, items in T.EPILOGUES.items():
        yield f"EP_{cle}", items


def principal():
    lignes = []
    for nom, items in sections():
        n = k = 0
        for it in items:
            if it[0] == "n" or it[0] == "p":              # narration (texte blanc) et phrases-titres : voix du narrateur
                k += 1
                h, f = variantes(it[1])
                ident = f"{nom}_N{k:03d}"
                if h == f:
                    lignes.append((ident, "Narrateur", "narrateur", "0.5", "0.5", h))
                else:
                    lignes.append((ident + "_h", "Narrateur", "narrateur", "0.5", "0.5", h))
                    lignes.append((ident + "_f", "Narrateur", "narrateur", "0.5", "0.5", f))
                continue
            if it[0] != "d":
                continue
            n += 1
            qui, texte = it[1], it[2]
            h, f = variantes(texte)
            if qui == "{nom}":                              # le joueur : sa voix d'homme / de femme
                lignes.append((f"{nom}_{n:02d}_h", "Joueur", "joueur_h", "0.5", "0.5", h))
                lignes.append((f"{nom}_{n:02d}_f", "Joueur", "joueur_f", "0.5", "0.5", f))
                continue
            voix = VOIX.get(qui, "figurant_h")
            intense = qui == "Voix des Rab" or "!" in texte or (qui == "Sokhna Diaw" and "…" in texte and len(texte) < 70)
            ex, cfg = ("0.7", "0.3") if intense else ("0.5", "0.5")
            if h == f:
                lignes.append((f"{nom}_{n:02d}", qui, voix, ex, cfg, h))
            else:
                lignes.append((f"{nom}_{n:02d}_h", qui, voix, ex, cfg, h))
                lignes.append((f"{nom}_{n:02d}_f", qui, voix, ex, cfg, f))
    # Dernière phrase de chaque fin (jeu.py) : le prénom du joueur n'est pas dit, la voix dit « guerrier » / « guerrière »
    for suffixe, mot in (("h", "guerrier"), ("f", "guerrière")):
        lignes.append((f"FIN_dernier_{suffixe}", "Narrateur", "narrateur", "0.5", "0.5",
                       f"Le Cayor ne t'oubliera pas, {mot}. Et toi, tu ne l'oublieras jamais."))
    chemin = os.path.join(os.path.dirname(__file__), "repliques.csv")
    with open(chemin, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["id", "personnage", "voix", "exaggeration", "cfg_weight", "texte"])
        w.writerows(lignes)
    voix = sorted({l[2] for l in lignes if l[2]})
    print(f"{len(lignes)} lignes écrites dans {chemin}")
    print("Voix de référence à fournir (voix_refs/<nom>.wav) :", ", ".join(voix))


if __name__ == "__main__":
    principal()
