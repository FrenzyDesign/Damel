import json
import re
import random
import time
from colorama import Fore
from music import arreter_musique, jouer_son
from ui import afficher_statut as afficher_lent, afficher_message, barre_pv, demander_commande, pause, impact
from utils import chemin_ressource
import textes_combat as T

CAPACITES_COMBAT = {          # première capacité active
    "Ceddo":         "Dagg",
    "Griot":         "Tagg",
    "Marabout":      "Safara",
    "Borom Xam-Xam": "Garab",
    "Gaïndé":        "Simb",
    "Tëgg":          "Door",
}
CAPACITES_SECONDE = {         # seconde capacité active
    "Ceddo":         "Rey",
    "Griot":         "Xas",
    "Marabout":      "Ñaan",
    "Borom Xam-Xam": "Setlou",
    "Gaïndé":        "Khirou",
    "Tëgg":          "Weñ",
}
CAPACITES_MAINS_NUES = {      # Ceddo sans arme : gestes de lutte à la place de Dagg / Rey
    "Ceddo": ("Gaañ", "Mbott"),
    "Tëgg":  ("Moytu", "Loxo-weñ"),     # sans arme, le forgeron n'a plus de marteau : il esquive et durcit ses poings
}


def capacites_du_moment(personnage, inventaire):
    """(capacité 1, capacité 2) : à mains nues, un Ceddo troque Dagg/Rey contre Gaañ/Mbott."""
    c1 = CAPACITES_COMBAT.get(personnage.classe, "Capacité")
    c2 = CAPACITES_SECONDE.get(personnage.classe, "Capacité")
    if inventaire is not None and inventaire.arme_equipee is None and personnage.classe in CAPACITES_MAINS_NUES:
        return CAPACITES_MAINS_NUES[personnage.classe]
    return c1, c2


def _pl(n):
    return "dégât" if abs(n) == 1 else "dégâts"


PASSIVES = {                  # capacité passive (toujours active)
    "Ceddo":         "Ngor",
    "Griot":         "Waxtaan",
    "Marabout":      "Baraka",
    "Borom Xam-Xam": "Gëstu",
    "Gaïndé":        "Jàmbaar",
    "Tëgg":          "Dëgër",
}

UTILISATIONS_MAX = {
    "dagg": 2, "rey": 1,
    "gaañ": 2, "mbott": 1,          # Ceddo à mains nues
    "tagg": 2, "xas": 2,
    "safara": 2, "ñaan": 1,
    "garab": 2, "setlou": 1,
    "simb": 2, "khirou": 1,
    "door": 1, "weñ": 1,
    "moytu": 1, "loxo-weñ": 1,      # Tëgg à mains nues
}

# ── Probabilités de fuite selon difficulté ───────────────────────────────────
PROBA_FUITE = {
    "Initié":   1.0,
    "Guerrier": 0.65,
    "Damel":    0.35,
}

# ── Probabilité de double combat (ennemi supplémentaire après victoire) ───────
# Ennemis dont la seconde vague est OBLIGATOIRE (toutes difficultés) : l'Exécuteur se relève toujours.
SECONDE_VAGUE_OBLIGATOIRE = {"executeur_guilde"}

PROBA_DOUBLE = {
    "Initié":   0.0,
    "Guerrier": 0.12,
    "Damel":    0.25,
}

def charger_monstre(cle):
    with open(chemin_ressource("data/monstres.json"), encoding="utf-8") as f:
        monstres = json.load(f)
    monstre = monstres.get(cle, None)
    if monstre:
        monstre["paralyse"] = 0
        monstre["maudit"] = 0
    return monstre

def get_sous_type_arme(inventaire):
    """Retourne le sous_type de l'arme équipée : 'normal', 'anti_rab', 'anti_sokhna' ou None."""
    if inventaire is None or inventaire.arme_equipee is None:
        return None
    for cle, objet in inventaire.catalogue.items():
        if objet["nom"] == inventaire.arme_equipee:
            return objet.get("sous_type", "normal")
    return "normal"

def arme_efficace_contre(sous_type_arme, type_monstre):
    """
    Retourne True si l'arme peut infliger des dégâts normaux.
    - Aucune arme (None) : inefficace contre rab/esprit/sokhna
    - arme normale : inefficace contre rab/esprit
    - arme anti_rab : efficace contre rab/esprit, inefficace contre humains (dégâts /4)
    - arme anti_sokhna : efficace contre tout, très efficace contre sokhna
    """
    if sous_type_arme is None:
        return type_monstre not in ("rab", "esprit")
    if sous_type_arme == "normal":
        return type_monstre not in ("rab", "esprit")
    if sous_type_arme == "anti_rab":
        return True  # mais pénalité contre humains gérée dans calcul dégâts
    if sous_type_arme == "anti_sokhna":
        return True
    return True

