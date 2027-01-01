import json
import os
import sys

from colorama import Fore

from inventaire import Inventaire
from journal import Journal
from monde import Monde
from personnage import Personnage
from pnj import GestionnairePNJ
from quetes import GestionnaireQuetes
from ui import afficher_fiche as afficher_lent, afficher_message
from utils import chemin_ressource


SLOT = 1                      # emplacement courant : 1, 2, 3 ; 0 = sauvegarde automatique (avant un boss)
_NOMS = {0: "sauvegarde_auto.json", 1: "sauvegarde.json", 2: "sauvegarde_2.json", 3: "sauvegarde_3.json"}


def definir_slot(n):
    global SLOT
    SLOT = n if n in _NOMS else 1


def _chemin_sauvegarde(slot=None):
    """
    Chemin du fichier sauvegarde (un par emplacement).
    Dans l'exe, on écrit à côté de l'exe (pas dans _MEIPASS qui est temporaire).
    En développement, dans le dossier du projet.
    """
    nom = _NOMS.get(SLOT if slot is None else slot, "sauvegarde.json")
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(os.path.dirname(sys.executable), nom)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), nom)


def slots_existants():
    return [n for n in (1, 2, 3, 0) if os.path.exists(_chemin_sauvegarde(n))]


def resume_slot(n):
    try:
        with open(_chemin_sauvegarde(n), encoding="utf-8") as f:
            p = json.load(f)["personnage"]
        nom = "Auto (avant un boss)" if n == 0 else f"Emplacement {n}"
        return f"{nom} : {p['nom']} — {p['classe']} {p['race']}, niv. {p['niveau']}, acte {p['acte']}, {p['pv']}/{p['pv_max']} PV"
    except Exception:
        return None


def premier_slot_libre():
    for n in (1, 2, 3):
        if not os.path.exists(_chemin_sauvegarde(n)):
            return n
    return 1


def sauvegarder_auto(personnage):
    """Sauvegarde automatique avant un boss : emplacement 0, sans toucher à l'emplacement courant."""
    global SLOT
    try:
        s = getattr(personnage, "_session_sauv", None)
        if not s:
            return
        ancien = SLOT
        SLOT = 0
        try:
            sauvegarder(personnage, *s)
        finally:
            SLOT = ancien
    except Exception:
        pass


def _cle_objet(inventaire, objet):
    for cle, o in inventaire.catalogue.items():
        if o is objet or o["nom"] == objet["nom"]:
            return cle
    return None


def sauvegarder(personnage, inventaire, journal, gestionnaire_quetes, gpnj, monde):
    data = {
        "version": 5,
        "personnage": {
            "nom":          personnage.nom,
            "genre":        personnage.genre,
            "race":         personnage.race,
            "classe":       personnage.classe,
            "difficulte":   personnage.difficulte,
            "niveau":       personnage.niveau,
            "xp":           personnage.xp,
            "pv":           personnage.pv,
            "pv_max":       personnage.pv_max,
            "or_pieces":    personnage.or_pieces,
            "faction":      personnage.faction,
            "relations_trahies": sorted(getattr(personnage, '_relations_trahies', set())),
            "achats_gratuits_thierno": getattr(personnage, '_achats_gratuits_thierno', 0),
            "ingredients_achetes": getattr(personnage, '_ingredients_achetes', False),
            "tissu_samba_achete": getattr(personnage, '_tissu_samba_achete', False),
            "tissu_demande": getattr(personnage, '_tissu_demande', False),
            "bouclier": getattr(personnage, '_bouclier', 0),
            "fin": getattr(personnage, '_fin', None),
            "escorte_active": getattr(personnage, '_escorte_active', False),
            "minutes":        getattr(personnage, 'minutes', 480),
            "fatigue":        getattr(personnage, 'fatigue', 0),
            "blessure":       bool(getattr(personnage, "blessure", False)),
            "compagnon":      getattr(personnage, "compagnon", None),
            "suivi":          dict(getattr(personnage, "suivi", {}) or {}),
            "solitaire":      bool(getattr(personnage, "solitaire", False)),
            "evts":           sorted(getattr(personnage, "_evts", set()) or []),
            "flags_dlg":      sorted(getattr(personnage, "_flags_dlg", set()) or []),
            "recherche":      int(getattr(personnage, "recherche", 0)),
            "epreuves":       dict(getattr(personnage, "_epreuves", {}) or {}),
            "accuses":        list(getattr(personnage, "_accuse", []) or []),
            "faim":           getattr(personnage, 'faim', 0),
            "soif":           getattr(personnage, 'soif', 0),
            "factions_refusees": sorted(getattr(personnage, 'factions_refusees', set())),
            "objets_examines": sorted(getattr(personnage, 'objets_examines', set())),
            "amulette_identifiee": getattr(personnage, 'amulette_identifiee', False),
            "histoire": getattr(personnage, 'histoire', {}),
            "acte":         personnage.acte,
            "zone_actuelle":personnage.zone_actuelle,
            "stats":        personnage.stats,
        },
        "inventaire": {
            "objets":       [o["nom"] for o in inventaire.objets],
            "cles":         [_cle_objet(inventaire, o) for o in inventaire.objets],
            "arme_equipee": inventaire.arme_equipee,
            "armure_equipee": inventaire.armure_equipee,
        },
        "journal": {
            "indices": journal.indices,
            "quetes":  journal.quetes,
            "lexique": journal.lexique,
        },
        "quetes_actives": gestionnaire_quetes.quetes_actives,
        "zone_visitees": {
            cle: zone.get("visite", False)
            for cle, zone in monde.zones.items()
        },
        "pnj_etat": {
            cle: {
                "relation": pnj.relation,
                "zone": pnj.zone,
                "options_utilisees": {
                    rel: sorted(opts)
                    for rel, opts in pnj.options_utilisees.items()
                }
            }
            for cle, pnj in gpnj.pnj.items()
        },
        "zones_etat": {
            cle: {
                "ennemis_actifs": zone.get("ennemis_actifs", True),
                "objets": list(zone.get("objets", [])),
                "presents": list(zone.get("presents", [])),
                "gardien_vaincu": zone.get("gardien_vaincu", False),
            }
            for cle, zone in monde.zones.items()
        }
    }
    chemin = _chemin_sauvegarde()
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _lire():
    with open(_chemin_sauvegarde(), encoding="utf-8") as f:
        return json.load(f)


