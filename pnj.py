import json
import time
from colorama import Fore
from ui import afficher_lent as _afficher_lent_brut, afficher_message, afficher_separateur, demander_commande, pause
from utils import chemin_ressource
from music import jouer_musique, reprendre_musique_zone

_CTX = {"pnj": None, "perso": None}      # conversation en cours (pour les voix)


def afficher_lent(texte, couleur=Fore.WHITE, delai=0.025, mode=None, cps=None):
    """Comme ui.afficher_lent ; si une voix existe pour cette réplique (voix_pnj.py), elle est jouée pendant l'affichage
    puis on la laisse finir. Réplique du joueur « Nom : "…" », du PNJ « Nom : "…" » ou citation seule (ouverture du dialogue)."""
    chemin = None
    try:
        pnj, perso = _CTX["pnj"], _CTX["perso"]
        if pnj is not None and perso is not None and '"' in texte and not texte.lstrip()[:2].rstrip(". ").isdigit():
            import voix_pnj, os, sys
            inner = voix_pnj.citation(texte)
            if inner:
                joueur = texte.lstrip().startswith(f"{perso.nom} :")
                ident = voix_pnj.identifiant(pnj.cle, inner, joueur)
                femme = getattr(perso, "genre", "") == "Femme"
                base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
                suffixes = (("_f" if femme else "_h"), "") if joueur else ("",)
                for s in suffixes:
                    c = os.path.join(base, "voix", ident + s + ".ogg")
                    if os.path.exists(c):
                        chemin = c
                        break
    except Exception:
        chemin = None
    if chemin:
        try:
            import music, ui as _ui, threading, re as _re
            music.couper_voix(120)
            avant = texte[:texte.index('"')] if '"' in texte else ""
            # « Nom : "…" » ou citation seule : la voix part avec la ligne (le texte se cale déjà sur elle, voir ui._presenter).
            # Description + citation (« Ibrahima te regarde froidement. "…" ») : la voix part quand la citation commence,
            # et le texte est réglé (cps) pour que la citation s'écrive pendant que la voix parle.
            if _ui.FAST or _re.fullmatch(r"\s*[^.!?\"]*:?\s*", avant):
                music.jouer_voix(chemin)
            else:
                import pygame
                duree = pygame.mixer.Sound(chemin).get_length()
                n_citation = max(1, len(texte) - len(avant))
                if duree > 0.3:
                    cps = n_citation * _ui.VITESSE_TEXTE / (duree * 0.95)
                    cps = max(10.0, min(cps, 60.0))
                attente = min(len(avant) / cps, _ui.DUREE_MAX_LIGNE) * _ui.VITESSE_TEXTE
                _t0 = threading.Timer(attente, lambda: music.jouer_voix(chemin))
                _t0.daemon = True
                _t0.start()
        except Exception:
            try:
                import music
                music.jouer_voix(chemin)
            except Exception:
                chemin = None
    kw = {"mode": mode, "cps": cps}
    _afficher_lent_brut(texte, couleur, delai, **{k: v for k, v in kw.items() if v is not None})
    if chemin:
        try:
            import music, ui as _ui, time as _t
            if _ui.FAST:
                music.couper_voix(50)
            else:
                limite = _t.time() + 25
                while music.voix_en_cours() and _t.time() < limite:
                    _t.sleep(0.05)
                _t.sleep(0.35)
        except Exception:
            pass


NOMS_FACTIONS = {
    "ceddos":    "Les Ceddos de Watt",
    "marabouts": "L'Ordre de Thierno Kounta",
    "sans_nom":  "Les Sans-nom de Ndéye Fatou",
    "rab":       "Les Rab",
}


def _min(nom):
    """« Les Ceddos de Watt » -> « les Ceddos de Watt » (en milieu de phrase)."""
    return nom[:1].lower() + nom[1:] if nom.startswith(("Les ", "L'")) else nom


def _de(nom):
    """« de » + nom : « des Ceddos de Watt », « de l'Ordre de Thierno Kounta »."""
    if nom.startswith("Les "):
        return "des " + nom[4:]
    if nom.startswith("L'"):
        return "de l'" + nom[2:]
    return "de " + nom

OBJECTIFS_ENQUETE_AUTO = {
    "commandant_ibrahima": 0,
    "servante_rokhaya":    1,
}

# Objectifs cochés par le JSON (coche_objectif.apres) une fois toutes les questions posées, pas à la première.
OBJECTIFS_PAR_APRES = {"servante_rokhaya"}

RESTRICTIONS_FACTION = {
    "ceddos":    ["Marabout"],
    "marabouts": ["Ceddo"],
    "sans_nom":  [],
    "rab":       [],
}


DUREES_EFFET = {"samba_lore_1": 20, "samba_lore_2": 20, "samba_lore_3": 25,
                "boutique": 4, "vendre": 4, "boutique_thierno_gratuit": 3, "donner_repas": 4}


