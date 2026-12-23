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
        afficher_lent("  Sokhna hurle. Ses yeux deviennent blancs : elle est ENRAGÉE !", Fore.RED, delai=0.04, mode="lecture", cps=36)
    if monstre.get("enragee"):
        degats += 3
    if monstre["tour_boss"] % 3 == 0:
        afficher_lent("  Sokhna lève les mains : « Que ton sang me réponde ! » — MALÉDICTION DU SANG", Fore.MAGENTA, delai=0.04, mode="lecture", cps=36)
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
    "loup_garou":       _A,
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

def afficher_etat_combat(personnage, monstre):
    afficher_message("", Fore.WHITE, mode="instant")
    larg = max(20, len(personnage.nom), len(monstre["nom"]))
    barre_pv(personnage.nom, personnage.pv, personnage.pv_max, mode="fiche", largeur_nom=larg)
    barre_pv(monstre["nom"], monstre["pv"], monstre["pv_max"], mode="fiche", largeur_nom=larg)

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


def _combat(personnage, cle_monstre, inventaire, forcer_fuite_impossible=False, degats_initiaux=0):
    monstre = charger_monstre(cle_monstre)
    if monstre is None:
        afficher_message("Monstre introuvable.", Fore.RED)
        return "erreur"

    if degats_initiaux:
        monstre["pv"] = max(1, monstre["pv"] - degats_initiaux)

    personnage._bonus_combat = 0
    resultat = None
    utilisations = dict(UTILISATIONS_MAX)
    type_monstre = monstre.get("type", "humain")
    duel = bool(monstre.get("duel"))
    fuite_impossible = monstre.get("fuite_impossible", False) or forcer_fuite_impossible or duel

    son_debut, son_fin, son_defaite = _sons_monstre(cle_monstre, monstre)
    monstre["cle"] = cle_monstre
    _intro_combat(monstre, son_debut, fuite_impossible)

    diff = getattr(personnage, 'difficulte', 'Guerrier')

    # Seconde vague décidée d'avance (Guerrier/Damel) : le combat CONTINUE, sans intro ni coupure de musique.
    seconde_vague = (type_monstre != "sokhna" and not duel
                     and (cle_monstre in SECONDE_VAGUE_OBLIGATOIRE
                          or (diff in ("Guerrier", "Damel") and not fuite_impossible
                              and random.random() < PROBA_DOUBLE.get(diff, 0.0))))
    vaincus_en_plus = 0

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
        if son_debut:
            bruitage(son_debut)              # cri d'arrivée par-dessus la musique, qui continue
        impact(0.4)
        return True

    while personnage.est_vivant() and monstre["pv"] > 0 and resultat is None:
        afficher_etat_combat(personnage, monstre)
        capacite, capacite2 = capacites_du_moment(personnage, inventaire)
        choix = menu_combat(personnage, utilisations, fuite_impossible=fuite_impossible, duel=duel, inventaire=inventaire)

        if choix in ("1", "attaquer"):
            _son_attaque(inventaire)
            degats = calculer_degats_joueur(personnage, inventaire, type_monstre)
            if degats == 0:
                afficher_lent(f"  → {decrire_attaque_joueur(0, monstre['nom'], inefficace=True)}", Fore.RED, delai=0.025, mode="reponse")
                afficher_lent("  ⚠  Il te faut une arme sacrée : 4. Utiliser / équiper un objet (ça prend ton tour).", Fore.RED, delai=0.025)
            else:
                monstre["pv"] = max(0, monstre["pv"] - degats)
                texte = decrire_attaque_joueur(degats, monstre["nom"], arme=_nom_arme(inventaire))
                maj_barre_joueur(personnage, inventaire)
                afficher_lent(f"  → {texte}", Fore.GREEN, delai=0.025, mode="reponse")
                afficher_lent(f"  → Tu infliges {degats} {_pl(degats)}.", Fore.GREEN, delai=0.025, mode="lecture", cps=45)
            impact(0.2)
            if monstre["pv"] == 0:
                resultat = "victoire"

        elif choix in ("2", capacite.lower()):
            bruitage("capacite")
            effet = appliquer_capacite(personnage, monstre, capacite.lower(), inventaire, utilisations)
            if effet == "fuite":
                resultat = "fuite"
            if monstre["pv"] == 0:
                resultat = "victoire"

        elif choix in ("3", capacite2.lower()):
            bruitage("capacite")
            effet = appliquer_capacite(personnage, monstre, capacite2.lower(), inventaire, utilisations)
            if effet == "fuite":
                resultat = "fuite"
            if monstre["pv"] == 0:
                resultat = "victoire"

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
                inventaire.utiliser(objet_trouve, personnage)
                maj_barre_joueur(personnage, inventaire)
            else:
                afficher_lent("  Objet introuvable.", Fore.RED, delai=0.025)

        elif choix in ("5", "fuir"):
            if fuite_impossible:
                afficher_lent("  Tu ne peux pas fuir ce combat !", Fore.RED, delai=0.025)
            else:
                proba = min(1.0, PROBA_FUITE.get(diff, 0.65) + personnage.trait("fuite", 0))
                if random.random() <= proba:
                    afficher_lent("  Vous fuyez le combat !", Fore.YELLOW, delai=0.025)
                    resultat = "fuite"
                else:
                    afficher_lent("  Tu tentes de fuir... mais l'ennemi te bloque !", Fore.RED, delai=0.025)
                    # La fuite échouée = l'ennemi attaque quand même

        if resultat == "victoire" and _vague_suivante():
            resultat = None
            continue

        try:
            import temps
            temps.passer(personnage, "combat_tour")
        except Exception:
            pass

        # ── Tour du monstre ────────────────────────────────────────────────
        if monstre["pv"] > 0 and resultat is None:
            afficher_message("", Fore.WHITE)
            pause(0.3)

            if monstre.get("voleur") and monstre.get("a_vole") and monstre.get("paralyse", 0) <= 0 \
                    and random.random() < CHANCE_FUITE_VOLEUR.get(diff, 0.4):
                bruitage("fuite")
                afficher_lent(f"  {monstre['nom']} détale avec ton butin !", Fore.RED, delai=0.03)
                resultat = "bandit_fuit"
            elif monstre.get("paralyse", 0) > 0:
                monstre["paralyse"] -= 1
                afficher_lent(f"  {monstre['nom']} est paralysé — passe son tour.", Fore.YELLOW, delai=0.025)
            elif monstre.get("voleur") and not monstre.get("a_vole") and _tenter_vol(monstre, personnage, inventaire, diff):
                pause(1.0)
            else:
                degats = calculer_degats_monstre(monstre, personnage)
                if type_monstre == "sokhna":
                    degats = _sokhna_special(monstre, degats, diff)
                if monstre.get("maudit", 0) > 0:
                    monstre["maudit"] -= 1
                    degats = max(1, degats // 2)
                    afficher_lent(f"  {monstre['nom']} est affaibli par la malédiction.", Fore.YELLOW, delai=0.02)

                degats = max(0, degats - reduction_defensive(personnage, inventaire))
                if degats > 0:
                    degats = max(1, degats - personnage.trait("reduction", 0) - (1 if personnage.classe == "Tëgg" else 0))   # Dëgër
                bruitage("degats")
                personnage.prendre_degats(degats)
                texte = decrire_attaque_monstre(degats, monstre["nom"])
                afficher_lent(f"  → {texte}", Fore.RED, delai=0.025, mode="reponse")
                afficher_lent(f"  → Tu reçois {degats} {_pl(degats)}.", Fore.RED, delai=0.025, mode="lecture", cps=45)
                impact(0.2)

                maj_barre_joueur(personnage, inventaire)
                if not personnage.est_vivant():
                    resultat = "defaite"

        # ── Jet de moral ───────────────────────────────────────────────────
        if monstre["pv"] > 0 and resultat is None and not seconde_vague:
            if jet_moral(monstre):
                resultat = "victoire"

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



def combat(personnage, cle_monstre, inventaire, forcer_fuite_impossible=False, degats_initiaux=0):
    """Enveloppe : le duel d'honneur se bat à mains nues ; le temps passe pendant le combat."""
    arme_avant = inventaire.arme_equipee if inventaire is not None else None
    duel = cle_monstre == "duel_demba"
    if duel and inventaire is not None:
        inventaire.arme_equipee = None
        afficher_lent("  Un duel d'honneur se bat à mains nues : tu poses ton arme.", Fore.YELLOW, delai=0.03)
    try:
        return _combat(personnage, cle_monstre, inventaire, forcer_fuite_impossible, degats_initiaux)
    finally:
        if duel and inventaire is not None:
            inventaire.arme_equipee = arme_avant