def appliquer_sauvegarde(save, personnage, monde, inventaire, journal, gq, gpnj):
    """Applique une sauvegarde sur des objets existants (chargement ET rechargement après défaite)."""
    p = save["personnage"]
    for champ in ("niveau", "xp", "pv", "pv_max", "or_pieces", "faction", "acte", "zone_actuelle", "stats"):
        setattr(personnage, champ, p[champ])
    import utils
    utils.synchroniser_nom_sokhna(personnage)
    personnage._relations_trahies = set(p.get("relations_trahies", []))
    personnage._achats_gratuits_thierno = p.get("achats_gratuits_thierno", 0)
    personnage.histoire = dict(p.get("histoire", {}))
    personnage._ingredients_achetes = p.get("ingredients_achetes", False)
    personnage._tissu_samba_achete = p.get("tissu_samba_achete", False)
    personnage._tissu_demande = p.get("tissu_demande", False)
    personnage._bouclier = p.get("bouclier", 0)
    personnage._fin = p.get("fin")
    personnage._escorte_active = p.get("escorte_active", False)
    if "minutes" in p:
        personnage.minutes = p["minutes"]
    else:                                     # ancienne sauvegarde (jours + pas)
        personnage.jour = p.get("jour", 1)
    personnage.fatigue = p.get("fatigue", 10.0)
    personnage.blessure = bool(p.get("blessure", False))
    personnage.compagnon = p.get("compagnon")
    personnage.suivi = dict(p.get("suivi", {}))
    personnage.solitaire = bool(p.get("solitaire", False))
    personnage._evts = set(p.get("evts", []))
    personnage._flags_dlg = set(p.get("flags_dlg", []))
    personnage.recherche = int(p.get("recherche", 0))
    personnage._epreuves = dict(p.get("epreuves", {}))
    personnage._accuse = list(p.get("accuses", []))
    personnage.faim = p.get("faim", 15.0)
    personnage.soif = p.get("soif", 15.0)
    personnage._niveau_besoin = {"fatigue": 0, "faim": 0, "soif": 0}
    personnage.compte_actif = True
    personnage.factions_refusees = set(p.get("factions_refusees", []))
    try:
        import temps as _t
        _t.maj_presences(personnage, gpnj)
    except Exception:
        pass
    personnage.objets_examines = set(p.get("objets_examines", []))
    personnage.amulette_identifiee = p.get("amulette_identifiee", False)

    inventaire.objets = []
    inventaire.poids_actuel = 0
    cles = save["inventaire"].get("cles")
    if cles:                         # sauvegardes récentes : par clé (fiable)
        for cle in cles:
            objet = inventaire.catalogue.get(cle)
            if objet:
                inventaire.objets.append(objet)
                inventaire.poids_actuel += objet["poids"]
    else:                            # anciennes sauvegardes : par nom
        for nom_objet in save["inventaire"]["objets"]:
            for cle, objet in inventaire.catalogue.items():
                if objet["nom"] == nom_objet:
                    inventaire.objets.append(objet)
                    inventaire.poids_actuel += objet["poids"]
                    break
    personnage._inventaire = inventaire
    if personnage.amulette_identifiee and "gris_gris_1" in inventaire.catalogue:
        inventaire.catalogue["gris_gris_1"]["nom"] = "Gris-gris — Premier"
    inventaire.arme_equipee   = save["inventaire"]["arme_equipee"]
    inventaire.armure_equipee = save["inventaire"]["armure_equipee"]

    journal.indices = save["journal"]["indices"]
    journal.quetes  = save["journal"]["quetes"]
    from journal import Journal as _J
    journal.lexique = {**_J().lexique, **save["journal"]["lexique"]}      # les mots ajoutés depuis la sauvegarde apparaissent aussi

    gq.quetes_actives = save["quetes_actives"]

    for cle, etat in save.get("pnj_etat", {}).items():
        pnj = gpnj.pnj.get(cle)
        if pnj:
            pnj.relation = etat["relation"]
            pnj.zone = etat.get("zone", pnj.zone)
            pnj.options_utilisees = {rel: set(opts) for rel, opts in etat.get("options_utilisees", {}).items()}

    for cle, visite in save.get("zone_visitees", {}).items():
        if cle in monde.zones:
            monde.zones[cle]["visite"] = visite
    for cle, etat in save.get("zones_etat", {}).items():
        z = monde.zones.get(cle)
        if z is None:
            continue
        z["ennemis_actifs"] = etat.get("ennemis_actifs", True)
        if "objets" in etat:
            z["objets"] = list(etat["objets"])
        if "presents" in etat:
            z["presents"] = list(etat["presents"])
        if etat.get("gardien_vaincu"):
            z["gardien_vaincu"] = True