class PNJ:
    def __init__(self, cle, data):
        self.cle = cle
        self.nom = data["nom"]
        self.nom_initial = data["nom"]                 # le nom peut changer (Ibou libéré) : la liste des présents l'ignore alors
        self.zone = data["zone"]
        self.relation = data["relation"]
        self.faction = data["faction"]
        self.dialogues = data["dialogues"]
        self.options_utilisees = {}
        self.restriction_classe = data.get("restriction_classe", [])
        self.dialogue_classe_hostile = data.get("dialogue_classe_hostile", {})
        self.voix = data.get("voix")
        self.zone_jour = data["zone"]
        self._gestionnaire = None

    def est_hostile_a_classe(self, personnage):
        return personnage.classe in self.restriction_classe

    def obtenir_dialogue_actuel(self):
        return self.dialogues.get(self.relation, {})

    def _evaluer_condition(self, option, personnage, gq, monde, inventaire=None):
        """Retourne True si l'option doit être affichée selon sa condition."""
        cond = option.get("condition")
        if not cond:
            return True
        if "&" in cond:    # plusieurs conditions : toutes doivent être vraies
            return all(self._evaluer_condition({"condition": c}, personnage, gq, monde, inventaire)
                       for c in cond.split("&"))
        if cond.startswith("indice:") or cond.startswith("sans_indice:"):
            mot = cond.split(":", 1)[1].lower()
            if mot == "sokhna":     # le nom n'est « connu » qu'à la fin de l'Acte 2
                import utils
                return utils.NOM_SOKHNA_CONNU if cond.startswith("indice:") else not utils.NOM_SOKHNA_CONNU
            journal = getattr(gq, "_journal", None)
            present = any(mot in i["texte"].lower() for i in journal.indices) if journal else False
            return present if cond.startswith("indice:") else not present
        if cond.startswith("relation_min:"):
            ordre = ["Inconnu", "Méfiant", "Neutre", "Confiant", "Allié"]
            mini = cond.split(":", 1)[1]
            return ordre.index(self.relation) >= ordre.index(mini) if self.relation in ordre else False
        if cond == "deja_parle":
            return getattr(self, "_nb_discussions", 0) > 0
        if cond == "sans_flag:tissu_achete":
            return not getattr(personnage, "_tissu_samba_achete", False)
        if cond == "trois_chefs_rencontres":
            if gq and (gq.est_terminee("choisir_faction")):
                return True
            if gq and "choisir_faction" in gq.quetes_actives:
                objs = gq.quetes_actives["choisir_faction"]["quete"]["objectifs"]
                manquants = [i for i, o in enumerate(objs[:3]) if not o.get("complete")]
                return not manquants      # l'offre n'apparaît qu'après avoir rencontré les trois chefs
            return False
        if cond.startswith("classe_non:"):
            return personnage.classe != cond.split(":", 1)[1]
        if cond.startswith("flag:"):
            return cond[5:] in getattr(personnage, "_flags_dlg", set())
        if cond.startswith("sans_flag:") and cond != "sans_flag:tissu_achete":
            return cond[10:] not in getattr(personnage, "_flags_dlg", set())
        if cond.startswith("faction_non:"):
            return getattr(personnage, "faction", None) != cond[len("faction_non:"):]
        if cond == "sans_duel_gagne":
            return not getattr(personnage, "_duel_demba", False)
        if cond in ("lettre_portee", "lettre_inconnue"):
            import ndeye
            remise = bool(ndeye.H(personnage).get("lettre_remise"))
            if cond == "lettre_portee":
                return bool(inventaire and inventaire.possede("lettre_scellee")) and not remise
            return bool(inventaire) and not remise and not ndeye.lettre_lue_ou_prise(personnage, inventaire)
        if cond == "duel_gagne":
            return bool(getattr(personnage, "_duel_demba", False))
        if cond.startswith("offre_faction:"):
            fac = cond.split(":", 1)[1]
            if getattr(personnage, "faction", None):          # déjà engagé : l'offre n'a plus lieu d'être
                return False
            return fac not in getattr(personnage, "factions_refusees", set())
        if cond == "histoire_a_ecouter":
            # Récit du Cayor : une fois seulement ; la demande de tissu n'est dite qu'une fois
            if gq and (gq.est_terminee("lore_cayor_1")):
                return False
            if gq and "lore_cayor_1" in gq.quetes_actives:
                objs = gq.quetes_actives["lore_cayor_1"]["quete"]["objectifs"]
                if len(objs) > 1 and objs[1].get("complete"):
                    return False
            return getattr(personnage, "_tissu_samba_achete", False) or not getattr(personnage, "_tissu_demande", False)
        if cond.startswith("zone:"):
            return personnage.zone_actuelle == cond[len("zone:"):]
        if cond.startswith("sans_zone:"):
            return personnage.zone_actuelle != cond[len("sans_zone:"):]
        if cond.startswith("avant_acte:"):
            return getattr(personnage, "acte", 1) < int(cond[len("avant_acte:"):])
        if cond.startswith("sans_possede:"):
            return not (inventaire and inventaire.possede(cond[len("sans_possede:"):]))
        if cond.startswith("possede:"):
            return bool(inventaire and inventaire.possede(cond[len("possede:"):]))
        if cond == "escorte_au_fleuve":
            return bool(getattr(personnage, "_escorte_active", False)
                        and personnage.zone_actuelle == "bords_fleuve")
        if cond.startswith("quete_active:"):
            cle_q = cond[len("quete_active:"):]
            return gq.est_active(cle_q) if gq else False
        if cond.startswith("quete_absente:"):
            cle_q = cond[len("quete_absente:"):]
            return not (gq.est_active(cle_q) or gq.est_terminee(cle_q)) if gq else True
        if cond.startswith("quete_terminee:"):
            cle_q = cond[len("quete_terminee:"):]
            return gq.est_terminee(cle_q) if gq else False
        if cond.startswith("faction:"):
            return getattr(personnage, "faction", None) == cond[len("faction:"):]
        if cond.startswith("acte:"):
            return getattr(personnage, "acte", 1) >= int(cond[len("acte:"):])
        if cond.startswith("objectif_complete:"):
            parts = cond.split(":")
            if len(parts) == 3:
                cle_q, idx_str = parts[1], parts[2]
                if gq and cle_q in gq.quetes_actives:
                    obj = gq.quetes_actives[cle_q]["quete"]["objectifs"]
                    return int(idx_str) < len(obj) and obj[int(idx_str)].get("complete", False)
            return False
        if cond.startswith("objectif_incomplet:"):
            _, cle_q, idx_str = cond.split(":")
            if gq and cle_q in gq.quetes_actives:
                obj = gq.quetes_actives[cle_q]["quete"]["objectifs"]
                return int(idx_str) < len(obj) and not obj[int(idx_str)].get("complete", False)
            return False
        if cond == "prison_visitee":
            return monde.zones.get("prison_royale", {}).get("visite", False) if monde else False
        if cond == "ingredients_a_acheter":      # l'offre disparaît une fois les ingrédients achetés
            if getattr(personnage, "_ingredients_achetes", False):
                return False
            if gq and "nourrir_ibou" in gq.quetes_actives:
                obj = gq.quetes_actives["nourrir_ibou"]["quete"]["objectifs"]
                return len(obj) > 1 and obj[0].get("complete", False) and not obj[1].get("complete", False)
            return False
        if cond == "ingredients_achetes":
            return getattr(personnage, "_ingredients_achetes", False)
        return True

    def _options_quete(self, personnage, gq, monde, inventaire=None):
        """Retourne les options de la relation Quête filtrées par condition."""
        quete_bloc = self.dialogues.get("Quête", {})
        if not quete_bloc:
            return []
        toutes = quete_bloc.get("options", [])
        utilisees = self.options_utilisees.get("Quête", set())
        resultat = []
        for o in toutes:
            if not self._evaluer_condition(o, personnage, gq, monde, inventaire):
                continue
            est_permanent = o.get("permanent") or o.get("exclusif_permanent")
            est_boutique = o.get("effet") in (
                "boutique", "vendre", "boutique_thierno", "boutique_thierno_gratuit",
                "donner_repas", "acheter_ingredient", "acheter_tissu_samba"
            )
            if not est_permanent and not est_boutique:
                if o["texte"] in utilisees:
                    continue
            if o.get("apres_options"):
                deja = set().union(*self.options_utilisees.values()) if self.options_utilisees else set()
                if not all(x in deja for x in o["apres_options"]):
                    continue
            if o.get("par_conversation") and o["texte"] in getattr(self, "_utilisees_conv", set()):
                continue
            resultat.append(o)
        return resultat

    def obtenir_options(self, personnage, gq=None, monde=None, inventaire=None):
        """Options du dialogue normal + options Quête insérées avant Ma gui dem."""
        dialogue = self.obtenir_dialogue_actuel()
        if not dialogue:
            return []
        toutes = list(dialogue.get("options", []))
        exclusives = dialogue.get("options_exclusives", {})
        # Options exclusives : classe, RACE ou genre du personnage (clés insensibles à la casse)
        profil = {str(personnage.classe).lower(), str(personnage.race).lower(), str(personnage.genre).lower()}
        for cle_excl, opt_excl in exclusives.items():
            if cle_excl.lower() in profil:
                toutes.append(opt_excl)

        utilisees = self.options_utilisees.get(self.relation, set())
        normales = []
        quitter_opt = None
        for o in toutes:
            if o.get("effet") == "quitter":
                quitter_opt = o
                continue
            if not self._evaluer_condition(o, personnage, gq, monde, inventaire):
                continue
            est_permanent = o.get("permanent") or o.get("exclusif_permanent")
            est_boutique = o.get("effet") in (
                "boutique", "vendre", "boutique_thierno", "boutique_thierno_gratuit",
                "donner_repas", "acheter_ingredient"
            )
            if o.get("effet") == "epreuve":
                # une épreuve reste proposée tant qu'elle n'a pas réussi (l'échec dure jusqu'à demain)
                vu = (getattr(personnage, "_epreuves", None) or {}).get(f"{self.cle}:{o.get('texte', '')[:30]}", {})
                if vu.get("issue") in ("reussite", "partiel") and o.get("une_fois", True):
                    continue
            elif not est_permanent and not est_boutique:
                if o["texte"] in utilisees:
                    continue
            if o.get("apres_options"):
                deja = set().union(*self.options_utilisees.values()) if self.options_utilisees else set()
                if not all(x in deja for x in o["apres_options"]):
                    continue
            if o.get("par_conversation") and o["texte"] in getattr(self, "_utilisees_conv", set()):
                continue
            normales.append(o)

        # Ordre logique : les « suites » (progression de la relation, dernière question)
        # ne sont proposées qu'une fois épuisées les questions d'information du palier.
        if any(self._est_contenu(o) for o in normales):
            normales = [o for o in normales if not self._est_suite(o)]

        # Insérer les options Quête avant Ma gui dem
        options_quete = self._options_quete(personnage, gq, monde, inventaire)

        resultat = normales + options_quete
        if quitter_opt:
            resultat.append(quitter_opt)
        return resultat

    @staticmethod
    def _est_suite(option):
        """Option qui vient « après » : faire progresser la relation, ou question de clôture permanente."""
        e = str(option.get("effet", ""))
        return e.startswith("relation") or (option.get("permanent") and e == "info")

    @staticmethod
    def _est_contenu(option):
        """Question d'information ou don d'objet, à épuiser avant les suites."""
        return (option.get("effet") in ("info", "objet")
                and not option.get("permanent") and not option.get("exclusif_permanent"))

    def marquer_option_utilisee(self, option, depuis_quete=False):
        bucket = "Quête" if depuis_quete else self.relation
        if option.get("exclusif_permanent") or option.get("permanent"):
            return
        if option.get("effet") in (
            "boutique", "vendre", "boutique_thierno", "boutique_thierno_gratuit",
            "quitter", "donner_repas", "acheter_ingredient", "acheter_tissu_samba"
        ):
            return
        if bucket not in self.options_utilisees:
            self.options_utilisees[bucket] = set()
        self.options_utilisees[bucket].add(option["texte"])

    def ameliorer_relation(self):
        ordre = ["Inconnu", "Méfiant", "Neutre", "Confiant", "Allié"]
        if self.relation in ordre:
            idx = ordre.index(self.relation)
            if idx < len(ordre) - 1:
                ancienne = self.relation
                self.relation = ordre[idx + 1]
                try:
                    from music import jouer_son; jouer_son("up")
                except Exception:
                    pass
                afficher_lent(
                    f"  → Relation avec {self.nom} : {ancienne} → {self.relation}",
                    Fore.YELLOW
                )

    def degrader_relation_trahison(self, personnage):
        self.relation = "Méfiant"
        personnage._relations_trahies = getattr(personnage, "_relations_trahies", set())
        personnage._relations_trahies.add(self.cle)
        afficher_lent(
            f"  → {self.nom} sait que tu l'as trahi. Sa confiance est perdue à jamais.",
            Fore.RED, delai=0.03
        )

    def _rien_a_dire(self):
        """Fin de discussion sans option utile : le PNJ le dit, puis Entrée avant de revenir à la zone."""
        import ui as _ui, os as _os
        titres = ("Prisonnier", "Prisonnière", "Commandant", "Servante", "Aubergiste", "Marchande", "Marchand",
                  "Forgeron", "Pêcheur", "Gardien", "Garde", "Griot")
        mots = self.nom.split()
        court = " ".join(mots[1:]) if len(mots) > 1 and mots[0] in titres else self.nom
        afficher_lent(f"  {court} n'a rien de plus à te dire pour l'instant.", Fore.WHITE)
        _ui.entree_pour_continuer()

    def _reaction(self, option):
        """Réplique du PNJ qui répond à ce que tu viens de dire, avant que la relation ne change."""
        n = option.get("narration")
        if n and option.get("effet", "").startswith("relation"):      # geste muet : on raconte avant la réplique
            afficher_lent("  " + n, Fore.YELLOW, 0.03)
            afficher_message("", Fore.WHITE)
        r = option.get("reaction")
        if r:
            afficher_lent(f"  {self.nom} : \"{r}\"", Fore.WHITE, 0.03)
            afficher_message("", Fore.WHITE)

    def _epreuve(self, option, personnage, inventaire, journal, gq, monde=None):
        """Test de compétence visible : d20 + modificateur contre un DD. Trois issues, l'échec dure jusqu'à demain."""
        import random
        try:
            import temps
            jour = temps.jour_de(personnage)
        except Exception:
            jour = 1
        vus = getattr(personnage, "_epreuves", None)
        if vus is None:
            vus = personnage._epreuves = {}
        cle = f"{self.cle}:{option.get('texte', '')[:30]}"
        if vus.get(cle, {}).get("jour") == jour and vus[cle].get("issue") == "echec":
            afficher_lent(f"  {self.nom} ne veut plus rien dire sur ce sujet aujourd'hui. Reviens demain.", Fore.YELLOW, 0.03)
            return
        if vus.get(cle, {}).get("issue") in ("reussite", "partiel") and option.get("une_fois", True):
            afficher_lent(f"  {self.nom} : \"Je t'ai déjà dit ce que je savais.\"", Fore.WHITE, 0.03)
            return
        stat = option.get("stat", "CHR")
        dd = int(option.get("dd", 12))
        mod = personnage.calculer_modificateur(stat)
        tentative = option.get("tentative") or {
            "CHR": "Tu choisis tes mots avec soin et tu souris.",
            "SAG": "Tu observes, tu écoutes ce qui n'est pas dit.",
            "DEX": "Tu agis vite, sans bruit.",
            "FOR": "Tu te fais plus imposant et tu bombes le torse.",
        }.get(stat, "Tu tentes ta chance.")
        afficher_lent("  " + tentative, Fore.YELLOW, 0.03)        # d'abord la narration de la tentative
        jet = random.randint(1, 20)
        total = jet + mod
        if total >= dd:
            issue = "reussite"
        elif total >= dd - 3:
            issue = "partiel"
        else:
            issue = "echec"
        vus[cle] = {"jour": jour, "issue": issue}          # le dé ne s'affiche plus : le résultat se lit dans la narration
        if issue == "reussite":
            if getattr(personnage, "_flags_dlg", None) is None:
                personnage._flags_dlg = set()
            personnage._flags_dlg.add(f"reussi_{self.cle}")     # une réussite débloque une suite utile
        suite = option.get(issue)
        if suite:
            self.appliquer_effet(suite, personnage, inventaire, journal, gq, monde)

    def appliquer_effet(self, option, personnage, inventaire, journal, gq, monde=None):
        effet = option["effet"]
        depuis_quete = option in self._options_quete(personnage, gq, monde, inventaire)

        match effet:
            case "relation+":
                self._reaction(option)
                self.ameliorer_relation()

            case "relation++":
                self._reaction(option)
                # Double progression, mais JAMAIS au-delà de « Confiant » : l'alliance
                # (Allié) se gagne par des étapes d'histoire, et le niveau Confiant
                # porte les choix de faction.
                self.ameliorer_relation()
                if self.relation != "Confiant":
                    self.ameliorer_relation()

            case "info":
                if option.get("identifie") == "gris_gris_1" and inventaire is not None:
                    personnage.amulette_identifiee = True
                    if "gris_gris_1" in inventaire.catalogue:
                        inventaire.catalogue["gris_gris_1"]["nom"] = "Gris-gris — Premier"
                info = option.get("info", "")
                note = option.get("note")
                if option.get("pose_flag"):
                    if getattr(personnage, "_flags_dlg", None) is None:
                        personnage._flags_dlg = set()
                    personnage._flags_dlg.add(option["pose_flag"])
                if option.get("narration"):                  # le PNJ se tait : texte narratif, sans guillemets ni voix
                    afficher_lent("  " + option["narration"], Fore.YELLOW, 0.03)
                else:
                    afficher_lent(f"  {self.nom} : \"{info}\"", Fore.WHITE, 0.03)
                if note and journal:
                    pause(0.8)
                    journal.ajouter_indice(note, self.zone)
                if gq:
                    co = option.get("coche_objectif")
                    if co:
                        # « apres » : l'objectif n'est coché qu'une fois TOUTES ces questions posées (ordre libre)
                        deja = set().union(*self.options_utilisees.values()) if self.options_utilisees else set()
                        deja.add(option.get("texte"))
                        if all(x in deja for x in co.get("apres", [])):
                            gq.completer_objectif(co["quete"], co["index"])
                    if self.cle in OBJECTIFS_ENQUETE_AUTO and self.cle not in OBJECTIFS_PAR_APRES and gq.est_active("enquete_meurtre"):
                        idx = OBJECTIFS_ENQUETE_AUTO[self.cle]
                        data = gq.quetes_actives["enquete_meurtre"]
                        objs = data["quete"]["objectifs"]
                        if idx < len(objs) and not objs[idx].get("complete"):
                            gq.completer_objectif("enquete_meurtre", idx)
                    if note and "sokhna" in (note or "").lower() and self.cle == "prisonnier_ibou":
                        _cocher_ibou_enquete(gq)
                        _verifier_identification(journal, gq)
                    if gq.est_active("lore_cayor_2"):
                        data_l2 = gq.quetes_actives["lore_cayor_2"]
                        obj_l2 = data_l2["quete"]["objectifs"]
                        if not obj_l2[0].get("complete") and self.cle in OBJECTIFS_ENQUETE_AUTO:
                            gq.completer_objectif("lore_cayor_2", 0)

            case "objet":
                cle_objet = option.get("objet")
                if cle_objet and inventaire:
                    inventaire.ajouter(cle_objet)

            case "don_or":
                montant = int(option.get("montant", 10))
                cq, ci = option.get("quete"), option.get("index", 1)
                if personnage.or_pieces < montant:
                    afficher_lent(f"  Il te faut {montant} pièces d'or.", Fore.RED, delai=0.03)
                else:
                    personnage.or_pieces -= montant
                    afficher_lent(f"  Tu remets {montant} pièces d'or.", Fore.GREEN, delai=0.03)
                    afficher_lent(f"  {option.get('reaction') or self.nom + ' hoche la tête.'}", Fore.WHITE, delai=0.03)
                    personnage._rafraichir_hud()
                    if gq and cq:
                        gq.completer_objectif(cq, ci)

            case "faction":
                _gerer_choix_faction(option, personnage, inventaire, journal, gq)

            case "duel_honneur":
                from combat import combat as _lancer_combat
                afficher_lent("  Demba Watt : \"Un Ceddo qui demande le Ngor ? Alors montre-moi ton cœur.\"", Fore.WHITE, 0.03)
                afficher_lent("  Vous vous mesurez au corps à corps — jusqu'à ce que l'un des deux cède.", Fore.YELLOW, 0.03)
                res = _lancer_combat(personnage, "duel_demba", inventaire)
                if res == "victoire":
                    afficher_lent("  Demba Watt s'essuie la bouche et sourit. \"Tu as du cœur, soldat.\"", Fore.GREEN, 0.03)
                    if not getattr(personnage, "_duel_demba", False):
                        personnage._duel_demba = True
                        if journal:
                            journal.ajouter_indice("Duel d'honneur gagné contre Demba Watt — il me respecte", self.zone)
                        self.ameliorer_relation()
                elif res == "duel_perdu":
                    afficher_lent("  Demba Watt : \"Reviens quand tu auras plus de souffle. Le Ngor ne s'offre pas.\"", Fore.WHITE, 0.03)
                    if getattr(personnage, "_flags_dlg", None) is None:
                        personnage._flags_dlg = set()
                    personnage._flags_dlg.add("duel_demba_perdu")

            case "remettre_lettre":
                import ndeye
                ndeye.remise_en_dialogue(self, personnage, inventaire, journal, gq)

            case "refus_faction":
                _refuser_faction(option, personnage, journal, gq)

            case "quete":
                cle_quete = option.get("quete")
                if cle_quete and gq:
                    info = option.get("info")
                    if info:
                        afficher_lent(f"  {self.nom} : \"{info}\"", Fore.WHITE, 0.03)
                    note = option.get("note")
                    if note and journal:
                        journal.ajouter_indice(note, self.zone)
                    gq.activer_quete(cle_quete)
                    if cle_quete == "escorte_baye_ibou":
                        personnage._escorte_active = True       # Baye Mor te suit

            case "epreuve":
                self._epreuve(option, personnage, inventaire, journal, gq, monde)

            case "boutique":
                _ouvrir_boutique(option, personnage, inventaire)

            case "boutique_thierno_gratuit":
                _ouvrir_boutique_thierno_gratuit(option, personnage, inventaire)

            case "vendre":
                _ouvrir_vente(personnage, inventaire)

            case "acheter_ingredient":
                _acheter_ingredient(option, personnage, inventaire, gq)

            case "acheter_tissu_samba":
                _acheter_tissu_samba(personnage, inventaire, gq, self)

            case "mariama_info_repas":
                if gq and gq.est_active("nourrir_ibou"):
                    gq.completer_objectif("nourrir_ibou", 0)
                afficher_lent(
                    f"  Mariama : \"Un prisonnier ? Le pauvre... Apporte-moi les ingrédients "
                    f"de chez Mame Diarra (15 or) et je prépare un repas chaud.\"",
                    Fore.WHITE, 0.03
                )

            case "donner_repas_mariama":
                _donner_repas_mariama(personnage, inventaire, gq)

            case "donner_repas":
                _donner_repas_ibou(personnage, inventaire, gq, self)

            case "annoncer_arrestation":
                _annoncer_arrestation(personnage, journal, gq, self)

            case "ibrahima_ibou_sequence":
                _ibrahima_ibou_sequence(personnage, inventaire, journal, gq, self)

            case "colis_livre":
                info = option.get("info", "")
                afficher_lent(f"  {self.nom} : \"{info}\"", Fore.WHITE, 0.03)
                if gq and gq.est_active("contrats_marche"):
                    gq.completer_objectif("contrats_marche", 0)

            case "colis_confirme":
                afficher_lent(
                    f"  {self.nom} : \"Excellent ! Voilà ta récompense.\"",
                    Fore.WHITE, 0.03
                )
                if gq and gq.est_active("contrats_marche"):
                    gq.completer_objectif("contrats_marche", 1)

            case "samba_lore_1":
                _samba_lore_1(personnage, inventaire, journal, gq, self)

            case "samba_lore_2":
                _samba_lore_2(personnage, journal, gq, self)

            case "samba_lore_3":
                _samba_lore_3(personnage, journal, gq, self)

            case "birane_combat":
                _birane_combat(personnage, inventaire, journal, gq, self)
                return "fin"   # le dialogue se termine avec le combat

            case "escorte_terminer":
                afficher_lent(
                    "  Baye Mor sort sa bourse avec un large sourire. \"Waaw ! On est arrivés. "
                    "Tu mérites chaque pièce.\"", Fore.WHITE, 0.03)
                personnage._escorte_active = False
                if gq and gq.est_active("escorte_baye_ibou"):
                    gq.completer_objectif("escorte_baye_ibou", 1)
                    gq.completer_objectif("escorte_baye_ibou", 2)   # la récompense vient de la quête
                self.zone = "place_marche"                           # Baye repart au Marché

            case "message_kofi":
                afficher_lent(f"  {self.nom} : \"Un message de Pape Samb ? Donne. Merci, soldat.\"", Fore.WHITE, 0.03)
                if getattr(personnage, "_flags_dlg", None) is None:
                    personnage._flags_dlg = set()
                personnage._flags_dlg.add("message_livre")
                if gq and gq.est_active("courses_marche"):
                    gq.completer_objectif("courses_marche", 1)

            case "courses_confirme":
                afficher_lent("  Pape Samb : \"Parfait ! Voilà ta paie. Reviens me voir si tu veux d'autre travail.\"",
                              Fore.WHITE, 0.03)
                if gq and gq.est_active("courses_marche"):
                    gq.completer_objectif("courses_marche", 2)

            case "carnet_rendu":
                afficher_lent("  Mariama : \"Mon carnet ! Ah merci, tu me sauves la mise. Tiens, prends ça.\"",
                              Fore.WHITE, 0.03)
                inventaire.retirer("carnet_comptes")
                if gq and not gq.est_active("objets_perdus") and not gq.est_terminee("objets_perdus"):
                    gq.activer_quete("objets_perdus", silencieux=True)   # carnet trouvé avant d'avoir accepté : la quête se clôt d'un coup
                if gq and gq.est_active("objets_perdus"):
                    for _i in (0, 1, 2):
                        gq.completer_objectif("objets_perdus", _i)

            case "rendre_objet":
                info = option.get("info")
                if info:
                    afficher_lent(f"  {self.nom} : \"{info}\"", Fore.WHITE, 0.03)
                if option.get("note") and journal:
                    journal.ajouter_indice(option["note"], self.zone)
                inventaire.retirer(option["objet"])
                if gq and gq.est_active(option["quete"]):
                    gq.completer_objectif(option["quete"], option["index"])

            case "quitter":
                return "quitter"

        return "ok"

    def parler(self, personnage, inventaire, journal, gq, monde=None):
        import temps
        _CTX["pnj"], _CTX["perso"] = self, personnage
        try:
            return self._parler(personnage, inventaire, journal, gq, monde)
        finally:
            _CTX["pnj"] = _CTX["perso"] = None

    def _parler(self, personnage, inventaire, journal, gq, monde=None):
        import temps
        if self.cle == "prisonnier_ibou" and gq and gq.est_terminee("liberer_ibou"):
            self.nom = "Ibou"                              # il n'est plus prisonnier
        if getattr(personnage, "compte_actif", False) and not temps.est_ouvert(self.cle, personnage):
            h = temps.horaires().get(self.cle, (7, 19))
            afficher_message(f"  {self.nom} a fermé pour la nuit. (Ouvert de {h[0]}h à {h[1]}h.)", Fore.YELLOW)
            return
        try:                                    # la musique du lieu où se trouve ce personnage
            from music import musique_de_zone, musique_zone_actuelle
            if self.zone and musique_zone_actuelle() != self.zone:
                musique_de_zone(self.zone)
        except Exception:
            pass
        try:
            from music import jouer_son_alea
            if self.voix:
                jouer_son_alea(self.voix, 0.8)
        except Exception:
            pass
        if not self.est_hostile_a_classe(personnage):
            self._utilisees_conv = set()
            try:
                _opts = self.obtenir_options(personnage, gq, monde, inventaire)
            except Exception:
                _opts = [1]
            if not _opts or all(o.get("effet") == "quitter" for o in _opts):
                # rien à dire : une seule ligne, sans en-tête de discussion ni séparateurs
                afficher_message("", Fore.WHITE)
                self._rien_a_dire()
                return
        afficher_separateur()
        afficher_lent(f"  Discussion avec {self.nom}", Fore.YELLOW, delai=0.04)
        afficher_separateur()

        if self.est_hostile_a_classe(personnage):
            if self.faction:
                personnage.factions_refusees.add(self.faction)
            dialogue_hostile = self.dialogue_classe_hostile.get(personnage.classe, "")
            if dialogue_hostile:
                afficher_lent(f"  {dialogue_hostile}", Fore.RED, delai=0.03)
            if gq and self.cle == "thierno_kounta":
                if gq.est_active("choisir_faction"):
                    data = gq.quetes_actives["choisir_faction"]
                    objs = data["quete"]["objectifs"]
                    if len(objs) > 1 and not objs[1].get("complete"):
                        gq.completer_objectif("choisir_faction", 1)
            afficher_separateur()
            return

        # Vérifier trahison
        relations_trahies = getattr(personnage, "_relations_trahies", set())
        if self.cle in relations_trahies and self.relation != "Méfiant":
            self.relation = "Méfiant"

        relation_affichee = None
        self._utilisees_conv = set()
        while True:
            dialogue = self.obtenir_dialogue_actuel()
            if not dialogue:
                afficher_lent("Ce personnage n'a rien à dire.", Fore.WHITE)
                break

            if self.relation != relation_affichee:
                texte_intro = dialogue["texte"]
                for alt in dialogue.get("textes_alt", []):
                    if self._evaluer_condition(alt, personnage, gq, monde, inventaire):
                        texte_intro = alt["texte"]
                        break
                afficher_lent(texte_intro, Fore.WHITE, 0.03)
                afficher_message("", Fore.WHITE)
                relation_affichee = self.relation

            options = self.obtenir_options(personnage, gq, monde, inventaire)
            if not options or all(o.get("effet") == "quitter" for o in options):
                self._rien_a_dire()
                break

            for i, o in enumerate(options, 1):
                afficher_lent(f"  {i}. {o['texte']}", Fore.GREEN, delai=0.02)

            choix = demander_commande()
            option_choisie = None
            if choix.isdigit():
                idx = int(choix) - 1
                if 0 <= idx < len(options):
                    option_choisie = options[idx]
            else:
                # Texte libre : au moins 3 lettres (évite qu'un « n » ou un « o » tapé par
                # erreur choisisse la première réplique contenant cette lettre)
                if len(choix.strip()) >= 3:
                    for o in options:
                        if choix.lower() in o["texte"].lower():
                            option_choisie = o
                            break

            if option_choisie is None:
                afficher_message("Choix invalide.", Fore.RED)
                continue

            afficher_message("", Fore.WHITE)
            _t = option_choisie['texte']
            if _t.lstrip().startswith("(") or _t.split(" — ")[0].isalpha():     # geste ou action : pas de « Nom : » devant
                afficher_lent(f"  {_t}", Fore.GREEN, delai=0.02)
            else:
                afficher_lent(f"  {personnage.nom} : {_t}", Fore.GREEN, delai=0.02)
            afficher_message("", Fore.WHITE)

            # Déterminer si c'est une option Quête
            depuis_quete = option_choisie in self._options_quete(personnage, gq, monde, inventaire)

            resultat = self.appliquer_effet(option_choisie, personnage, inventaire, journal, gq, monde)
            self.marquer_option_utilisee(option_choisie, depuis_quete=depuis_quete)
            try:
                minutes = option_choisie.get("duree") or DUREES_EFFET.get(option_choisie.get("effet"))
                if not minutes:
                    minutes = 2 if len(option_choisie.get("info") or "") > 160 else 1
                temps.avancer_minutes(personnage, minutes, self._gestionnaire)
            except Exception:
                pass
            if option_choisie.get("par_conversation"):
                self._utilisees_conv.add(option_choisie["texte"])

            if resultat == "fin":
                break
            if resultat == "quitter":
                afficher_message("", Fore.WHITE)
                afficher_lent(f"  {self.nom} tourne le regard.", Fore.WHITE, delai=0.03)
                import ui as _ui
                _ui.entree_pour_continuer()
                break
            afficher_message("", Fore.WHITE)          # une ligne d'air avant le menu suivant

        self._nb_discussions = getattr(self, "_nb_discussions", 0) + 1


