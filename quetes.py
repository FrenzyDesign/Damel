import json
import time
from colorama import Fore
from ui import afficher_statut as afficher_lent, afficher_message, afficher_separateur, pause_annonce
from utils import chemin_ressource
import voix_texte as VT      # voix du narrateur : nouvelle quête, objectifs, fin de quête

# Regroupement par acte — inclut les nouvelles quêtes secondaires
ACTES_QUETES = {
    1: ["enquete_meurtre", "choisir_faction", "trouver_document",
        "preuve_ndeye", "nourrir_ibou", "liberer_ibou", "apprehender_suspect",
        "contrats_marche", "lore_cayor_1", "lore_cayor_2"],
    2: ["trouver_gris_gris", "remonter_a_sokhna", "forger_arme_rab", "forger_lame_ancetre"],
    3: ["acte3_ceddo", "acte3_marabout", "acte3_samba", "acte3_reconciliation", "lore_cayor_3"],
}

# Ce que chaque acte ouvre sur la carte (zones.json : « acte_requis »). Tape CARTE pour la voir.
CARTE_DEBLOQUEE = {
    2: ["  ✦ La carte s'ouvre :",
        "    • AU NORD DE LA MOSQUÉE : la route de Thiès, la forêt de Thiès, les Hautes Terres et les bords du fleuve.",
        "    • AU SUD DES FORGES : le port de Dakar et le village Lébou."],
    3: ["  ✦ La carte s'ouvre : les falaises de Dakar, au sud du port, et au bout le sanctuaire de Sokhna Diaw."],
}

def etape_objectif(quete, i):
    """Étape d'un objectif : champ « etape », sinon 1 (tout visible) ou son rang si la quête est « lineaire »."""
    o = quete["objectifs"][i]
    if o.get("etape"):
        return o["etape"]
    return i + 1 if quete.get("lineaire") else 1


def etape_courante(quete):
    restantes = [etape_objectif(quete, i) for i, o in enumerate(quete["objectifs"]) if not o.get("complete")]
    return min(restantes) if restantes else max(etape_objectif(quete, i) for i in range(len(quete["objectifs"])))


def objectifs_visibles(quete):
    """[(index, objectif)] : l'étape en cours et les précédentes. Les suivantes restent à découvrir."""
    cour = etape_courante(quete)
    rangs = [(etape_objectif(quete, i), i) for i in range(len(quete["objectifs"]))]
    res = [(i, quete["objectifs"][i]) for et, i in sorted(rangs) if et <= cour]
    return res



def _son(nom, volume=0.8, delai=0.0):
    """Jingle de quête/objectif ; jamais bloquant, muet en test."""
    try:
        import os
        if os.environ.get("HISTOIRE_AUTO") or os.environ.get("DAMEL_FAST"):
            return
        if delai:
            import time
            time.sleep(delai)
        from music import jouer_son
        jouer_son(nom, volume)
    except Exception:
        pass

PRINCIPALES = ["enquete_meurtre", "choisir_faction", "trouver_document",
               "trouver_gris_gris", "acte3_ceddo", "acte3_marabout",
               "acte3_samba", "acte3_reconciliation", "nourrir_ibou"]