def charger(monde: Monde):
    if not sauvegarde_existe():
        return None
    save = _lire()
    p = save["personnage"]
    personnage = Personnage(p["nom"], p["genre"], p["race"], p["classe"], p["difficulte"])
    inventaire = Inventaire()
    journal = Journal()
    gq = GestionnaireQuetes()
    gpnj = GestionnairePNJ()
    appliquer_sauvegarde(save, personnage, monde, inventaire, journal, gq, gpnj)
    from jeu import lier_session
    lier_session(personnage, monde, inventaire, journal, gq, gpnj)
    return (personnage, inventaire, journal, gq, gpnj)


def recharger_en_place(personnage, monde, inventaire, journal, gq, gpnj):
    """Défaite en mode Guerrier : recharge la sauvegarde dans les objets déjà en jeu."""
    try:
        appliquer_sauvegarde(_lire(), personnage, monde, inventaire, journal, gq, gpnj)
        return True
    except Exception:
        return False


def sauvegarde_existe():
    return os.path.exists(_chemin_sauvegarde())


def afficher_resume_sauvegarde():
    if not sauvegarde_existe():
        afficher_message("Aucune sauvegarde trouvée.", Fore.RED)
        return
    with open(_chemin_sauvegarde(), encoding="utf-8") as f:
        save = json.load(f)
    p = save["personnage"]
    afficher_lent("Une aventure sauvegardée a été trouvée :", Fore.YELLOW)
    afficher_lent(f"{p['nom']} — {p['classe']} {p['race']}, Niveau {p['niveau']}", Fore.GREEN)
    afficher_lent(f"PV {p['pv']}/{p['pv_max']} | {p['or_pieces']} pièces d'or | Acte {p['acte']}", Fore.GREEN)
    try:
        with open(chemin_ressource("data/zones.json"), encoding="utf-8") as fz:
            nom_zone = json.load(fz).get(p['zone_actuelle'], {}).get("nom", p['zone_actuelle'])
    except Exception:
        nom_zone = p['zone_actuelle']
    afficher_lent(f"Dernière zone : {nom_zone}", Fore.GREEN)
    afficher_lent("[C] Continuer   [N] Nouveau personnage", Fore.YELLOW)


def supprimer_sauvegarde():
    chemin = _chemin_sauvegarde()
    if os.path.exists(chemin):
        os.remove(chemin)