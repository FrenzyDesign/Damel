import json
import random
from ui import afficher_zone as ui_afficher_zone, afficher_message
from colorama import Fore
from utils import chemin_ressource


class Monde:
    def __init__(self):
        with open(chemin_ressource("data/zones.json"), encoding="utf-8") as f:
            self.zones = json.load(f)
        self.session = None   # renseigné par jeu.lier_session (inventaire, journal, gq, gpnj)

    def obtenir_zone(self, cle):
        return self.zones.get(cle, None)

    def afficher_zone(self, cle, narratif=False):
        zone = self.obtenir_zone(cle)
        if zone is None:
            afficher_message(f"Zone '{cle}' introuvable.", Fore.RED)
            return
        from inventaire import Inventaire
        try:
            import json as _json
            from utils import chemin_ressource as _cr
            with open(_cr("data/objets.json"), encoding="utf-8") as f:
                catalogue_data = _json.load(f)
            noms_objets = [
                catalogue_data[cle_obj]["nom"] if cle_obj in catalogue_data else cle_obj
                for cle_obj in zone["objets"]
            ]
        except Exception:
            noms_objets = zone["objets"]

        ui_afficher_zone(
            nom_zone=zone["nom"],
            description=zone["description"],
            sorties=zone["sorties"],
            presents=self.presents_de(cle),
            objets=noms_objets,
            narratif=narratif,
        )

    def presents_de(self, cle):
        """Présents d'une zone d'après la position réelle des PNJ (Baye Mor qui escorte,
        Birane arrêté...). Les noms qui ne sont pas des PNJ (Sokhna Diaw) sont conservés."""
        zone = self.zones[cle]
        gpnj = (self.session or {}).get("gpnj")
        if not gpnj:
            return list(zone["presents"])
        noms_pnj = {p.nom: p for p in gpnj.pnj.values()}
        anciens = {p.nom_initial for p in gpnj.pnj.values() if getattr(p, "nom_initial", p.nom) != p.nom}
        res = [n for n in zone["presents"] if n not in anciens and (n not in noms_pnj or noms_pnj[n].zone == cle)]
        res += [p.nom for p in gpnj.pnj.values() if p.zone == cle and p.nom not in res]
        perso = (self.session or {}).get("personnage")
        if perso is not None and getattr(perso, "compte_actif", False):
            import temps
            cles = {p.nom: p.cle for p in gpnj.pnj.values()}
            res = [f"{n} (fermé)" if n in cles and not temps.est_ouvert(cles[n], perso) else n for n in res]
        return res

    def se_deplacer(self, personnage, direction, inventaire=None):
        zone = self.obtenir_zone(personnage.zone_actuelle)
        if zone is None:
            afficher_message("Zone actuelle introuvable.", Fore.RED)
            return False
        if direction not in zone["sorties"]:
            afficher_message("Tu ne peux pas aller dans cette direction.", Fore.RED)
            return False

        cle_destination = zone["sorties"][direction]
        destination = self.obtenir_zone(cle_destination)
        if destination is None:
            afficher_message("Destination introuvable.", Fore.RED)
            return False
        if destination["acte_requis"] > personnage.acte:
            afficher_message("Cette zone n'est pas encore accessible.", Fore.RED)
            return False
        if destination["faction_requise"] not in (None, personnage.faction):
            afficher_message("On te barre le passage.", Fore.RED)
            return False

        try:
            from music import jouer_son
            jouer_son("pas")
        except Exception:
            pass
        try:                                   # la carte glisse tout de suite, pendant le bruit de pas
            from ui import get_interface
            itf = get_interface()
            if itf is not None and hasattr(itf, "rafraichir_carte"):
                avant = personnage.zone_actuelle
                personnage.zone_actuelle = cle_destination
                try:
                    itf.rafraichir_carte(self, personnage)
                finally:
                    personnage.zone_actuelle = avant
        except Exception:
            pass
        try:
            import temps
            temps.avancer_minutes(personnage, temps.duree_trajet(personnage.zone_actuelle, cle_destination),
                                  (self.session or {}).get("gpnj"))
        except Exception:
            pass
        personnage.zone_actuelle = cle_destination
        # Escorte : Baye Mor suit le joueur
        if getattr(personnage, "_escorte_active", False) and self.session:
            baye = self.session["gpnj"].pnj.get("baye_ibou")
            if baye:
                baye.zone = cle_destination
        try:
            from music import musique_de_zone
            musique_de_zone(cle_destination)
        except Exception:
            pass
        self._maj_fenetre(personnage, inventaire)           # titre du lieu, commandes du bas et carte : tout de suite, avant le texte du lieu
        self.afficher_zone(cle_destination, narratif=True)

        # ── Ennemis fixes (première visite) ────────────────────────────────
        ennemis = destination.get("ennemis", [])
        ennemis_actifs = destination.get("ennemis_actifs", True)
        a_combattu = False                     # un combat fixe vient d'avoir lieu : pas de seconde rencontre dans la foulée
        if ennemis and ennemis_actifs:
            from combat import combat as lancer_combat
            a_combattu = True
            for cle_monstre in ennemis:
                resultat = lancer_combat(personnage, cle_monstre, inventaire)
                if resultat in ("defaite", "sauvegarde", "mort_permanente", "evanoui"):
                    self._gerer_defaite_deplacement(personnage, zone, direction, resultat)
                    return False
            self.zones[cle_destination]["ennemis_actifs"] = False

        # ── Rencontre aléatoire (jour, ou nuit hors de la ville) ───────────
        cle_m = None
        if getattr(personnage, "compte_actif", False) and not a_combattu:
            import rencontres
            cle_m = rencontres.tirer_ennemi(personnage, destination)
        if cle_m:
            from ui import afficher_lent
            afficher_lent(f"\n  ⚠  Un ennemi surgit !", Fore.RED, delai=0.03)
            from combat import combat as lancer_combat
            resultat = lancer_combat(personnage, cle_m, inventaire)
            if resultat in ("defaite", "sauvegarde", "mort_permanente", "evanoui"):
                self._gerer_defaite_deplacement(personnage, zone, direction, resultat)
                return False

        # ── Contrôle de la garde (statut recherché) ────────────────────────
        if getattr(personnage, "compte_actif", False) and not a_combattu and not cle_m:
            try:
                import garde
                r_g = garde.controle(personnage, self, inventaire, (self.session or {}).get("gpnj"), cle_destination)
                if r_g in ("defaite", "sauvegarde", "mort_permanente", "evanoui"):
                    self._gerer_defaite_deplacement(personnage, zone, direction, r_g)
                    return False
            except Exception:
                import os
                if os.environ.get("DAMEL_DEBUG"):
                    raise
                from utils import journaliser_erreur
                journaliser_erreur("controle de la garde")

        # ── Événement de voyage (zones sauvages) ───────────────────────────
        if getattr(personnage, "compte_actif", False) and not a_combattu and not cle_m:
            try:
                import temps as _t
                if cle_destination not in _t.VILLE:
                    import evenements
                    resultat = evenements.declencher(personnage, self, inventaire, cle_destination)
                    if resultat in ("defaite", "sauvegarde", "mort_permanente", "evanoui"):
                        self._gerer_defaite_deplacement(personnage, zone, direction, resultat)
                        return False
            except Exception:
                import os
                if os.environ.get("DAMEL_DEBUG"):
                    raise
                from utils import journaliser_erreur
                journaliser_erreur("evenement de voyage")

        # ── Cocher objectif accès appartements ─────────────────────────────
        if cle_destination == "appartements_damel":
            try:
                # Passer gq est difficile ici — on le gère dans jeu.py via traiter_commande
                pass
            except Exception:
                pass
        self.marquer_visitee(cle_destination)
        return True

    def _gerer_defaite_deplacement(self, personnage, zone_precedente, direction, resultat):
        """Compatibilité : défaite pendant un déplacement."""
        self.gerer_defaite(personnage, resultat)

    def gerer_defaite(self, personnage, resultat):
        """
        Suite d'une défaite, selon la difficulté :
          evanoui         (Initié)   → réveil à l'Auberge, PV réduits
          sauvegarde      (Guerrier) → rechargement de la dernière sauvegarde
          mort_permanente (Damel)    → fin de partie
        """
        from ui import afficher_lent
        from utils import FinDePartie
        if resultat == "mort_permanente":
            try:
                from music import arreter_musique, jouer_son
                arreter_musique(300)
                jouer_son("rire_demon", 0.9)
            except Exception:
                pass
            raise FinDePartie("mort")
        if resultat == "sauvegarde" and self.session:
            from sauvegarde import recharger_en_place, sauvegarde_existe
            if sauvegarde_existe():
                s = self.session
                if recharger_en_place(personnage, self, s["inventaire"], s["journal"], s["gq"], s["gpnj"]):
                    afficher_lent("  Dernière sauvegarde chargée.", Fore.YELLOW, delai=0.03)
                    self.afficher_zone(personnage.zone_actuelle)
                    return
            afficher_lent("  Aucune sauvegarde trouvée : tu te réveilles à l'Auberge.", Fore.YELLOW, delai=0.03)
            personnage.pv = max(personnage.pv, max(1, personnage.pv_max // 2))
        # Évanoui (ou repli faute de sauvegarde) : réveil à l'Auberge de Mbacké
        personnage.zone_actuelle = "auberge"
        try:
            from music import musique_de_zone
            musique_de_zone("auberge")
        except Exception:
            pass
        afficher_lent("  Tu te réveilles à l'Auberge de Mbacké. Mariama t'a recueilli.", Fore.YELLOW, delai=0.03)
        self.afficher_zone("auberge")

    def _maj_fenetre(self, personnage, inventaire):
        """Barre joueur et mini-carte (aussi dans le tutoriel, qui se déplace sans passer par jeu.py)."""
        try:
            from ui import get_interface
            itf = get_interface()
            if itf is None:
                return
            self.zones[personnage.zone_actuelle]["visite"] = True
            if hasattr(itf, "mettre_a_jour_joueur"):
                itf.mettre_a_jour_joueur(personnage, inventaire, self)
            if hasattr(itf, "rafraichir_carte"):
                itf.rafraichir_carte(self, personnage)
        except Exception:
            pass

    def marquer_visitee(self, cle):
        self.zones[cle]["visite"] = True