def calculer_degats_joueur(personnage, inventaire, type_monstre="humain", plancher=False):
    """plancher=True : capacités offensives, le jet de dé ne descend pas sous la moitié de sa valeur maximale."""
    de_arme = 6
    stat = "FOR"
    sous_type = get_sous_type_arme(inventaire)

    if inventaire is not None and inventaire.arme_equipee is not None:
        for cle, objet in inventaire.catalogue.items():
            if objet["nom"] == inventaire.arme_equipee:
                de_arme = objet["degats_max"]
                stat = objet.get("stat", "FOR")
                break

    jet = random.randint(1, de_arme)
    if plancher:
        jet = max(jet, (de_arme + 1) // 2)
    degats = jet + personnage.calculer_modificateur(stat)
    degats += getattr(personnage, "_bonus_combat", 0)          # Weñ
    degats += getattr(personnage, "_buff_force", 0)            # potion de force
    try:
        import besoins
        if besoins.fatigue_critique(personnage):                # épuisé : gestes ralentis
            degats -= 1
    except Exception:
        pass
    if getattr(personnage, "_peur", 0) > 0:                    # la peur serre le bras
        degats -= 1
    if getattr(personnage, "blessure", False):                 # plaie ouverte non soignée
        degats -= 1
    if personnage.classe == "Gaïndé":                          # passive Jàmbaar
        degats += 1
        _passif(personnage, "jambaar")
    if personnage.classe == "Ceddo" and personnage.pv <= personnage.pv_max * 0.3:   # passive Ngor
        degats = int(degats * 1.5) + 1
        _passif(personnage, "ngor")

    # ── Règles d'efficacité des armes ──────────────────────────────────────
    if type_monstre in ("rab", "esprit"):
        if sous_type is None or sous_type == "normal":
            # Arme normale : totalement inefficace
            return 0
        elif sous_type == "anti_rab":
            # Efficace normalement
            pass
        elif sous_type == "anti_sokhna":
            # Légèrement moins efficace sur Rab standards qu'humains, mais toujours ok
            degats = max(1, int(degats * 0.8))

    elif type_monstre == "sokhna":
        if sous_type is None or sous_type == "normal":
            return 0
        elif sous_type == "anti_rab":
            # Anti_rab sur Sokhna : très peu efficace
            degats = max(1, degats // 4)
        elif sous_type == "anti_sokhna":
            # Efficace normalement — bonus même
            degats = int(degats * 1.5)

    elif type_monstre == "humain":
        if sous_type == "anti_rab":
            # Anti_rab sur humains : quasi inefficace (l'arme n'est pas faite pour ça)
            degats = max(1, degats // 4)

    if degats > 0:
        if type_monstre in ("rab", "esprit", "sokhna"):
            degats += personnage.trait("degats_esprit", 0)
        else:
            degats += personnage.trait("degats_normaux", 0)
        degats += personnage.trait("degats", 0)
    return max(0, degats)

def _sokhna_special(monstre, degats, diff):
    """Boss finale : rage à mi-vie, et tous les 3 tours une attaque maudite qui frappe double."""
    monstre["tour_boss"] = monstre.get("tour_boss", 0) + 1
    if not monstre.get("enragee") and monstre["pv"] <= monstre["pv_max"] * 0.5:
        monstre["enragee"] = True
        bruitage("cri_rage_sokhna")
        _carte_technique("Sokhna Diaw", "tang_xol")
        afficher_lent("  Ses yeux deviennent blancs : elle est ENRAGÉE !", Fore.RED, delai=0.04, mode="lecture", cps=36)
        afficher_lent("  " + T.REACTION_RAGE, Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
        afficher_message("", Fore.WHITE)
        bruitage("alerte")
        afficher_lent("────────────────  LE COMBAT CHANGE  ────────────────", Fore.RED, delai=0.02)
        afficher_message("", Fore.WHITE)
    if monstre.get("enragee"):
        degats += 3
    if monstre["tour_boss"] % 3 == 0:
        _carte_technique("Sokhna Diaw", "deret", Fore.MAGENTA)
        afficher_lent("  " + T.EFFET_DERET, Fore.MAGENTA, delai=0.03, mode="lecture", cps=40)
        degats = int(degats * (2.0 if diff != "Initié" else 1.6))
    return degats

def calculer_degats_monstre(monstre, personnage=None):
    degats = random.randint(1, monstre["degats"])
    if personnage is not None:
        try:
            from temps import bonus_degats_ennemis
            degats += bonus_degats_ennemis(personnage)
        except Exception:
            pass
    # ── Les Rab/esprits font plus de dégâts aux non-Marabouts ─────────────
    if personnage and monstre.get("type") in ("rab", "esprit", "sokhna"):
        if personnage.classe != "Marabout":
            degats = int(degats * 1.4)
    if personnage:
        t = monstre.get("type")
        if t == "animal":
            degats = max(1, int(degats * personnage.trait("animaux_recus", 1)))
        elif t in ("rab", "esprit", "sokhna"):
            degats = max(1, int(degats * personnage.trait("esprit_recus", 1)))
    return degats

def reduction_defensive(personnage, inventaire):
    """Dégâts absorbés par l'armure équipée + amulette de protection (usage unique)."""
    reduc = 0
    if inventaire is not None and inventaire.armure_equipee:
        for objet in inventaire.catalogue.values():
            if objet["nom"] == inventaire.armure_equipee:
                reduc += (objet.get("defense", 0) + 1) // 2
                break
    reduc += getattr(personnage, "_buff_garde", 0)             # potion de garde, bandes de forge
    bouclier = getattr(personnage, "_bouclier", 0)
    if bouclier:
        reduc += bouclier
        personnage._bouclier = 0
    return reduc

def _charge(personnage, nom):
    """Objet de classe préparé : vrai une seule fois, puis la charge est consommée."""
    ch = getattr(personnage, "_charges", None)
    if ch and nom in ch:
        ch.discard(nom)
        return True
    return False


def _tick_buffs(personnage):
    """Fin de tour : les potions de force et de garde s'usent."""
    for k in ("_buff_force", "_buff_garde"):
        t = getattr(personnage, k + "_tours", 0)
        if t > 0:
            t -= 1
            setattr(personnage, k + "_tours", t)
            if t == 0:
                setattr(personnage, k, 0)
                afficher_lent("  L'effet de la potion " + ("de force" if k == "_buff_force" else "de garde") + " se dissipe.",
                              Fore.YELLOW, delai=0.02)


def maj_barre_joueur(personnage, inventaire):
    """Met à jour la barre joueur (PV, arme, or) de la fenêtre, si elle existe."""
    try:
        from ui import get_interface
        itf = get_interface()
        if itf is not None and hasattr(itf, "mettre_a_jour_joueur"):
            itf.mettre_a_jour_joueur(personnage, inventaire, None)
    except Exception:
        pass

def _volume_son(son):
    """Voix, techniques, cris et chutes à pleine puissance ; les autres bruitages de combat bien présents."""
    if son.startswith(("voix_", "tech_", "cri_", "ecroulement")):
        return 1.0
    return 0.9


def bruitage(son):
    try:
        if son == "ecroulement_corps":                 # chute des ennemis : l'ancien son, renforcé
            jouer_son("ecroulement_corps", 1.0)
            jouer_son("ecroulement_renforce", 1.0)
        else:
            jouer_son(son, _volume_son(son))
    except Exception:
        pass


def _est_boss(m):
    """Boss : Sokhna, les boss à musique, le Loup-Garou (pas le duel de Demba)."""
    return m.get("type") == "sokhna" or m.get("cle") in (set(MUSIQUE_BOSS) | {"loup_garou"})


# ── Voix et sons des techniques : la voix à la réplique, une pause, puis le son du nom ─────────
PAUSE_IMPACT = 1.3                         # pause APRÈS la carte-titre d'une technique : sentir l'impact
PAUSE_TECHNIQUE = 0.6                      # secondes entre la réplique et l'annonce du nom (à régler ici)
SONS_TECH = {                              # clé : (voix de la réplique, son du nom)
    "dogal":  ("voix_malal_hmm", "tech_dogal"),   # annonce = ancien son ; le coup de hache (dogal_impact_hache) retentit APRÈS la carte-titre
    "poson":  ("voix_malal_hmm", "tech_poson"),
    "tej":    ("voix_maodo_souffle", "tech_tej"),
    "aar":    ("voix_maodo_souffle", "tech_aar"),
    "ndepp":  ("voix_rab", "tech_ndepp"),
    "lendem": ("voix_rab", "tech_lendem"),
    "woote":  ("grognement_loup", "tech_woote"),
    "duma":   ("grognement_loup", "tech_duma_dee"),
    "deret":  ("voix_sokhna_rire", "tech_deret"),
    "feyu":   ("voix_demba_hmph", "tech_feyu"),
    "jàpp":   ("voix_demba_ha_japp", "tech_japp"),
    "du_la_laal": ("voix_demba_ha_dll", "tech_du_la_laal"),
    "bokk":   ("voix_demba_hmph", "tech_bokk"),
}


def _pause_tech(duree=None):
    import ui
    if getattr(ui, "FAST", False):
        return
    ui._attendre(PAUSE_TECHNIQUE if duree is None else duree)


# (début de combat, ennemi vaincu, joueur vaincu) — None = silence
_A = ("debut_animal_1", "fin_animal_2", "debut_animal_1")
_HUM = ("debut_humain_epee", "ecroulement_corps", "defaite_humain")
SONS_COMBAT = {
    "lion_foret":       ("debut_animal_3", "fin_lion", "debut_animal_3"),
    "serpent_venimeux": ("debut_animal_4", None, "debut_animal_4"),
    "aigle_falaise":    ("debut_aigle", "fin_aigle", "debut_aigle"),
    "singe_agressif":   ("debut_singe", "ecroulement_corps", "debut_singe"),
    "loup_garou":       ("loup_hurlement", "fin_animal_2", "loup_hurlement"),
    "hyene":            ("debut_animal_2", "fin_animal_2", "debut_animal_2"),
    "chien_errant":     ("debut_animal_5", "fin_animal_2", "debut_animal_5"),
    "rab_mauvais":      ("debut_rab", "fin_rab", "debut_rab"),
    "rab_fleuve":       ("debut_rab", "fin_rab", "debut_rab"),
    "sbire_guilde":     ("debut_humain_dague", "ecroulement_corps", "defaite_humain"),
    "homme_main_guilde": ("debut_humain_dague", "ecroulement_corps", "defaite_humain"),
    "bandit":           ("debut_humain_dague", "ecroulement_corps", "defaite_humain"),
    "executeur_guilde": ("debut_executeur_guilde", "ecroulement_corps", "defaite_humain"),
    "duel_demba":       ("debut_duel_poings", "ecroulement_corps", "defaite_humain"),
    "sokhna_diaw_boss": ("debut_sokhna", "detresse_sokhna", "rire_demon"),
}


def _sons_monstre(cle_monstre, monstre):
    if cle_monstre in SONS_COMBAT:
        return SONS_COMBAT[cle_monstre]
    t = monstre.get("type", "humain")
    return _A if t == "animal" else (("debut_rab", "fin_rab", "debut_rab") if t in ("rab", "esprit") else _HUM)


def _son_attaque(inventaire):
    """Coup de poing si aucune arme n'est équipée, sinon le son d'arme habituel."""
    bruitage("coup_poing" if (inventaire is None or inventaire.arme_equipee is None) else "attaque")


def _cle_objet(inventaire, objet):
    for cle, o in inventaire.catalogue.items():
        if o is objet or o == objet:
            return cle
    return None


# ── Voleurs (bandits) : ils détroussent en plein combat ───────────────────────
CHANCE_VOL = {"Initié": 0.15, "Guerrier": 0.25, "Damel": 0.35}
CHANCE_FUITE_VOLEUR = {"Initié": 0.30, "Guerrier": 0.40, "Damel": 0.50}


def _tenter_vol(monstre, personnage, inventaire, diff):
    """Retourne True si le voleur a détroussé le joueur ce tour-ci."""
    if random.random() >= CHANCE_VOL.get(diff, 0.25):
        return False
    butin = monstre.setdefault("butin_vole", {"or": 0, "objets": []})
    objets_ok = [o for o in inventaire.objets if not o.get("objet_quete")
                 and o["nom"] not in (inventaire.arme_equipee, inventaire.armure_equipee)]
    if personnage.or_pieces > 0 and (not objets_ok or random.random() < 0.6):
        somme = min(personnage.or_pieces, random.randint(5, 15))
        personnage.or_pieces -= somme
        butin["or"] += somme
        bruitage("gold")
        afficher_lent(f"  → {monstre['nom']} te délie la bourse : {somme} pièces d'or disparaissent !", Fore.RED, delai=0.025)
    elif objets_ok:
        o = random.choice(objets_ok)
        cle = _cle_objet(inventaire, o)
        inventaire.objets.remove(o)
        inventaire.poids_actuel = max(0, inventaire.poids_actuel - o["poids"])
        butin["objets"].append(cle)
        bruitage("equip")
        afficher_lent(f"  → {monstre['nom']} te subtilise : {o['nom']} !", Fore.RED, delai=0.025)
    else:
        return False
    maj_barre_joueur(personnage, inventaire)
    monstre["a_vole"] = True
    return True


def _rendre_butin(monstre, personnage, inventaire):
    b = monstre.get("butin_vole")
    if not b or (not b["or"] and not b["objets"]):
        return
    afficher_lent("  Tu récupères ce qu'il t'avait volé.", Fore.GREEN, delai=0.025)
    if b["or"]:
        personnage.or_pieces += b["or"]
        bruitage("gold")
        afficher_lent(f"  +{b['or']} pièces d'or (reprises).", Fore.YELLOW, delai=0.025)
    for cle in b["objets"]:
        if cle:
            inventaire.ajouter(cle)
    monstre["butin_vole"] = {"or": 0, "objets": []}


def _butin_perdu(monstre):
    b = monstre.get("butin_vole")
    if b and (b["or"] or b["objets"]):
        afficher_lent("  Ce qu'il t'avait volé est perdu.", Fore.RED, delai=0.025)

def _nom_arme(inventaire):
    """None = mains nues ; sinon le nom de l'arme équipée."""
    if inventaire is None or inventaire.arme_equipee is None:
        return None
    return inventaire.arme_equipee


def decrire_attaque_joueur(degats, nom_cible, inefficace=False, arme=False):
    """arme : False = non précisée (tutoriel) · None = mains nues · str = nom de l'arme équipée."""
    if inefficace:
        return f"Ton arme passe à travers {nom_cible} sans l'entamer. C'est une entité spirituelle !"
    if degats >= 8:
        return f"Coup dévastateur. {nom_cible} vacille sous l'impact."
    elif degats >= 4:
        if arme is None:
            return f"Tes poings atteignent {nom_cible}. Un coup sec, bien placé."
        if arme is False:
            return f"Ton arme touche {nom_cible}. Une entaille nette."
        fem = arme.split()[0].lower() in ("lance", "lame", "serpe")
        return f"{'Ta' if fem else 'Ton'} {arme[0].lower() + arme[1:]} atteint {nom_cible} de plein fouet."
    elif degats > 0:
        return f"Tu touches {nom_cible} — blessure légère."
    else:
        return f"{nom_cible} esquive de justesse."

def decrire_attaque_monstre(degats, nom_monstre):
    if degats >= 8:
        return f"{nom_monstre} frappe avec une puissance terrifiante. Tu encaisses le coup."
    elif degats >= 4:
        return f"{nom_monstre} t'atteint au bras."
    elif degats > 0:
        return f"{nom_monstre} t'effleure."
    else:
        return f"Tu pares l'attaque de {nom_monstre}."

# ── Mise en scène des textes (voir textes_combat.py) ────────────────────────────────────────────
def _fem(m):
    return bool(m) and m.get("genre") == "f"


def _acc(m, masculin, feminin):
    """Accord selon le genre du monstre : _acc(m, "paralysé", "paralysée")."""
    return feminin if _fem(m) else masculin


def _incantation(cle):
    """Parole des classes à incantation (Marabout, Borom Xam-Xam, Griot) : « … » — NOM !"""
    parole, nom = T.INCANTATIONS[cle]
    _t = _voix_texte(parole)
    afficher_lent(f"  « {parole} »", Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
    _voix_fin(_t)
    afficher_lent(f"  — {nom} !", Fore.YELLOW, delai=0.03)


# ── Voix de combat (voix/CB_*.ogg, index voix/index_combat.json) ──────────────────────────
_VOIX_IDX = None
_GENRE_JOUEUR = "h"


def _voix_index():
    global _VOIX_IDX
    if _VOIX_IDX is None:
        try:
            import json as _j
            with open(chemin_ressource("voix/index_combat.json"), encoding="utf-8") as f:
                _VOIX_IDX = _j.load(f)
        except Exception:
            _VOIX_IDX = {"t": {}, "c": {}, "p": {}}
    return _VOIX_IDX


def _slug(s):
    import re as _re, unicodedata as _u
    s = _u.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return _re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def _norm(t):
    import re as _re
    return _re.sub(r"\s+", " ", t.replace("’", "'").replace("\u00a0", " ")).strip().lower()


def _id_voix(v):
    if isinstance(v, dict):
        return v.get(_GENRE_JOUEUR)
    return v


def _voix_debut(ident):
    """Lance la voix (musique baissée) sans bloquer ; renvoie un témoin pour _voix_fin, ou None."""
    if not ident:
        return None
    try:
        import music as _m, os as _os
        if not _m.VOIX_ACTIVES:
            return None
        c = chemin_ressource(f"voix/{ident}.ogg")
        if not _os.path.exists(c):
            return None
        vol = _m.volume_musique_actuel()
        _m.couper_voix(60)
        if not _m.jouer_voix(c):
            return None
        if vol is not None:
            _m.volume_musique(vol * 0.55)
        return (vol,)
    except Exception:
        return None


def _voix_fin(t):
    """Laisse la voix finir (20 s max), puis rend le volume de la musique."""
    if not t:
        return
    try:
        import music as _m, ui as _ui
        if _ui.FAST:
            _m.couper_voix(30)
        else:
            limite = time.time() + 20
            while _m.voix_en_cours() and time.time() < limite:
                time.sleep(0.05)
        if t[0] is not None:
            _m.volume_musique(t[0])
    except Exception:
        pass


def _voix_texte(texte):
    return _voix_debut(_id_voix(_voix_index()["t"].get(_norm(texte))))


def _voix_cri(nom, sous):
    cles = _voix_index()["c"]
    cle = _slug(nom) + "|" + _slug(sous or "")
    ident = cles.get(cle)
    if ident is None:                      # même technique, sous-titre un peu différent (ex. Feyu de Demba allié)
        ident = next((v for k, v in cles.items() if k.startswith(_slug(nom) + "|")), None)
    return _voix_debut(_id_voix(ident))


def _dire(ligne, couleur, **kw):
    """Affiche une ligne de narration qui contient une réplique « … » et joue la voix de cette réplique."""
    m = re.search(r"«\s*(.+?)\s*»", ligne)
    t = _voix_texte(m.group(1)) if m else None
    afficher_lent(ligne, couleur, **kw)
    _voix_fin(t)


def _espace(texte):
    """« Dogal » -> « D O G A L » ; les mots restent séparés par un double espace."""
    return "  ".join(" ".join(mot) for mot in texte.upper().split())


def _titre_technique(nom, description, couleur=Fore.RED, saut=True, son_apres=None):
    """Carte-titre d'une technique : ───  N O M  ·  DESCRIPTION  ───  (puis une ligne vide).
    son_apres : bruitage joué juste après l'affichage du titre."""
    _t = _voix_cri(nom, description)
    afficher_lent(f"        ───  {_espace(nom)}  ·  {_espace(description)}  ───", couleur, delai=0.02)
    _voix_fin(_t)
    if son_apres:
        bruitage(son_apres)
    _pause_tech(PAUSE_IMPACT)
    if saut:
        afficher_message("", Fore.WHITE)


CARTES_PERSO = {            # clé : (nom, sous-titre, genre) ; genre « coup » = Boom, « sort » = Horror impact
    "dagg":     ("Dagg", "Le Croc du Ceddo", "coup"),
    "rey":      ("Rey", "Le Coup de Grâce", "coup"),
    "gaañ":     ("Gaañ", "Le Poing du Bélier", "coup"),
    "mbott":    ("Mbott", "La Prise du Lutteur", "coup"),
    "simb":     ("Simb", "Le Bond du Lion", "coup"),
    "khirou":   ("Khirou", "Le Cri de la Savane", "coup"),
    "door":     ("Door", "Le Marteau de Forge", "coup"),
    "weñ":      ("Weñ", "La Lame Rougie", "sort"),
    "moytu":    ("Moytu", "L'Œil de l'Enclume", "sort"),
    "loxo-weñ": ("Loxo-weñ", "Les Poings de Fer", "sort"),
    "tagg":     ("Tagg", "Le Chant des Anciens", "magie"),
    "xas":      ("Xas", "La Parole Qui Blesse", "magie"),
    "safara":   ("Safara", "Le Souffle Sacré", "magie"),
    "ñaan":     ("Ñaan", "Le Voile de Dieu", "magie"),
    "garab":    ("Garab", "Le Souffle du Guérisseur", "magie"),
    "setlou":   ("Setlou", "Le Mauvais Œil", "magie"),
}


def _carte_perso(cle):
    """Carte-titre de la technique du joueur, même format que celles des boss.
    Coup : « boom » ; sort ou renfort : « horror impact » (violet pour les sorts de classe)."""
    nom, sous, genre = CARTES_PERSO[cle]
    _pause_tech()
    bruitage("carte_coup" if genre == "coup" else "carte_sort")
    _titre_technique(nom, sous, Fore.MAGENTA if genre == "magie" else Fore.YELLOW, saut=False)


OFFENSIVES = {"gaañ", "mbott", "dagg", "rey", "simb", "door", "khirou"}


def _boomerang(personnage, cible, cap, inventaire, utilisations, infliger):
    """Feyu : la technique que tu lances se retourne contre toi (dégâts de base, sans le multiplicateur
    de la technique, et l'effet qui devait frapper l'adversaire te frappe). La charge est perdue."""
    utilisations[cap] -= 1
    nom = cible["nom"]
    cle_narr = {"gaañ": "gaañ", "mbott": "mbott", "dagg": "dagg", "rey": "rey", "simb": "simb",
                "door": "door", "khirou": "khirou"}[cap]
    afficher_lent(f"  {T.NARRATION[cle_narr]}", Fore.YELLOW, delai=0.04, mode="lecture", cps=40)
    _carte_perso(cap)
    pause(0.3)
    bruitage("attaque")
    afficher_lent(f"  → {nom} se fait léger comme l'air : ton coup glisse, et tout ce qu'il portait te revient !",
                  Fore.GREEN, delai=0.03, mode="reponse")
    _pause_tech(0.5)
    base = max(1, calculer_degats_joueur(personnage, inventaire, cible.get("type", "humain"), plancher=True))
    bruitage("coup_poing")
    infliger(cible, base, f"{nom} te renvoie ta propre technique. (Feyu)")
    if personnage.est_vivant():
        if cap == "mbott" and random.random() < 0.4:
            personnage._possede = 1
            personnage._motif_fige = "paralyse"
            afficher_lent("  → Tu t'écrases au sol, étourdi : tu perdras ton prochain tour !", Fore.MAGENTA, delai=0.03)
        elif cap == "khirou":
            jet = random.randint(1, 20) + personnage.calculer_modificateur("FOR")
            if jet >= 11:
                personnage._possede = 1
                personnage._motif_fige = "paralyse"
                afficher_lent("  → Ton propre cri te glace : tu perdras ton prochain tour !", Fore.MAGENTA, delai=0.03)
    pause(0.3)
    restantes = utilisations[cap]
    if restantes > 0:
        afficher_lent(f"  [{cap.upper()} : {restantes} utilisation(s) restante(s)]", Fore.YELLOW, delai=0)
    else:
        afficher_lent(f"  [{cap.upper()} épuisé pour ce combat]", Fore.RED, delai=0)


SONS_FOULE = {"debut": "foule_tambours", "demba": "foule_acclame", "joueur": "foule_stupeur", "chant": "foule_chant",
              "fin_demba": "foule_acclame", "fin_joueur": "foule_stupeur"}


def _foule(evt):
    """Le duel de Demba se joue en ville : la foule réagit (bruitage + une ligne de narration)."""
    lignes = T.FOULE.get(evt)
    if not lignes:
        return
    afficher_message("", Fore.WHITE)
    bruitage(SONS_FOULE[evt])
    afficher_lent("  " + random.choice(lignes), Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
    afficher_message("", Fore.WHITE)


def _foule_ambiance(marche):
    try:
        import music
        if marche:
            music.jouer_son_canal("foule_murmure", canal=4, volume=0.45, boucle=True)
        else:
            music.arreter_canal(4)
    except Exception:
        pass


def _demba_carte(cle, narration, couleur=Fore.GREEN):
    """Technique de Demba : voix + réplique, pause, carte-titre avec son du nom, puis la narration."""
    rep, nom, desc = T.DEMBA_TECH[cle]
    voix, son_nom = SONS_TECH[cle]
    _bruit_puis_voix(voix, rep)
    _parole("Demba Watt", rep, couleur, voix=False)
    _pause_tech()
    bruitage(son_nom)
    _titre_technique(nom, desc, couleur)
    afficher_lent("  " + narration, couleur, delai=0.03, mode="lecture", cps=40)


def _scene_defaite(monstre, allies):
    """Ta défaite : tu tombes, l'écroulement retentit aussitôt, puis le vainqueur parle (voix, réplique)."""
    cle = monstre.get("cle")
    if monstre.get("type") == "sokhna":
        afficher_lent("  " + T.CHUTE_JOUEUR, Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
        bruitage("ecroulement_corps")                   # l'écroulement retentit à la fin de la phrase
        demba = [a for a in allies if a.get("nom", "").startswith("Demba") and not a.get("tombe")]
        if demba:
            bruitage("voix_demba_non")
            _parole("Demba Watt", T.DEMBA_DEFAITE_SOKHNA, Fore.GREEN, voix=False)
            pause(0.5)
        _parole("Sokhna Diaw", T.SOKHNA_DEFAITE_DEMBA if demba else T.SOKHNA_DEFAITE_SEUL, Fore.RED)
    elif cle in T.DEFAITES:
        voix, qui, texte, fin = T.DEFAITES[cle]
        afficher_lent("  " + T.CHUTE_JOUEUR, Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
        bruitage("ecroulement_corps")                   # l'écroulement retentit à la fin de la phrase
        if qui:
            bruitage(voix)
            _parole(qui, texte, Fore.GREEN if qui == "Demba Watt" else Fore.RED, voix=False)
        else:
            bruitage(voix)
            afficher_lent("  " + texte, Fore.RED, delai=0.03, mode="lecture", cps=40)
        if fin:
            afficher_lent("  " + fin, Fore.RED, delai=0.03, mode="lecture", cps=40)
    else:
        return
    pause(0.6)


def _passif(personnage, cle):
    """Message d'une capacité passive, une seule fois par combat (jamais hors combat, jamais au tutoriel)."""
    if not getattr(personnage, "_passifs_actifs", False):
        return
    dits = personnage.__dict__.setdefault("_passifs_dits", set())
    if cle in dits:
        return
    dits.add(cle)
    _t = _voix_debut(_id_voix(_voix_index()["p"].get(cle)))
    afficher_lent(f"  {T.PASSIFS[cle]}", Fore.GREEN, delai=0.03, mode="lecture", cps=40)
    _voix_fin(_t)


def appliquer_capacite(personnage, monstre, capacite, inventaire, utilisations):
    uses = utilisations.get(capacite, 0)

    if uses <= 0:
        afficher_lent(
            f"  {capacite.upper()} — Plus d'utilisations disponibles !",
            Fore.RED, delai=0.03
        )
        return "epuise"

    utilisations[capacite] -= 1
    restantes = utilisations[capacite]
    type_monstre = monstre.get("type", "humain")
    nom = monstre["nom"]

    match capacite:

        case "dagg":
            degats = int(calculer_degats_joueur(personnage, inventaire, type_monstre, plancher=True) * 1.5)
            monstre["pv"] = max(0, monstre["pv"] - degats)
            afficher_lent(f"  {T.NARRATION['dagg']}", Fore.YELLOW, delai=0.04, mode="lecture", cps=40)
            _carte_perso("dagg")
            pause(0.3)
            _son_attaque(inventaire)
            if degats == 0:
                afficher_lent(f"  → {decrire_attaque_joueur(0, nom, inefficace=True)}", Fore.RED, delai=0.025, mode="reponse")
            else:
                afficher_lent(f"  → {decrire_attaque_joueur(degats, nom, arme=_nom_arme(inventaire))}", Fore.GREEN, delai=0.025, mode="reponse")
                afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)

        case "rey":
            degats = calculer_degats_joueur(personnage, inventaire, type_monstre, plancher=True) * 2
            achevage = degats > 0 and monstre.get("_pv_reel", monstre["pv"]) <= monstre["pv_max"] * 0.4
            if achevage:
                degats = int(degats * (1.25 if _est_boss(monstre) else 1.5))   # Rey achève : +50 % (+25 % sur un boss)
            monstre["pv"] = max(0, monstre["pv"] - degats)
            afficher_lent(f"  {T.NARRATION['rey']}", Fore.YELLOW, delai=0.04, mode="lecture", cps=40)
            _carte_perso("rey")
            pause(0.3)
            _son_attaque(inventaire)
            if degats == 0:
                afficher_lent(f"  → {decrire_attaque_joueur(0, nom, inefficace=True)}", Fore.RED, delai=0.025, mode="reponse")
            else:
                afficher_lent(f"  → Le coup s'enfonce : {nom} est touché{'e' if _fem(monstre) else ''} à mort.", Fore.GREEN, delai=0.025, mode="reponse")
                if achevage:
                    bruitage("arme_enfonce")
                    afficher_lent(f"  → {nom} chancelle déjà : tu l'achèves avec une force redoublée.", Fore.GREEN, delai=0.025, mode="reponse")
                afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)

        case "gaañ":
            degats = int(calculer_degats_joueur(personnage, inventaire, type_monstre, plancher=True) * 1.5)
            monstre["pv"] = max(0, monstre["pv"] - degats)
            afficher_lent(f"  {T.NARRATION['gaañ']}", Fore.YELLOW, delai=0.04, mode="lecture", cps=40)
            _carte_perso("gaañ")
            pause(0.3)
            _son_attaque(inventaire)
            if degats == 0:
                afficher_lent(f"  → {decrire_attaque_joueur(0, nom, inefficace=True)}", Fore.RED, delai=0.025, mode="reponse")
            else:
                afficher_lent(f"  → Le coup écrase {nom}, qui chancelle.", Fore.GREEN, delai=0.025, mode="reponse")
                afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)

        case "mbott":
            degats = calculer_degats_joueur(personnage, inventaire, type_monstre, plancher=True) * 2
            monstre["pv"] = max(0, monstre["pv"] - degats)
            afficher_lent(f"  {T.NARRATION['mbott']}", Fore.YELLOW, delai=0.04, mode="lecture", cps=40)
            _carte_perso("mbott")
            pause(0.3)
            _son_attaque(inventaire)
            if degats == 0:
                afficher_lent(f"  → {decrire_attaque_joueur(0, nom, inefficace=True)}", Fore.RED, delai=0.025, mode="reponse")
            else:
                afficher_lent(f"  → {nom} s'écrase lourdement.", Fore.GREEN, delai=0.025, mode="reponse")
                afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)
                if monstre["pv"] > 0 and random.random() < 0.4:
                    monstre["paralyse"] = 1
                    afficher_lent(f"  → {nom} reste au sol, {_acc(monstre, 'étourdi', 'étourdie')} — {_acc(monstre, 'il', 'elle')} passera son prochain tour !",
                                  Fore.GREEN, delai=0.025)

        case "tagg":
            soin = random.randint(2, 7) + (4 if _charge(personnage, "kora") else 0)
            _incantation("tagg")
            _carte_perso("tagg")
            bruitage("soin")
            personnage.soigner(soin)
            afficher_lent("  → Ton nom résonne, ton cœur se raffermit.", Fore.GREEN, delai=0.025)
            afficher_lent(f"  → Tu récupères {soin} PV.", Fore.GREEN, delai=0.025)

        case "ñaan":
            vb = 5 + (4 if _charge(personnage, "sacre") else 0)
            personnage._bouclier = getattr(personnage, "_bouclier", 0) + vb
            _incantation("ñaan")
            _carte_perso("ñaan")
            bruitage("sort")
            afficher_lent(f"  → Un voile de protection t'enveloppe : le prochain coup sera amorti de {vb} points.", Fore.GREEN, delai=0.025)

        case "garab":
            soin = random.randint(3, 10) + (5 if _charge(personnage, "herbe") else 0)
            _incantation("garab")
            _carte_perso("garab")
            bruitage("soin")
            personnage.soigner(soin)
            afficher_lent("  → La préparation agit : la douleur s'apaise.", Fore.GREEN, delai=0.025)
            afficher_lent(f"  → Tu récupères {soin} PV.", Fore.GREEN, delai=0.025)
            _passif(personnage, "baraka") if personnage.classe == "Marabout" else None

        case "khirou":
            if type_monstre in ("rab", "esprit", "sokhna"):
                afficher_lent(f"  {T.NARRATION['khirou_esprit']}", Fore.RED, delai=0.03, mode="lecture", cps=40)
                utilisations[capacite] += 1
                return "ok"
            jet = random.randint(1, 20) + personnage.calculer_modificateur("FOR")
            bruitage("voix_khirou")
            afficher_lent(f"  {T.NARRATION['khirou']}", Fore.YELLOW, delai=0.04, mode="lecture", cps=40)
            _carte_perso("khirou")
            pause(0.4)
            if jet >= 11:
                monstre["paralyse"] = 1
                afficher_lent(f"  → {nom} recule, {_acc(monstre, 'terrifié', 'terrifiée')} — {_acc(monstre, 'il', 'elle')} passe son prochain tour !",
                              Fore.GREEN, delai=0.025)
            else:
                afficher_lent(f"  → {nom} tient bon. (jet {jet} / DC 11)", Fore.RED, delai=0.025)

        case "door":
            degats = random.randint(2, 20)
            afficher_lent(f"  {T.NARRATION['door']}", Fore.YELLOW, delai=0.04, mode="lecture", cps=40)
            _carte_perso("door")
            pause(0.5)
            afficher_lent(f"  → {nom} attaque en premier !", Fore.RED, delai=0.025)
            degats_ennemi = calculer_degats_monstre(monstre, personnage)
            personnage.prendre_degats(degats_ennemi)
            bruitage("degats")
            afficher_lent(f"  → {nom} t'inflige {degats_ennemi} {_pl(degats_ennemi)}.", Fore.RED, delai=0.025)
            pause(0.5)
            monstre["pv"] = max(0, monstre["pv"] - degats)
            bruitage("attaque")
            afficher_lent(f"  → Mais ta frappe de forge écrase {nom} : {degats} {_pl(degats)} !", Fore.GREEN, delai=0.025)

        case "weñ":
            personnage._bonus_combat = getattr(personnage, "_bonus_combat", 0) + 3
            afficher_lent(f"  {T.NARRATION['weñ']}", Fore.YELLOW, delai=0.04, mode="lecture", cps=40)
            _carte_perso("weñ")
            bruitage("equip")
            afficher_lent("  → +3 dégâts à toutes tes attaques pour la suite du combat.", Fore.GREEN, delai=0.025)

        case "moytu":
            personnage._esquives = [1.0, 0.5]        # esquive sûre, puis une chance sur deux
            afficher_lent(f"  {T.NARRATION['moytu']}", Fore.YELLOW, delai=0.04, mode="lecture", cps=40)
            _carte_perso("moytu")
            bruitage("capacite")
            afficher_lent("  → Tu esquiveras à coup sûr la prochaine attaque, puis une fois sur deux la suivante.", Fore.GREEN, delai=0.025)

        case "loxo-weñ":
            personnage._bonus_combat = getattr(personnage, "_bonus_combat", 0) + 3
            afficher_lent(f"  {T.NARRATION['loxo-weñ']}", Fore.YELLOW, delai=0.04, mode="lecture", cps=40)
            _carte_perso("loxo-weñ")
            bruitage("equip")
            afficher_lent("  → +3 dégâts à toutes tes attaques pour la suite du combat.", Fore.GREEN, delai=0.025)

        case "xas":
            # Xas : la parole du griot humilie, et un ennemi humilié frappe moins fort (2 tours)
            jet = random.randint(1, 20) + personnage.calculer_modificateur("CHR") + (4 if _charge(personnage, "kora") else 0)
            _incantation("xas")
            _carte_perso("xas")
            bruitage("capacite")
            pause(0.5)
            if type_monstre == "sokhna":
                degats = 2
                monstre["pv"] = max(0, monstre["pv"] - degats)
                afficher_lent(f"  → Sokhna encaisse à peine : {degats} {_pl(degats)}. Elle a entendu pire.", Fore.GREEN, delai=0.025)
            elif type_monstre in ("rab", "esprit"):
                degats = 3
                monstre["pv"] = max(0, monstre["pv"] - degats)
                monstre["affaibli"] = 2
                afficher_lent(f"  → Ta parole le lie : {nom} subit {degats} {_pl(degats)} et frappera moins fort pendant 2 tours.",
                              Fore.GREEN, delai=0.025)
            elif type_monstre == "animal":
                if random.random() < 0.25:
                    monstre["paralyse"] = 1
                    afficher_lent(f"  → Ton cri l'effraie : {nom} passe son prochain tour !", Fore.GREEN, delai=0.025)
                else:
                    afficher_lent(f"  → {nom} ne comprend pas tes vers.", Fore.RED, delai=0.025)
            else:
                degats = random.randint(1, 4)
                monstre["pv"] = max(0, monstre["pv"] - degats)
                afficher_lent(f"  → L'insulte fait mouche : {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025)
                if jet >= 10:
                    monstre["paralyse"] = 1
                    monstre["affaibli"] = 2
                    afficher_lent(f"  → {nom} baisse la tête, rongé de honte : il passe son prochain tour, puis frappera moins fort pendant 2 tours.",
                                  Fore.GREEN, delai=0.025)
                else:
                    afficher_lent(f"  → {nom} serre les dents. (jet {jet} / DC 10)", Fore.RED, delai=0.025)

        case "safara":
            if type_monstre in ("rab", "esprit", "sokhna"):
                mult = 2 if type_monstre == "sokhna" else 1       # contre Sokhna, Safara est encore plus puissant
                degats = random.randint(2, 12) * mult + (4 if _charge(personnage, "sacre") else 0)
                monstre["pv"] = max(0, monstre["pv"] - degats)
                _incantation("safara_sokhna" if type_monstre == "sokhna" else "safara_rab")
                _carte_perso("safara")
                bruitage("sort")
                pause(0.3)
                afficher_lent(f"  → L'eau bénite brûle {nom} : {degats} {_pl(degats)} sacrés.", Fore.GREEN, delai=0.025)
            else:
                soin = random.randint(1, 8) + (4 if _charge(personnage, "sacre") else 0)
                _incantation("safara_soin")
                _carte_perso("safara")
                bruitage("soin")
                personnage.soigner(soin)
                pause(0.3)
                afficher_lent("  → L'eau bénite referme tes plaies.", Fore.GREEN, delai=0.025)
                afficher_lent(f"  → Tu récupères {soin} PV.", Fore.GREEN, delai=0.025)
                _passif(personnage, "baraka") if personnage.classe == "Marabout" else None

        case "setlou":
            _dur = 3 + (2 if _charge(personnage, "herbe") else 0)
            monstre["maudit"] = _dur
            _incantation("setlou")
            _carte_perso("setlou")
            bruitage("sort")
            pause(0.3)
            afficher_lent(f"  → {nom} est {_acc(monstre, 'affaibli', 'affaiblie')} pour {_dur} tours — dégâts réduits de moitié.", Fore.GREEN, delai=0.025)

        case "simb":
            degats = (max(4, random.randint(1, 10)) + personnage.calculer_modificateur("DEX")) * 2
            monstre["pv"] = max(0, monstre["pv"] - degats)
            bruitage("voix_simb")
            afficher_lent(f"  {T.NARRATION['simb']}", Fore.YELLOW, delai=0.04, mode="lecture", cps=40)
            _carte_perso("simb")
            pause(0.3)
            bruitage("attaque")
            afficher_lent(f"  → Tu touches {nom} en plein bond.", Fore.GREEN, delai=0.025)
            afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)

    pause(0.3)
    if restantes > 0:
        afficher_lent(f"  [{capacite.upper()} : {restantes} utilisation(s) restante(s)]", Fore.YELLOW, delai=0)
    else:
        afficher_lent(f"  [{capacite.upper()} épuisé pour ce combat]", Fore.RED, delai=0)

    return "ok"


def menu_combat(personnage, utilisations, fuite_impossible=False, duel=False, inventaire=None):
    capacite, capacite2 = capacites_du_moment(personnage, inventaire)
    uses = utilisations.get(capacite.lower(), 0)
    couleur_cap = Fore.GREEN if uses > 0 else Fore.RED
    suffix = f" [{uses}x]" if uses > 0 else " [épuisé]"
    uses2 = utilisations.get(capacite2.lower(), 0)
    couleur_cap2 = Fore.GREEN if uses2 > 0 else Fore.RED
    suffix2 = f" [{uses2}x]" if uses2 > 0 else " [épuisé]"

    while True:
        afficher_message("", Fore.WHITE)
        from ui import afficher_segments
        tag_o = " [INTERDIT EN DUEL]"
        tag_f = " [IMPOSSIBLE]"
        segs = [(f"  1. Attaquer   2. Garde   3. {capacite}{suffix}   4. {capacite2}{suffix2}   5. Utiliser un objet", Fore.GREEN)]
        if duel:
            segs.append((tag_o, Fore.RED))
        segs.append(("   6. Fuir", Fore.GREEN))
        if fuite_impossible or duel:
            segs.append((tag_f, Fore.RED))
        if getattr(personnage, "faction", None) == "rab" and not getattr(personnage, "_rab_appele", False):
            segs.append(("   7. Appeler un Rab (−8 PV)", Fore.MAGENTA))
        afficher_segments(segs, mode="zone")
        choix = demander_commande()
        if isinstance(choix, str) and choix.strip().isdigit():
            # numéros affichés -> codes internes (l'ancien ordre reste utilisé partout dans le combat)
            choix = {"1": "1", "2": "6", "3": "2", "4": "3", "5": "4", "6": "5", "7": "7"}.get(str(int(choix.strip())), "0")
        if choix in ("1", "attaquer", "2", capacite.lower(), "3", capacite2.lower(), "4", "utiliser", "5", "fuir", "6", "garde", "7"):
            if choix == "7" and not (getattr(personnage, "faction", None) == "rab" and not getattr(personnage, "_rab_appele", False)):
                afficher_lent("Commande inconnue.", Fore.RED, delai=0.02)
                continue
            return choix
        afficher_lent("Commande inconnue.", Fore.RED, delai=0.02)

def jet_moral(monstre):
    if monstre.get("cle") == "duel_demba" or monstre.get("duel"):
        return False                      # le duel d'honneur se termine par le Ngor (15 % de PV), jamais par une fuite
    if monstre.get("type") == "sokhna" or (monstre.get("cle") in (set(MUSIQUE_BOSS) | {"loup_garou"}) and monstre.get("cle") != "duel_demba"):
        return False                      # les boss se battent jusqu'au bout (seul Demba, en duel, s'incline)
    if monstre["pv"] <= monstre["pv_max"] * 0.25:
        if random.randint(1, 20) < 8:
            monstre["_capitule"] = True               # il part : pas de bruit de chute à la victoire
            if monstre.get("type") == "humain":
                bruitage("fuite")                                     # il jette l'arme et détale
                afficher_lent(f"\n  {monstre['nom']} capitule !", Fore.YELLOW, delai=0.025)
            else:
                afficher_lent(f"\n  {monstre['nom']} s'enfuit en geignant !", Fore.YELLOW, delai=0.025)
            return True
    return False

def distribuer_butin(monstre, personnage, inventaire, entete=True):
    """entete=False : seconde vague, le « Butin : » a déjà été écrit. Rien à ramasser : rien d'écrit."""
    if entete and monstre.get("butin"):
        afficher_lent("\n  Butin :", Fore.YELLOW, delai=0.025)
    for item in monstre.get("butin", []):
        if item.startswith("or_"):
            montant = int(item.split("_")[1])
            personnage.or_pieces += montant
            bruitage("gold")
            afficher_lent(f"  +{montant} pièces d'or.", Fore.YELLOW, delai=0.025)
        else:
            inventaire.ajouter(item)

def gerer_defaite(personnage, difficulte, son_defaite="defaite"):
    """Gère la mort selon la difficulté."""
    arreter_musique()
    bruitage(son_defaite or "defaite")
    afficher_lent("⚔  DÉFAITE.", Fore.RED, delai=0.04)
    pause(0.3)

    diff = getattr(personnage, 'difficulte', 'Guerrier')
    if diff == "Initié":
        # Évanoui — retour à un lieu sûr avec PV minimaux
        personnage.pv = max(1, personnage.pv_max // 4)
        afficher_lent("  Tu t'effondres... mais tu te relèves, meurtri.", Fore.YELLOW, delai=0.025)
        afficher_lent("  En mode Initié, la mort te renvoie à l'entrée de la zone.", Fore.WHITE, delai=0.025)
        pause(1)
        return "evanoui"
    elif diff == "Guerrier":
        afficher_lent("  Tu t'évanouis...", Fore.RED, delai=0.025)
        afficher_lent("  Chargement de la dernière sauvegarde.", Fore.YELLOW, delai=0.025)
        pause(1)
        return "sauvegarde"
    else:  # Damel
        afficher_lent("  Tu tombes. Le Cayor n'aura pas son héros.", Fore.RED, delai=0.025)
        afficher_lent("  DAMEL — Mort permanente. Fin de partie.", Fore.RED, delai=0.04)
        pause(2)
        return "mort_permanente"

TYPES_COURTS = {"humain": "Humain", "animal": "Animal", "rab": "Rab", "esprit": "Esprit", "sokhna": "Sokhna"}
TYPES_AFFICHES = {"humain": "humain", "animal": "animal", "rab": "Rab — esprit ancestral",
                  "esprit": "esprit des hautes terres", "sokhna": "Sokhna"}


# Musique des combats de boss (les autres ennemis : « combat »)
MUSIQUE_BOSS = {"sokhna_diaw_boss": "boss", "rab_fleuve": "rab_fleuve", "executeur_guilde": "executeur",
                "gardien_coffre": "gardien", "duel_demba": "demba", "loup_garou": "loup_garou"}


def _intro_combat(monstre, son_debut, fuite_impossible=False):
    """Début de combat posé : bruit d'ouverture, « quelque chose se dresse devant toi », puis le nom
    de l'ennemi qui apparaît lentement. Une touche quelconque saute les pauses."""
    import ui
    attendre = (lambda t: None) if getattr(ui, "FAST", False) else ui._attendre
    sujet = {"humain": "Un adversaire", "animal": "Une bête", "rab": "Une présence",
             "esprit": "Une présence", "sokhna": "Une silhouette"}.get(monstre.get("type"), "Un adversaire")
    # Son d'ouverture et musique partent AU MÊME INSTANT que le titre ; la musique est lancée dans un
    # fil à part pour ne jamais retarder l'affichage.
    import threading
    try:
        from music import jouer_musique, prechauffer
        prechauffer([son_debut] if son_debut else [])
        cle_mus = MUSIQUE_BOSS.get(monstre.get("cle"), "combat")
        threading.Thread(target=jouer_musique, args=(cle_mus,), daemon=True).start()
    except Exception:
        pass
    afficher_lent("\n⚔  COMBAT DÉCLENCHÉ  ⚔", Fore.RED, delai=0.05, cps=30)
    attendre(0.7)
    if son_debut:                       # le bruitage accompagne « se dresse devant vous »
        bruitage(son_debut)
    afficher_lent(f"  {sujet} se dresse devant toi !", Fore.RED, delai=0.04, mode="lecture", cps=36)
    attendre(1.0)
    print()                                                           # ligne vide avant l'en-tête
    type_txt = f"{TYPES_COURTS.get(monstre.get('type'), 'Adversaire')} · {monstre['pv_max']} PV"
    titre = monstre.get("titre", "")
    if monstre.get("cle") == "sokhna_diaw_boss":                      # seule Sokhna garde la bannière encadrée
        nom_txt = monstre["nom"].upper()
        sous = f"{titre} · {monstre['pv_max']} PV" if titre else type_txt
        larg = max(len(nom_txt), len(sous)) + 6
        afficher_lent("      ╔" + "═" * larg + "╗", Fore.RED, delai=0.01, cps=80)
        for ligne in (nom_txt, sous):
            afficher_lent(f"      ║   {ligne:<{larg - 3}}║", Fore.RED, delai=0.04, cps=30)
        afficher_lent("      ╚" + "═" * larg + "╝", Fore.RED, delai=0.01, cps=80)
    else:
        entete = f"⚔  {monstre['nom'].upper()}  —  " + (f"{titre}  —  " if titre else "") + type_txt
        afficher_lent(entete, Fore.YELLOW, delai=0.05, cps=30)
        ui.afficher_separateur()
    if fuite_impossible:
        afficher_lent("  ⚠  La fuite est impossible ici !", Fore.RED, delai=0.025, cps=45)
    attendre(1.2)


# ══════════════════════════════════════════════════════════════════════════════
#  TECHNIQUES ET PASSIFS DES BOSS · COMBAT À PLUSIEURS · ALLIÉS
# ══════════════════════════════════════════════════════════════════════════════
CADENCE_SPECIALE = 4                   # une technique tous les 4 tours, annoncée un tour avant
SPECIAUX = {"executeur_guilde", "duel_demba", "gardien_coffre", "rab_fleuve", "loup_garou"}
ANNONCES = T.ANNONCES
# (période, tour de départ) : technique quand t % période == départ, annoncée au tour précédent.
CADENCES = {
    "gardien_coffre": (3, 0),      # Aar tous les 3 tours, dès le 3e
    "rab_fleuve":     (4, 3),      # première technique à sa 3e action
    "loup_garou":     (4, 3),
}
BOUCLIER_AAR = 14                  # PV du voile
TOURS_BOUCLIER_AAR = 2             # il tient 2 tours du joueur
MAX_APPARITIONS_RAB = 3            # Rab bu Ñuul rappelé par Sokhna : 3 apparitions au plus
ATTENTE_RAB = 2                    # tours de Sokhna entre sa mort et le rappel


VOIX_LOCUTEUR = {"Malal": "voix_malal_hmm", "Maodo Ka": "voix_maodo_souffle", "Demba Watt": "voix_demba_hmph",
                 "Sokhna Diaw": "voix_sokhna_rire", "Mbayang": "voix_rab", "Rab bu Ñuul": "voix_rab"}


VOIX_EVENEMENT = {("sokhna_diaw_boss", "25"): "voix_sokhna_colere",       # « Non… pas ici… »
                  ("sokhna_diaw_boss", "rab_mort"): "voix_sokhna_colere",  # « Mon rab… Tu me le paieras ! »
                  ("sokhna_diaw_boss", "mort"): "detresse_sokhna"}         # dernières paroles : son de sa défaite


def _bruit_puis_voix(son, texte):
    """Bruitage d'abord ; si la réplique a une voix, on attend la fin du bruitage (2 s max) avant de la lancer."""
    bruitage(son)
    try:
        import music as _m, ui as _ui
        if _ui.FAST or not _m.VOIX_ACTIVES or not _voix_existe(texte):
            return
        time.sleep(min(_m.duree_son(son), 2.0) + 1.2)   # bruitage, 1,2 s de silence, puis la voix
    except Exception:
        pass


def _voix_existe(texte):
    import os as _os
    ident = _id_voix(_voix_index()["t"].get(_norm(texte)))
    return bool(ident) and _os.path.exists(chemin_ressource(f"voix/{ident}.ogg"))


def _parole(qui, texte, couleur=Fore.RED, voix=True, son=None):
    if voix and son:
        _bruit_puis_voix(son, texte)
    elif voix and qui in VOIX_LOCUTEUR:
        _bruit_puis_voix(VOIX_LOCUTEUR[qui], texte)  # un bruit de voix à chaque réplique
    _t = _voix_texte(texte)
    afficher_lent(f"  {qui} : « {texte} »", couleur, delai=0.03, mode="lecture", cps=40)
    _voix_fin(_t)


def _carte_technique(boss, cle, couleur=Fore.RED, saut=True, son_apres=None):
    """Technique d'un boss : voix + réplique (ou narration), pause, puis carte-titre avec son du nom."""
    rep, nom, desc, parole = T.TECHNIQUES[cle]
    voix, son_nom = SONS_TECH.get(cle, (None, None))
    if voix:
        _bruit_puis_voix(voix, rep or "")
    if rep:
        if parole:
            _parole(boss, rep, couleur, voix=False)
        else:
            afficher_lent(f"  {rep}", couleur, delai=0.03, mode="lecture", cps=40)
    if son_nom:
        _pause_tech()
        bruitage(son_nom)
    _titre_technique(nom, desc, couleur, saut, son_apres)


def _alerte(annonce):
    """Préparation d'une technique spéciale : impossible à manquer, aérée avant et après."""
    afficher_message("", Fore.WHITE)
    bruitage("alerte")
    afficher_lent("  ⚠  A T T E N T I O N  ⚠", Fore.RED, delai=0.03)
    vu, sens = annonce
    afficher_lent("  " + vu, Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
    afficher_lent("  " + sens, Fore.RED, delai=0.03, mode="lecture", cps=40)
    afficher_message("", Fore.WHITE)
    impact(0.5)


SAIGNENT = {"lion_foret", "bandit", "hyene", "chien_errant", "singe_agressif", "sbire_guilde", "homme_main_guilde",
            "soldat_ronde", "garde_palais", "bandit_embuscade", "sbire_embuscade", "aigle_falaise"}
SURVIE_DUMA_DEE = {"Initié": 0.20, "Guerrier": 0.35, "Damel": 0.50}
TECHNIQUES_DEMBA = ("Jàpp", "Feyu", "Du la laal", "Bokk")
ROTATION_DEMBA = ("Jàpp", "Feyu", "Du la laal")     # après Bokk (joué une fois, 4e technique)


def _vivants(ennemis):
    return [e for e in ennemis if e["pv"] > 0]


def _son_ouverture(m):
    try:
        return _sons_monstre(m.get("cle"), m)[0]
    except Exception:
        return None


def _choisir_cible(ennemis):
    """Une seule cible : pas de question. Plusieurs : « Quelle cible ?  1. nom  2. nom »."""
    vivants = _vivants(ennemis)
    if len(vivants) <= 1:
        return vivants[0] if vivants else ennemis[0]
    liste = "   ".join(f"{i}. {e['nom']}" for i, e in enumerate(vivants, 1))
    afficher_lent(f"  Quelle cible ?   {liste}", Fore.YELLOW, delai=0, mode="instant")
    rep = demander_commande(purger=False)             # ce que tu as déjà tapé n'est pas jeté
    if isinstance(rep, str) and rep.strip().isdigit() and 1 <= int(rep.strip()) <= len(vivants):
        return vivants[int(rep.strip()) - 1]
    for e in vivants:
        if isinstance(rep, str) and len(rep.strip()) >= 3 and rep.strip().lower() in e["nom"].lower():
            return e
    return vivants[0]


def _protegee(cible, ennemis):
    """Sokhna prend moitié moins tant que Rab bu Ñuul est debout."""
    return cible.get("cle") == "sokhna_diaw_boss" and any(
        e.get("cle") == "rab_bu_nuul" and e["pv"] > 0 for e in ennemis)


def _bouclier_brise(cible):
    """Le voile du Gardien cède : il proteste, jamais deux fois la même phrase de suite."""
    cible["bouclier_tours"] = 0
    if cible.get("pv", 1) <= 0:                  # coup mortel : le voile se déchire, mais il n'a plus la force de protester
        afficher_lent("  → " + T.REACTION_VOILE, Fore.YELLOW, delai=0.02)
        return
    choix = [i for i in range(len(T.BOUCLIER_BRISE)) if i != cible.get("derniere_brisure")]
    i = random.choice(choix)
    cible["derniere_brisure"] = i
    afficher_lent("  → " + T.REACTION_VOILE, Fore.YELLOW, delai=0.02)
    _parole(cible["nom"], T.BOUCLIER_BRISE[i])


def _appliquer_brut(cible, brut, ennemis):
    """Applique des dégâts BRUTS (non plafonnés par les PV restants) : le bouclier Aar les absorbe d'abord,
    puis Rab bu Ñuul amortit de moitié ce qui reste pour Sokhna. Retourne les PV réellement perdus."""
    if brut <= 0:
        return 0
    perte = brut
    detail = False
    brise = False
    if cible.get("bouclier", 0) > 0:
        absorbe = min(cible["bouclier"], perte)
        cible["bouclier"] -= absorbe
        perte -= absorbe
        detail = True
        afficher_lent(f"  → Le voile de {cible['nom']} absorbe {absorbe} {_pl(absorbe)}.", Fore.YELLOW, delai=0.02)
        brise = cible["bouclier"] == 0
    if perte > 0 and _protegee(cible, ennemis):
        perte = max(1, (perte + 1) // 2)
        detail = True
        afficher_lent("  → Sokhna est protégée par Rab bu Ñuul : le coup est amorti de moitié.", Fore.MAGENTA, delai=0.02)
    cible["pv"] = max(0, cible["pv"] - perte)
    if detail:
        afficher_lent(f"  → Au final, {cible['nom']} perd {perte} PV." if perte else f"  → {cible['nom']} ne perd aucun PV.",
                      Fore.GREEN, delai=0.02)
    if brise:
        _bouclier_brise(cible)
    return perte


def _frappe_directe(cible, degats, ennemis):
    """Dégâts infligés par un allié ou une riposte (ignorent les immunités, respectent bouclier et protection)."""
    return _appliquer_brut(cible, degats, ennemis)


def _survie_boss(m, diff):
    """Duma dee : le Loup-Garou, à 0 PV, se relève une fois avec une part de ses PV."""
    if m.get("cle") == "loup_garou" and not m.get("duma_fait") and m["pv"] <= 0:
        m["duma_fait"] = True
        m["pv"] = max(1, int(m["pv_max"] * SURVIE_DUMA_DEE.get(diff, 0.35)))
        impact(0.3)
        _carte_technique("Le Loup-Garou", "duma")
        return True
    return False


def _nouvel_allie_demba():
    return {"nom": "Demba Watt", "pv": 90, "pv_max": 90, "degats": 4, "protege": False, "feyu": False,
            "bokk_fait": False, "tombe": False, "tour": 0, "n_tech": 0, "soins": 0, "soins_max": 1}


SOIN_DEMBA = 25                         # PV rendus par une potion tendue à Demba
REVIVE_DEMBA = 0.30                     # part de ses PV quand il se relève


def afficher_etat_combat(personnage, monstre, ennemis=None, allies=None):
    """Toi en blanc, alliés en vert, une ligne « contre », ennemis en rouge. ▲ : technique préparée ·
    ◈ : ennemi protégé · séparateur rouge quand le danger approche, « ENRAGÉE » pour Sokhna."""
    ennemis = ennemis or [monstre]
    allies = allies or []
    larg = max(20, len(personnage.nom), *(len(e["nom"]) for e in ennemis), *(len(a["nom"]) for a in allies))
    principal = ennemis[0]
    danger = bool(principal.get("prepare"))
    enragee = bool(principal.get("enragee"))
    afficher_message("", Fore.WHITE, mode="instant")
    n_poison = getattr(personnage, "_poison", 0)
    etats = []
    if n_poison > 0:
        etats.append(f"☠ {n_poison}")                                   # poison : tours restants
    if getattr(personnage, "_possede", 0) > 0:
        etats.append("⛓ Paralysé 1" if getattr(personnage, "_motif_fige", "") == "paralyse" else "⛓ Figé 1")
    suffixe = ("   " + "  ".join(etats)) if etats else ""
    barre_pv("  " + personnage.nom, personnage.pv, personnage.pv_max, mode="fiche", largeur_nom=larg + 4,
             couleur=Fore.WHITE, suffixe=suffixe)
    for a in allies:
        barre_pv("  " + a["nom"], max(0, a["pv"]), a["pv_max"], mode="fiche", largeur_nom=larg + 4, couleur=Fore.GREEN)
        if a["tombe"]:
            afficher_message(f"  ↳ {a['nom']} est à terre.", Fore.YELLOW, mode="instant")
        elif a.get("protege"):
            afficher_message(f"  ◈ {a['nom']} te couvre", Fore.GREEN, mode="instant")
    titre = " contre · ENRAGÉE " if enragee else " contre "
    reste = max(4, larg + 40 - len(titre))
    afficher_message("  " + "─" * (reste // 2) + titre + "─" * (reste - reste // 2),
                     Fore.RED if (danger or enragee) else Fore.YELLOW, mode="instant")
    for e in ennemis:
        if e["pv"] > 0 or e is principal:
            marque = "  "
            parts = []
            if e.get("prepare"):
                marque = "▲ "
                parts.append(f"prépare {e['prepare']}")
            if e.get("bouclier", 0) > 0:
                marque = marque if e.get("prepare") else "◈ "
                parts.append(f"⛨ {e['bouclier']} PV · {e.get('bouclier_tours', 0)} t.")
            elif _protegee(e, ennemis):
                marque = marque if e.get("prepare") else "◈ "
                parts.append("◈ −50 %")
            if e.get("paralyse", 0) > 0:
                parts.append(f"⛓ Paralysé {e['paralyse']}")
            if e.get("affaibli", 0) > 0 or e.get("maudit", 0) > 0:
                parts.append(f"⇣ {max(e.get('affaibli', 0), e.get('maudit', 0))}")
            note = ("   " + "  ".join(parts)) if parts else ""
            barre_pv(marque + e["nom"], max(0, e["pv"]), e["pv_max"], mode="fiche", largeur_nom=larg + 4,
                     couleur=Fore.RED, suffixe=note)


def _combat(personnage, cle_monstre, inventaire, forcer_fuite_impossible=False, degats_initiaux=0, allies=None, compagnons=None):
    monstre = charger_monstre(cle_monstre)
    if monstre is None:
        afficher_message("Monstre introuvable.", Fore.RED)
        return "erreur"

    if degats_initiaux:
        monstre["pv"] = max(1, monstre["pv"] - degats_initiaux)

    personnage._bonus_combat = 0
    personnage._buff_force = personnage._buff_garde = 0
    personnage._buff_force_tours = personnage._buff_garde_tours = 0
    personnage._charges = set()
    personnage._en_combat = True
    personnage._poison = 0
    personnage._possede = 0
    personnage._motif_fige = ""
    personnage._esquives = []
    personnage._bouclier = getattr(personnage, "_bouclier", 0)
    personnage._passifs_actifs = True
    personnage._passifs_dits = set()
    resultat = None
    utilisations = dict(UTILISATIONS_MAX)
    type_monstre = monstre.get("type", "humain")
    duel = bool(monstre.get("duel"))
    fuite_impossible = monstre.get("fuite_impossible", False) or forcer_fuite_impossible or duel

    son_debut, son_fin, son_defaite = _sons_monstre(cle_monstre, monstre)
    monstre["cle"] = cle_monstre
    ennemis = [monstre]                         # l'ennemi principal en premier ; ses compagnons ensuite
    allies = [_nouvel_allie_demba() if a == "demba" else a for a in (allies or [])]
    if not allies and not duel and cle_monstre not in ("duel_demba",):
        try:
            import compagnon
            _ac = compagnon.allie_pour_combat(personnage)
            if _ac:
                allies.append(_ac)
        except Exception:
            pass
    personnage._rab_appele = False
    for a in allies:
        a.setdefault("soins", 0)
        a.setdefault("n_tech", 0)
        a["soins_max"] = 2 if type_monstre == "sokhna" else 1
    for _i, k in enumerate(compagnons or [], 2):  # ennemis supplémentaires dès le début du combat : (2), (3)…
        neuf = charger_monstre(k)
        if neuf:
            neuf["cle"] = f"{k}_{_i}"
            neuf["nom"] = f"{neuf['nom']} ({_i})"
            ennemis.append(neuf)
    _intro_combat(monstre, son_debut, fuite_impossible)
    if allies and allies[0].get("generique"):
        afficher_lent(f"  {allies[0]['nom']} se tient à ton côté.", Fore.GREEN, delai=0.03, mode="lecture", cps=40)
    elif allies:
        afficher_lent("  Demba Watt se tient à ton côté, les poings serrés.", Fore.GREEN, delai=0.03, mode="lecture", cps=40)

    diff = getattr(personnage, 'difficulte', 'Guerrier')

    # ── Paroles du combat : chaque réplique n'est dite qu'une fois par ennemi ───────────────────────
    def _dialogue(evt, m=None):
        m = m or monstre
        d = T.DIALOGUES.get(m.get("cle"), {}).get(evt)
        if d is None:
            return
        if isinstance(d, dict):
            fac = getattr(personnage, "faction", None)
            if allies:
                d = d.get("demba") or d.get("seul")
            elif fac == "marabouts" and "marabouts" in d:
                d = d["marabouts"]
            elif fac == "sans_nom" and "sans_nom" in d:
                d = d["sans_nom"]
            else:
                d = d.get("seul")
            if d is None:
                return
        dits = m.setdefault("dits", set())
        if evt in dits:
            return
        dits.add(evt)
        afficher_message("", Fore.WHITE)
        for qui, texte in d:
            if qui is None:
                afficher_lent(f"  {texte}", Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
            elif qui == "Demba Watt":
                _parole("Demba Watt", texte, Fore.GREEN)
            elif qui == "Ndéye Fatou":
                _parole("Ndéye Fatou", texte, Fore.CYAN)
            elif qui == "{nom}":
                _parole(personnage.nom, texte, Fore.GREEN, voix=False)
            elif qui == "Sokhna Diaw":
                _parole("Sokhna Diaw", texte, Fore.RED, son=VOIX_EVENEMENT.get((m.get("cle"), evt)))
            else:
                _parole(qui, texte, Fore.RED)
        afficher_message("", Fore.WHITE)

    def _surveiller():
        """Paroles liées à l'état du combat : seuils de PV, mort de Rab bu Ñuul."""
        for e in ennemis:
            if e.get("cle") == "rab_bu_nuul" and e["pv"] <= 0 and not e.get("mort_dite"):
                e["mort_dite"] = True
                _dialogue("mort", e)
                if monstre.get("cle") == "sokhna_diaw_boss":
                    monstre["rab_mort_t"] = monstre.get("tours_agis", 0)
                    _dialogue("rab_mort", monstre)
        if monstre["pv"] <= 0 or resultat is not None:      # combat fini (Ngor, victoire…) : plus de réplique de seuil
            return
        frac = monstre["pv"] / monstre["pv_max"]
        if monstre.get("cle") == "sokhna_diaw_boss":
            for seuil, evt in ((0.25, "25"), (0.5, "50"), (0.75, "75")):
                if frac <= seuil:
                    _dialogue(evt)
                    break
        elif frac <= 0.5:
            _dialogue("50")

    if duel:
        _foule_ambiance(True)
        _foule("debut")
    _dialogue("debut")

    # Seconde vague décidée d'avance : le combat CONTINUE, sans intro ni coupure de musique.
    # Loup-Garou (et tout combat à plusieurs) : 10 % quelle que soit la difficulté.
    if cle_monstre == "loup_garou":
        proba_vague = 0.10
    else:
        proba_vague = PROBA_DOUBLE.get(diff, 0.0)
    seconde_vague = (type_monstre != "sokhna" and not duel
                     and (cle_monstre in SECONDE_VAGUE_OBLIGATOIRE
                          or (not fuite_impossible
                              and (diff in ("Guerrier", "Damel") or cle_monstre == "loup_garou")
                              and random.random() < proba_vague)))
    vaincus_en_plus = 0
    etat = {"dernier_degats": 0, "tour": 0}

    def _vague_suivante():
        """Si une seconde vague est prévue et que l'ennemi tombe : le combat continue. True = déclenchée."""
        nonlocal seconde_vague, vaincus_en_plus, monstre, utilisations
        if not seconde_vague or monstre["pv"] > 0:
            return False
        seconde_vague = False
        afficher_message("", Fore.WHITE)
        impact(0.4)
        if type_monstre == "humain":
            afficher_lent(f"  {monstre['nom']} se relève, plus furieux que jamais !", Fore.RED, delai=0.04, mode="lecture", cps=36)
            _dialogue("releve")
            monstre["pv_max"] = int(monstre["pv_max"] * (2 if monstre.get("cle") in MUSIQUE_BOSS else 1.5))
            monstre["pv"] = monstre["pv_max"]
            monstre["degats"] = max(monstre["degats"] + 1, int(monstre["degats"] * 1.4))
            monstre["paralyse"] = 0
            monstre["maudit"] = 0
        else:
            vaincus_en_plus += 1
            afficher_lent("  ⚠  Un autre ennemi surgit de l'ombre !", Fore.RED, delai=0.04, mode="lecture", cps=36)
            neuf = charger_monstre(cle_monstre)
            if neuf is not None:
                neuf["cle"] = cle_monstre
                monstre.clear()
                monstre.update(neuf)
        ennemis[:] = [monstre]
        if son_debut:
            bruitage(son_debut)              # cri d'arrivée par-dessus la musique, qui continue
        impact(0.4)
        return True

    # ── Attaques portées au joueur (ou à un allié) ───────────────────────────
    def _infliger_au_joueur(m, degats, libelle=None):
        esq = getattr(personnage, "_esquives", None)
        if esq and degats > 0:                                     # Moytu : esquive sûre, puis une chance sur deux
            p = esq.pop(0)
            if random.random() < p:
                afficher_lent("  → Tu te dérobes d'un pas : le coup frappe le vide.", Fore.GREEN, delai=0.025, mode="reponse")
                return 0
            afficher_lent("  → Tu tentes de te dérober… trop tard.", Fore.RED, delai=0.025, mode="reponse")
        avant = max(0, degats - reduction_defensive(personnage, inventaire))
        if getattr(personnage, "_garde_tour", False) and avant > 0:
            _eff = 0.25 if etat.get("suite_gardes", 0) >= 3 else 0.5
            _abs = int(avant * _eff + 0.5)
            if _abs > 0:
                avant -= _abs
                afficher_lent(f"  ✦ Ta garde absorbe {_abs} {_pl(_abs)}.", Fore.CYAN, delai=0.02)
                if _eff >= 0.5:
                    personnage._garde_bonus = 3
        degats = avant
        if degats > 0:
            degats = max(1, degats - personnage.trait("reduction", 0) - (1 if personnage.classe == "Tëgg" else 0))   # Dëgër
            if personnage.classe == "Tëgg" and avant > 1:
                _passif(personnage, "degher")
        bruitage("degats")
        personnage.prendre_degats(degats)
        texte = libelle or decrire_attaque_monstre(degats, m["nom"])
        afficher_lent(f"  → {texte}", Fore.RED, delai=0.025, mode="reponse")
        afficher_lent(f"  → Tu reçois {degats} {_pl(degats)}.", Fore.RED, delai=0.025, mode="lecture", cps=45)
        impact(0.2)
        maj_barre_joueur(personnage, inventaire)
        return degats

    def _frapper_allie(m, allie, degats):
        allie["pv"] = max(0, allie["pv"] - degats)
        bruitage("degats")
        afficher_lent(f"  → {m['nom']} frappe {allie['nom']} : {degats} {_pl(degats)}.", Fore.RED, delai=0.025, mode="reponse")
        if allie.get("feyu") and allie["pv"] > 0:
            allie["feyu"] = False
            afficher_message("", Fore.WHITE)
            bruitage("tech_feyu")
            afficher_lent("        ───  F E Y U  ·  L A  R I P O S T E  ───", Fore.GREEN, delai=0.02)
            _pause_tech(0.5)
            bruitage("coup_poing")
            r = _frappe_directe(m, int(allie["degats"] * 1.5) + 1, ennemis)
            afficher_lent("  → " + T.DEMBA["feyu_riposte"].format(n=r, deg=_pl(r), cible=m["nom"]), Fore.GREEN, delai=0.025, mode="reponse")
            afficher_message("", Fore.WHITE)
        if allie["pv"] <= 0:
            allie["tombe"] = True
            afficher_lent(f"  {allie['nom']} s'effondre, hors de combat — mais il vit.", Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
            _dialogue("demba_tombe")
            afficher_lent("  " + T.REACTION_DEMBA_TOMBE, Fore.YELLOW, delai=0.03, mode="lecture", cps=40)

    # ── Tour d'un ennemi ─────────────────────────────────────────────────────
    def _agir(m):
        nonlocal resultat
        cle = m.get("cle")
        if m.get("voleur") and m.get("a_vole") and m.get("paralyse", 0) <= 0 \
                and random.random() < CHANCE_FUITE_VOLEUR.get(diff, 0.4):
            bruitage("fuite")
            afficher_lent(f"  {m['nom']} détale avec ton butin !", Fore.RED, delai=0.03)
            resultat = "bandit_fuit"
            return
        if m.get("paralyse", 0) > 0:
            m["paralyse"] -= 1
            afficher_lent(f"  {m['nom']} est {_acc(m, 'paralysé', 'paralysée')} — passe son tour.", Fore.YELLOW, delai=0.025)
            return
        if m.get("voleur") and not m.get("a_vole") and _tenter_vol(m, personnage, inventaire, diff):
            pause(1.0)
            return

        m["tours_agis"] = m.get("tours_agis", 0) + 1
        t = m["tours_agis"]

        # Le voile Aar du Gardien ne tient que quelques tours
        if cle == "gardien_coffre" and m.get("bouclier", 0) > 0:
            m["bouclier_tours"] = m.get("bouclier_tours", 0) - 1
            if m["bouclier_tours"] <= 0:
                m["bouclier"] = 0
                afficher_lent(f"  Le voile de lumière qui entourait {m['nom']} se dissipe.", Fore.YELLOW, delai=0.03)

        # Sokhna appelle Rab bu Ñuul : à sa 2e action, puis de nouveau 2 tours après sa chute (3 apparitions au plus)
        if cle == "sokhna_diaw_boss":
            app = m.get("rab_apparitions", 0)
            rab_vivant = any(e.get("cle") == "rab_bu_nuul" and e["pv"] > 0 for e in ennemis)
            rab_mort_t = m.get("rab_mort_t")
            appeler = (app == 0 and t == 2) or (
                0 < app < MAX_APPARITIONS_RAB and not rab_vivant and rab_mort_t is not None
                and t >= rab_mort_t + ATTENTE_RAB)
            if appeler:
                neuf = charger_monstre("rab_bu_nuul")
                if neuf:
                    m["rab_apparitions"] = app + 1
                    m["rab_mort_t"] = None
                    ennemis[:] = [e for e in ennemis if e.get("cle") != "rab_bu_nuul" or e["pv"] > 0]
                    neuf["cle"] = "rab_bu_nuul"
                    ennemis.append(neuf)
                    afficher_message("", Fore.WHITE)
                    afficher_lent("  " + T.AVERTISSEMENT_APPEL, Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
                    _parole("Sokhna Diaw", T.APPEL_RAB[app % len(T.APPEL_RAB)])
                    bruitage("tech_appel_ombre_incantation")
                    _pause_tech(max(PAUSE_TECHNIQUE, 1.0))
                    bruitage("tech_appel_ombre_impact")
                    _titre_technique("Rab bu Ñuul", "Le Pacte de l'Ombre")
                    bruitage(_son_ouverture({"cle": "rab_mauvais", "type": "rab"}))
                    afficher_lent("  Une ombre noire se détache de la roche. Sokhna est protégée par Rab bu Ñuul.", Fore.MAGENTA,
                                  delai=0.04, mode="lecture", cps=36)
                    return                                  # tour d'incantation : pas d'attaque

        # Annonce un tour avant la technique
        special = False
        m["prepare"] = None
        cad, decalage = CADENCES.get(cle, (CADENCE_SPECIALE, 0))
        if cle in SPECIAUX:
            if t % cad == (decalage - 1) % cad:
                _alerte(T.ANNONCES[cle])
                m["prepare"] = T.PREPARE[cle]
            elif t % cad == decalage:
                special = True
        if cle == "rab_bu_nuul" and t % 4 == 3:
            _alerte(T.ANNONCES["rab_bu_nuul"])
            m["prepare"] = T.PREPARE[cle]
        if cle == "sokhna_diaw_boss" and (m.get("tour_boss", 0) + 1) % 3 == 2:
            _alerte(T.ANNONCES["sokhna_diaw_boss"])
            m["prepare"] = T.PREPARE[cle]
        if cle == "rab_bu_nuul" and t % 4 == 0:                      # Lëndëm du petit Rab
            personnage._possede = 1
            bruitage("debut_rab")
            _carte_technique(m["nom"], "lendem", Fore.MAGENTA)
            afficher_lent("  Tes membres se figent : tu perdras ton prochain tour.", Fore.MAGENTA, delai=0.03)
            return

        degats = calculer_degats_monstre(m, personnage)
        if m.get("type") == "sokhna":
            degats = _sokhna_special(m, degats, diff)
        if m.get("maudit", 0) > 0:
            m["maudit"] -= 1
            degats = max(1, degats // 2)
            afficher_lent(f"  {m['nom']} est {_acc(m, 'affaibli', 'affaiblie')} par la malédiction.", Fore.YELLOW, delai=0.02)
        if m.get("affaibli", 0) > 0:                                 # Xas : l'ennemi humilié frappe moins fort
            m["affaibli"] -= 1
            degats = max(1, degats - 2)
            afficher_lent(f"  {m['nom']} est {_acc(m, 'humilié', 'humiliée')} : le coup perd de sa force.", Fore.YELLOW, delai=0.02)

        if not special and not _est_boss(m) and m.get("type") in ("humain", "animal") and cle != "duel_demba":
            if m.pop("lourd_annonce", False):                        # le coup annoncé tombe : plus fort, la garde le divise
                degats = int(degats * 1.5) + 1
                afficher_lent(f"  ✦ {m['nom']} frappe de toutes ses forces !", Fore.RED, delai=0.025)
            elif t == 2 and not m.get("lourd_fait"):
                m["lourd_fait"] = True
                m["lourd_annonce"] = True
                afficher_lent(f"  ⚠ {m['nom']} se prépare à un COUP LOURD au prochain tour. Garde ou esquive !", Fore.YELLOW, delai=0.025)

        if special:
            bruitage(_son_ouverture(m))                              # son d'ouverture rejoué
            if cle == "executeur_guilde":
                _carte_technique(m["nom"], "dogal", son_apres="dogal_impact_hache")
                if personnage.pv < personnage.pv_max * 0.5:
                    bruitage("dogal_tombe")
                    afficher_lent("  La sentence tombe : la lame plonge sur toi.", Fore.RED, delai=0.04)
                    degats *= 2
                else:
                    bruitage("dogal_resiste")
                    afficher_lent("  Tu tiens encore debout : la sentence n'est pas exécutée.", Fore.YELLOW, delai=0.04)
            elif cle == "duel_demba":
                m["feyu"] = True
                _carte_technique(m["nom"], "feyu", Fore.YELLOW)
                return
            elif cle == "gardien_coffre":
                _carte_technique(m["nom"], "aar", Fore.YELLOW)
                _traine = etat.get("tour", 0) >= 8
                m["bouclier"] = BOUCLIER_AAR + (6 if _traine else 0)
                m["bouclier_tours"] = TOURS_BOUCLIER_AAR
                if _traine:
                    afficher_lent(f"  {m['nom']} sent que tu temporises : le voile est plus dense.", Fore.YELLOW, delai=0.03)
                afficher_lent(f"  Un voile de lumière enveloppe {m['nom']}.", Fore.YELLOW, delai=0.03)
                afficher_lent(f"  ◈ Voile : {m['bouclier']} PV, {TOURS_BOUCLIER_AAR} tours", Fore.YELLOW, delai=0.02)
                return                                               # lancer Aar prend son tour : pas d'attaque en plus
            elif cle == "rab_fleuve":
                personnage._possede = 1
                _carte_technique(m["nom"], "ndepp", Fore.MAGENTA)
                afficher_lent("  Tu ne contrôles plus tes membres : tu perdras ton prochain tour.", Fore.MAGENTA, delai=0.03)
                return
            elif cle == "loup_garou":
                if not any(e.get("cle") == "loup_appele" and e["pv"] > 0 for e in ennemis):
                    neuf = charger_monstre("loup_appele")
                    if neuf:
                        neuf["cle"] = "loup_appele"
                        ennemis.append(neuf)
                        _carte_technique(m["nom"], "woote")
                        return

        # Qui est visé ? Un allié debout attire 35 % des coups ; Du la laal le fait s'interposer.
        allie_debout = [a for a in allies if not a["tombe"]]
        cible_allie = None
        if allie_debout:
            for a in allie_debout:
                if a.get("protege"):
                    a["protege"] = False
                    cible_allie = a
                    _demba_carte("du_la_laal", T.DEMBA["du_la_laal"].format(agresseur=m["nom"]))
                    bruitage("cri_mort_demba")
                    break
            seuil = 0.5 if m.get("cle") in ("sokhna_diaw_boss", "rab_bu_nuul") else 0.65
            if cible_allie is None and (random.random() >= seuil or etat.get("suite_joueur", 0) >= 2):
                cible_allie = random.choice(allie_debout)
        if cible_allie is not None:
            etat["suite_joueur"] = 0
            _frapper_allie(m, cible_allie, degats)
            return
        if allie_debout:
            etat["suite_joueur"] = etat.get("suite_joueur", 0) + 1      # jamais 3 fois de suite sur toi

        degats_recus = _infliger_au_joueur(m, degats)
        if degats_recus > 0 and cle in SAIGNENT and getattr(personnage, "_saigne", 0) <= 0 and random.random() < 0.22:
            personnage._saigne = 3                                   # saignement : 1 PV par tour, et la blessure peut durer après le combat
            afficher_lent("  Une entaille s'ouvre : tu saignes.", Fore.RED, delai=0.03)
        if degats_recus > 0 and m.get("type") == "rab" and getattr(personnage, "_peur", 0) <= 0 and random.random() < 0.25:
            personnage._peur = 3
            afficher_lent("  Un froid t'envahit : la peur te serre le bras (−1 dégât).", Fore.MAGENTA, delai=0.03)
        if cle == "executeur_guilde" and degats_recus > 0 and random.random() < 0.25 and personnage._poison < 3:
            personnage._poison = 3                                   # Poson : lame empoisonnée
            _carte_technique(m["nom"], "poson", Fore.MAGENTA)
            afficher_lent("  Tu es empoisonné.", Fore.MAGENTA, delai=0.03)
        if not personnage.est_vivant():
            resultat = "defaite"

    def _tour_allies():
        sep = {"fait": False}

        def _sep():                                              # ligne vide entre tes actes et ceux de Demba
            if not sep["fait"]:
                sep["fait"] = True
                afficher_message("", Fore.WHITE)

        for a in allies:
            if a["tombe"] or not _vivants(ennemis):
                continue
            a["tour"] += 1
            if a.get("generique"):
                cible_g = _vivants(ennemis)[0]
                _sep()
                if a.get("duree") is not None:
                    a["duree"] -= 1
                if a["tour"] % 3 == 0 and a.get("cle_comp"):
                    import compagnon as _cp
                    _nom_t, _txt = _cp.COMPAGNONS[a["faction"]]["tech"]
                    if a["faction"] == "marabouts":
                        personnage.soigner(4)
                        afficher_lent("  " + _txt, Fore.GREEN, delai=0.03)
                    elif a["faction"] == "sans_nom":
                        cible_g["paralyse"] = max(cible_g.get("paralyse", 0), 1)
                        afficher_lent("  " + _txt.format(cible=cible_g["nom"]), Fore.GREEN, delai=0.03)
                    else:
                        n = a["degats"] + random.randint(3, 5)
                        afficher_lent("  " + _txt.format(cible=cible_g["nom"], n=n), Fore.GREEN, delai=0.03)
                        _frappe_directe(cible_g, n, ennemis)
                else:
                    n = a["degats"] + random.randint(0, 3)
                    bruitage("coup_poing")
                    afficher_lent(f"  {a['nom']} frappe {cible_g['nom']} : {n} {_pl(n)}.", Fore.GREEN, delai=0.03)
                    _frappe_directe(cible_g, n, ennemis)
                if a.get("duree") == 0:
                    a["tombe"] = True
                    a["pv"] = 0
                    afficher_lent(f"  {a['nom']} se dissout dans l'ombre : l'appel prend fin.", Fore.MAGENTA, delai=0.03)
                continue
            rab = [e for e in _vivants(ennemis) if e.get("cle") == "rab_bu_nuul"]
            cible = rab[0] if rab else _vivants(ennemis)[0]        # le Rab d'abord : il protège Sokhna de moitié
            _i = a["n_tech"]
            _prochaine = TECHNIQUES_DEMBA[_i] if _i < len(TECHNIQUES_DEMBA) else ROTATION_DEMBA[(_i - len(TECHNIQUES_DEMBA)) % len(ROTATION_DEMBA)]
            bokk_reporte = _prochaine == "Bokk" and cible.get("type") != "sokhna"   # Bokk : seulement sur Sokhna elle-même
            if a["tour"] % 2 == 0 or bokk_reporte:                   # tours pairs : coup ordinaire
                n = random.randint(6, 8)
                _sep()
                bruitage("coup_poing")
                afficher_lent("  " + T.DEMBA["frappe"].format(cible=cible["nom"], n=n, deg=_pl(n)), Fore.GREEN, delai=0.03)
                _frappe_directe(cible, n, ennemis)
                continue
            i = a["n_tech"]                                          # tours impairs : technique, en rotation
            a["n_tech"] += 1
            tech = TECHNIQUES_DEMBA[i] if i < len(TECHNIQUES_DEMBA) else ROTATION_DEMBA[(i - len(TECHNIQUES_DEMBA)) % len(ROTATION_DEMBA)]
            if tech == "Jàpp":
                _sep()
                bruitage("coup_poing")
                cible["paralyse"] = max(cible.get("paralyse", 0), 1)
                _demba_carte("jàpp", T.DEMBA["jàpp"].format(cible=cible["nom"], pron=_acc(cible, "il", "elle")))
            elif tech == "Du la laal":
                a["protege"] = True                                  # annoncé seulement quand il encaisse le coup
            elif tech == "Feyu":
                _sep()
                a["feyu"] = True
                _demba_carte("feyu", T.DEMBA["feyu"])
            elif tech == "Bokk":
                _sep()
                a["bokk_fait"] = True
                extra = max(4, etat["dernier_degats"])
                if _est_boss(cible):
                    extra = max(4, min(extra, int(cible["pv_max"] * 0.15)))   # contre un boss : au plus 15 % de ses PV max
                _demba_carte("bokk", T.DEMBA["bokk"].format(cible=cible["nom"], n=extra, deg=_pl(extra)))
                bruitage("coup_poing")                               # deux coups : le sien, puis le tien
                pause(1.0)
                _son_attaque(inventaire)
                _frappe_directe(cible, extra, ennemis)

    def _ngor():
        """Duel d'honneur : il s'arrête quand l'un des deux passe sous 20 % de PV."""
        nonlocal resultat
        if not duel or resultat is not None:
            return
        if monstre["pv"] <= monstre["pv_max"] * 0.20:
            bruitage("voix_demba_hmph")
            _dire("  " + T.NGOR_VICTOIRE, Fore.YELLOW, delai=0.04, mode="lecture", cps=36)
            resultat = "victoire"
        elif personnage.pv <= personnage.pv_max * 0.20:
            bruitage("voix_demba_hmph")
            _dire("  " + T.NGOR_DEFAITE, Fore.YELLOW, delai=0.04, mode="lecture", cps=36)
            etat["ngor_dit"] = True
            resultat = "defaite"

    while personnage.est_vivant() and monstre["pv"] > 0 and resultat is None:
        etat["tour"] += 1
        personnage._garde_tour = False
        for _nom, _mx in UTILISATIONS_MAX.items():              # les techniques se rechargent : une utilisation revient après 3 tours
            if _nom in utilisations and utilisations[_nom] < _mx:
                _r = etat.setdefault("recharge", {})
                _r[_nom] = _r.get(_nom, 0) + 1
                if _r[_nom] >= 3:
                    _r[_nom] = 0
                    utilisations[_nom] += 1
                    afficher_lent(f"  ✦ {_nom.upper()} est de nouveau prêt.", Fore.CYAN, delai=0.02)
        afficher_etat_combat(personnage, monstre, ennemis, allies)
        capacite, capacite2 = capacites_du_moment(personnage, inventaire)
        saute = getattr(personnage, "_possede", 0) > 0
        if saute:
            personnage._possede = 0
            if getattr(personnage, "_motif_fige", "") == "paralyse":
                afficher_lent("  Paralysé, tu ne peux plus bouger : tu perds ton tour.", Fore.MAGENTA, delai=0.03)
            else:
                afficher_lent("  Possédé, tu restes figé : tu perds ton tour.", Fore.MAGENTA, delai=0.03)
            personnage._motif_fige = ""
            choix = None
        else:
            choix = menu_combat(personnage, utilisations, fuite_impossible=fuite_impossible, duel=duel, inventaire=inventaire)

        cible = monstre
        if choix in ("1", "attaquer", "2", capacite.lower(), "3", capacite2.lower()):
            cible = _choisir_cible(ennemis)

        if choix in ("1", "attaquer"):
            _son_attaque(inventaire)
            degats = calculer_degats_joueur(personnage, inventaire, cible.get("type", "humain"))
            if degats > 0 and getattr(personnage, "fatigue", 0) >= 75 and random.random() < 0.2:
                degats = 0
                afficher_lent("  → Épuisé, ton geste part trop lent : l'ennemi l'évite.", Fore.YELLOW, delai=0.025, mode="reponse")
                impact(0.2)
                etat["suite_attaques"] = etat.get("suite_attaques", 0)
                degats = -1
            if degats > 0:
                _bg = getattr(personnage, "_garde_bonus", 0)
                if _bg:
                    degats += _bg
                    personnage._garde_bonus = 0
                    afficher_lent(f"  ✦ Ta garde t'ouvre la riposte : +{_bg} dégâts.", Fore.CYAN, delai=0.02)
                if etat.get("derniere") in ("garde", "technique", "objet"):
                    degats += 1
                    afficher_lent("  ✦ Enchaînement : +1 dégât.", Fore.CYAN, delai=0.02)
                if etat.get("suite_attaques", 0) >= 2:
                    degats = max(1, degats - 1)
                    afficher_lent("  ✦ Tes gestes se répètent, l'ennemi les lit : −1 dégât. Varie tes actions.", Fore.YELLOW, delai=0.02)
            if degats == -1:
                pass
            elif degats == 0:
                afficher_lent(f"  → {decrire_attaque_joueur(0, cible['nom'], inefficace=True)}", Fore.RED, delai=0.025, mode="reponse")
                afficher_lent("  ⚠  Il te faut une arme sacrée : 4. Utiliser / équiper un objet (ça prend ton tour).", Fore.RED, delai=0.025)
            elif cible.get("feyu"):
                cible["feyu"] = False
                afficher_lent(f"  → {cible['nom']} esquive d'un pas : ton coup frappe le vide !", Fore.YELLOW, delai=0.025, mode="reponse")
                r = int(calculer_degats_monstre(cible, personnage) * 1.5) + 1
                _infliger_au_joueur(cible, r, f"{cible['nom']} esquive d'un pas et te rend le coup. (Feyu)")
                if not personnage.est_vivant():
                    resultat = "defaite"
            elif cible.get("esquive") and random.random() < cible["esquive"]:
                afficher_lent(f"  → {cible.get('esquive_texte', cible['nom'] + ' esquive : ton coup frappe le vide.')}", Fore.YELLOW, delai=0.025, mode="reponse")
            elif cible.get("cle") == "rab_fleuve" and random.random() < 0.20:
                afficher_lent("  → NDOX ! La Rab se dissout dans l'eau : ton coup passe à travers.", Fore.YELLOW, delai=0.025, mode="reponse")
            else:
                texte = decrire_attaque_joueur(degats, cible["nom"], arme=_nom_arme(inventaire))
                maj_barre_joueur(personnage, inventaire)
                afficher_lent(f"  → {texte}", Fore.GREEN, delai=0.025, mode="reponse")
                afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)
                etat["dernier_degats"] = _appliquer_brut(cible, degats, ennemis)
            impact(0.2)

        elif choix in ("2", capacite.lower(), "3", capacite2.lower()):
            nom_cap = capacite.lower() if choix in ("2", capacite.lower()) else capacite2.lower()
            bruitage("capacite")
            if cible.get("cle") == "gardien_coffre" and not cible.get("tej_fait") and utilisations.get(nom_cap, 0) > 0:
                cible["tej_fait"] = True
                utilisations[nom_cap] -= 1
                _carte_technique(cible["nom"], "tej", Fore.YELLOW)
                afficher_lent(f"  → {nom_cap.upper()} se perd dans le sceau : ta première capacité est sans effet.", Fore.YELLOW, delai=0.03)
            elif cible.get("feyu") and nom_cap in OFFENSIVES and utilisations.get(nom_cap, 0) > 0:
                cible["feyu"] = False
                _boomerang(personnage, cible, nom_cap, inventaire, utilisations, _infliger_au_joueur)
                if not personnage.est_vivant():
                    resultat = "defaite"
            else:
                base = cible["pv"]
                cible["_pv_reel"] = base
                cible["pv"] = base + 1000            # les dégâts bruts ne sont pas plafonnés par les PV restants
                effet = appliquer_capacite(personnage, cible, nom_cap, inventaire, utilisations)
                brut = (base + 1000) - cible["pv"]
                cible["pv"] = base
                cible.pop("_pv_reel", None)
                if brut > 0:
                    etat["dernier_degats"] = _appliquer_brut(cible, brut, ennemis)
                if effet == "fuite":
                    resultat = "fuite"

        elif choix == "7":
            if personnage.pv <= 8:
                afficher_lent("  Tu n'as plus assez de force pour lancer l'Appel.", Fore.RED, delai=0.025)
                continue
            personnage.pv -= 8
            personnage._rab_appele = True
            personnage._rafraichir_hud()
            import compagnon
            allies.append(compagnon.allie_rab())
            bruitage("tech_appel_ombre_incantation")
            afficher_lent("  Tu offres un peu de ton sang à l'ombre. Une forme noire se dresse à tes côtés.", Fore.MAGENTA, delai=0.03)
            etat["derniere"], etat["suite_attaques"], etat["suite_gardes"] = "technique", 0, 0
            maj_barre_joueur(personnage, inventaire)

        elif choix in ("6", "garde"):
            _suite_g = etat.get("suite_gardes", 0) + 1
            etat["suite_gardes"] = _suite_g
            personnage._garde_tour = True
            personnage.fatigue = min(100, getattr(personnage, "fatigue", 0) + 2)
            bruitage("equip")
            if _suite_g >= 3:
                afficher_lent("  Tu te recroquevilles derrière ta lame : mais à force d'attendre, ta garde faiblit.", Fore.YELLOW, delai=0.025)
            else:
                afficher_lent("  Tu serres ta garde, les pieds ancrés dans le sol.", Fore.CYAN, delai=0.025)

        elif choix in ("4", "utiliser"):
            if duel:
                afficher_lent("  Pas de ça en duel d'honneur : aucun objet, à mains nues !", Fore.RED, delai=0.025)
                continue
            lignes, vus = [], {}
            for o in inventaire.objets:
                if o.get("type") not in ("consommable", "arme", "armure") or (o.get("objet_quete") and o.get("type") == "consommable"):   # les armes de quête (Glaive sacré) restent équipables en combat
                    continue
                cle_o = _cle_objet(inventaire, o)
                if not cle_o or (o["type"] in ("arme", "armure") and o["nom"] in (inventaire.arme_equipee, inventaire.armure_equipee)):
                    continue
                if cle_o in vus:
                    vus[cle_o]["n"] += 1
                else:
                    vus[cle_o] = {"cle": cle_o, "objet": o, "n": 1}
                    lignes.append(vus[cle_o])
            dem = allies[0] if allies and not allies[0].get("generique") else None

            def _note_demba():
                if dem["soins"] >= dem["soins_max"]:
                    return f"(soin {dem['soins']}/{dem['soins_max']} : déjà soigné)", False
                if dem["tombe"]:
                    return f"(soin {dem['soins']}/{dem['soins_max']} · il est à terre : il se relèvera)", True
                if dem["pv"] > dem["pv_max"] * 0.5:
                    return f"(soin {dem['soins']}/{dem['soins_max']} · Demba à {dem['pv'] * 100 // dem['pv_max']} % : il tient)", False
                return f"(soin {dem['soins']}/{dem['soins_max']} · Demba à {dem['pv'] * 100 // dem['pv_max']} %)", True

            afficher_message("", Fore.WHITE)
            afficher_lent("  Que veux-tu utiliser ?", Fore.YELLOW, delai=0.02, mode="liste")
            for i, e in enumerate(lignes, 1):
                o = e["objet"]
                if o["type"] == "consommable":
                    _e = o.get("effet", "soin")
                    if _e == "soin":
                        note = f"(+{o['valeur_effet']} PV)"
                    elif _e == "buff_force":
                        note = f"(+{o['valeur_effet']} dégâts · {o.get('tours', 3)} tours)"
                    elif _e == "buff_garde":
                        note = f"(−{o['valeur_effet']} dégâts reçus · {o.get('tours', 3)} tours)"
                    elif _e == "buff_forge":
                        note = f"({o.get('classe', '')} : +{o['valeur_effet']} dégâts, −{o['valeur_effet']} reçus)"
                    elif _e == "charge_classe":
                        note = f"({o.get('classe', '')} : renforce ta technique)"
                    else:
                        note = f"({o.get('description', '')[:38]})"
                else:
                    note = "(équiper : prend ton tour)"
                qte = f"  x{e['n']}" if e["n"] > 1 else ""
                afficher_lent(f"  {i}. {o['nom']}{qte}   {note}", Fore.GREEN, delai=0.01, mode="zone")
            n_dem = len(lignes) + 1 if dem else None
            if dem:
                note_d, ok_d = _note_demba()
                afficher_lent(f"  {n_dem}. Tendre une potion à Demba   {note_d}", Fore.GREEN if ok_d else Fore.WHITE,
                              delai=0.01, mode="zone")
            afficher_lent("  0. Retour", Fore.YELLOW, delai=0.01, mode="zone")
            saisie = demander_commande().strip().lower()
            objet_trouve = None
            soigne_demba = False
            if saisie in ("", "0", "retour"):
                continue
            choix_o = None
            if saisie.isdigit() and 1 <= int(saisie) <= len(lignes) + (1 if dem else 0):
                choix_o = int(saisie)
            elif dem and "demba" in saisie:
                choix_o = n_dem
            else:
                for i, e in enumerate(lignes, 1):
                    if saisie in e["objet"]["nom"].lower() or saisie in e["cle"].lower():
                        choix_o = i
                        break
            if choix_o is None:
                afficher_lent("  Objet introuvable.", Fore.RED, delai=0.025)
                continue
            if dem and choix_o == n_dem:                              # tendre une potion à Demba
                if dem["soins"] >= dem["soins_max"]:
                    _dire("  " + T.DEMBA["soin_quota"], Fore.YELLOW, delai=0.025)
                    continue
                if not dem["tombe"] and dem["pv"] > dem["pv_max"] * 0.5:
                    _dire("  " + T.DEMBA["soin_refus"], Fore.YELLOW, delai=0.025)
                    continue
                if not inventaire.possede("potion_soin"):
                    afficher_lent("  Tu n'as aucune potion de soin à lui tendre.", Fore.RED, delai=0.025)
                    continue
                inventaire.retirer("potion_soin")
                dem["soins"] += 1
                bruitage("soin")
                _dire("  " + T.DEMBA["soin_ok"], Fore.GREEN, delai=0.03, mode="lecture", cps=40)
                if dem["tombe"]:
                    dem["tombe"] = False
                    dem["pv"] = max(1, int(dem["pv_max"] * REVIVE_DEMBA))
                    _dire("  " + T.DEMBA["relever"], Fore.GREEN, delai=0.03, mode="lecture", cps=40)
                else:
                    dem["pv"] = min(dem["pv_max"], dem["pv"] + SOIN_DEMBA)
                maj_barre_joueur(personnage, inventaire)
                soigne_demba = True
            else:
                objet_trouve = lignes[choix_o - 1]["cle"]
            if objet_trouve and inventaire.catalogue[objet_trouve]["type"] in ("arme", "armure"):
                bruitage("equip")
                inventaire.equiper(objet_trouve)
                afficher_lent(f"  Tu changes d'équipement — {monstre['nom']} en profite !", Fore.YELLOW, delai=0.025)
                maj_barre_joueur(personnage, inventaire)
            elif objet_trouve:
                pv_avant = personnage.pv
                inventaire.utiliser(objet_trouve, personnage)
                if personnage.pv > pv_avant and personnage.classe == "Marabout":
                    _passif(personnage, "baraka")
                if personnage.pv > pv_avant and getattr(personnage, "_poison", 0) > 0:
                    personnage._poison = 0
                    afficher_lent("  Le soin chasse le venin : tu n'es plus empoisonné.", Fore.GREEN, delai=0.025)
                maj_barre_joueur(personnage, inventaire)
            elif soigne_demba:
                pass
            else:
                afficher_lent("  Objet introuvable.", Fore.RED, delai=0.025)

        elif choix in ("5", "fuir"):
            _tent = T.FUITE_TENTATIVE.get(cle_monstre)
            if _tent:                                  # le boss répond à ta tentative
                afficher_message("", Fore.WHITE)
                if _tent[0]:
                    _parole(_tent[0], _tent[1], Fore.RED)
                else:
                    afficher_lent(f"  {_tent[1]}", Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
                afficher_message("", Fore.WHITE)
            if fuite_impossible:
                afficher_lent("  Tu ne peux pas fuir ce combat !", Fore.RED, delai=0.025)
            else:
                proba = min(1.0, PROBA_FUITE.get(diff, 0.65) + personnage.trait("fuite", 0))
                if len(_vivants(ennemis)) > 1 or cle_monstre == "loup_garou":
                    proba *= 0.5                      # à plusieurs, la fuite est deux fois plus dure
                if random.random() <= proba:
                    if not _tent:                      # ennemi ordinaire : il te regarde partir
                        _l = T.FUITE_REUSSIE.get(cle_monstre)
                        afficher_message("", Fore.WHITE)
                        if _l:
                            _parole(_l[0].format(nom=monstre["nom"]), _l[1], Fore.RED, voix=False)
                        elif monstre.get("type") == "animal":
                            afficher_lent(f"  {T.FUITE_REUSSIE_ANIMAL}", Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
                    afficher_lent(f"  {T.FUITE_REUSSIE_TOI}", Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
                    afficher_lent("  Tu fuis le combat !", Fore.YELLOW, delai=0.025)
                    resultat = "fuite"
                else:
                    afficher_lent("  Tu tentes de fuir... mais l'ennemi te bloque !", Fore.RED, delai=0.025)

        if choix in ("1", "attaquer"):                       # mémoire des dernières actions : enchaînements et lassitude
            etat["suite_attaques"] = etat.get("suite_attaques", 0) + 1
            etat["derniere"], etat["suite_gardes"] = "attaque", 0
        elif choix in ("6", "garde"):
            etat["derniere"], etat["suite_attaques"] = "garde", 0
        elif choix in ("2", capacite.lower(), "3", capacite2.lower()):
            etat["derniere"], etat["suite_attaques"], etat["suite_gardes"] = "technique", 0, 0
        elif choix in ("4", "utiliser"):
            etat["derniere"], etat["suite_attaques"], etat["suite_gardes"] = "objet", 0, 0

        # ── Victoire de l'ennemi principal : Duma dee, seconde vague ────────
        if resultat is None and monstre["pv"] <= 0:
            if _survie_boss(monstre, diff):
                pass
            else:
                resultat = "victoire"
        if resultat == "victoire" and _vague_suivante():
            resultat = None
            continue
        _ngor()
        _surveiller()

        if resultat is None:
            _tick_buffs(personnage)
        try:
            import temps
            temps.passer(personnage, "combat_tour")
        except Exception:
            pass

        # ── Alliés puis ennemis ─────────────────────────────────────────────
        if resultat is None and monstre["pv"] > 0:
            _tour_allies()
            _surveiller()
            afficher_message("", Fore.WHITE)
            pause(0.3)
            for m in list(ennemis):
                if m["pv"] > 0 and resultat is None:
                    _agir(m)
            if duel and resultat is None and personnage.est_vivant():
                _pf = personnage.pv / max(1, personnage.pv_max)
                _df = monstre["pv"] / max(1, monstre["pv_max"])
                _lead = "demba" if _df - _pf > 0.15 else ("joueur" if _pf - _df > 0.15 else None)
                if _lead and _lead != etat.get("foule_lead"):
                    etat["foule_lead"], etat["foule_n"] = _lead, 0
                    _foule(_lead)
                elif _lead:
                    etat["foule_n"] = etat.get("foule_n", 0) + 1
                    if etat["foule_n"] == 3:
                        _foule("chant")
                else:
                    etat["foule_lead"] = None
            _ngor()

        # ── Saignement et peur ──────────────────────────────────────────────
        if resultat is None and getattr(personnage, "_saigne", 0) > 0:
            personnage._saigne -= 1
            if personnage.pv > 1:
                personnage.pv -= 1
                afficher_lent("  Tu saignes : −1 PV.", Fore.RED, delai=0.02)
                personnage._rafraichir_hud()
        if getattr(personnage, "_peur", 0) > 0:
            personnage._peur -= 1
            if personnage._peur == 0:
                afficher_lent("  Ta peur retombe.", Fore.YELLOW, delai=0.02)

        # ── Poison ──────────────────────────────────────────────────────────
        if resultat is None and getattr(personnage, "_poison", 0) > 0:
            personnage._poison -= 1
            if personnage.pv > 1:
                personnage.pv -= 1
                personnage._rafraichir_hud()

        # ── Jet de moral (ennemi principal seul) ────────────────────────────
        if monstre["pv"] > 0 and resultat is None and not seconde_vague and len(_vivants(ennemis)) == 1:
            if jet_moral(monstre):
                resultat = "victoire"

    if resultat is None:                      # le boss tombe sous les coups de Demba, ou toi sous le poison
        if monstre["pv"] <= 0:
            resultat = "victoire"
        elif not personnage.est_vivant():
            resultat = "defaite"
    personnage._poison = 0
    personnage._possede = 0
    personnage._esquives = []
    personnage._passifs_actifs = False
    personnage._garde_tour = False
    personnage._garde_bonus = 0
    personnage._peur = 0
    try:
        import compagnon
        compagnon.synchroniser(personnage, allies)
    except Exception:
        pass
    if getattr(personnage, "_saigne", 0) > 0 and personnage.est_vivant():     # la plaie reste ouverte : à soigner
        personnage._saigne = 0
        personnage.blessure = True
        afficher_lent("  Ta blessure continue de saigner. Soigne-la (potion ou auberge) avant qu'elle ne t'affaiblisse.", Fore.RED, delai=0.03)
    for a in allies:
        if a["tombe"]:
            afficher_lent(f"  {a['nom']} se relève, couvert de sang.", Fore.GREEN, delai=0.03)

    # ── Duel d'honneur : jamais mortel ─────────────────────────────────────
    if monstre.get("duel"):
        afficher_message("", Fore.WHITE)
        if resultat == "defaite":
            if not etat.get("ngor_dit"):
                _scene_defaite(monstre, allies)
            if son_defaite:
                bruitage(son_defaite)
            personnage.pv = max(1, personnage.pv_max // 4)
            personnage._rafraichir_hud()
            _foule("fin_demba")
            afficher_lent("  Tu t'écroules, le souffle coupé. Le duel est perdu — mais tu vis.", Fore.YELLOW, delai=0.025)
            try:
                from music import reprendre_musique_zone      # la musique du duel s'arrête, celle du lieu revient
                reprendre_musique_zone()
            except Exception:
                pass
            return "duel_perdu"
        if resultat == "victoire":
            if son_fin:
                bruitage(son_fin)
            pause(0.4)
            bruitage("victoire")
            afficher_lent("⚔  DUEL GAGNÉ !", Fore.GREEN, delai=0.04)
            _foule("fin_joueur")
            personnage.gagner_xp(monstre["xp"])
            afficher_lent(f"  +{monstre['xp']} XP", Fore.YELLOW, delai=0.025)
        try:
            from music import reprendre_musique_zone
            reprendre_musique_zone()
        except Exception:
            pass
        return resultat


    # ── Résultat final ─────────────────────────────────────────────────────
    if getattr(personnage, "_escorte_active", False) and resultat in ("fuite", "defaite"):
        f = getattr(personnage, "_echec_escorte", None)
        if f:
            f()
    afficher_message("", Fore.WHITE)
    if resultat == "victoire":
        arreter_musique()
        if son_fin and not monstre.get("_capitule") and cle_monstre != "sokhna_diaw_boss":
            bruitage(son_fin)                      # (Sokhna : son joué avec ses dernières paroles)
            pause(0.5)
        if monstre["pv"] <= 0:
            _dialogue("mort")                      # dernières paroles, avant la victoire
        if monstre.get("cle") == "loup_garou" and any(e.get("cle") == "loup_appele" and e["pv"] > 0 for e in ennemis):
            afficher_lent("  " + T.LOUP_FUIT, Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
        est_boss = monstre.get("cle") in MUSIQUE_BOSS or monstre.get("type") == "sokhna"
        if monstre.get("type") == "sokhna":
            afficher_lent("────────────────  FIN DU COMBAT  ────────────────", Fore.GREEN, delai=0.02)
        bruitage("victoire")
        afficher_lent("⚔  VICTOIRE !", Fore.GREEN, delai=0.04)
        if est_boss:
            afficher_lent("  " + (T.REACTION_VICTOIRE_SOKHNA if monstre.get("type") == "sokhna" else T.REACTION_VICTOIRE),
                          Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
        _rendre_butin(monstre, personnage, inventaire)
        pause(0.3)
        bruitage("xp")
        xp_total = monstre["xp"] * (1 + vaincus_en_plus)   # chaque ennemi supplémentaire abattu rapporte aussi
        personnage.gagner_xp(xp_total)
        afficher_lent(f"  +{xp_total} XP", Fore.YELLOW, delai=0.025)
        distribuer_butin(monstre, personnage, inventaire)
        for _ in range(vaincus_en_plus):
            distribuer_butin(monstre, personnage, inventaire, entete=False)

    elif resultat == "defaite":
        _scene_defaite(monstre, allies)
        _butin_perdu(monstre)
        code = gerer_defaite(personnage, diff, son_defaite)
        try:
            from music import reprendre_musique_zone
            reprendre_musique_zone()
        except Exception:
            pass
        return code

    elif resultat == "fuite":
        _butin_perdu(monstre)
        arreter_musique()
        bruitage("fuite")
        afficher_lent("  Tu as fui le combat.", Fore.YELLOW, delai=0.025)
    elif resultat == "bandit_fuit":
        arreter_musique()
        afficher_lent("  Il s'est enfui : ton butin est perdu. Tu ne l'auras pas rattrapé.", Fore.RED, delai=0.03)

    try:
        from music import reprendre_musique_zone
        reprendre_musique_zone()
    except Exception:
        pass

    return resultat



def combat(personnage, cle_monstre, inventaire, forcer_fuite_impossible=False, degats_initiaux=0, allies=None, compagnons=None):
    """Enveloppe : le duel d'honneur se bat à mains nues ; le temps passe pendant le combat."""
    global _GENRE_JOUEUR
    _GENRE_JOUEUR = "f" if getattr(personnage, "genre", "") == "Femme" else "h"
    arme_avant = inventaire.arme_equipee if inventaire is not None else None
    duel = cle_monstre == "duel_demba"
    if cle_monstre == "sokhna_diaw_boss":
        import utils
        utils.definir_nom_sokhna_connu(True)       # affronter Sokhna = Acte 3 : son vrai nom est connu (même dans le banc)
    if duel and inventaire is not None:
        inventaire.arme_equipee = None
        afficher_lent("  Un duel d'honneur se bat à mains nues : tu poses ton arme.", Fore.YELLOW, delai=0.03)
    try:
        _m0 = charger_monstre(cle_monstre) or {}
        if cle_monstre in set(MUSIQUE_BOSS) | {"loup_garou"} or _m0.get("type") == "sokhna":
            import sauvegarde
            sauvegarde.sauvegarder_auto(personnage)         # point de reprise avant un boss
    except Exception:
        pass
    _itf = None
    try:
        from ui import get_interface
        _itf = get_interface()
        if _itf is not None and hasattr(_itf, "mode_combat"):
            try:
                from utils import masquer_nom
                _nom = masquer_nom(charger_monstre(cle_monstre).get("nom", ""))      # le nom de Sokhna reste caché jusqu'à l'Acte 3
            except Exception:
                _nom = ""
            _surnoms = {"executeur_guilde": "Exécuteur de la Guilde", "gardien_coffre": "Gardien du gris-gris", "rab_fleuve": "Le Rab du fleuve"}
            if _nom and cle_monstre in _surnoms:
                _nom = f"{_nom} — {_surnoms[cle_monstre]}"           # les boss portent leur surnom dans le titre
            _itf.mode_combat(_nom or "adversaire")      # le titre du lieu devient « COMBAT — … »
    except Exception:
        _itf = None
    try:
        _res = _combat(personnage, cle_monstre, inventaire, forcer_fuite_impossible, degats_initiaux, allies, compagnons)
        try:
            import garde
            garde.apres_combat(personnage, cle_monstre, _res)
        except Exception:
            pass
        return _res
    finally:
        if _itf is not None and hasattr(_itf, "mode_combat"):
            _itf.mode_combat(None)
        if duel:
            _foule_ambiance(False)
        personnage._en_combat = False
        for _k in ("_buff_force", "_buff_garde", "_buff_force_tours", "_buff_garde_tours"):
            setattr(personnage, _k, 0)
        if duel and inventaire is not None:
            inventaire.arme_equipee = arme_avant
