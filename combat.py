import json
import random
import time
from colorama import Fore
from music import arreter_musique, jouer_son
from ui import afficher_statut as afficher_lent, afficher_message, barre_pv, demander_commande, pause, impact
from utils import chemin_ressource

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

def calculer_degats_joueur(personnage, inventaire, type_monstre="humain"):
    de_arme = 6
    stat = "FOR"
    sous_type = get_sous_type_arme(inventaire)

    if inventaire is not None and inventaire.arme_equipee is not None:
        for cle, objet in inventaire.catalogue.items():
            if objet["nom"] == inventaire.arme_equipee:
                de_arme = objet["degats_max"]
                stat = objet.get("stat", "FOR")
                break

    degats = random.randint(1, de_arme) + personnage.calculer_modificateur(stat)
    degats += getattr(personnage, "_bonus_combat", 0)          # Weñ
    try:
        import besoins
        if besoins.fatigue_critique(personnage):                # épuisé : gestes ralentis
            degats -= 1
    except Exception:
        pass
    if personnage.classe == "Gaïndé":                          # passive Jàmbaar
        degats += 1
    if personnage.classe == "Ceddo" and personnage.pv <= personnage.pv_max * 0.3:   # passive Ngor
        degats = int(degats * 1.5) + 1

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
        afficher_lent("  Sokhna hurle. Ses yeux deviennent blancs : TÀNG-XOL, elle est ENRAGÉE !", Fore.RED, delai=0.04, mode="lecture", cps=36)
    if monstre.get("enragee"):
        degats += 3
    if monstre["tour_boss"] % 3 == 0:
        afficher_lent("  Sokhna lève les mains : « Que ton sang me réponde ! » — DERET, MALÉDICTION DU SANG", Fore.MAGENTA, delai=0.04, mode="lecture", cps=36)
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
    bouclier = getattr(personnage, "_bouclier", 0)
    if bouclier:
        reduc += bouclier
        personnage._bouclier = 0
    return reduc

def maj_barre_joueur(personnage, inventaire):
    """Met à jour la barre joueur (PV, arme, or) de la fenêtre, si elle existe."""
    try:
        from ui import get_interface
        itf = get_interface()
        if itf is not None and hasattr(itf, "mettre_a_jour_joueur"):
            itf.mettre_a_jour_joueur(personnage, inventaire, None)
    except Exception:
        pass

def bruitage(son):
    try:
        jouer_son(son)
    except Exception:
        pass


