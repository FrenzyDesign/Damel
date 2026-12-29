"""Extrait les répliques PARLÉES des combats (textes_combat.py) dans repliques_combat.csv.

Usage (depuis la racine du projet) :  python outils/voix/extraire_combat.py

Identifiants (préfixe CB_) :
  CB_D_<boss>_<événement>[_<variante>]_<NN>   dialogues de combat (début, 50 %, mort…)
  CB_T_<technique>        parole d'une technique de boss          CB_C_<technique>   CRI du nom de la technique (voix <perso>_cri)
  CB_BB_<NN>              Maodo Ka : le bouclier se brise          CB_AR_<NN>         Sokhna : appel de Rab bu Ñuul
  CB_DT_<technique>       Demba (allié) : parole de technique      CB_CD_<technique>  Demba : CRI du nom
  CB_DA_<clé>             Demba (allié) : réponses (soin, relever)
  CB_DF_<…>               défaites                                 CB_NG_victoire/defaite   fin du duel (Ngor)
  CB_FT_<boss>            fuite tentée                              CB_FR_<ennemi>     fuite réussie
  CB_PJ_<clé>_h|_f        CRI du joueur (techniques de classe, passifs)
  CB_INC_<clé>_h|_f       incantation du joueur (parole)           CB_CN_<NOM>_h|_f   CRI du nom d'incantation
Voix « <perso>_cri » : cri façon anime (voix dessinée criante + écho), voir generer_voix_clone.py.
"""
import csv, json, os, re, sys, unicodedata
RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, RACINE)
import textes_combat as C

VOIX = {"Malal": "malal", "Demba Watt": "demba", "Maodo Ka": "maodo_ka", "Sokhna Diaw": "sokhna", "Mbayang": "mbayang"}
BOSS_VOIX = {"executeur_guilde": "malal", "duel_demba": "demba", "gardien_coffre": "maodo_ka", "rab_fleuve": "mbayang",
             "sokhna_diaw_boss": "sokhna", "loup_garou": "loup_garou", "rab_bu_nuul": "rab"}
TECH_VOIX = {"dogal": "malal", "poson": "malal", "aar": "maodo_ka", "tej": "maodo_ka", "deret": "sokhna", "tang_xol": "sokhna",
             "ndepp": "mbayang", "lendem": "rab", "woote": "loup_garou", "feyu": "demba", "duma": "loup_garou"}
ENNEMI_VOIX = {"bandit": "bandit", "sbire_guilde": "guilde", "homme_main_guilde": "guilde", "soldat_ronde": "garde",
               "garde_palais": "garde", "cultiste": "cultiste", "rab_mauvais": "rab"}
NOMS = {"malal": "Malal", "demba": "Demba Watt", "maodo_ka": "Maodo Ka", "sokhna": "Sokhna Diaw", "mbayang": "Mbayang",
        "loup_garou": "Loup-Garou", "rab": "Rab", "bandit": "Bandit", "guilde": "Guilde", "garde": "Garde", "cultiste": "Cultiste"}

lignes = []
INDEX = {"t": {}, "c": {}, "p": {}}      # texte parlé -> id ; (nom|sous-titre) d'un cri -> id ; passifs -> id


def norm(t):
    t = t.replace("’", "'").replace("\u00a0", " ")
    return re.sub(r"\s+", " ", t).strip().lower()


def _reg(d, cle, id_, voix):
    g = id_[-1] if voix.startswith("joueur_") and id_[-2:] in ("_h", "_f") else None
    if g:
        d.setdefault(cle, {})[g] = id_
    else:
        d.setdefault(cle, id_)


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def ajouter(id_, voix, texte, perso=None, cri_cle=None, passif=None):
    texte = re.sub(r"\s+", " ", texte).strip()
    if texte:
        if voix.endswith("_cri"):
            if cri_cle:
                _reg(INDEX["c"], slug(cri_cle[0]) + "|" + slug(cri_cle[1] or ""), id_, voix)
            if passif:
                _reg(INDEX["p"], passif, id_, voix)
        else:
            _reg(INDEX["t"], norm(texte), id_, voix)
        lignes.append([id_, perso or NOMS.get(voix.replace("_cri", ""), voix), voix, "0.5", "0.5", texte])


def cri(nom, sous=None):
    """Nom de technique crié, suivi de son sous-titre : « DOGAL » + « La sentence » -> « Dogal ! La sentence ! »."""
    n = nom.strip().rstrip("!").strip()
    n = n[:1].upper() + n[1:].lower()
    if sous:
        s = sous.strip().rstrip("!.").strip()
        return f"{n} ! {s[:1].upper() + s[1:]} !"
    return n + " !"


def tirer_replique(texte):
    """Extrait la première réplique entre « » ou entre guillemets droits dans une phrase narrée."""
    m = re.search(r"«\s*(.+?)\s*»", texte)
    return m.group(1) if m else None


# ── Dialogues de combat ──
def parcourir(boss, ev, val, prefixe):
    if isinstance(val, dict):
        for var, sous in val.items():
            parcourir(boss, ev, sous, prefixe + "_" + var)
        return
    for i, (qui, texte) in enumerate(val, 1):
        if qui in VOIX:
            ajouter(f"CB_D_{boss}_{prefixe}_{i:02d}", VOIX[qui], texte, qui)


