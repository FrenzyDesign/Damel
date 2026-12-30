import json
from collections import Counter
from colorama import Fore
from ui import afficher_fiche as afficher_lent, afficher_message, afficher_separateur, afficher_segments, get_interface
from utils import chemin_ressource

class Inventaire:
    def __init__(self):
        self.objets = []
        self.arme_equipee = None
        self.armure_equipee = None
        self._poids_actuel = 0
        self._poids_max = 10
        with open(chemin_ressource("data/objets.json"), encoding="utf-8") as f:
            self.catalogue = json.load(f)

    # Le poids prévient l'interface à chaque changement : la jauge est toujours à jour.
    @property
    def poids_actuel(self):
        return self._poids_actuel

    @poids_actuel.setter
    def poids_actuel(self, v):
        self._poids_actuel = v
        self._notifier()

    @property
    def poids_max(self):
        return self._poids_max

    @poids_max.setter
    def poids_max(self, v):
        self._poids_max = v
        self._notifier()

    def _notifier(self):
        try:
            itf = get_interface()
            if itf is not None and hasattr(itf, "maj_charge"):
                itf.maj_charge(self._poids_actuel, self._poids_max)
        except Exception:
            pass

    def obtenir_objet(self, cle):
        return self.catalogue.get(cle, None)

    def ajouter(self, cle_objet, quantite=1):
        objet = self.obtenir_objet(cle_objet)
        if objet is None:
            afficher_message(f"Objet '{cle_objet}' introuvable.", Fore.RED)
            return False
        # Les objets de quête (poids 0) ne comptent pas dans la limite
        if objet["poids"] > 0 and objet["poids"] + self.poids_actuel > self.poids_max:
            afficher_message("  Inventaire plein. Vendez ou abandonnez un objet.", Fore.RED)
            return False
        for _ in range(quantite):
            self.objets.append(objet)
            self.poids_actuel += objet["poids"]
        try:
            from music import jouer_son
            jouer_son("drop")
        except Exception:
            pass
        afficher_message(f"  Inventaire : + {objet['nom']}", Fore.GREEN)
        return True

    def retirer(self, cle_objet):
        objet = self.obtenir_objet(cle_objet)
        if objet is None:
            # Chercher par nom
            objet = next((o for o in self.objets if o["nom"].lower() == cle_objet.lower()), None)
        if objet is None or objet not in self.objets:
            afficher_message("  Objet introuvable dans l'inventaire.", Fore.RED)
            return False
        self.objets.remove(objet)
        self.poids_actuel = max(0, self.poids_actuel - objet["poids"])
        try:
            from music import jouer_son
            jouer_son("drop")
        except Exception:
            pass
        return True

    def possede(self, cle_objet):
        objet = self.obtenir_objet(cle_objet)
        if objet:
            return objet in self.objets
        # Fallback par nom
        return any(o["nom"].lower() == cle_objet.lower() for o in self.objets)

    def equiper(self, cle_objet):
        # Recherche par clé ou par partie du nom
        objet_trouve = None
        cle_effective = None
        for cle, objet in self.catalogue.items():
            if (cle_objet.lower() in cle.lower() or cle_objet.lower() in objet["nom"].lower()):
                if self.possede(cle):
                    objet_trouve = objet
                    cle_effective = cle
                    break

        if objet_trouve is None:
            afficher_message("  Objet non trouvé dans l'inventaire.", Fore.RED)
            return
        objet = objet_trouve
        try:
            from music import jouer_son
            jouer_son("equip")
        except Exception:
            pass
        if objet["type"] == "arme":
            self.arme_equipee = objet["nom"]
            afficher_message(f"  {objet['nom']} équipé(e) en arme.", Fore.GREEN)
        elif objet["type"] == "armure":
            self.armure_equipee = objet["nom"]
            afficher_message(f"  {objet['nom']} équipé(e) en armure.", Fore.GREEN)
        else:
            afficher_message("  Cet objet ne peut pas être équipé.", Fore.RED)

    def utiliser(self, cle_objet, personnage):
        # Recherche flexible par nom ou clé
        objet_trouve = None
        cle_effective = None
        for cle, objet in self.catalogue.items():
            if (cle_objet.lower() in cle.lower() or cle_objet.lower() in objet["nom"].lower()):
                if self.possede(cle):
                    objet_trouve = objet
                    cle_effective = cle
                    break

        if objet_trouve is None:
            afficher_message("  Objet non trouvé dans l'inventaire.", Fore.RED)
            return

        objet = objet_trouve
        if objet["type"] == "consommable":
            effet = objet.get("effet", "soin")
            if effet == "soin":
                try:
                    from music import jouer_son
                    jouer_son("soin")
                except Exception:
                    pass
                soin = int(round(objet["valeur_effet"] * personnage.trait("potion", 1)))
                personnage.soigner(soin)
                if getattr(personnage, "blessure", False):
                    personnage.blessure = False
                    afficher_message("  La plaie se referme.", Fore.GREEN)
                self.retirer(cle_effective)
                afficher_message(f"  Tu utilises {objet['nom']} — +{soin} PV.", Fore.GREEN)
            elif effet in ("nourriture", "eau"):
                import besoins
                try:
                    from music import jouer_son
                    jouer_son("soin")
                except Exception:
                    pass
                self.retirer(cle_effective)
                if effet == "nourriture":
                    avait_faim = getattr(personnage, "faim", 0) >= 30
                    besoins.manger(personnage, objet["valeur_effet"])
                    if avait_faim and personnage.pv < personnage.pv_max:     # un vrai repas redonne un peu de force
                        _pv = 4
                        personnage.soigner(_pv)
                        afficher_message(f"  Le repas te redonne des forces : +{_pv} PV.", Fore.GREEN)
                    afficher_message(f"  Tu manges : {objet['nom']}. La faim recule.", Fore.GREEN)
                else:
                    besoins.boire(personnage, objet["valeur_effet"])
                    afficher_message(f"  Tu bois : {objet['nom']}. La soif recule.", Fore.GREEN)
                extra = objet.get("effets_extra", {})
                if extra.get("soif"):
                    besoins.boire(personnage, extra["soif"])
                if extra.get("faim"):
                    besoins.manger(personnage, extra["faim"])
                if extra.get("fatigue"):
                    besoins.reposer(personnage, extra["fatigue"])
                    afficher_message("  Tes jambes se reposent un peu.", Fore.GREEN)
                try:
                    import temps
                    temps.passer(personnage, "objet")
                except Exception:
                    pass
            elif effet == "protection":
                # Stocker la protection sur le personnage
                try:
                    from music import jouer_son
                    jouer_son("soin")
                except Exception:
                    pass
                prot = objet["valeur_effet"]
                personnage._bouclier = getattr(personnage, '_bouclier', 0) + prot
                self.retirer(cle_effective)
                afficher_message(f"  Tu utilises {objet['nom']} — prochain coup réduit de {prot}.", Fore.GREEN)
            elif effet in ("buff_force", "buff_garde", "buff_forge", "charge_classe"):
                if not getattr(personnage, "_en_combat", False):
                    afficher_message("  À garder pour un combat : l'effet ne dure pas.", Fore.YELLOW)
                    return
                if objet.get("classe") and personnage.classe != objet["classe"]:
                    afficher_message(f"  Réservé aux {objet['classe']}s : tu ne sais pas t'en servir.", Fore.RED)
                    return
                try:
                    from music import jouer_son
                    jouer_son("soin")
                except Exception:
                    pass
                val, tours = objet["valeur_effet"], objet.get("tours", 3)
                if effet == "buff_force":
                    personnage._buff_force, personnage._buff_force_tours = val, tours
                    afficher_message(f"  Tu bois {objet['nom']} — +{val} dégâts pendant {tours} tours.", Fore.GREEN)
                elif effet == "buff_garde":
                    personnage._buff_garde, personnage._buff_garde_tours = val, tours
                    afficher_message(f"  Tu utilises {objet['nom']} — coups reçus réduits de {val} pendant {tours} tours.", Fore.GREEN)
                elif effet == "buff_forge":
                    personnage._bonus_combat = getattr(personnage, "_bonus_combat", 0) + val
                    personnage._buff_garde, personnage._buff_garde_tours = val, tours
                    afficher_message(f"  Tu serres {objet['nom']} — +{val} dégâts pour le combat, coups reçus réduits de {val} pendant {tours} tours.", Fore.GREEN)
                else:
                    charges = getattr(personnage, "_charges", None)
                    if charges is None:
                        charges = personnage._charges = set()
                    charges.add(objet["charge"])
                    afficher_message(f"  Tu prépares {objet['nom']} — ta prochaine technique de classe sera renforcée.", Fore.GREEN)
                self.retirer(cle_effective)
            else:
                afficher_message("  Cet objet ne peut pas être utilisé directement.", Fore.RED)
        elif objet["type"] in ("arme", "armure"):
            # Equiper si c'est une arme/armure
            self.equiper(cle_effective)
        else:
            afficher_message("  Cet objet ne peut pas être utilisé directement.", Fore.RED)

    def afficher(self, nom_personnage="Joueur", or_pieces=0):
        try:
            from music import jouer_son
            jouer_son("inventaire")
        except Exception:
            pass
        afficher_separateur()
        afficher_lent(f"  INVENTAIRE — {nom_personnage}", Fore.YELLOW, delai=0.04)
        afficher_separateur()

        arme = self.arme_equipee if self.arme_equipee else "aucune"
        armure = self.armure_equipee if self.armure_equipee else "aucune"
        afficher_lent(f"  Arme équipée   : {arme}", Fore.GREEN, delai=0.02)
        afficher_lent(f"  Armure équipée : {armure}", Fore.GREEN, delai=0.02)
        afficher_message("", Fore.WHITE)
        afficher_lent("  Objets portés :", Fore.GREEN, delai=0.02)

        if not self.objets:
            afficher_lent("    Aucun objet.", Fore.WHITE, delai=0.02)
        else:
            # Compter par clé pour éviter confusion entre objets du même nom
            compteur_cle = {}
            for obj in self.objets:
                cle = next((c for c, o in self.catalogue.items() if o["nom"] == obj["nom"]), obj["nom"])
                compteur_cle[cle] = compteur_cle.get(cle, 0) + 1

            affiche_deja = set()
            for obj in self.objets:
                cle = next((c for c, o in self.catalogue.items() if o["nom"] == obj["nom"]), obj["nom"])
                if cle in affiche_deja:
                    continue
                affiche_deja.add(cle)
                quantite = compteur_cle[cle]

                if obj.get("objet_quete"):
                    tag = "[objet de quête]"
                elif obj["type"] == "consommable":
                    _e, _v = obj.get("effet"), obj.get("valeur_effet", 0)
                    tag = {"soin": f"(restaure {_v} PV)", "nourriture": f"(apaise la faim −{_v})", "eau": f"(étanche la soif −{_v})",
                           "buff_force": f"(force +{_v} au prochain combat)",
                           "buff_garde": f"(garde +{_v} au prochain combat)", "protection": f"(protection +{_v})"}.get(_e, f"(effet +{_v})")
                elif obj["type"] == "arme":
                    tag = f"({obj.get('degats_min',1)}-{obj.get('degats_max',6)} dégâts + {obj.get('stat','FOR')})"
                elif obj["type"] == "armure":
                    tag = f"(DEF +{obj.get('defense',0)})"
                elif obj["type"] == "materiau":
                    tag = "[matériau de forge]"
                else:
                    tag = ""
                afficher_lent(f"    x{quantite}  {obj['nom']:<28} {tag}", Fore.WHITE, delai=0.02)

        afficher_message("", Fore.WHITE)
        afficher_lent(f"  Or : {or_pieces} pièces", Fore.YELLOW, delai=0.0)
        largeur = max(1, int(self.poids_max))          # une case par place du sac
        rempli = min(largeur, int(self.poids_actuel))
        ratio = self.poids_actuel / largeur
        coul = Fore.RED if ratio > 0.8 else (Fore.YELLOW if ratio > 0.5 else Fore.GREEN)
        afficher_segments([(f"  Charge : {self.poids_actuel}/{self.poids_max}  ", Fore.WHITE),
                           ("■" * rempli, coul), ("□" * (largeur - rempli), Fore.WHITE)], mode="fiche")
        afficher_message("", Fore.WHITE)
        afficher_lent("  Commandes : equiper [nom] | utiliser [nom] | laisser [nom]", Fore.YELLOW, delai=0.02)
        afficher_separateur()