# (début de combat, ennemi vaincu, joueur vaincu) — None = silence
_A = ("debut_animal_1", "fin_animal_2", "debut_animal_1")
_HUM = ("debut_humain_epee", "ecroulement_corps", "defaite_humain")
SONS_COMBAT = {
    "lion_foret":       ("debut_animal_3", "fin_lion", "debut_animal_3"),
    "serpent_venimeux": ("debut_animal_4", None, "debut_animal_4"),
    "aigle_falaise":    ("debut_aigle", "fin_aigle", "debut_aigle"),
    "singe_agressif":   ("debut_singe", "ecroulement_corps", "debut_singe"),
    "loup_garou":       ("loup_hurlement", "fin_animal_2", "debut_animal_1"),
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

    match capacite:

        case "dagg":
            degats = int(calculer_degats_joueur(personnage, inventaire, type_monstre) * 1.5)
            monstre["pv"] = max(0, monstre["pv"] - degats)
            afficher_lent("  DAGG ! Tu te jettes sur l'ennemi avec toute ta force !", Fore.YELLOW, delai=0.04)
            pause(0.3)
            _son_attaque(inventaire)
            if degats == 0:
                afficher_lent(f"  → {decrire_attaque_joueur(0, monstre['nom'], inefficace=True)}", Fore.RED, delai=0.025, mode="reponse")
            else:
                afficher_lent(f"  → {decrire_attaque_joueur(degats, monstre['nom'], arme=_nom_arme(inventaire))}", Fore.GREEN, delai=0.025, mode="reponse")
                afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)

        case "rey":
            degats = calculer_degats_joueur(personnage, inventaire, type_monstre) * 2
            monstre["pv"] = max(0, monstre["pv"] - degats)
            afficher_lent("  REY ! Tu fonces, tête baissée !", Fore.YELLOW, delai=0.04)
            pause(0.3)
            _son_attaque(inventaire)
            if degats == 0:
                afficher_lent(f"  → {decrire_attaque_joueur(0, monstre['nom'], inefficace=True)}", Fore.RED, delai=0.025, mode="reponse")
            else:
                afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)

        case "gaañ":
            degats = int(calculer_degats_joueur(personnage, inventaire, type_monstre) * 1.5)
            monstre["pv"] = max(0, monstre["pv"] - degats)
            afficher_lent("  GAAÑ ! Ton poing part comme un bélier.", Fore.YELLOW, delai=0.04)
            pause(0.3)
            _son_attaque(inventaire)
            if degats == 0:
                afficher_lent(f"  → {decrire_attaque_joueur(0, monstre['nom'], inefficace=True)}", Fore.RED, delai=0.025, mode="reponse")
            else:
                afficher_lent(f"  → Le coup écrase {monstre['nom']}, qui chancelle.", Fore.GREEN, delai=0.025, mode="reponse")
                afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)

        case "mbott":
            degats = calculer_degats_joueur(personnage, inventaire, type_monstre) * 2
            monstre["pv"] = max(0, monstre["pv"] - degats)
            afficher_lent("  MBOTT ! Tu saisis ton adversaire et le projettes au sol !", Fore.YELLOW, delai=0.04)
            pause(0.3)
            _son_attaque(inventaire)
            if degats == 0:
                afficher_lent(f"  → {decrire_attaque_joueur(0, monstre['nom'], inefficace=True)}", Fore.RED, delai=0.025, mode="reponse")
            else:
                afficher_lent(f"  → {monstre['nom']} s'écrase lourdement.", Fore.GREEN, delai=0.025, mode="reponse")
                afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)
                if monstre["pv"] > 0 and random.random() < 0.4:
                    monstre["paralyse"] = 1
                    afficher_lent(f"  → {monstre['nom']} reste au sol, étourdi — il passera son prochain tour !", Fore.GREEN, delai=0.025)

        case "tagg":
            soin = random.randint(2, 7)
            bruitage("soin")
            personnage.soigner(soin)
            afficher_lent("  TAGG ! Tu te loues à voix haute : ton cœur se raffermit.", Fore.YELLOW, delai=0.04)
            afficher_lent(f"  → Tu récupères {soin} PV.", Fore.GREEN, delai=0.025)

        case "ñaan":
            personnage._bouclier = getattr(personnage, "_bouclier", 0) + 5
            bruitage("sort")
            afficher_lent("  ÑAAN ! Ta prière t'enveloppe d'un voile de protection.", Fore.YELLOW, delai=0.04)
            afficher_lent("  → Le prochain coup sera amorti de 5 points.", Fore.GREEN, delai=0.025)

        case "garab":
            soin = random.randint(3, 10)
            bruitage("soin")
            personnage.soigner(soin)
            afficher_lent("  GARAB ! Tu appliques une préparation de plantes.", Fore.YELLOW, delai=0.04)
            afficher_lent(f"  → Tu récupères {soin} PV.", Fore.GREEN, delai=0.025)

        case "khirou":
            if type_monstre in ("rab", "esprit", "sokhna"):
                afficher_lent("  KHIROU — Les esprits ne craignent pas un rugissement !", Fore.RED, delai=0.03)
                utilisations[capacite] += 1
                return "ok"
            jet = random.randint(1, 20) + personnage.calculer_modificateur("FOR")
            bruitage("capacite")
            afficher_lent("  KHIROU ! Tu rugis comme le gaynde !", Fore.YELLOW, delai=0.04)
            pause(0.4)
            if jet >= 11:
                monstre["paralyse"] = 1
                afficher_lent(f"  → {monstre['nom']} recule, terrifié — il passe son prochain tour !", Fore.GREEN, delai=0.025)
            else:
                afficher_lent(f"  → {monstre['nom']} tient bon. (jet {jet} / DC 11)", Fore.RED, delai=0.025)

        case "weñ":
            personnage._bonus_combat = getattr(personnage, "_bonus_combat", 0) + 3
            bruitage("equip")
            afficher_lent("  WEÑ ! Tu bats ta lame à chaud, l'acier chante.", Fore.YELLOW, delai=0.04)
            afficher_lent("  → +3 dégâts à toutes tes attaques pour la suite du combat.", Fore.GREEN, delai=0.025)

        case "xas":
            # Xas : la parole du griot agit selon la nature de l'ennemi
            jet = random.randint(1, 20) + personnage.calculer_modificateur("CHR")
            bruitage("capacite")
            afficher_lent("  XAS ! Tu lances un vers cinglant...", Fore.YELLOW, delai=0.04)
            pause(0.5)
            if type_monstre == "sokhna":
                degats = 2
                monstre["pv"] = max(0, monstre["pv"] - degats)
                afficher_lent(f"  → Sokhna encaisse à peine : {degats} {_pl(degats)}. Elle a entendu pire.", Fore.GREEN, delai=0.025)
            elif type_monstre in ("rab", "esprit"):
                degats = 3
                monstre["pv"] = max(0, monstre["pv"] - degats)
                afficher_lent(f"  → Ta parole le lie : {monstre['nom']} subit {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025)
            elif type_monstre == "animal":
                if random.random() < 0.25:
                    monstre["paralyse"] = 1
                    afficher_lent(f"  → Ton cri l'effraie : {monstre['nom']} passe son prochain tour !", Fore.GREEN, delai=0.025)
                else:
                    afficher_lent(f"  → {monstre['nom']} ne comprend pas tes vers.", Fore.RED, delai=0.025)
            else:
                degats = random.randint(1, 4)
                monstre["pv"] = max(0, monstre["pv"] - degats)
                afficher_lent(f"  → L'insulte fait mouche : {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025)
                if jet >= 10:
                    monstre["paralyse"] = 1
                    afficher_lent(f"  → {monstre['nom']} est humilié — il passe son prochain tour !", Fore.GREEN, delai=0.025)
                else:
                    afficher_lent(f"  → {monstre['nom']} serre les dents. (jet {jet} / DC 10)", Fore.RED, delai=0.025)

        case "safara":
            if type_monstre in ("rab", "esprit", "sokhna"):
                # Contre Sokhna, Safara est encore plus puissant
                mult = 2 if type_monstre == "sokhna" else 1
                degats = random.randint(2, 12) * mult
                monstre["pv"] = max(0, monstre["pv"] - degats)
                bruitage("sort")
                afficher_lent("  SAFARA ! L'eau bénite consume le Rab !", Fore.YELLOW, delai=0.04)
                pause(0.3)
                afficher_lent(f"  → Tu infliges {degats} {_pl(degats)} sacrés.", Fore.GREEN, delai=0.025)
            else:
                soin = random.randint(1, 8)
                bruitage("soin")
                personnage.soigner(soin)
                afficher_lent("  SAFARA ! Une prière te restaure.", Fore.YELLOW, delai=0.04)
                pause(0.3)
                afficher_lent(f"  → Tu récupères {soin} PV.", Fore.GREEN, delai=0.025)

        case "setlou":
            monstre["maudit"] = 3
            bruitage("sort")
            afficher_lent("  SETLOU ! Tu purges la force de ton ennemi !", Fore.YELLOW, delai=0.04)
            pause(0.3)
            afficher_lent(f"  → {monstre['nom']} est affaibli pour 3 tours — dégâts réduits de moitié.", Fore.GREEN, delai=0.025)

        case "simb":
            degats = (random.randint(1, 10) + personnage.calculer_modificateur("DEX")) * 2
            monstre["pv"] = max(0, monstre["pv"] - degats)
            afficher_lent("  SIMB ! Tu bondis sur lui, à l'improviste !", Fore.YELLOW, delai=0.04)
            pause(0.3)
            bruitage("attaque")
            afficher_lent(f"  → Tu touches {monstre['nom']} en plein mouvement.", Fore.GREEN, delai=0.025)
            afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)

        case "door":
            degats = random.randint(2, 20)
            afficher_lent("  DOOR ! Tu lèves ton marteau de forge...", Fore.YELLOW, delai=0.04)
            pause(0.5)
            afficher_lent(f"  → {monstre['nom']} attaque en premier !", Fore.RED, delai=0.025)
            degats_ennemi = calculer_degats_monstre(monstre, personnage)
            personnage.prendre_degats(degats_ennemi)
            bruitage("degats")
            afficher_lent(f"  → {monstre['nom']} t'inflige {degats_ennemi} {_pl(degats_ennemi)}.", Fore.RED, delai=0.025)
            pause(0.5)
            monstre["pv"] = max(0, monstre["pv"] - degats)
            bruitage("attaque")
            afficher_lent(f"  → Mais ta frappe de forge écrase {monstre['nom']} : {degats} {_pl(degats)} !", Fore.GREEN, delai=0.025)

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
        afficher_lent("  Que faites-vous ?", Fore.YELLOW, delai=0.04, mode="liste")
        afficher_lent("  1. Attaquer", Fore.GREEN, delai=0.03, mode="zone")
        afficher_lent(f"  2. {capacite}{suffix}", couleur_cap, delai=0.03, mode="zone")
        afficher_lent(f"  3. {capacite2}{suffix2}", couleur_cap2, delai=0.03, mode="zone")
        if duel:
            afficher_lent("  4. Utiliser objet [INTERDIT EN DUEL]", Fore.RED, delai=0.03, mode="zone")
        else:
            afficher_lent("  4. Utiliser / équiper un objet", Fore.GREEN, delai=0.03, mode="zone")
        if fuite_impossible or duel:
            afficher_lent("  5. Fuir [IMPOSSIBLE]", Fore.RED, delai=0.03, mode="zone")
        else:
            afficher_lent("  5. Fuir", Fore.GREEN, delai=0.03, mode="zone")
        choix = demander_commande()
        if isinstance(choix, str) and choix.strip().isdigit():
            choix = str(int(choix.strip()))
        if choix in ("1", "attaquer", "2", capacite.lower(), "3", capacite2.lower(), "4", "utiliser", "5", "fuir"):
            return choix
        afficher_lent("Commande inconnue.", Fore.RED, delai=0.02)

def jet_moral(monstre):
    if monstre.get("type") == "sokhna" or (monstre.get("cle") in (set(MUSIQUE_BOSS) | {"loup_garou"}) and monstre.get("cle") != "duel_demba"):
        return False                      # les boss se battent jusqu'au bout (seul Demba, en duel, s'incline)
    if monstre["pv"] <= monstre["pv_max"] * 0.25:
        if random.randint(1, 20) < 8:
            afficher_lent(f"\n  {monstre['nom']} capitule !", Fore.YELLOW, delai=0.025)
            return True
    return False

def distribuer_butin(monstre, personnage, inventaire):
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
        afficher_lent("  Vous vous évanouissez...", Fore.RED, delai=0.025)
        afficher_lent("  Chargement de la dernière sauvegarde.", Fore.YELLOW, delai=0.025)
        pause(1)
        return "sauvegarde"
    else:  # Damel
        afficher_lent("  Vous tombez. Le Cayor n'aura pas son héros.", Fore.RED, delai=0.025)
        afficher_lent("  DAMEL — Mort permanente. Fin de partie.", Fore.RED, delai=0.04)
        pause(2)
        return "mort_permanente"

TYPES_AFFICHES = {"humain": "humain", "animal": "animal", "rab": "Rab — esprit ancestral",
                  "esprit": "esprit des hautes terres", "sokhna": "Sokhna"}


# Musique des combats de boss (les autres ennemis : « combat »)
MUSIQUE_BOSS = {"sokhna_diaw_boss": "boss", "rab_fleuve": "rab_fleuve", "executeur_guilde": "executeur",
                "gardien_coffre": "gardien", "duel_demba": "demba", "loup_garou": "loup_garou"}


def _intro_combat(monstre, son_debut, fuite_impossible=False):
    """Début de combat posé : bruit d'ouverture, « quelque chose se dresse devant vous », puis le nom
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
    afficher_lent(f"  {sujet} se dresse devant vous !", Fore.RED, delai=0.04, mode="lecture", cps=36)
    attendre(1.0)
    ui.afficher_separateur()
    attendre(0.5)                       # courte respiration avant le nom
    afficher_lent(f"      {monstre['nom'].upper()}", Fore.RED, delai=0.07, cps=22)
    attendre(0.5)
    afficher_lent(f"      {TYPES_AFFICHES.get(monstre.get('type'), monstre.get('type', '')).capitalize()} · {monstre['pv_max']} PV",
                  Fore.YELLOW, delai=0.03, cps=45)
    ui.afficher_separateur()
    if fuite_impossible:
        afficher_lent("  ⚠  La fuite est impossible ici !", Fore.RED, delai=0.025, cps=45)
    attendre(1.2)


# ══════════════════════════════════════════════════════════════════════════════
#  TECHNIQUES ET PASSIFS DES BOSS · COMBAT À PLUSIEURS · ALLIÉS
# ══════════════════════════════════════════════════════════════════════════════
CADENCE_SPECIALE = 4                   # une technique tous les 4 tours, annoncée un tour avant
SPECIAUX = {"executeur_guilde", "duel_demba", "gardien_coffre", "rab_fleuve", "loup_garou"}
ANNONCES = {
    "executeur_guilde": "  L'Exécuteur baisse sa lame, cherche ton flanc… il prépare DOGAL.",
    "duel_demba":       "  Demba se met en garde, l'œil fixé sur tes épaules… il prépare FEYU.",
    "gardien_coffre":   "  Le Gardien serre son gris-gris contre lui… il prépare AAR.",
    "rab_fleuve":       "  L'eau se tait autour du Rab… il prépare NDËPP.",
    "loup_garou":       "  Le Loup-Garou lève le museau vers la lune… il prépare WOOTE.",
}
CADENCES = {"gardien_coffre": (3, 2)}    # (période, tour de départ) : Aar dès son 2e tour, puis tous les 3 tours
BOUCLIER_AAR = 10
BOUCLIER_MAX = 30                         # cumulable, jusqu'à 30


def _alerte(texte):
    """Préparation d'une technique spéciale : impossible à manquer."""
    afficher_message("", Fore.WHITE)
    bruitage("alerte")
    afficher_lent("  ⚠ ⚠ ⚠   A T T E N T I O N   ⚠ ⚠ ⚠", Fore.RED, delai=0.03)
    afficher_lent("  ⚠  " + texte.strip(), Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
    afficher_lent("  ⚠  Prépare-toi : le prochain tour sera dangereux !", Fore.RED, delai=0.02)
    impact(0.25)


SURVIE_DUMA_DEE = {"Initié": 0.20, "Guerrier": 0.35, "Damel": 0.50}
TECHNIQUES_DEMBA = ("Jàpp", "Du la laal", "Feyu", "Bokk")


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
    afficher_lent(f"  Quelle cible ?   {liste}", Fore.YELLOW, delai=0.02)
    rep = demander_commande()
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


def _appliquer_brut(cible, brut, ennemis):
    """Applique des dégâts BRUTS (non plafonnés par les PV restants) : le bouclier Aar les absorbe d'abord,
    puis Rab bu Ñuul amortit de moitié ce qui reste pour Sokhna. Retourne les PV réellement perdus."""
    if brut <= 0:
        return 0
    perte = brut
    detail = False
    if cible.get("bouclier", 0) > 0:
        absorbe = min(cible["bouclier"], perte)
        cible["bouclier"] -= absorbe
        perte -= absorbe
        detail = True
        afficher_lent(f"  → Le bouclier de {cible['nom']} absorbe {absorbe} {_pl(absorbe)}.", Fore.YELLOW, delai=0.02)
        if cible["bouclier"] == 0:
            afficher_lent("  → AAR se brise !", Fore.YELLOW, delai=0.02)
    if perte > 0 and _protegee(cible, ennemis):
        perte = max(1, (perte + 1) // 2)
        detail = True
        afficher_lent("  → Sokhna est protégée par Rab bu Ñuul : le coup est amorti de moitié.", Fore.MAGENTA, delai=0.02)
    cible["pv"] = max(0, cible["pv"] - perte)
    if detail:
        afficher_lent(f"  → Au final, {cible['nom']} perd {perte} PV." if perte else f"  → {cible['nom']} ne perd aucun PV.",
                      Fore.GREEN, delai=0.02)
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
        afficher_lent("  Le Loup-Garou s'écroule… puis se redresse en grondant : « DUMA DEE ! » (je ne mourrai pas)",
                      Fore.RED, delai=0.04, mode="lecture", cps=36)
        return True
    return False


def _nouvel_allie_demba():
    return {"nom": "Demba Watt", "pv": 90, "pv_max": 90, "degats": 4, "protege": False, "feyu": False,
            "bokk_fait": False, "tombe": False, "tour": 0}


def afficher_etat_combat(personnage, monstre, ennemis=None, allies=None):
    ennemis = ennemis or [monstre]
    allies = allies or []
    multi = len(ennemis) > 1 or bool(allies)
    afficher_message("", Fore.WHITE, mode="instant")
    larg = max(20, len(personnage.nom), *(len(e["nom"]) for e in ennemis), *(len(a["nom"]) for a in allies))
    barre_pv(personnage.nom, personnage.pv, personnage.pv_max, mode="fiche", largeur_nom=larg)
    if getattr(personnage, "_poison", 0) > 0:
        afficher_message(f"  ☠ Empoisonné ({personnage._poison} tour(s)) : −1 PV par tour", Fore.MAGENTA, mode="instant")
    for a in allies:
        barre_pv(a["nom"], max(0, a["pv"]), a["pv_max"], mode="fiche", largeur_nom=larg)
        if a["tombe"]:
            afficher_message(f"  ↳ {a['nom']} est à terre.", Fore.YELLOW, mode="instant")
    for e in ennemis:
        if e["pv"] > 0 or e is ennemis[0]:
            barre_pv(e["nom"], max(0, e["pv"]), e["pv_max"], mode="fiche", largeur_nom=larg)
    if getattr(ennemis[0], "get", None) and ennemis[0].get("bouclier", 0) > 0:
        afficher_message(f"  ◈ {ennemis[0]['nom']} : bouclier AAR ({ennemis[0]['bouclier']})", Fore.YELLOW, mode="instant")



def _combat(personnage, cle_monstre, inventaire, forcer_fuite_impossible=False, degats_initiaux=0, allies=None, compagnons=None):
    monstre = charger_monstre(cle_monstre)
    if monstre is None:
        afficher_message("Monstre introuvable.", Fore.RED)
        return "erreur"

    if degats_initiaux:
        monstre["pv"] = max(1, monstre["pv"] - degats_initiaux)

    personnage._bonus_combat = 0
    personnage._poison = 0
    personnage._possede = 0
    resultat = None
    utilisations = dict(UTILISATIONS_MAX)
    type_monstre = monstre.get("type", "humain")
    duel = bool(monstre.get("duel"))
    fuite_impossible = monstre.get("fuite_impossible", False) or forcer_fuite_impossible or duel

    son_debut, son_fin, son_defaite = _sons_monstre(cle_monstre, monstre)
    monstre["cle"] = cle_monstre
    ennemis = [monstre]                         # l'ennemi principal en premier ; ses compagnons ensuite
    allies = [_nouvel_allie_demba() if a == "demba" else a for a in (allies or [])]
    for k in (compagnons or []):                  # ennemis supplémentaires dès le début du combat
        neuf = charger_monstre(k)
        if neuf:
            neuf["cle"] = k + "_2"
            neuf["nom"] = neuf["nom"] + " (2)"
            ennemis.append(neuf)
    _intro_combat(monstre, son_debut, fuite_impossible)
    if allies:
        afficher_lent("  Demba Watt se tient à ton côté, les poings serrés.", Fore.GREEN, delai=0.03, mode="lecture", cps=40)

    diff = getattr(personnage, 'difficulte', 'Guerrier')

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
            monstre["pv_max"] = monstre["pv_max"] * 2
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
        degats = max(0, degats - reduction_defensive(personnage, inventaire))
        if degats > 0:
            degats = max(1, degats - personnage.trait("reduction", 0) - (1 if personnage.classe == "Tëgg" else 0))   # Dëgër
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
            r = _frappe_directe(m, int(allie["degats"] * 1.5) + 1, ennemis)
            bruitage("attaque")
            afficher_lent(f"  → FEYU ! {allie['nom']} esquive et riposte : {r} {_pl(r)} à {m['nom']}.", Fore.GREEN, delai=0.025)
        if allie["pv"] <= 0:
            allie["tombe"] = True
            afficher_lent(f"  {allie['nom']} s'effondre, hors de combat — mais il vit.", Fore.YELLOW, delai=0.03, mode="lecture", cps=40)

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
            afficher_lent(f"  {m['nom']} est paralysé — passe son tour.", Fore.YELLOW, delai=0.025)
            return
        if m.get("voleur") and not m.get("a_vole") and _tenter_vol(m, personnage, inventaire, diff):
            pause(1.0)
            return

        m["tours_agis"] = m.get("tours_agis", 0) + 1
        t = m["tours_agis"]

        # Sokhna invoque Rab bu Ñuul à son deuxième tour (une seule fois)
        if cle == "sokhna_diaw_boss" and t == 2 and not m.get("rab_appele"):
            m["rab_appele"] = True
            neuf = charger_monstre("rab_bu_nuul")
            if neuf:
                neuf["cle"] = "rab_bu_nuul"
                ennemis.append(neuf)
                bruitage(_son_ouverture({"cle": "rab_mauvais", "type": "rab"}))
                afficher_lent("  Sokhna Diaw : « Rab bu Ñuul… viens. »", Fore.RED, delai=0.04, mode="lecture", cps=36)
                afficher_lent("  Une ombre noire se détache de la roche. Sokhna est protégée par Rab bu Ñuul.", Fore.MAGENTA,
                              delai=0.04, mode="lecture", cps=36)
            return

        # Annonce un tour avant la technique
        special = False
        cad, decalage = CADENCES.get(cle, (CADENCE_SPECIALE, 0))
        if cle in SPECIAUX:
            if t % cad == (decalage - 1) % cad:
                _alerte(ANNONCES[cle])
            elif t % cad == decalage:
                special = True
        if cle == "rab_bu_nuul" and t % 4 == 3:
            _alerte("Rab bu Ñuul gonfle ses ombres… il prépare NDËPP.")
        if cle == "sokhna_diaw_boss" and (m.get("tour_boss", 0) + 1) % 3 == 2:
            _alerte("Sokhna Diaw lève lentement les mains, le sang pulse dans ses veines… elle prépare DERET (dégâts doublés).")
        if cle == "rab_bu_nuul" and t % 4 == 0:                      # Ndëpp du petit Rab
            personnage._possede = 1
            bruitage("debut_rab")
            afficher_lent("  Rab bu Ñuul souffle sur toi — NDËPP ! Tes membres se figent.", Fore.MAGENTA, delai=0.04)
            return

        degats = calculer_degats_monstre(m, personnage)
        if m.get("type") == "sokhna":
            degats = _sokhna_special(m, degats, diff)
        if m.get("maudit", 0) > 0:
            m["maudit"] -= 1
            degats = max(1, degats // 2)
            afficher_lent(f"  {m['nom']} est affaibli par la malédiction.", Fore.YELLOW, delai=0.02)

        if special:
            bruitage(_son_ouverture(m))                              # son d'ouverture rejoué
            if cle == "executeur_guilde":
                if personnage.pv < personnage.pv_max * 0.5:
                    afficher_lent("  DOGAL ! L'Exécuteur plonge sur toi pour le coup de grâce !", Fore.RED, delai=0.04)
                    degats *= 2
                else:
                    afficher_lent("  DOGAL ! L'Exécuteur cherche le coup de grâce — mais tu tiens encore debout.", Fore.YELLOW, delai=0.04)
            elif cle == "duel_demba":
                m["feyu"] = True
                afficher_lent("  FEYU ! Demba se fait léger comme l'air : son prochain coup ne t'atteindra pas.", Fore.YELLOW, delai=0.04)
                return
            elif cle == "gardien_coffre":
                m["bouclier"] = min(BOUCLIER_MAX, m.get("bouclier", 0) + BOUCLIER_AAR)
                afficher_lent(f"  AAR ! Le gris-gris du Gardien s'illumine : le bouclier s'épaissit (total {m['bouclier']}).", Fore.YELLOW, delai=0.04)
            elif cle == "rab_fleuve":
                personnage._possede = 1
                afficher_lent("  NDËPP ! Le Rab du Fleuve s'engouffre en toi : tu ne contrôles plus tes membres.", Fore.MAGENTA, delai=0.04)
                return
            elif cle == "loup_garou":
                if not any(e.get("cle") == "loup_appele" and e["pv"] > 0 for e in ennemis):
                    neuf = charger_monstre("loup_appele")
                    if neuf:
                        neuf["cle"] = "loup_appele"
                        ennemis.append(neuf)
                        afficher_lent("  WOOTE ! Le Loup-Garou hurle : un loup surgit du taillis à son appel.", Fore.RED, delai=0.04)
                        return

        # Qui est visé ? Un allié debout attire 35 % des coups ; Du la laal le fait s'interposer.
        allie_debout = [a for a in allies if not a["tombe"]]
        cible_allie = None
        if allie_debout:
            for a in allie_debout:
                if a.get("protege"):
                    a["protege"] = False
                    cible_allie = a
                    bruitage("cri_demba")
                    afficher_lent(f"  DU LA LAAL ! {a['nom']} se jette devant toi et encaisse le coup !", Fore.GREEN, delai=0.04)
                    break
            if cible_allie is None and random.random() >= 0.65:
                cible_allie = random.choice(allie_debout)
        if cible_allie is not None:
            _frapper_allie(m, cible_allie, degats)
            return

        degats_recus = _infliger_au_joueur(m, degats)
        if cle == "executeur_guilde" and degats_recus > 0 and random.random() < 0.25 and personnage._poison < 3:
            personnage._poison = 3                                   # Poson : lame empoisonnée
            afficher_lent("  POSON ! La lame était enduite de venin : tu es empoisonné.", Fore.MAGENTA, delai=0.03)
        if not personnage.est_vivant():
            resultat = "defaite"

    def _tour_allies():
        for a in allies:
            if a["tombe"] or not _vivants(ennemis):
                continue
            a["tour"] += 1
            cible = _vivants(ennemis)[0]
            rab = [e for e in _vivants(ennemis) if e.get("cle") == "rab_bu_nuul"]
            if a["tour"] <= 4:
                tech = TECHNIQUES_DEMBA[a["tour"] - 1]
            else:
                tech = random.choice(TECHNIQUES_DEMBA[:3] if a["bokk_fait"] else TECHNIQUES_DEMBA)
            if tech == "Bokk" and a["bokk_fait"]:
                tech = "Jàpp"
            if tech == "Jàpp":
                c = rab[0] if rab else cible
                bruitage("coup_poing")
                c["paralyse"] = max(c.get("paralyse", 0), 1)
                afficher_lent(f"  JÀPP ! Demba saisit {c['nom']} à bras-le-corps : il est immobilisé un tour.", Fore.GREEN, delai=0.03)
            elif tech == "Du la laal":
                bruitage("cri_demba")
                a["protege"] = True
                afficher_lent("  DU LA LAAL ! Demba rugit et se place devant toi : « Il ne te touchera pas ! »", Fore.GREEN, delai=0.03)
            elif tech == "Feyu":
                bruitage("attaque")
                a["feyu"] = True
                afficher_lent("  FEYU ! Demba se met en garde, prêt à esquiver et riposter.", Fore.GREEN, delai=0.03)
            elif tech == "Bokk":
                a["bokk_fait"] = True
                bruitage("capacite")
                extra = max(4, etat["dernier_degats"])
                r = _frappe_directe(cible, extra, ennemis)
                afficher_lent(f"  BOKK ! Demba et toi frappez ensemble : +{r} {_pl(r)} à {cible['nom']}.", Fore.GREEN, delai=0.03)

    def _ngor():
        """Duel d'honneur : il s'arrête quand l'un des deux passe sous 15 % de PV."""
        nonlocal resultat
        if not duel or resultat is not None:
            return
        if monstre["pv"] <= monstre["pv_max"] * 0.15:
            afficher_lent("  Demba lève la main : « Ngor. Assez — tu m'as vaincu. »", Fore.YELLOW, delai=0.04)
            resultat = "victoire"
        elif personnage.pv <= personnage.pv_max * 0.15:
            afficher_lent("  Demba baisse son poing : « Je ne frappe pas un homme à terre. »", Fore.YELLOW, delai=0.04)
            resultat = "defaite"

    while personnage.est_vivant() and monstre["pv"] > 0 and resultat is None:
        etat["tour"] += 1
        afficher_etat_combat(personnage, monstre, ennemis, allies)
        capacite, capacite2 = capacites_du_moment(personnage, inventaire)
        saute = getattr(personnage, "_possede", 0) > 0
        if saute:
            personnage._possede = 0
            afficher_lent("  Possédé, tu restes figé : tu perds ton tour.", Fore.MAGENTA, delai=0.03)
            choix = None
        else:
            choix = menu_combat(personnage, utilisations, fuite_impossible=fuite_impossible, duel=duel, inventaire=inventaire)

        cible = monstre
        if choix in ("1", "attaquer", "2", capacite.lower(), "3", capacite2.lower()):
            cible = _choisir_cible(ennemis)

        if choix in ("1", "attaquer"):
            _son_attaque(inventaire)
            degats = calculer_degats_joueur(personnage, inventaire, cible.get("type", "humain"))
            if degats == 0:
                afficher_lent(f"  → {decrire_attaque_joueur(0, cible['nom'], inefficace=True)}", Fore.RED, delai=0.025, mode="reponse")
                afficher_lent("  ⚠  Il te faut une arme sacrée : 4. Utiliser / équiper un objet (ça prend ton tour).", Fore.RED, delai=0.025)
            elif cible.get("feyu"):
                cible["feyu"] = False
                afficher_lent(f"  → {cible['nom']} esquive d'un pas : ton coup frappe le vide !", Fore.YELLOW, delai=0.025, mode="reponse")
                r = int(calculer_degats_monstre(cible, personnage) * 1.5) + 1
                _infliger_au_joueur(cible, r, f"FEYU ! {cible['nom']} riposte aussitôt.")
                if not personnage.est_vivant():
                    resultat = "defaite"
            elif cible.get("cle") == "rab_fleuve" and random.random() < 0.20:
                afficher_lent("  → NDOX ! Le Rab se dissout dans l'eau : ton coup passe à travers.", Fore.YELLOW, delai=0.025, mode="reponse")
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
            if cible.get("cle") == "gardien_coffre" and not cible.get("safara_fait") and utilisations.get(nom_cap, 0) > 0:
                cible["safara_fait"] = True
                utilisations[nom_cap] -= 1
                afficher_lent(f"  SAFARA ! Le gris-gris du Gardien repousse {nom_cap.upper()} : la première capacité est sans effet.",
                              Fore.YELLOW, delai=0.03)
            else:
                base = cible["pv"]
                cible["pv"] = base + 1000            # les dégâts bruts ne sont pas plafonnés par les PV restants
                effet = appliquer_capacite(personnage, cible, nom_cap, inventaire, utilisations)
                brut = (base + 1000) - cible["pv"]
                cible["pv"] = base
                if brut > 0:
                    etat["dernier_degats"] = _appliquer_brut(cible, brut, ennemis)
                if effet == "fuite":
                    resultat = "fuite"

        elif choix in ("4", "utiliser"):
            if duel:
                afficher_lent("  Pas de ça en duel d'honneur : aucun objet, à mains nues !", Fore.RED, delai=0.025)
                continue
            afficher_lent("  Quel objet ? (nom ou partie du nom — une arme ou une armure s'équipe, et prend ton tour)", Fore.YELLOW, delai=0.025)
            inventaire.afficher(personnage.nom, personnage.or_pieces)
            saisie = demander_commande("Objet > ").lower()
            for prefixe in ("équiper ", "equiper ", "équipe ", "equipe "):
                if saisie.startswith(prefixe):
                    saisie = saisie[len(prefixe):]
                    break
            objet_trouve = None
            for cle, objet in inventaire.catalogue.items():
                if saisie and (saisie in objet["nom"].lower() or saisie in cle.lower()):
                    if inventaire.possede(cle):
                        objet_trouve = cle
                        break
            if objet_trouve and inventaire.catalogue[objet_trouve]["type"] in ("arme", "armure"):
                bruitage("equip")
                inventaire.equiper(objet_trouve)
                afficher_lent(f"  Tu changes d'équipement — {monstre['nom']} en profite !", Fore.YELLOW, delai=0.025)
                maj_barre_joueur(personnage, inventaire)
            elif objet_trouve:
                pv_avant = personnage.pv
                inventaire.utiliser(objet_trouve, personnage)
                if personnage.pv > pv_avant and getattr(personnage, "_poison", 0) > 0:
                    personnage._poison = 0
                    afficher_lent("  Le soin chasse le venin : tu n'es plus empoisonné.", Fore.GREEN, delai=0.025)
                maj_barre_joueur(personnage, inventaire)
            else:
                afficher_lent("  Objet introuvable.", Fore.RED, delai=0.025)

        elif choix in ("5", "fuir"):
            if fuite_impossible:
                afficher_lent("  Tu ne peux pas fuir ce combat !", Fore.RED, delai=0.025)
            else:
                proba = min(1.0, PROBA_FUITE.get(diff, 0.65) + personnage.trait("fuite", 0))
                if len(_vivants(ennemis)) > 1 or cle_monstre == "loup_garou":
                    proba *= 0.5                      # à plusieurs, la fuite est deux fois plus dure
                if random.random() <= proba:
                    afficher_lent("  Vous fuyez le combat !", Fore.YELLOW, delai=0.025)
                    resultat = "fuite"
                else:
                    afficher_lent("  Tu tentes de fuir... mais l'ennemi te bloque !", Fore.RED, delai=0.025)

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

        try:
            import temps
            temps.passer(personnage, "combat_tour")
        except Exception:
            pass

        # ── Alliés puis ennemis ─────────────────────────────────────────────
        if resultat is None and monstre["pv"] > 0:
            _tour_allies()
            afficher_message("", Fore.WHITE)
            pause(0.3)
            for m in list(ennemis):
                if m["pv"] > 0 and resultat is None:
                    _agir(m)
            _ngor()

        # ── Poison ──────────────────────────────────────────────────────────
        if resultat is None and getattr(personnage, "_poison", 0) > 0:
            personnage._poison -= 1
            if personnage.pv > 1:
                personnage.pv -= 1
                personnage._rafraichir_hud()
                afficher_lent("  ☠ Le venin te ronge : −1 PV.", Fore.MAGENTA, delai=0.02)

        # ── Jet de moral (ennemi principal seul) ────────────────────────────
        if monstre["pv"] > 0 and resultat is None and not seconde_vague and len(_vivants(ennemis)) == 1:
            if jet_moral(monstre):
                resultat = "victoire"

    personnage._poison = 0
    personnage._possede = 0
    for a in allies:
        if a["tombe"]:
            afficher_lent(f"  {a['nom']} se relève, couvert de sang.", Fore.GREEN, delai=0.03)

    # ── Duel d'honneur : jamais mortel ─────────────────────────────────────
    if monstre.get("duel"):
        afficher_message("", Fore.WHITE)
        if resultat == "defaite":
            if son_defaite:
                bruitage(son_defaite)
            personnage.pv = max(1, personnage.pv_max // 4)
            personnage._rafraichir_hud()
            afficher_lent("  Tu t'écroules, le souffle coupé. Le duel est perdu — mais tu vis.", Fore.YELLOW, delai=0.025)
            return "duel_perdu"
        if resultat == "victoire":
            if son_fin:
                bruitage(son_fin)
            pause(0.4)
            bruitage("victoire")
            afficher_lent("⚔  DUEL GAGNÉ !", Fore.GREEN, delai=0.04)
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
        if son_fin:
            bruitage(son_fin)
            pause(0.5)
        bruitage("victoire")
        afficher_lent("⚔  VICTOIRE !", Fore.GREEN, delai=0.04)
        _rendre_butin(monstre, personnage, inventaire)
        pause(0.3)
        bruitage("xp")
        personnage.gagner_xp(monstre["xp"])
        afficher_lent(f"  +{monstre['xp']} XP", Fore.YELLOW, delai=0.025)
        distribuer_butin(monstre, personnage, inventaire)

        for _ in range(vaincus_en_plus):          # chaque ennemi supplémentaire abattu rapporte aussi
            personnage.gagner_xp(monstre["xp"])
            afficher_lent(f"  +{monstre['xp']} XP", Fore.YELLOW, delai=0.025)
            distribuer_butin(monstre, personnage, inventaire)

    elif resultat == "defaite":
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
        afficher_lent("  Vous avez fui le combat.", Fore.YELLOW, delai=0.025)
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
    arme_avant = inventaire.arme_equipee if inventaire is not None else None
    duel = cle_monstre == "duel_demba"
    if duel and inventaire is not None:
        inventaire.arme_equipee = None
        afficher_lent("  Un duel d'honneur se bat à mains nues : tu poses ton arme.", Fore.YELLOW, delai=0.03)
    try:
        return _combat(personnage, cle_monstre, inventaire, forcer_fuite_impossible, degats_initiaux, allies, compagnons)
    finally:
        if duel and inventaire is not None:
            inventaire.arme_equipee = arme_avant