# ══════════════════════════════════════════════════════════════════
# ── Fonctions d'effets spéciaux ───────────────────────────────────
# ══════════════════════════════════════════════════════════════════

def _acheter_tissu_samba(personnage, inventaire, gq, pnj_mame):
    """Achat du tissu pour Samba Laobé — dans la conversation."""
    if getattr(personnage, "_tissu_samba_achete", False):
        afficher_lent(
            f"  {pnj_mame.nom} : \"Tu as déjà pris le tissu pour Samba.\"",
            Fore.WHITE, 0.03
        )
        return
    cout = 5
    afficher_lent(
        f"  {pnj_mame.nom} : \"Du tissu pour Samba Laobé ? "
        f"J'en ai de beau. {cout} pièces d'or.\"",
        Fore.WHITE, 0.03
    )
    afficher_lent(f"  Cela coûte {cout} or. Accepter ? (O/N)", Fore.YELLOW, delai=0.02)
    rep = demander_commande()
    if rep in ("o", "oui"):
        if personnage.or_pieces < cout:
            afficher_lent("  Mame Diarra : \"Sans pièces, pas de tissu. Reviens quand tu auras 5 or.\"", Fore.WHITE, 0.03)
            return
        personnage.or_pieces -= cout
        personnage._tissu_samba_achete = True
        afficher_lent("  Tu reçois le tissu. Retourne voir Samba Laobé.", Fore.GREEN, delai=0.02)
        if inventaire is not None:
            inventaire.ajouter("tissu_samba")
    else:
        afficher_lent("  Tu repars sans le tissu.", Fore.WHITE)