for boss, evs in C.DIALOGUES.items():
    for ev, val in evs.items():
        parcourir(boss, ev, val, ev)

# ── Techniques de boss : parole (si parlée) + cri du nom ──
for cle, (texte, nom, _desc, parole) in C.TECHNIQUES.items():
    v = TECH_VOIX[cle]
    if parole:
        ajouter(f"CB_T_{cle}", v, texte)
    ajouter(f"CB_C_{cle}", v + "_cri", cri(nom, _desc), cri_cle=(nom, _desc))

# ── Maodo Ka : bouclier brisé ; Sokhna : appel de Rab bu Ñuul ──
for i, t in enumerate(C.BOUCLIER_BRISE, 1):
    ajouter(f"CB_BB_{i:02d}", "maodo_ka", t)
for i, t in enumerate(C.APPEL_RAB, 1):
    ajouter(f"CB_AR_{i:02d}", "sokhna", t)
ajouter("CB_C_appel_ombre", "sokhna_cri", cri("Rab bu Ñuul", "Le Pacte de l'Ombre"), cri_cle=("Rab bu Ñuul", "Le Pacte de l'Ombre"))

# ── Demba allié ──
for cle, (parole, nom, _d) in C.DEMBA_TECH.items():
    ajouter(f"CB_DT_{slug(cle)}", "demba", parole)
    if slug(cle) != "feyu":
        ajouter(f"CB_CD_{slug(cle)}", "demba_cri", cri(nom, _d), cri_cle=(nom, _d))
for cle in ("soin_ok", "soin_refus", "soin_quota", "relever"):
    r = tirer_replique(C.DEMBA[cle])
    if r:
        ajouter(f"CB_DA_{cle}", "demba", r)

# ── Défaites ──
for boss, (_son, qui, texte, _fin) in C.DEFAITES.items():
    if qui in VOIX:
        ajouter(f"CB_DF_{boss}", VOIX[qui], texte, qui)
ajouter("CB_DF_sokhna_seul", "sokhna", C.SOKHNA_DEFAITE_SEUL)
ajouter("CB_DF_sokhna_demba", "sokhna", C.SOKHNA_DEFAITE_DEMBA)
ajouter("CB_DF_demba_sokhna", "demba", C.DEMBA_DEFAITE_SOKHNA)
ajouter("CB_NG_victoire", "demba", tirer_replique(C.NGOR_VICTOIRE) or "")
ajouter("CB_NG_defaite", "demba", tirer_replique(C.NGOR_DEFAITE) or "")

# ── Fuite ──
for boss, (qui, texte) in C.FUITE_TENTATIVE.items():
    if qui in VOIX:
        ajouter(f"CB_FT_{boss}", VOIX[qui], texte, qui)
for ennemi, (_q, texte) in C.FUITE_REUSSIE.items():
    ajouter(f"CB_FR_{ennemi}", ENNEMI_VOIX[ennemi], texte)

# ── Le joueur : cris des techniques de classe et des passifs, incantations ──
try:
    import combat as _CB
    CARTES = {slug(k): v for k, v in _CB.CARTES_PERSO.items()}
except Exception:
    CARTES = {}


def cris_joueur(dico, passifs=False):
    for cle, texte in dico.items():
        nom = texte.split("!")[0]
        sous = (CARTES.get(slug(cle)) or CARTES.get(slug(cle).split("_")[0]) or (None, None))[1]
        for g in ("h", "f"):
            ajouter(f"CB_PJ_{slug(cle)}_{g}", f"joueur_{g}_cri", cri(nom, sous), "Joueur",
                    cri_cle=None if passifs else (nom.strip(), sous), passif=cle if passifs else None)


cris_joueur(C.NARRATION)
cris_joueur(C.PASSIFS, passifs=True)
vus = set()
for cle, (parole, nom) in C.INCANTATIONS.items():
    for g in ("h", "f"):
        ajouter(f"CB_INC_{slug(cle)}_{g}", f"joueur_{g}", parole, "Joueur")
        if nom not in vus:
            ajouter(f"CB_CN_{slug(nom)}_{g}", f"joueur_{g}_cri", cri(nom, CARTES.get(slug(nom), (None, None))[1]), "Joueur",
                    cri_cle=(nom, CARTES.get(slug(nom), (None, None))[1]))
    vus.add(nom)

with open(os.path.join(RACINE, "voix", "index_combat.json"), "w", encoding="utf-8") as fh:
    json.dump(INDEX, fh, ensure_ascii=False, indent=0)
chemin = os.path.join(os.path.dirname(__file__), "repliques_combat.csv")
with open(chemin, "w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["id", "personnage", "voix", "exaggeration", "cfg_weight", "texte"])
    w.writerows(lignes)
par_voix = {}
for l in lignes:
    par_voix[l[2]] = par_voix.get(l[2], 0) + 1
print(len(lignes), "répliques ->", chemin)
for v, n in sorted(par_voix.items()):
    print(f"  {v:16} {n}")