class GestionnaireQuetes:
    def __init__(self):
        with open(chemin_ressource("data/quetes.json"), encoding="utf-8") as f:
            self.quetes_disponibles = json.load(f)
        self.quetes_actives = {}
        self._personnage = None
        self._gpnj = None
        self._inventaire = None
        self._monde = None
        self._en_synchro = False

    def activer_quete(self, cle, silencieux=False):
        if getattr(self, "_mode_tutoriel", False):
            return          # le tutoriel ne crée aucune quête
        quete = self.quetes_disponibles.get(cle)
        if quete is None:
            return
        if cle in self.quetes_actives:
            return
        import copy
        self.quetes_actives[cle] = {
            "quete": copy.deepcopy(quete),
            "statut": "active"
        }
        if not silencieux:
            _son("quete_nouvelle")
            # Rattrapage : ce que le joueur a déjà fait est coché AVANT l'annonce (sans bruit)
            self._muet = cle
            try:
                self.synchroniser()
            finally:
                self._muet = None
            if self.quetes_actives.get(cle, {}).get("statut") == "active":
                self.annoncer_quete(cle)
            self.synchroniser()

    def annoncer_quete(self, cle):
        """Titre de la quête et ses objectifs de l'étape en cours (les suivants se découvrent plus tard)."""
        quete = self.quetes_actives[cle]["quete"]
        principale = cle in PRINCIPALES
        marque = "★ PRINCIPALE" if principale else "✦ SECONDAIRE"
        afficher_message("", Fore.WHITE)
        VT.dire(VT.phrase_quete(quete["nom"], principale))
        afficher_message(f"[ Nouvelle quête : {quete['nom']} ]  {marque}", Fore.YELLOW)
        for i, o in objectifs_visibles(quete):
            if o.get("complete"):
                afficher_message(f"    ✔ {o['texte']}", Fore.GREEN, mode="info")
            else:
                VT.dire(VT.phrase_objectif(o["texte"]))
                afficher_message(f"    ○ {o['texte']}", Fore.WHITE, mode="info")
        pause_annonce(3.0)                                   # le joueur doit remarquer la nouvelle quête
        VT.attendre()

    # ── Synchronisation état du monde → objectifs ──────────────────────────
    def _tick(self, cle, index):
        if self.est_active(cle):
            self.completer_objectif(cle, index)

    def synchroniser(self):
        """
        Coche les objectifs déjà accomplis d'après l'état réel du jeu
        (objets possédés, lieux visités, acte atteint). Appelée après chaque
        commande : plus aucun objectif ne peut rester bloqué parce qu'on l'a
        fait « avant » que la quête soit active.
        """
        if self._en_synchro:
            return
        inv, monde, p = self._inventaire, self._monde, self._personnage
        if inv is None or monde is None or p is None:
            return
        self._en_synchro = True
        try:
            visite = lambda z: monde.zones.get(z, {}).get("visite", False)
            if self.est_active("trouver_gris_gris"):
                for i, c in enumerate(("gris_gris_1", "gris_gris_2", "gris_gris_3")):
                    if inv.possede(c):
                        self._tick("trouver_gris_gris", i)
            if self.est_active("trouver_document"):
                if visite("appartements_damel"):
                    self._tick("trouver_document", 0)
                try:
                    import ndeye
                    ndeye.signaux_lettre(p, inv)
                    lettre_ok = ndeye.lettre_acquise_pour_quete(p, inv)
                except Exception:
                    lettre_ok = inv.possede("lettre_scellee")
                if lettre_ok:
                    self._tick("trouver_document", 0)
                    self._tick("trouver_document", 1)
                    self._tick("trouver_document", 2)
            if self.est_active("lore_cayor_2") and "enquete_meurtre" in self.quetes_actives:
                objs = self.quetes_actives["enquete_meurtre"]["quete"]["objectifs"]
                if any(objs[i].get("complete") for i in (0, 1, 3)):
                    self._tick("lore_cayor_2", 0)
            a = inv.possede
            for q_acc in ("courses_marche", "objets_perdus", "escorte_baye_ibou",
                          "relique_forgeron", "rumeurs_port"):
                self._tick(q_acc, 0)          # « Accepter… » : coché dès que la quête est prise
            if a("carnet_comptes"):
                self._tick("objets_perdus", 1)
            if a("minerai_hautes_terres"):
                self._tick("relique_forgeron", 1)
            if self.est_active("forger_arme_rab"):
                self._tick("forger_arme_rab", 0)
                if a("fragment_fer_sacre") or a("glaive_rab") or a("lame_ibou"):
                    self._tick("forger_arme_rab", 1)
                if a("eau_fleuve_sacree") or a("glaive_rab") or a("lame_ibou"):
                    self._tick("forger_arme_rab", 2)
                if a("glaive_rab") or a("lame_ibou"):
                    self._tick("forger_arme_rab", 3)
            if self.est_active("forger_lame_ancetre"):
                self._tick("forger_lame_ancetre", 0)
                if a("plumes_rab") or a("lame_ibou"):
                    self._tick("forger_lame_ancetre", 1)
                if a("lame_ibou"):
                    self._tick("forger_lame_ancetre", 2)
            if self.est_active("lore_cayor_3") and p.acte >= 3:
                self._tick("lore_cayor_3", 0)
            for q in ("acte3_ceddo", "acte3_marabout", "acte3_samba"):
                if self.est_active(q):
                    if visite("falaises_dakar"):
                        self._tick(q, 0)
                    if visite("sanctuaire_sokhna"):
                        self._tick(q, 1)
            if self.est_active("acte3_reconciliation"):
                if inv.possede("lettre_scellee") or getattr(p, "histoire", {}).get("lettre_remise"):
                    self._tick("acte3_reconciliation", 0)
                if all(inv.possede(c) for c in ("gris_gris_1", "gris_gris_2", "gris_gris_3")):
                    self._tick("acte3_reconciliation", 1)
                if visite("sanctuaire_sokhna"):
                    self._tick("acte3_reconciliation", 2)
        finally:
            self._en_synchro = False

    def completer_objectif(self, cle_quete, index_objectif):
        if cle_quete not in self.quetes_actives:
            return
        quete = self.quetes_actives[cle_quete]["quete"]
        if index_objectif >= len(quete["objectifs"]):
            return
        objectif = quete["objectifs"][index_objectif]
        if objectif.get("complete"):
            return
        cachee = etape_objectif(quete, index_objectif) > etape_courante(quete)
        objectif["complete"] = True
        if getattr(self, "_muet", None) == cle_quete:   # rattrapage avant l'annonce : on coche sans rien dire
            if all(o["complete"] for o in quete["objectifs"]):
                self._muet = None
                self.terminer_quete(cle_quete, self._personnage)
            return
        if cachee:                    # étape pas encore découverte : on la cochera sans l'annoncer
            if all(o["complete"] for o in quete["objectifs"]):
                self.terminer_quete(cle_quete, self._personnage)
            return
        if not all(o["complete"] for o in quete["objectifs"]):      # quête finie : c'est son propre jingle qui sonne
            _son("objectif_complete")
        afficher_message("", Fore.WHITE)
        VT.dire(VT.phrase_accompli(objectif["texte"]))
        afficher_message(f"[ Objectif complété : {objectif['texte']} ]", Fore.GREEN)
        pause_annonce(2.8)                                   # long temps pour le remarquer
        tous_completes = all(o["complete"] for o in quete["objectifs"])
        if tous_completes:
            self.terminer_quete(cle_quete, self._personnage)
        else:
            avant = etape_objectif(quete, index_objectif)
            apres = etape_courante(quete)
            if apres > avant:               # étape terminée : la suivante se révèle
                for i, o in objectifs_visibles(quete):
                    if etape_objectif(quete, i) == apres and not o.get("complete"):
                        VT.dire(VT.phrase_nouvel_objectif(o["texte"]))
                        afficher_message(f"[ Nouvel objectif : {o['texte']} ]", Fore.YELLOW)
                        _son("nouvel_objectif", 0.7, delai=0.55)
                        pause_annonce(3.2)
                        VT.attendre()

    def terminer_quete(self, cle, personnage=None, inventaire=None):
        if cle not in self.quetes_actives:
            return
        quete = self.quetes_actives[cle]["quete"]
        self.quetes_actives[cle]["statut"] = "terminée"
        _son("quete_terminee")
        VT.dire(VT.phrase_quete_finie(quete["nom"]))
        afficher_message(f"[ Quête terminée : {quete['nom']} ]", Fore.GREEN)
        if personnage:
            xp = quete.get("recompense_xp", 0)
            or_r = quete.get("recompense_or", 0)
            if xp > 0:
                afficher_message(f"  +{xp} XP", Fore.YELLOW)
                personnage.gagner_xp(xp)
            if or_r > 0:
                personnage.or_pieces += or_r
                try:
                    from music import jouer_son
                    jouer_son("gold")
                except Exception:
                    pass
                afficher_message(f"  +{or_r} pièces d'or", Fore.YELLOW)

        if self._personnage:
            self._verifier_passage_acte()

    def _verifier_passage_acte(self):
        p = self._personnage
        if p is None:
            return

        if p.acte == 1:
            quetes_acte1 = ["enquete_meurtre", "choisir_faction"]   # quêtes principales de l'acte 1
            toutes_terminees = all(
                cle in self.quetes_actives and
                self.quetes_actives[cle]["statut"] == "terminée"
                for cle in quetes_acte1
            )
            if toutes_terminees:
                p.acte = 2
                self._afficher_debut_acte(p.acte)
                self.activer_quete("trouver_gris_gris")
                self.activer_quete("remonter_a_sokhna")
                if self.est_active("trouver_document") is False and not self.est_terminee("trouver_document"):
                    afficher_lent("  (Indice : Ndéye Fatou, au palais, parle d'un document caché du Damel.)",
                                  Fore.WHITE, delai=0.02)

        elif p.acte == 2:
            quetes_acte2 = ["trouver_document", "trouver_gris_gris"]
            toutes_terminees = all(
                cle in self.quetes_actives and
                self.quetes_actives[cle]["statut"] == "terminée"
                for cle in quetes_acte2
            )
            if toutes_terminees:
                p.acte = 3
                self._reveler_nom_sokhna()
                self._afficher_debut_acte(p.acte)
                try:
                    samba = self._gpnj.pnj.get("samba_laobe") if self._gpnj else None
                    if samba and samba.relation == "Confiant":
                        samba.relation = "Allié"
                except Exception:
                    pass

    def _reveler_nom_sokhna(self):
        """Fin de l'Acte 2 : le nom tenu secret depuis le début est enfin connu."""
        import utils
        if utils.NOM_SOKHNA_CONNU:
            return
        utils.definir_nom_sokhna_connu(True)
        afficher_message("", Fore.WHITE)
        afficher_lent("  Les trois gris-gris, le sceau du Damel, les silences du griot : tout s'assemble.", Fore.WHITE, mode="lecture")
        afficher_lent("  Le nom que Samba Laobé refusait de prononcer te vient enfin aux lèvres.", Fore.WHITE, mode="lecture")
        import ui as _ui, os as _os
        _rapide = _os.environ.get("HISTOIRE_AUTO") or _ui.FAST
        if not _rapide:
            _ui.pause(0.8)
        _son("carte_coup", 1.0)                      # même impact que les cartes de technique (Dagg…)
        afficher_lent("        ───  " + "   ".join(" ".join(m) for m in "SOKHNA DIAW".split()) + "  ───", Fore.RED, delai=0.02)
        if not _rapide:
            _ui.pause(1.3)
        j = getattr(self, "_journal", None)
        if j:
            j.ajouter_indice("Le nom est connu : Sokhna Diaw, du clan Diaw — les trois gris-gris portent sa marque.",
                             "Cayor")
        if self.est_active("remonter_a_sokhna"):
            self.completer_objectif("remonter_a_sokhna", 0)
        if self.est_terminee("lore_cayor_1") and not self.est_active("lore_cayor_2") and not self.est_terminee("lore_cayor_2"):
            self.activer_quete("lore_cayor_2")          # Samba peut enfin raconter Sokhna : la quête s'ouvre maintenant

    def _afficher_debut_acte(self, acte):
        from ui import afficher_separateur
        afficher_message("", Fore.WHITE)
        afficher_separateur()
        messages = {
            2: "  ══ ACTE 2 — LA VÉRITÉ CACHÉE ══\n  Tu connais le suspect. Maintenant, trouve les preuves.",
            3: "  ══ ACTE 3 — LA CONFRONTATION ══\n  Le moment de vérité approche. Marche sur le sanctuaire.",
        }
        msg = messages.get(acte, f"  ══ ACTE {acte} ══")
        try:
            from music import jouer_son
            jouer_son("act")
        except Exception:
            pass
        if acte in VT.ACTES:
            VT.dire(VT.phrase_acte(acte))                    # voix du narrateur
        afficher_lent(msg, Fore.YELLOW, delai=0.04)
        afficher_separateur()
        for ligne in CARTE_DEBLOQUEE.get(acte, []):          # ce que l'acte ouvre sur la carte
            afficher_lent(ligne, Fore.CYAN, delai=0.03)
        afficher_message("", Fore.WHITE)

    def est_active(self, cle):
        return (cle in self.quetes_actives and
                self.quetes_actives[cle]["statut"] == "active")

    def est_terminee(self, cle):
        return (cle in self.quetes_actives and
                self.quetes_actives[cle]["statut"] == "terminée")

    def afficher_quetes_actives(self):
        if not self.quetes_actives:
            afficher_message("Aucune quête active.", Fore.WHITE)
            return

        afficher_separateur()
        afficher_lent("  JOURNAL — QUÊTES", Fore.YELLOW, 0.04)
        afficher_separateur()

        for acte_num, cles_acte in ACTES_QUETES.items():
            quetes_de_cet_acte = [
                (cle, self.quetes_actives[cle])
                for cle in cles_acte
                if cle in self.quetes_actives
            ]
            if not quetes_de_cet_acte:
                continue

            afficher_message(f"  ── ACTE {acte_num} ──", Fore.YELLOW)
            afficher_message("", Fore.WHITE)

            # Séparer principales et secondaires pour plus de lisibilité
            principales = ["enquete_meurtre", "choisir_faction", "trouver_document",
                           "trouver_gris_gris", "acte3_ceddo", "acte3_marabout",
                           "acte3_samba", "acte3_reconciliation", "nourrir_ibou"]

            quetes_princ = [(c, d) for c, d in quetes_de_cet_acte if c in principales]
            quetes_sec   = [(c, d) for c, d in quetes_de_cet_acte if c not in principales]

            if quetes_princ:
                afficher_message("  [ Quêtes principales ]", Fore.YELLOW)
                for cle, data in quetes_princ:
                    _afficher_une_quete(cle, data)

            if quetes_sec:
                afficher_message("  [ Quêtes secondaires ]", Fore.WHITE)
                for cle, data in quetes_sec:
                    _afficher_une_quete(cle, data)

        afficher_separateur()


def _afficher_une_quete(cle, data):
    quete = data["quete"]
    statut = data["statut"]
    active = (statut == "active")
    couleur = Fore.YELLOW if active else Fore.GREEN
    tag = "[ ACTIVE ]  " if active else "[ TERMINÉE ]"
    afficher_message(f"    {tag} {quete['nom']}", couleur)
    cachees = len(quete.get("objectifs", [])) - len(objectifs_visibles(quete))
    for i, obj in objectifs_visibles(quete):
        coche = "●" if obj.get("complete") else "○"
        afficher_message(f"      {coche} {obj['texte']}", Fore.WHITE)
    if active and cachees > 0:
        afficher_message("      ○ …", Fore.WHITE)
    afficher_message("    " + "·" * 40, Fore.WHITE, mode="fiche")