def _acheter_ingredient(option, personnage, inventaire, gq):
    cout = option.get("cout", 15)
    info = option.get("info", "")
    if getattr(personnage, "_ingredients_achetes", False):
        afficher_lent("  Tu as déjà acheté les ingrédients.", Fore.YELLOW)
        return
    afficher_lent(f"  Marchande Mame Diarra : \"{info}\"", Fore.WHITE, 0.03)
    afficher_lent(f"  Cela coûte {cout} or. Accepter ? (O/N)", Fore.YELLOW)
    rep = demander_commande()
    if rep in ("o", "oui"):
        if personnage.or_pieces < cout:
            afficher_lent("  Marchande Mame Diarra : \"Sans pièces, pas d'ingrédients. Reviens quand tu auras "
                          f"{cout} or.\"", Fore.WHITE, 0.03)
            afficher_lent(f"  Tu n'as pas assez d'or ({personnage.or_pieces}/{cout}).", Fore.RED)
            afficher_lent("  (Mame Diarra a peut-être un petit service rémunéré à te confier. Tu peux aussi vendre un objet à Tëgg Moussa.)", Fore.YELLOW)
            return
        personnage.or_pieces -= cout
        afficher_lent("  Tu paies et reçois les ingrédients.", Fore.GREEN)
        personnage._ingredients_achetes = True
        if gq and gq.est_active("nourrir_ibou"):
            gq.completer_objectif("nourrir_ibou", 1)
    else:
        afficher_lent("  Tu repars sans les ingrédients.", Fore.WHITE)

