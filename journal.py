import time
from colorama import Fore
from ui import afficher_fiche as afficher_lent, afficher_fiche as afficher_message, afficher_message as _msg, afficher_separateur

_NOMS_ZONES = None

def nom_zone_affichable(cle_ou_nom):
    """'place_marche' → 'Place du Marché' (nom réel de zones.json), jamais la clé brute."""
    global _NOMS_ZONES
    if _NOMS_ZONES is None:
        try:
            import json
            from utils import chemin_ressource
            with open(chemin_ressource("data/zones.json"), encoding="utf-8") as f:
                _NOMS_ZONES = {k: v["nom"] for k, v in json.load(f).items()}
        except Exception:
            _NOMS_ZONES = {}
    if cle_ou_nom in _NOMS_ZONES:
        return _NOMS_ZONES[cle_ou_nom]
    return cle_ou_nom.replace("_", " ").title() if "_" in cle_ou_nom else cle_ou_nom

# ── Sujets pour le regroupement des indices ───────────────────────────────────
SUJETS_INDICES = {
    "Sokhna Diaw": ["sokhna", "sorcière", "lébou", "clan diaw"],
    "Nuit du meurtre": ["nuit du meurtre", "nuit", "bougie", "empreinte", "fenêtre", "fenetre", "boubou sombre"],
    "Suspects et témoins": ["ibou", "ibrahima", "samba", "rokhaya", "témoignage", "temoignage", "témoin", "temoin"],
    "Gris-gris et Rab": ["gris-gris", "rab", "esprit", "pangool", "malédiction", "malediction"],
    "Politique du Cayor": ["damel", "ceddo", "marabout", "couronnement", "faction", "terres", "cayor"],
    "Armes et forge": ["lame", "forge", "arme", "moussa", "fer sacré", "plumes"],
    "Autres": [],
}

class Journal:
    def __init__(self):
        self.indices = []
        self.quetes = []
        self.lexique = {
            "Waaw":          "Oui",
            "Déedéet":       "Non",
            "Jaàmrëkk":     "Paix / Salutation",
            "Ma gui dem":     "Je pars",
            "Dëkk":          "Ville / Royaume",
            "Xam":           "Savoir / Connaître",
            "Damel":         "Roi du Cayor",
            "Lingère":       "Reine / Princesse",
            "Ceddo":         "Guerrier noble",
            "Griot":         "Gardien de la mémoire",
            "Rab":           "Esprit ancestral",
            "Gris-gris":     "Amulette magique",
            "Yëgël sa baat": "Comprends bien ce que tu cherches",
            "Ngor":          "Code d'honneur Ceddo",
            "Teranga":       "Hospitalité / Bienveillance",
            "Xam nga":       "Tu sais / Sache que",
            "Thiéboudienne": "Plat national sénégalais — riz au poisson",
            "Pangool":       "Esprits ancestraux des Sérères",
            "Tëgg":          "Forgeron",
            "Dogal":         "Sentence, arrêt du destin (technique de l'Exécuteur)",
            "Poson":         "Poison",
            "Feyu":          "Se venger, rendre le coup",
            "Aar":           "Protéger (bouclier du Gardien)",
            "Safara":        "Eau-talisman protectrice",
            "Ndëpp":         "Rituel de possession par les Rab",
            "Ndox":          "Eau",
            "Woote":         "Appeler",
            "Duma dee":      "Je ne mourrai pas",
            "Jàpp":          "Saisir, retenir",
            "Du la laal":    "Il ne te touchera pas",
            "Bokk":          "Partager, ne faire qu'un",
            "Deret":         "Sang",
            "Tàng-xol":      "Cœur brûlant : la rage",
            "Rab bu Ñuul":   "Le Rab noir",
            "Tëj":           "Fermer, sceller (technique du Gardien)",
            "Lëndëm":        "L'obscurité (technique de Rab bu Ñuul)",
            "Moytu":         "Faire attention, se garder (esquive du Tëgg)",
            "Loxo-weñ":      "Main de fer (poings durcis du Tëgg)",
            "Mbayang":       "La Rab du Fleuve",
        }
        self._gq = None

    def set_gestionnaire_quetes(self, gq):
        self._gq = gq

    def ajouter_indice(self, texte, zone):
        deja_present = any(i["texte"] == texte for i in self.indices)
        if not deja_present:
            self.indices.append({"texte": texte, "zone": zone})
            try:
                from music import jouer_son
                jouer_son("journal")
            except Exception:
                pass
            afficher_message("[ Note ajoutée au journal ]", Fore.GREEN)

    def ajouter_quete(self, nom, objectifs):
        self.quetes.append({"nom": nom, "objectif": objectifs, "statut": "active"})

    def terminer_quete(self, nom):
        quete = next((q for q in self.quetes if q["nom"] == nom), None)
        if quete:
            quete["statut"] = "terminée"

    def ajouter_mot_wolof(self, mot, traduction):
        if mot not in self.lexique:
            self.lexique[mot] = traduction

    def _classer_indice(self, texte_indice):
        """Retourne le sujet d'un indice selon ses mots-clés."""
        texte_low = texte_indice.lower()
        for sujet, mots_cles in SUJETS_INDICES.items():
            if sujet == "Autres":
                continue
            for mot in mots_cles:
                if mot in texte_low:
                    return sujet
        return "Autres"

    def afficher_indices(self):
        try:
            from music import jouer_son
            jouer_son("journal")
        except Exception:
            pass

        afficher_separateur()
        afficher_lent("  JOURNAL — INDICES", Fore.YELLOW, 0.04)
        afficher_separateur()

        if not self.indices:
            afficher_lent("  Aucun indice pour le moment.", Fore.WHITE)
            afficher_separateur()
            return

        # ── Regrouper par sujet ───────────────────────────────────────────
        groupes = {s: [] for s in SUJETS_INDICES}
        for indice in self.indices:
            sujet = self._classer_indice(indice["texte"])
            groupes[sujet].append(indice)

        for sujet, liste in groupes.items():
            if not liste:
                continue
            afficher_message(f"  ── {sujet} ──", Fore.YELLOW)
            for i in liste:
                zone_affichee = nom_zone_affichable(i["zone"])
                afficher_message(f"    [ {zone_affichee} ]", Fore.WHITE)
                afficher_message(f"    → {i['texte']}", Fore.GREEN)
                afficher_message("", Fore.WHITE)

        afficher_separateur()

    def afficher_quetes(self):
        if self._gq and self._gq.quetes_actives:
            self._gq.afficher_quetes_actives()
        else:
            afficher_lent("Aucune quête active.", Fore.WHITE)

    def afficher_lexique(self):
        try:
            from music import jouer_son
            jouer_son("journal")
        except Exception:
            pass
        afficher_separateur()
        _msg("  LEXIQUE WOLOF", Fore.GREEN, mode="instant")
        afficher_separateur()
        for mot, trad in self.lexique.items():
            _msg(f"  {mot:<22} → {trad}", Fore.GREEN, mode="instant")
        afficher_separateur()

    def afficher_journal(self):
        try:
            from music import jouer_son
            jouer_son("journal")
        except Exception:
            pass
        self.afficher_indices()
        self.afficher_quetes()