def _donner_repas_mariama(personnage, inventaire, gq):
    """Mariama remet le repas si les ingrédients ont été achetés."""
    if not getattr(personnage, "_ingredients_achetes", False):
        afficher_lent(
            "  Mariama : \"Apporte d'abord les ingrédients de chez Mame Diarra.\"",
            Fore.WHITE, 0.03
        )
        return
    if inventaire.possede("repas_ibou"):
        afficher_lent(
            "  Mariama : \"Tu as déjà le repas. Va le donner à Ibou.\"",
            Fore.WHITE, 0.03
        )
        return
    afficher_lent("  Mariama : \"Donne-moi ça. Assieds-toi, ce sera prêt dans un instant.\"", Fore.WHITE, 0.03)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Elle disparaît derrière le comptoir. Le riz mijote, le poisson séché grésille, une odeur "
                  "d'oignon et de piment envahit la salle.", Fore.YELLOW, 0.03)
    pause(1.5)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Mariama : \"Voilà le repas chaud pour le prisonnier. Il est brûlant : dis-lui de manger avant "
                  "qu'il refroidisse.\"", Fore.WHITE, 0.03)
    inventaire.ajouter("repas_ibou")
    if gq and gq.est_active("nourrir_ibou"):
        gq.completer_objectif("nourrir_ibou", 2)

def _donner_repas_ibou(personnage, inventaire, gq, pnj_ibou):
    if inventaire.possede("repas_ibou"):
        inventaire.retirer("repas_ibou")
        afficher_lent("  Tu glisses le bol chaud à travers les barreaux.", Fore.WHITE, 0.03)
        afficher_lent("  Ibou mange en silence puis lève les yeux.", Fore.WHITE, 0.03)
        pause(1)
        pnj_ibou.ameliorer_relation()
        if gq:
            if gq.est_active("nourrir_ibou"):
                gq.completer_objectif("nourrir_ibou", 3)
    else:
        afficher_lent(
            "  Ibou : \"Je n'ai rien à te dire sans manger d'abord.\"",
            Fore.WHITE, 0.03
        )
        if getattr(personnage, "_ingredients_achetes", False):
            afficher_lent(
                "  Retourne à l'auberge récupérer le repas auprès de Mariama.",
                Fore.YELLOW
            )
        else:
            afficher_lent(
                "  Il faut obtenir un repas. Parle à l'Aubergiste Mariama.",
                Fore.YELLOW
            )

def _ibrahima_ibou_sequence(personnage, inventaire, journal, gq, pnj_ibrahima):
    nom = personnage.nom
    afficher_lent(
        f"  {pnj_ibrahima.nom} : \"Le libérer ? Un homme qui sème des rumeurs en pleine crise… "
        f"Pourquoi prendrais-je ce risque ? Donne-moi une raison.\"",
        Fore.WHITE, 0.03
    )
    pause(0.8)

    afficher_message("", Fore.WHITE)
    afficher_lent("  1. (Lui expliquer la situation)", Fore.GREEN, delai=0.02)
    afficher_lent('  2. "Ma gui dem."', Fore.GREEN, delai=0.02)
    if demander_commande() not in ("1", "expliquer"):
        return

    afficher_message("", Fore.WHITE)
    afficher_lent(f"  {nom} : (Lui expliquer la situation)", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        f"  {pnj_ibrahima.nom} : \"Ibou ? S'il a coopéré avec ton enquête... soit. Je lèverai "
        f"l'ordre de détention, mais avant, j'aimerais que tu fasses quelque chose pour moi.\"",
        Fore.WHITE, 0.03
    )
    pause(0.8)

    afficher_message("", Fore.WHITE)
    afficher_lent("  1. \"Quoi exactement ?\"", Fore.GREEN, delai=0.02)
    afficher_lent('  2. "Ma gui dem."', Fore.GREEN, delai=0.02)
    if demander_commande() not in ("1", "quoi"):
        return

    afficher_message("", Fore.WHITE)
    afficher_lent(f"  {nom} : \"Quoi exactement ?\"", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        f"  {pnj_ibrahima.nom} : \"J'ai eu vent d'une autre personne suspecte qui répand des "
        f"rumeurs et sème le désordre dans le royaume.\"",
        Fore.WHITE, 0.03
    )
    if journal:
        journal.ajouter_indice(
            "Ibrahima a vent d'un agitateur qui sème le désordre — lié à la Guilde",
            pnj_ibrahima.zone
        )
    pause(0.8)

    afficher_message("", Fore.WHITE)
    afficher_lent("  1. \"As-tu une idée de l'endroit où il peut se trouver ?\"", Fore.GREEN, delai=0.02)
    afficher_lent('  2. "Ma gui dem."', Fore.GREEN, delai=0.02)
    if demander_commande() not in ("1", "où", "ou"):
        return

    afficher_message("", Fore.WHITE)
    afficher_lent(
        f"  {nom} : \"As-tu une idée de l'endroit où il peut se trouver ?\"",
        Fore.GREEN, delai=0.02
    )
    afficher_message("", Fore.WHITE)
    afficher_lent(
        f"  {pnj_ibrahima.nom} : \"D'après mes sources, les rumeurs auraient commencé à se "
        f"propager au Quartier des Forgerons. Tu devrais commencer par là-bas.\"",
        Fore.WHITE, 0.03
    )
    if journal:
        journal.ajouter_indice(
            "Suspect sème le désordre au Quartier des Forgerons — piste d'Ibrahima",
            pnj_ibrahima.zone
        )
    pause(0.8)

    afficher_message("", Fore.WHITE)
    afficher_lent("  1. \"Baxna, je vais voir ce que je peux faire.\"", Fore.GREEN, delai=0.02)
    afficher_lent('  2. "Ma gui dem."', Fore.GREEN, delai=0.02)
    if demander_commande() not in ("1", "baxna", "ok"):
        return

    afficher_message("", Fore.WHITE)
    afficher_lent(f"  {nom} : \"Baxna, je vais voir ce que je peux faire.\"", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        f"  {pnj_ibrahima.nom} : \"Démal. Si tu l'arrêtes, à ton retour, je libérerai Ibou.\"",
        Fore.WHITE, 0.03
    )
    if gq:
        gq.activer_quete("apprehender_suspect")
        if gq.est_active("liberer_ibou"):
            gq.completer_objectif("liberer_ibou", 0)

def _annoncer_arrestation(personnage, journal, gq, pnj):
    """Tu annonces à Ibrahima que le suspect est arrêté : il lève l'ordre de détention d'Ibou."""
    afficher_lent(f"  {pnj.nom} : \"Birane est arrêté ? Bien. Un agitateur de moins. Tu as tenu parole : "
                  f"je lève l'ordre de détention d'Ibou. Il est libre.\"", Fore.WHITE, 0.03)
    if journal:
        journal.ajouter_indice("Ibrahima a levé l'ordre de détention d'Ibou — Ibou est libre", "palais_royal")
    if gq:
        gq.completer_objectif("apprehender_suspect", 3)
        if gq.est_active("liberer_ibou"):
            gq.completer_objectif("liberer_ibou", 1)

def _samba_lore_1(personnage, inventaire, journal, gq, pnj_samba):
    if gq and not gq.est_active("lore_cayor_1") and not gq.est_terminee("lore_cayor_1"):
        gq.activer_quete("lore_cayor_1")
    if not getattr(personnage, "_tissu_samba_achete", False):
        afficher_lent(
            f"  {pnj_samba.nom} : \"Tu veux connaître le Cayor ? C'est rare chez un soldat. "
            f"Mais d'abord... rends-moi un service. Va chercher un bout de tissu chez Mame Diarra. "
            f"5 pièces d'or. C'est tout ce que je demande.\"",
            Fore.WHITE, 0.03
        )
        afficher_lent(
            "  ➜ Achète un tissu chez la Marchande Mame Diarra (5 or) puis reviens.",
            Fore.YELLOW, delai=0.03
        )
        personnage._tissu_demande = True
        return

    if inventaire is not None and inventaire.possede("tissu_samba"):
        inventaire.retirer("tissu_samba")
        afficher_lent("  Tu tends le tissu à Samba Laobé. Il le plie avec soin sur ses genoux.", Fore.GREEN, delai=0.02)
    if gq and gq.est_active("lore_cayor_1"):
        gq.completer_objectif("lore_cayor_1", 0)       # (aussi pour les anciennes parties : tissu déjà acheté)
    afficher_lent(f"  {pnj_samba.nom} : \"Merci. Assieds-toi.\"", Fore.WHITE, 0.03)
    pause(3)
    try:
        jouer_musique("histoire")      # le thème du récit ; la musique du lieu revient à la fin
    except Exception:
        pass
    afficher_lent("  Samba Laobé ferme les yeux. Le brouhaha du marché semble s'éloigner.", Fore.WHITE, 0.03)
    pause(2)
    afficher_message("", Fore.WHITE)
    afficher_lent("  \"Le Cayor...\"", Fore.WHITE, 0.03)
    pause(2)
    afficher_message("", Fore.WHITE)
    afficher_lent("  \"Ce nom vient de loin. Plus loin que la mémoire des hommes ordinaires.\"", Fore.WHITE, 0.03)
    pause(2)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Au XVe siècle, les Lébou et les Wolof partageaient ces terres. "
        "Il n'y avait pas de roi — seulement des familles, des clans, des puits.\"",
        Fore.WHITE, 0.03
    )
    pause(6)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Puis vint Détié Fou Ndiogou : le dernier des Lamane, et le premier à porter le titre de Damel. "
        "Un homme de guerre, pas de palabres.\"",
        Fore.WHITE, 0.03
    )
    pause(6)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Le Cayor est né dans le sang. Et le sang n'oublie pas.\"",
        Fore.WHITE, 0.05
    )
    pause(2)

    afficher_message("", Fore.WHITE)
    afficher_lent("  Samba marque une pause. Il boit une gorgée de thé.", Fore.YELLOW, 0.03)
    pause(6)

    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Amary Ngoné Sobel Fall... voilà un nom qui mérite qu'on se lève.\"",
        Fore.WHITE, 0.04
    )
    pause(3)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Le fils de Détié Fou Ndiogou. Le Djolof exigeait son tribut chaque année, "
        "comme on tient un cheval en bride. Il a refusé de plier.\"",
        Fore.WHITE, 0.03
    )
    pause(6)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"À Danki, il y a plus de cent ans, il a vaincu le Buurba du Djolof et fait du Cayor "
        "un royaume libre. Il a régné quarante-quatre ans.\"",
        Fore.WHITE, 0.03
    )
    pause(8)
    afficher_message("", Fore.WHITE)
    afficher_lent("  \"Un royaume né de la liberté ne s'achète pas.\"", Fore.WHITE, 0.05)
    pause(2)

    afficher_message("", Fore.WHITE)
    afficher_lent("  Le vieil homme ouvre les yeux et te regarde.", Fore.YELLOW, 0.03)
    pause(5)

    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Lat Soukabé, lui, était différent. Plus prudent. Plus politique.\"",
        Fore.WHITE, 0.03
    )
    pause(3)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Il a gouverné dans l'équilibre — les Ceddos d'un côté, "
        "les Marabouts de l'autre. Chacun content. Chacun à sa place.\"",
        Fore.WHITE, 0.03
    )
    pause(3.5)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Mais l'équilibre a un prix. Des terres confisquées pour financer les alliances. "
        "Des clans déplacés pour calmer des querelles. Des injustices oubliées "
        "parce qu'elles dérangeaient l'ordre établi.\"",
        Fore.WHITE, 0.03
    )
    pause(8)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Ces injustices... elles ne meurent pas. Elles attendent.\"",
        Fore.WHITE, 0.05
    )
    pause(3)
    afficher_message("", Fore.WHITE)
    try:
        reprendre_musique_zone()
    except Exception:
        pass

    if gq and gq.est_active("enquete_meurtre"):
        data = gq.quetes_actives["enquete_meurtre"]
        objs = data["quete"]["objectifs"]
        if len(objs) > 3 and not objs[3].get("complete"):
            gq.completer_objectif("enquete_meurtre", 3)
    if journal:
        journal.ajouter_indice(
            "Lat Soukabé gouvernait dans l'équilibre — terres confisquées — injustices oubliées qui attendent",
            pnj_samba.zone
        )
    if gq:
        if gq.est_active("lore_cayor_1"):
            gq.completer_objectif("lore_cayor_1", 1)
        import utils as _u2      # la suite du récit (Sokhna) n'est demandable qu'une fois son nom connu : pas de quête impossible avant
        if _u2.NOM_SOKHNA_CONNU and not gq.est_active("lore_cayor_2") and not gq.est_terminee("lore_cayor_2"):
            gq.activer_quete("lore_cayor_2")
            


def _samba_lore_2(personnage, journal, gq, pnj_samba):
    # Vérifier que le suspect est identifié avant de raconter
    suspect_identifie = False
    if gq and "enquete_meurtre" in gq.quetes_actives:
        objs = gq.quetes_actives["enquete_meurtre"]["quete"]["objectifs"]
        import utils as _u
        suspect_identifie = bool(_u.NOM_SOKHNA_CONNU)

    if not suspect_identifie:
        afficher_lent(
            f"  {pnj_samba.nom} : \"Tu n'as pas encore identifié le coupable. "
            f"Continue ton enquête. Reviens me voir quand tu sauras.\"",
            Fore.WHITE, 0.03
        )
        return

    if gq and gq.est_active("lore_cayor_2"):
        gq.completer_objectif("lore_cayor_2", 0)

    afficher_lent(
        f"  {pnj_samba.nom} : \"Sokhna Diaw...\"",
        Fore.WHITE, 0.04
    )
    try:
        jouer_musique("histoire")      # le thème du récit ; la musique du lieu revient à la fin
    except Exception:
        pass
    pause(1.2)
    afficher_message("", Fore.WHITE)
    afficher_lent("  \"Ce nom, je l'ai dans la tête depuis quinze ans.\"", Fore.WHITE, 0.03)
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Son clan — les Diaw — était établi sur les bords du fleuve "
        "depuis trois générations. Pêcheurs, guérisseurs, gardiens des Rab du fleuve.\"",
        Fore.WHITE, 0.03
    )
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent("  \"Des gens de paix. Des gens du fleuve.\"", Fore.WHITE, 0.04)
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Il y a quinze ans, le Damel a voulu construire une route de commerce "
        "vers le port. La route passait par les terres des Diaw.\"",
        Fore.WHITE, 0.03
    )
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Personne ne leur a demandé leur avis. "
        "Un matin, les gardes sont venus. Et le lendemain, les Diaw n'avaient plus rien.\"",
        Fore.WHITE, 0.03
    )
    pause(1.2)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Le père de Sokhna — Diouma Diaw — était un homme fier. "
        "Il a protesté. On l'a ignoré. Il a supplié. On l'a chassé.\"",
        Fore.WHITE, 0.03
    )
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent("  \"Il est mort de chagrin l'année suivante.\"", Fore.WHITE, 0.04)
    pause(1.2)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Samba Laobé s'arrête. Il regarde au loin.", Fore.WHITE, 0.03)
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Sokhna n'avait pas vingt ans. Elle n'a pas pleuré à l'enterrement. "
        "Elle regardait le fleuve.\"",
        Fore.WHITE, 0.03
    )
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Trois jours après, elle a disparu dans la forêt de Thiès. "
        "Personne ne l'a revue pendant dix ans.\"",
        Fore.WHITE, 0.03
    )
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Quand elle est revenue... elle n'était plus la même. "
        "Elle avait appris à parler aux Rab. À les lier. À les commander.\"",
        Fore.WHITE, 0.03
    )
    pause(1.2)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Ce qu'elle a fait à Lat Soukabé — ce n'est pas de la folie. "
        "C'est un calcul froid, préparé depuis des années.\"",
        Fore.WHITE, 0.04
    )
    pause(1.0)
    try:
        reprendre_musique_zone()
    except Exception:
        pass

    if journal:
        journal.ajouter_indice(
            "Sokhna Diaw — clan Diaw expulsé par le Damel il y a 15 ans — père Diouma mort de chagrin "
            "— 10 ans dans la forêt — revenue avec le pouvoir sur les Rab",
            pnj_samba.zone
        )
    if gq:
        if gq.est_active("lore_cayor_2"):
            gq.completer_objectif("lore_cayor_2", 1)
        if not gq.est_active("lore_cayor_3") and not gq.est_terminee("lore_cayor_3"):
            gq.activer_quete("lore_cayor_3")


def _samba_lore_3(personnage, journal, gq, pnj_samba):
    afficher_lent(
        f"  {pnj_samba.nom} : \"Tu vas l'affronter. Alors écoute bien.\"",
        Fore.WHITE, 0.04
    )
    try:
        jouer_musique("histoire")      # le thème du récit ; la musique du lieu revient à la fin
    except Exception:
        pass
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Sokhna Diaw ne veut pas détruire le Cayor. "
        "Elle veut qu'il souffre comme elle a souffert.\"",
        Fore.WHITE, 0.03
    )
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Les Rab qu'elle commande — elle les a enchaînés contre leur nature. "
        "Un Rab n'est pas mauvais par essence. C'est un esprit ancestral. "
        "Elle les a corrompus avec sa douleur.\"",
        Fore.WHITE, 0.03
    )
    pause(1.2)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Si tu arrives devant elle avec les armes, elle gagnera. "
        "Les Rab la protègeront jusqu'à la mort.\"",
        Fore.WHITE, 0.03
    )
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Mais si tu arrives avec les trois gris-gris — ses propres gris-gris — "
        "et que tu lui montres que tu comprends son histoire...\"",
        Fore.WHITE, 0.03
    )
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"Tu pourras lui offrir un choix. La vengeance ou la justice. "
        "Ce n'est pas la même chose.\"",
        Fore.WHITE, 0.05
    )
    pause(1.2)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"La vengeance prend. La justice répare. "
        "Elle a commencé avec la vengeance. Peut-être qu'elle a oublié qu'il y avait autre chose.\"",
        Fore.WHITE, 0.03
    )
    pause(1.0)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Samba Laobé pose sa main sur ton épaule.", Fore.WHITE, 0.03)
    pause(0.8)
    afficher_message("", Fore.WHITE)
    afficher_lent(
        "  \"C'est pour ça que je t'ai raconté tout ça. "
        "Pas pour te faire peur. Pour que tu y ailles avec les yeux ouverts.\"",
        Fore.WHITE, 0.03
    )
    pause(1.0)
    try:
        reprendre_musique_zone()
    except Exception:
        pass

    if journal:
        journal.ajouter_indice(
            "Sokhna Diaw veut la souffrance du Cayor, pas sa destruction — "
            "Rab corrompus par sa douleur — les 3 gris-gris permettent de lui offrir le choix entre vengeance et justice",
            pnj_samba.zone
        )
    if gq:
        if gq.est_active("lore_cayor_3"):
            gq.completer_objectif("lore_cayor_3", 1)

def _birane_combat(personnage, inventaire, journal, gq, pnj_birane):
    afficher_lent(
        f"  {personnage.nom} : \"Drôle de coïncidence. Les rumeurs sur le palais ont commencé dans ce quartier, "
        f"et toi, tu es le seul à ne rien en savoir.\"",
        Fore.GREEN, delai=0.03
    )
    pause(0.5)
    afficher_lent(
        "  Birane cesse de s'agiter. Son regard change. \"Tu poses trop de questions, toi.\"",
        Fore.RED, delai=0.03
    )
    pause(0.3)
    afficher_lent("  Il attrape un couteau caché sous sa veste.", Fore.RED, delai=0.03)
    pause(0.5)
    from combat import combat as lancer_combat
    resultat = lancer_combat(personnage, "sbire_guilde", inventaire)
    if resultat == "victoire":
        afficher_lent(
            "  Birane s'effondre. \"La Guilde... ne te laissera pas...\"",
            Fore.YELLOW, 0.03
        )
        afficher_lent("  Les gardes arrivent. Birane est arrêté et conduit à la Prison Royale.", Fore.GREEN, delai=0.03)
        # Birane quitte le Quartier des Forgerons pour la prison
        monde = getattr(gq, "_monde", None)
        if monde is not None:
            ancienne = monde.zones.get(pnj_birane.zone, {})
            if pnj_birane.nom in ancienne.get("presents", []):
                ancienne["presents"].remove(pnj_birane.nom)
            monde.zones["prison_royale"]["presents"].append(pnj_birane.nom)
        pnj_birane.zone = "prison_royale"
        if journal:
            journal.ajouter_indice(
                "Birane — sbire de la Guilde — arrêté au Quartier des Forgerons",
                pnj_birane.zone
            )
        if gq:
            if gq.est_active("apprehender_suspect"):
                gq.completer_objectif("apprehender_suspect", 2)

def _cocher_ibou_enquete(gq):
    if gq and gq.est_active("enquete_meurtre"):
        data = gq.quetes_actives["enquete_meurtre"]
        objs = data["quete"]["objectifs"]
        if len(objs) > 4 and not objs[4].get("complete"):
            gq.completer_objectif("enquete_meurtre", 4)

def _verifier_identification(journal, gq):
    if gq and gq.est_active("enquete_meurtre"):
        data = gq.quetes_actives["enquete_meurtre"]
        objs = data["quete"]["objectifs"]
        if len(objs) > 5 and not objs[5].get("complete"):
            gq.completer_objectif("enquete_meurtre", 5)

def _gerer_choix_faction(option, personnage, inventaire, journal, gq):
    nouvelle_faction = option.get("faction")
    if not nouvelle_faction:
        return
    classes_interdites = RESTRICTIONS_FACTION.get(nouvelle_faction, [])
    if personnage.classe in classes_interdites:
        nom_faction = NOMS_FACTIONS.get(nouvelle_faction, nouvelle_faction)
        afficher_lent(
            f"  Ta classe te ferme les portes de {nom_faction}. Nos valeurs sont incompatibles.",
            Fore.RED, delai=0.03
        )
        return
    if personnage.faction != nouvelle_faction:
        _presenter_cause(nouvelle_faction)
    if nouvelle_faction == "sans_nom" and personnage.faction != "sans_nom":
        femme = str(getattr(personnage, "genre", "")).lower().startswith("f")
        if femme:
            afficher_lent("  Ndéye Fatou : \"Une femme au palais sait ce que c'est que d'être ignorée. "
                          "Pas besoin de preuve entre nous : tu es des nôtres.\"", Fore.YELLOW, delai=0.03)
            _rejoindre_faction(nouvelle_faction, personnage, gq)
            return
        if gq and not gq.est_terminee("preuve_ndeye"):
            if gq.est_active("preuve_ndeye"):
                afficher_lent("  Ndéye Fatou : \"Tu n'as pas encore fini de me prouver ta valeur.\"",
                              Fore.YELLOW, delai=0.03)
            else:
                afficher_lent("  Ndéye Fatou : \"Les hommes m'ont trop souvent fait des promesses. "
                              "Prouve ta valeur d'abord, et nous verrons.\"", Fore.YELLOW, delai=0.03)
                gq.activer_quete("preuve_ndeye")
            return
    if personnage.faction and personnage.faction != nouvelle_faction:
        nom_actuelle = NOMS_FACTIONS.get(personnage.faction, personnage.faction)
        nom_nouvelle  = NOMS_FACTIONS.get(nouvelle_faction, nouvelle_faction)
        afficher_lent(f"  Tu es déjà membre de {_min(nom_actuelle)}.", Fore.YELLOW)
        afficher_lent(f"  Trahir ta faction pour rejoindre {_min(nom_nouvelle)} ? (O/N)", Fore.RED)
        if demander_commande() != "o":
            afficher_lent("  Tu restes fidèle à ta faction.", Fore.YELLOW)
            return
        _appliquer_penalite_trahison(personnage.faction, personnage, gq)
    elif personnage.faction == nouvelle_faction:
        afficher_lent(
            f"  Tu fais déjà partie {_de(NOMS_FACTIONS.get(nouvelle_faction, nouvelle_faction))}.",
            Fore.YELLOW
        )
        return
    else:
        afficher_lent(
            f"  Rejoindre {_min(NOMS_FACTIONS.get(nouvelle_faction, nouvelle_faction))} ? "
            f"Ce choix est IRRÉVERSIBLE. (O/N)",
            Fore.YELLOW
        )
        if demander_commande() != "o":
            afficher_lent("  Tu hésites et tu recules.", Fore.WHITE)
            return
    _rejoindre_faction(nouvelle_faction, personnage, gq)


PROPOSITIONS_CAUSE = {
    "ceddos": ["Demba Watt : \"Le Cayor appartient à ceux qui portent l'épée. Les marabouts prêchent la soumission, "
               "les étrangers convoitent nos terres. Seuls les Ceddos gardent l'honneur du royaume.\"",
               "Credo : la force protège la liberté. Le trône ne sera pas livré aux prêcheurs."],
    "marabouts": ["Thierno Kounta : \"Le Cayor ne sera sauvé ni par l'épée ni par la ruse, mais par la foi et la justice. "
                  "Notre ordre protège les faibles et juge selon la loi d'Allah.\"",
                  "Credo : la justice avant la vengeance. Un trône sans foi ne dure pas."],
    "sans_nom": ["Ndéye Fatou : \"Nous sommes les oubliés du palais : servantes, enfants sans nom, ceux que l'on efface. "
                 "Mon père m'avait reconnue. Nous voulons que le trône revienne à qui il revient, par la vérité.\"",
                 "Credo : la vérité d'abord. Personne ne doit être effacé."],
    "rab": ["Une voix sans corps : \"Les hommes oublient leurs morts. Nous, nous nous souvenons.\"",
            "Credo : honorer les esprits ou périr par leur colère."],
}


AVANTAGES_FACTION = {
    "ceddos": ("l'armée marche avec toi ; Demba te reconnaît comme un des siens ; la route des armes (défi d'honneur).",
               "Thierno Kounta et les Marabouts te ferment leur porte ; il te faudra la Lame de l'Ancêtre pour vaincre Sokhna."),
    "marabouts": ("amulettes de protection offertes par Thierno ; la route de la prière pour briser le pacte.",
                  "Demba Watt et les Ceddos te tourneront le dos."),
    "sans_nom": ("Ndéye Fatou, héritière légitime, te fait confiance ; alliés cachés au palais ; la route de la vérité.",
                 "ni armée, ni clergé derrière toi : un pouvoir fragile."),
}


def _presenter_cause(faction):
    for ligne in PROPOSITIONS_CAUSE.get(faction, []):
        afficher_lent("  " + ligne, Fore.YELLOW, delai=0.03)
    av = AVANTAGES_FACTION.get(faction)
    if av:
        afficher_lent("  ＋ Ce que ça t'apporte : " + av[0], Fore.GREEN, delai=0.03)
        afficher_lent("  － Ce que ça te coûte : " + av[1], Fore.RED, delai=0.03)


CHEFS_FACTION = {"ceddos": "Demba Watt", "marabouts": "Thierno Kounta", "sans_nom": "Ndéye Fatou"}


def _refuser_faction(option, personnage, journal, gq):
    fac = option.get("faction")
    refusees = personnage.factions_refusees
    chef = CHEFS_FACTION.get(fac, "Le chef")
    nom_fac = NOMS_FACTIONS.get(fac, fac)
    afficher_lent(f"  Refuser {nom_fac} est IRRÉVERSIBLE : {chef} ne te proposera plus jamais de les rejoindre. (O/N)",
                  Fore.YELLOW, delai=0.03)
    if demander_commande() not in ("o", "oui"):
        afficher_lent("  Tu réfléchis encore.", Fore.WHITE)
        return
    refusees.add(fac)
    afficher_lent(f"  {chef} : \"Comme tu voudras. Ne viens pas pleurer à ma porte.\"", Fore.WHITE, delai=0.03)
    if len(refusees) >= 3:
        personnage.faction = None
        personnage.solitaire = True
        afficher_message("", Fore.WHITE)
        afficher_lent("  Les trois chefs ont entendu ta réponse : tu n'appartiens à personne.", Fore.YELLOW, delai=0.03)
        afficher_lent("  Tu as choisi la solitude. Ni les Ceddos, ni les Marabouts, ni les Sans-nom ne te tendront plus la main :", Fore.YELLOW, delai=0.03)
        afficher_lent("  tu t'es mis les trois camps à dos, et chacun s'en souviendra.", Fore.RED, delai=0.03)
        try:
            gp = getattr(personnage, "_gpnj", None)
            if gp is not None:
                for cle_chef in ("demba_watt", "thierno_kounta", "ndeye_fatou"):
                    c = gp.pnj.get(cle_chef)
                    if c is not None:
                        c.relation = "Méfiant"
        except Exception:
            pass
        if journal:
            journal.ajouter_indice("Trois offres refusées — je marche seul. On dit que ceux qui n'appartiennent à personne "
                                   "entendent parfois ce que les autres ne perçoivent pas.", "palais_royal")
        if gq and gq.est_active("choisir_faction"):
            gq.completer_objectif("choisir_faction", 3)
    else:
        reste = 3 - len(refusees)
        afficher_message(f"  ({reste} offre(s) encore ouverte(s).)", Fore.YELLOW)


def _rejoindre_faction(nouvelle_faction, personnage, gq):
    personnage.faction = nouvelle_faction
    personnage.factions_refusees |= ({"ceddos", "marabouts", "sans_nom"} - {nouvelle_faction})
    nom_affiche = NOMS_FACTIONS.get(nouvelle_faction, nouvelle_faction)
    afficher_lent(f"  ✦ Tu rejoins {_min(nom_affiche)}.", Fore.YELLOW)
    lignes = {
        "ceddos":    "  Demba Watt pose la main sur ton épaule. \"Le sang des Ceddos coule en toi.\"",
        "marabouts": "  Thierno Kounta lève les mains. \"Allah guidera tes pas.\"",
        "sans_nom":  "  Ndéye Fatou : \"Je savais que tu choisirais la vérité. Merci.\"",
        "rab":       "  Une voix sans corps murmure : \"Tu es l'un des nôtres maintenant.\"",
    }
    ligne = lignes.get(nouvelle_faction)
    if ligne:
        afficher_lent(ligne, Fore.YELLOW, delai=0.03)
    if gq and gq.est_active("choisir_faction"):
        gq.completer_objectif("choisir_faction", 3)
    if nouvelle_faction in ("ceddos", "marabouts", "sans_nom"):
        try:
            import compagnon
            compagnon.proposer(personnage, nouvelle_faction)
        except Exception:
            pass

def _appliquer_penalite_trahison(faction_trahie, personnage, gq):
    chefs = {"ceddos": "demba_watt", "marabouts": "thierno_kounta", "sans_nom": "ndeye_fatou"}
    chef_cle = chefs.get(faction_trahie)
    if chef_cle and gq and hasattr(gq, "_gpnj") and gq._gpnj:
        chef = gq._gpnj.pnj.get(chef_cle)
        if chef:
            chef.degrader_relation_trahison(personnage)
            afficher_lent(
                f"  En rejoignant une autre faction, tu as trahi {chef.nom}.",
                Fore.RED, delai=0.03
            )

def _ouvrir_boutique(option, personnage, inventaire):
    catalogue_cles = option.get("catalogue", [])
    prix = option.get("prix", {})
    with open(chemin_ressource("data/objets.json"), encoding="utf-8") as f:
        cat = json.load(f)
    afficher_separateur()
    afficher_lent("  ── BOUTIQUE ──", Fore.YELLOW, delai=0.04)
    afficher_lent(f"  Or disponible : {personnage.or_pieces} pièces", Fore.YELLOW)
    afficher_message("", Fore.WHITE)
    disponibles = []
    largeur_nom = max([len(cat[c]["nom"]) for c in catalogue_cles if c in cat] + [10]) + 2
    try:
        import temps
        _jour = temps.jour_de(personnage)
    except Exception:
        _jour = 1
    _stock = option.get("stock_jour", {})
    _remise = option.get("faction_remise")
    _cachees = [c for c in catalogue_cles if _stock.get(c, 1) > _jour]
    catalogue_cles = [c for c in catalogue_cles if c not in _cachees]
    if _remise and getattr(personnage, "faction", None) == _remise:
        afficher_lent("  Le marchand te sourit : prix de la maison pour les tiens (−15 %).", Fore.GREEN, delai=0.02)
    for i, cle in enumerate(catalogue_cles, 1):
        obj = cat.get(cle)
        if obj:
            p = prix.get(cle, obj.get("valeur_or", "?"))
            if _remise and getattr(personnage, "faction", None) == _remise and isinstance(p, (int, float)):
                p = max(1, round(p * 0.85))
            p = personnage.prix_ajuste(p)
            afficher_lent(f"  {i}. {obj['nom']:<{largeur_nom}} {p:>3} or", Fore.GREEN, delai=0.02)
            disponibles.append((cle, obj, p))
    afficher_lent(f"  {len(disponibles)+1}. Quitter la boutique", Fore.WHITE, delai=0.02)
    afficher_message("", Fore.WHITE)
    _boutons = [(str(i), f"{i}. {d[1]['nom']}") for i, d in enumerate(disponibles, 1)] + [(str(len(disponibles) + 1), "Quitter")]
    while True:
        choix = demander_commande("Achat > ", choix=_boutons)
        if choix.isdigit():
            idx = int(choix) - 1
            if idx == len(disponibles):
                break
            if 0 <= idx < len(disponibles):
                cle_a, obj, px = disponibles[idx]
                if personnage.or_pieces < px:
                    afficher_lent("  Pas assez d'or.", Fore.RED)
                else:
                    personnage.or_pieces -= px
                    if inventaire.ajouter(cle_a):
                        afficher_lent(f"  Acheté : {obj['nom']} ({px} or).", Fore.GREEN)
                    else:
                        personnage.or_pieces += px
            else:
                afficher_message("  Choix invalide.", Fore.RED)
        else:
            trouve = False
            for cle_a, obj, px in disponibles:
                if choix.lower() in obj["nom"].lower():
                    if personnage.or_pieces < px:
                        afficher_lent("  Pas assez d'or.", Fore.RED)
                    else:
                        personnage.or_pieces -= px
                        if inventaire.ajouter(cle_a):
                            afficher_lent(f"  Acheté : {obj['nom']} ({px} or).", Fore.GREEN)
                        else:
                            personnage.or_pieces += px
                    trouve = True
                    break
            if not trouve:
                if choix in ("q", "quitter", "sortir"):
                    break
                afficher_message("  Article introuvable.", Fore.RED)
    afficher_separateur()

def _ouvrir_boutique_thierno_gratuit(option, personnage, inventaire):
    limite = option.get("limite_gratuite", 2)
    achats_gratuits = getattr(personnage, "_achats_gratuits_thierno", 0)
    restants = limite - achats_gratuits
    catalogue_cles = option.get("catalogue", [])
    with open(chemin_ressource("data/objets.json"), encoding="utf-8") as f:
        cat = json.load(f)
    afficher_separateur()
    afficher_lent("  ── DON DE THIERNO KOUNTA ──", Fore.YELLOW, delai=0.04)
    if restants <= 0:
        afficher_lent("  Tu as déjà reçu tous les dons auxquels tu avais droit.", Fore.RED)
        afficher_separateur()
        return
    afficher_lent(f"  {restants} don(s) gratuit(s) restant(s).", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    disponibles = []
    for i, cle in enumerate(catalogue_cles, 1):
        obj = cat.get(cle)
        if obj:
            afficher_lent(f"  {i}. {obj['nom']}", Fore.GREEN, delai=0.02)
            disponibles.append((cle, obj))
    afficher_lent(f"  {len(disponibles)+1}. Quitter", Fore.WHITE, delai=0.02)
    while restants > 0:
        choix = demander_commande("Choisir > ", choix=[(str(i), f"{i}. {d[1]['nom']}") for i, d in enumerate(disponibles, 1)]
                                  + [(str(len(disponibles) + 1), "Quitter")])
        if choix.isdigit():
            idx = int(choix) - 1
            if idx == len(disponibles):
                break
            if 0 <= idx < len(disponibles):
                cle_d, obj = disponibles[idx]
                if inventaire.ajouter(cle_d):
                    achats_gratuits += 1
                    restants -= 1
                    personnage._achats_gratuits_thierno = achats_gratuits
                    afficher_lent(f"  {obj['nom']} reçu en don.", Fore.GREEN)
                    if restants <= 0:
                        afficher_lent("  Tu as reçu tous tes dons.", Fore.YELLOW)
                        break
            else:
                afficher_message("  Choix invalide.", Fore.RED)
        else:
            if choix in ("q", "quitter"):
                break
    afficher_separateur()

def _ouvrir_vente(personnage, inventaire):
    with open(chemin_ressource("data/objets.json"), encoding="utf-8") as f:
        cat = json.load(f)
    afficher_separateur()
    afficher_lent("  ── VENTE ──", Fore.YELLOW, delai=0.04)
    afficher_lent("  Objets vendables (50% de la valeur) :", Fore.WHITE)
    afficher_message("", Fore.WHITE)
    vendables = []
    affiche_deja = set()
    for obj in inventaire.objets:
        cle = next((c for c, o in cat.items() if o["nom"] == obj["nom"]), None)
        if cle and not obj.get("objet_quete") and cle not in affiche_deja:
            val = max(1, obj.get("valeur_or", 0) // 2)
            vendables.append((cle, obj, val))
            affiche_deja.add(cle)
    if not vendables:
        afficher_lent("  Rien à vendre.", Fore.WHITE)
        afficher_separateur()
        return
    largeur_vente = max(len(o["nom"]) for _, o, _ in vendables) + 2
    for i, (cle, obj, val) in enumerate(vendables, 1):
        afficher_lent(f"  {i}. {obj['nom']:<{largeur_vente}} → {val:>3} or", Fore.GREEN, delai=0.02)
    afficher_lent(f"  {len(vendables)+1}. Quitter", Fore.WHITE, delai=0.02)
    while True:
        choix = demander_commande("Vendre > ", choix=[(str(i), f"{i}. {v[1]['nom']}") for i, v in enumerate(vendables, 1)]
                                  + [(str(len(vendables) + 1), "Quitter")])
        if choix.isdigit():
            idx = int(choix) - 1
            if idx == len(vendables):
                break
            if 0 <= idx < len(vendables):
                cle_v, obj, val = vendables[idx]
                if inventaire.retirer(cle_v):
                    personnage.or_pieces += val
                    afficher_lent(f"  Vendu : {obj['nom']} (+{val} or).", Fore.YELLOW)
                    vendables.pop(idx)
                    if not vendables:
                        afficher_lent("  Plus rien à vendre.", Fore.WHITE)
                        break
            else:
                afficher_message("  Choix invalide.", Fore.RED)
        else:
            if choix in ("q", "quitter"):
                break
            afficher_message("  Choix invalide.", Fore.RED)
    afficher_separateur()


class GestionnairePNJ:
    def __init__(self):
        with open(chemin_ressource("data/pnj.json"), encoding="utf-8") as f:
            data = json.load(f)
        self.pnj = {cle: PNJ(cle, info) for cle, info in data.items()}
        for p in self.pnj.values():
            p._gestionnaire = self
        self._monde = None

    def obtenir_pnj(self, cle):
        return self.pnj.get(cle, None)

    def pnj_dans_zone(self, cle_zone):
        return [p for p in self.pnj.values() if p.zone == cle_zone]

    def parler_a(self, cle_pnj, personnage, inventaire, journal, gq):
        pnj = self.obtenir_pnj(cle_pnj)
        if pnj is None:
            afficher_message("Personne ne répond à ce nom.", Fore.RED)
            return
        pnj.parler(personnage, inventaire, journal, gq, self._monde)
