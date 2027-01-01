from colorama import Fore
from ui import (afficher_lent, afficher_message, afficher_separateur,
                afficher_titre, effacer_ecran, demander_commande, afficher_aide, pause,
                afficher_rapide, afficher_segments)
from personnage import Personnage
from monde import Monde
from inventaire import Inventaire
from journal import Journal
from quetes import GestionnaireQuetes
from pnj import GestionnairePNJ
from combat import combat
from sauvegarde import sauvegarder, charger, sauvegarde_existe
from utils import FinDePartie

NOMS_FACTIONS = {
    "ceddos":    "Les Ceddos de Watt",
    "marabouts": "L'Ordre de Thierno Kounta",
    "sans_nom":  "Les Sans-nom de Ndéye Fatou",
    "rab":       "Les Rab",
}

COMMANDES = {
    "n": "nord", "nord": "nord",
    "s": "sud", "sud": "sud",
    "e": "est", "est": "est",
    "o": "ouest", "ouest": "ouest",
    "regarder": "regarder",
    "r": "regarder",
    "x": "examiner", "examiner": "examiner",
    "i": "inventaire", "inventaire": "inventaire",
    "j": "journal", "journal": "journal",
    "stats": "stats",
    "parler": "parler",
    "lexique": "lexique", "l": "lexique",
    "carte": "carte", "m": "carte",
    "vitesse": "vitesse",
    "voix": "voix",
    "repos": "repos", "dormir": "repos",
    "boire": "boire", "manger": "manger", "besoins": "besoins", "etat": "besoins", "état": "besoins",
    "forger": "forger",
    "remettre": "remettre",
    "factions": "factions", "faction": "factions",
    "copier": "copier",
    "aide": "aide", "a": "aide",
    "enquete": "enquete", "enquête": "enquete", "accuser": "accuser",
    "où": "ouensuis", "ou": "ouensuis", "bilan": "ouensuis", "resume": "ouensuis", "résumé": "ouensuis",
    "sauvegarder": "sauvegarder",
    "quitter": "quitter", "q": "quitter",
    "recommencer": "menu", "charger": "menu", "menu": "menu",
}

def _ou_en_suis(personnage, monde, inventaire, journal, gq, gpnj):
    """OÙ J'EN SUIS : un point clair sur le jour, la mission en cours et le prochain pas."""
    import temps
    from quetes import objectifs_visibles
    afficher_separateur()
    afficher_lent("  OÙ J'EN SUIS", Fore.YELLOW, delai=0.03)
    afficher_separateur()
    r = temps.jours_restants(personnage)
    afficher_message(f"  Jour {temps.jour_de(personnage)} sur {temps.JOURS_TOTAL} — {temps.texte_heure(personnage)} — "
                     f"il te reste {r} jour{'s' if r > 1 else ''} avant la fin du délai.", Fore.GREEN)
    nom_zone = monde.zones.get(personnage.zone_actuelle, {}).get("nom", personnage.zone_actuelle)
    afficher_message(f"  Tu es à : {nom_zone}.   PV {personnage.pv}/{personnage.pv_max} · Or {personnage.or_pieces}", Fore.WHITE)
    if getattr(personnage, "blessure", False):
        afficher_message("  ⚠ Une plaie reste ouverte : soigne-la (potion ou auberge).", Fore.RED)
    if getattr(personnage, "recherche", 0) > 0:
        afficher_message(f"  ⚠ Recherché par la garde ({personnage.recherche}/3) : évite la ville ou fais-toi pardonner.", Fore.RED)
    for b, mot in (("fatigue", "fatigue"), ("faim", "faim"), ("soif", "soif")):
        if getattr(personnage, b, 0) >= 75:
            afficher_message(f"  ⚠ {mot.capitalize()} critique.", Fore.RED)
    principales = ("enquete_meurtre", "choisir_faction", "trouver_document", "trouver_gris_gris",
                   "acte3_ceddo", "acte3_marabout", "acte3_samba", "acte3_reconciliation", "nourrir_ibou")
    afficher_message("", Fore.WHITE)
    vu = False
    for cle, data in gq.quetes_actives.items():
        if data["statut"] != "active" or cle not in principales:
            continue
        vu = True
        afficher_message(f"  Quête principale : {data['quete']['nom']}", Fore.YELLOW)
        for i, obj in objectifs_visibles(data["quete"]):
            if not obj.get("complete"):
                afficher_message(f"    ○ {obj['texte']}", Fore.WHITE)
    if not vu:
        afficher_message("  Aucune quête principale active : parle aux gens, explore.", Fore.WHITE)
    sec = [d["quete"]["nom"] for c, d in gq.quetes_actives.items() if d["statut"] == "active" and c not in principales]
    if sec:
        afficher_message("  Autres pistes : " + " · ".join(sec), Fore.WHITE)
    afficher_message("", Fore.WHITE)
    afficher_message("  (J = journal détaillé · CARTE = la carte)", Fore.WHITE)
    afficher_separateur()


def resume_etat(personnage, monde, inventaire, journal, gq, gpnj):
    """Résumé lisible de l'état du jeu (outil de développement : copié avec la partie)."""
    L = ["════════ ÉTAT DU JEU ════════",
         f"Personnage : {personnage.nom} — {personnage.genre} {personnage.race} {personnage.classe}, difficulté {personnage.difficulte}",
         f"Niv. {personnage.niveau} · PV {personnage.pv}/{personnage.pv_max} · Or {personnage.or_pieces} · XP {personnage.xp} · Acte {personnage.acte}",
         f"Zone : {personnage.zone_actuelle} · Faction : {personnage.faction}",
         f"Stats : {personnage.stats}",
         f"Arme : {inventaire.arme_equipee} · Armure : {inventaire.armure_equipee}",
         "Inventaire : " + ", ".join(o["nom"] for o in inventaire.objets),
         "Escorte active : " + str(getattr(personnage, "_escorte_active", False)),
         "Zones visitées : " + ", ".join(k for k, z in monde.zones.items() if z.get("visite")),
         "Relations : " + ", ".join(f"{p.nom}={p.relation}" for p in gpnj.pnj.values()),
         "Quêtes :"]
    for cle, d in gq.quetes_actives.items():
        marques = "".join("●" if o.get("complete") else "○" for o in d["quete"]["objectifs"])
        L.append(f"  - {cle} [{d['statut']}] {marques}")
    L.append(f"Indices du journal : {len(journal.indices)}")
    for i in journal.indices:
        L.append(f"  · [{i['zone']}] {i['texte']}")
    return "\n".join(L)

def lier_session(personnage, monde, inventaire, journal, gq, gpnj):
    """Relie tous les gestionnaires entre eux (nouvelle partie ET partie chargée)."""
    personnage._session_sauv = (inventaire, journal, gq, gpnj, monde)
    gq._personnage = personnage
    gq._gpnj = gpnj
    gq._inventaire = inventaire
    gq._monde = monde
    gq._journal = journal
    gpnj._monde = monde
    journal.set_gestionnaire_quetes(gq)

    def _echec_escorte():
        """Fuite ou défaite pendant une escorte : Baye Mor repart, la quête est à refaire."""
        personnage._escorte_active = False
        baye = gpnj.pnj.get("baye_ibou")
        if baye:
            baye.zone = "place_marche"
            baye.options_utilisees.pop("Neutre", None)
        gq.quetes_actives.pop("escorte_baye_ibou", None)
        afficher_lent("  Baye Mor : \"Je ne paie pas pour me faire abandonner ! Reviens me voir quand tu seras prêt.\"",
                      Fore.RED, delai=0.03)
        afficher_message("  [ Escorte échouée — tu peux la reprendre auprès de Baye Mor, au Marché ]", Fore.RED)
    personnage._echec_escorte = _echec_escorte
    personnage._inventaire = inventaire
    personnage._gpnj = gpnj
    try:
        inventaire.poids_max = 10 + personnage.trait("poids", 0)
    except Exception:
        pass
    try:
        from ui import get_interface
        itf = get_interface()
        if itf is not None and hasattr(itf, "etat_dev"):
            itf.etat_dev = lambda: resume_etat(personnage, monde, inventaire, journal, gq, gpnj)
    except Exception:
        pass
    monde.session = {"inventaire": inventaire, "journal": journal, "gq": gq, "gpnj": gpnj, "personnage": personnage}

def initialiser_jeu(personnage, silencieux=False):
    """silencieux=True : utilisé par le tutoriel (ni quêtes, ni bannière, ni équipement)."""
    import utils
    utils.synchroniser_nom_sokhna(personnage)
    monde = Monde()
    inventaire = Inventaire()
    journal = Journal()
    gq = GestionnaireQuetes()
    gpnj = GestionnairePNJ()
    lier_session(personnage, monde, inventaire, journal, gq, gpnj)
    if silencieux:
        gq._mode_tutoriel = True
        return (monde, inventaire, journal, gq, gpnj)

    # Équipement de départ : le sabre de garde et une potion (le joueur était de garde)
    _msg = afficher_message
    arme_depart, autres = Personnage.KITS.get(personnage.classe, ("sabre_garde", ["potion_soin"]))
    inventaire.ajouter(arme_depart)
    inventaire.equiper(arme_depart)
    for cle in autres:
        inventaire.ajouter(cle)

    gq.activer_quete("enquete_meurtre", silencieux=True)
    gq.activer_quete("choisir_faction", silencieux=True)
    afficher_message("", Fore.WHITE)
    afficher_separateur()
    try:
        from music import jouer_son
        jouer_son("act")
    except Exception:
        pass
    _a = max(1, int(getattr(personnage, "acte", 1) or 1))
    _titres = {1: ("L'ENQUÊTE", "Tu as sept jours pour trouver le vrai coupable."),
               2: ("LA VÉRITÉ CACHÉE", "Tu connais le suspect. Maintenant, trouve les preuves."),
               3: ("LA CONFRONTATION", "Le moment de vérité approche. Marche sur le sanctuaire.")}
    _t, _d = _titres.get(_a, _titres[1])
    try:
        import voix_texte as _VT
        _VT.dire(_VT.phrase_acte(_a))                         # voix du narrateur
    except Exception:
        pass
    afficher_lent(f"  ══ ACTE {_a} — {_t} ══", Fore.YELLOW, delai=0.04)
    afficher_lent(f"  {_d}", Fore.WHITE, delai=0.03)
    afficher_separateur()
    for cle in ("enquete_meurtre", "choisir_faction"):
        gq.annoncer_quete(cle)
    afficher_message("  (Tape J pour ton journal, AIDE pour les commandes, CARTE pour la carte.)", Fore.WHITE)
    afficher_message("", Fore.WHITE)
    return (monde, inventaire, journal, gq, gpnj)


# ══════════════════════════════════════════════════════════════════════════
#  OUTILS
# ══════════════════════════════════════════════════════════════════════════
import unicodedata

def _norm(texte):
    return unicodedata.normalize('NFD', texte).encode('ascii', 'ignore').decode('ascii').lower()

def _trouver_objet_zone(terme, zone, inventaire, prenable=False):
    """Cherche un objet de la zone : clé exacte, puis début de mot, puis morceau de nom.
    prenable=True ignore les décors (objets de type « indice »)."""
    objets_zone = zone.get("objets", []) if zone else []
    terme = _norm(terme).strip()
    if not terme:
        return None
    candidats = []
    for cle in objets_zone:
        objet = inventaire.obtenir_objet(cle)
        if prenable and objet and objet.get("type") == "indice":
            continue
        candidats.append((cle, _norm(cle), _norm(objet["nom"]) if objet else cle.lower()))
    for cle, k, n in candidats:
        if terme == k or terme == n:
            return cle
    for cle, k, n in candidats:
        mots = n.replace("'", " ").replace("-", " ").split() + k.split("_")
        if any(m.startswith(terme) for m in mots):
            return cle
    for cle, k, n in candidats:
        if terme in k or terme in n:
            return cle
    return None

def _gerer_issue_combat(resultat, personnage, monde):
    """Défaite / mort selon la difficulté. Retourne True si le joueur a été déplacé."""
    if resultat in ("evanoui", "sauvegarde", "mort_permanente"):
        monde.gerer_defaite(personnage, resultat)
        return True
    return False


# ══════════════════════════════════════════════════════════════════════════
#  GRIS-GRIS 2 (forêt, gardien) ET 3 (fleuve, plongée + Rab)
# ══════════════════════════════════════════════════════════════════════════
def _recuperer_gris_gris_2(personnage, monde, zone, inventaire, journal, gq):
    from combat import combat as lancer_combat
    if not zone.get("gardien_vaincu"):
        afficher_message("", Fore.WHITE)
        afficher_lent("  Une énergie sombre émane de la statuette. Une silhouette se lève dans l'ombre.", Fore.RED, delai=0.03)
        pause(0.8)
        nom_j = personnage.nom
        afficher_message("", Fore.WHITE)
        afficher_lent("  Un homme sort de l'ombre, une lance de bois noir à la main. Les perles de son collier luisent comme des braises.", Fore.WHITE, delai=0.03, mode="lecture")
        afficher_message("", Fore.WHITE)
        afficher_lent("  Maodo Ka : « Arrête-toi là, étranger. Ce coffre dort sous ce fromager depuis plus de dix saisons des pluies. "
                      "Ceux qui l'ont approché ne sont pas revenus le raconter. »", Fore.RED, delai=0.03, mode="lecture")
        afficher_message("", Fore.WHITE)
        afficher_lent(f"  {nom_j} : « Je ne viens pas voler. Ce gris-gris est lié à la mort du Damel : je dois savoir à qui il parle. »", Fore.GREEN, delai=0.03, mode="lecture")
        afficher_message("", Fore.WHITE)
        afficher_lent("  Maodo Ka : « Le Damel… Moi aussi, j'ai vu ce que cette amulette a fait de mon pays. On m'a confié ce coffre avec un serment : "
                      "ne l'ouvrir que pour celui que les ancêtres ont jugé. Je n'ai jamais osé demander qui les ancêtres jugeraient. »", Fore.RED, delai=0.03, mode="lecture")
        afficher_message("", Fore.WHITE)
        afficher_lent(f"  {nom_j} : « Alors juge-moi toi-même. »", Fore.GREEN, delai=0.03, mode="lecture")
        afficher_message("", Fore.WHITE)
        afficher_lent("  Maodo Ka : « Les ancêtres ne parlent plus par ma bouche, mais par mon bras. Sors ton arme, étranger : "
                      "si tu es celui qu'ils attendent, ils te le diront eux-mêmes. »", Fore.RED, delai=0.03, mode="lecture")
        afficher_message("", Fore.WHITE)
        afficher_lent("  Le gardien du gris-gris te fait face. Veux-tu l'affronter ? (O/N)", Fore.YELLOW, delai=0.03)
        if demander_commande() not in ("o", "oui"):
            afficher_lent("  Tu recules. Le gris-gris attend.", Fore.YELLOW, delai=0.03)
            return
        resultat = lancer_combat(personnage, "gardien_coffre", inventaire)
        if resultat != "victoire":
            if resultat == "fuite":
                afficher_lent("  Le gardien reste devant le gris-gris. Reviendras-tu ?", Fore.YELLOW, delai=0.03)
            else:
                _gerer_issue_combat(resultat, personnage, monde)
            return
        zone["gardien_vaincu"] = True
        afficher_lent("  Le gardien tombe. Le gris-gris est à toi.", Fore.GREEN, delai=0.03)
    if inventaire.ajouter("gris_gris_2") and "gris_gris_2" in zone["objets"]:
        zone["objets"].remove("gris_gris_2")

def _recuperer_gris_gris_3(personnage, monde, zone, inventaire, journal, gq):
    from combat import combat as lancer_combat, get_sous_type_arme
    indice_peche = any("brille au fond" in i["texte"].lower() or "entre deux rochers" in i["texte"].lower()
                       for i in journal.indices)
    if not indice_peche:
        afficher_message("  L'eau est trop profonde. Tu ne sais pas où chercher.", Fore.RED)
        afficher_message("  (Demande au Pêcheur Alioune s'il y a quelque chose d'étrange dans le fleuve.)", Fore.YELLOW)
        return
    afficher_message("", Fore.WHITE)
    afficher_lent("  Au fond, entre deux rochers noirs, tu vois scintiller le gris-gris.", Fore.WHITE, 0.03)
    arme_ok = (personnage.classe == "Marabout"
               or get_sous_type_arme(inventaire) in ("anti_rab", "anti_sokhna"))
    if not arme_ok:
        afficher_lent("  ⚠  Un Rab du fleuve garde cet endroit. Les armes ordinaires ne peuvent rien contre lui.", Fore.RED, 0.03)
        afficher_lent("  Il te faut une arme sacrée équipée (le Glaive sacré de Tëgg Moussa — demande conseil à Ibou).", Fore.RED, 0.03)
    if personnage.pv < personnage.pv_max * 0.6:
        afficher_lent(f"  ⚠  Tu es blessé ({personnage.pv}/{personnage.pv_max} PV). Le Rab du fleuve est redoutable : repose-toi d'abord à l'Auberge (REPOS).", Fore.RED, 0.03)
    afficher_lent("  Veux-tu plonger pour le récupérer ? (O/N)", Fore.YELLOW, 0.03)
    if demander_commande() not in ("o", "oui"):
        afficher_lent("  Tu hésites. Le gris-gris attend dans les profondeurs.", Fore.YELLOW, 0.03)
        return
    afficher_lent("  Tu inspires profondément et tu plonges dans les eaux sombres.", Fore.WHITE, 0.03)
    pause(1)
    afficher_lent("  L'eau est froide et noire. Tes poumons brûlent.", Fore.WHITE, 0.03)
    pause(0.5)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Une masse sombre surgit du fond du fleuve !", Fore.RED, delai=0.04)
    afficher_lent("  ⚠  Un Rab du Fleuve t'attaque ! La fuite est impossible !", Fore.RED, delai=0.04)
    resultat = lancer_combat(personnage, "rab_fleuve", inventaire, forcer_fuite_impossible=True)
    if resultat != "victoire":
        afficher_lent("  Tu n'as pas pu atteindre le gris-gris : il reste au fond du fleuve.", Fore.RED, 0.03)
        _gerer_issue_combat(resultat, personnage, monde)
        return
    afficher_lent("  Le Rab s'effondre en bulles noires. Tu replonges.", Fore.WHITE, 0.03)
    pause(0.5)
    afficher_lent("  Tes doigts se referment sur le collier de coquillages.", Fore.GREEN, 0.03)
    pause(0.5)
    afficher_lent("  Tu remontes à la surface, haletant.", Fore.WHITE, 0.03)
    if not inventaire.ajouter("gris_gris_3"):
        return
    if "gris_gris_3" in zone["objets"]:
        zone["objets"].remove("gris_gris_3")
    gq.synchroniser()


# ══════════════════════════════════════════════════════════════════════════
#  FORGE (Tëgg Moussa) : Glaive sacré, puis Lame de l'Ancêtre
# ══════════════════════════════════════════════════════════════════════════
def _bruit_forge():
    """Marteau sur l'enclume pendant que le texte attend (muet en test)."""
    import os as _os
    if _os.environ.get("HISTOIRE_AUTO") or _os.environ.get("DAMEL_FAST"):
        return
    try:
        import music
        music.jouer_son("forge", 0.9)          # le marteau résonne pendant que le texte s'écrit
    except Exception:
        pass


def _fin_forge():
    import os as _os
    if not (_os.environ.get("HISTOIRE_AUTO") or _os.environ.get("DAMEL_FAST")):
        pause(2.8)                              # laisse finir les derniers coups avant la suite


def _forger(personnage, monde, inventaire, journal, gq):
    if personnage.zone_actuelle != "quartier_forgerons":
        afficher_message("  Tu dois être au Quartier des Forgerons, auprès de Tëgg Moussa.", Fore.RED)
        return
    a = inventaire.possede
    if a("fragment_fer_sacre") and a("eau_fleuve_sacree") and not a("glaive_rab") and not a("lame_ibou"):
        afficher_lent("  Tëgg Moussa examine le fer sacré et l'eau du fleuve avec soin.", Fore.WHITE, 0.03)
        pause(1)
        _bruit_forge()
        afficher_lent("  Il forge jusqu'à l'aube. Le Glaive sacré luit d'une lueur dorée.", Fore.YELLOW, 0.04)
        _fin_forge()
        inventaire.retirer("fragment_fer_sacre")
        inventaire.retirer("eau_fleuve_sacree")
        inventaire.ajouter("glaive_rab")
        afficher_message("  (Équipe-le avec EQUIPER GLAIVE contre les Rab — il est presque inutile contre les humains.)", Fore.YELLOW)
    elif a("glaive_rab") and a("plumes_rab"):
        afficher_lent("  Tëgg Moussa plonge le Glaive sacré dans les plumes de Rab en fusion.", Fore.WHITE, 0.03)
        pause(1)
        _bruit_forge()
        afficher_lent("  La lame se couvre de signes des Pangool. La Lame de l'Ancêtre est née.", Fore.YELLOW, 0.04)
        _fin_forge()
        inventaire.retirer("glaive_rab")
        inventaire.retirer("plumes_rab")
        inventaire.ajouter("lame_ibou")
        afficher_message("  (Équipe-la avec EQUIPER LAME : c'est la seule arme qui blesse vraiment Sokhna Diaw.)", Fore.YELLOW)
    elif a("lame_ibou"):
        afficher_message("  Tëgg Moussa : \"Tu as déjà la Lame de l'Ancêtre. Va finir ce que tu as commencé.\"", Fore.WHITE)
    else:
        afficher_message("  Tëgg Moussa : \"Rien à forger avec ça.\"", Fore.WHITE)
        afficher_message("  • Glaive sacré  : Fragment de fer sacré (Hautes Terres) + Eau du fleuve sacrée (Bords du fleuve)", Fore.YELLOW)
        afficher_message("  • Lame de l'Ancêtre : Glaive sacré + Plumes de Rab vaincu", Fore.YELLOW)
    gq.synchroniser()


# ══════════════════════════════════════════════════════════════════════════
#  SANCTUAIRE : SCÈNE FINALE (5 dénouements)
# ══════════════════════════════════════════════════════════════════════════
FINS = {
    "ceddos": (1, "LE DAMEL DE FER", [
        "  Ta lame porte le dernier coup. Sokhna Diaw s'effondre ; les bougies s'éteignent une à une, le Rab se dissout dans la roche.",
        "  Devant les Ceddos assemblés, tu t'agenouilles et tu jures le serment ceddo — Ngor, jusqu'à la mort. Puis tu déposes la Lame de l'Ancêtre aux pieds de Demba Watt.",
        "  « Tu as juré de servir, pas de régner », dit-il. Il lève le poing ; les Ceddos l'acclament : ce n'est pas une lignée qu'ils couronnent, c'est l'épée. Demba Watt est Damel.",
        "  Ndéye Fatou est écartée du palais, les Marabouts chassés de Mbacké. Le Cayor est fort, craint — et divisé.",
        "  On te nomme capitaine du Damel. Les griots chantent ton nom ; dans les mosquées, on murmure déjà la guerre qui viendra."]),
    "marabouts": (2, "LE CAYOR DU LIVRE", [
        "  La voix de Thierno Kounta s'élève dans la grotte. Le pacte se brise comme une corde trop tendue ; le Rab est banni.",
        "  Sokhna Diaw, libérée et vide, est livrée vivante au jugement des sages.",
        "  Thierno Kounta proclame que la lignée des Damel s'arrête là : le Cayor sera conduit par la loi du Livre, et lui-même le conduira.",
        "  Tu deviens le protecteur de l'ordre. La paix règne — mais Demba Watt et ses Ceddos grondent derrière les murs."]),
    "sans_nom": (3, "LE RÈGNE DE LA LINGUÈRE", [
        "  Ndéye Fatou s'avance dans la grotte, la lettre scellée du Damel entre les mains, les trois gris-gris posés à tes pieds. Tu n'as pas dégainé : Sokhna Diaw est trop puissante pour qu'une lame suffise.",
        "  Elle lit à voix haute. Le Damel y reconnaît son tort envers le clan Diaw : la terre volée sera rendue, le nom de Lat Soukabé lavé. Les gris-gris, rendus à leur lignée, privent le Rab de la rancœur qui le nourrissait.",
        "  Sokhna Diaw baisse enfin les mains. On ne tue pas une promesse tenue. Elle est conduite devant le conseil, qui la condamne sans qu'une goutte de sang ne coule.",
        "  Ndéye Fatou est proclamée Linguère ; le trône reste vide, elle gouverne en régente. Tu deviens son bras droit.",
        "  Ni armée, ni clergé derrière vous : votre pouvoir ne tient qu'à la vérité. Le Cayor respire. Il ne dort pas."]),
    "pacte": (4, "LE PACTE", [
        "  Tu poses les trois gris-gris. Une voix sans corps monte de toute la grotte : Lat Soukabé avait rompu le pacte des ancêtres, et Sokhna Diaw n'était que leur main.",
        "  Tu choisis d'écouter. Le pacte est rétabli : les Rab reconnaissent Ndéye Fatou, fille du Damel, comme leur Damel. Sokhna est libérée de leur emprise.",
        "  Ndéye Fatou est couronnée, par le sang et par les ancêtres. Nul ne saura pourquoi le Cayor prospère.",
        "  Tu es le Gardien du pacte : tu ne quitteras plus jamais le Cayor. Les Rab sont ton serment — et tu es le leur."]),
    "seul": (5, "LE DAMEL SEUL", [
        "  Sans faction ni héritière pour te contester, le conseil se tourne vers toi : c'est toi qui as démasqué la meurtrière. Tu gardes la lettre scellée du Damel ; sans preuve, Ndéye Fatou ne peut rien contre toi.",
        "  Tu es acclamé Damel. Mais un Damel seul n'a ni armée, ni clergé, ni réseau. Ndéye Fatou, tenue à l'écart, devient ton ennemie.",
        "  Le Rab que tu as réduit au silence n'a pas pardonné. Chaque nuit, tu changes de chambre et tu dors avec ton arme à portée de main.",
        "  Tu as gardé la vérité, et il n'y avait personne à qui la dire."]),
    "mains_vides": (6, "LES MAINS VIDES DU VAINQUEUR", [
        "  Sokhna Diaw est tombée, et le Cayor n'a pas applaudi longtemps.",
        "  Sans camp pour te porter, le conseil te désigne Damel — quelques jours. Puis Ndéye Fatou paraît, la lettre scellée du Damel à la main : la volonté du roi mort, noir sur blanc. Le conseil se retourne ; la garde, lasse, ne bouge pas.",
        "  Tu es dépouillé du titre avant d'avoir porté la couronne. Tu quittes Mbacké avant l'aube, avec ta victoire — et rien dedans.",
        "  Une victoire sans preuve se laisse reprendre par la première main qui ouvre la bonne porte."]),
    "garde": (7, "LA GARDE DE LA LINGUÈRE", [
        "  Sokhna Diaw baisse les mains devant la lettre et les gris-gris rendus. Le Rab se retire ; la grotte redevient pierre et silence.",
        "  Ndéye Fatou lit la lettre devant le conseil, puis te cherche du regard. Tu offres ton épée ; elle t'offre un serment de sœur : générale de sa garde.",
        "  Le Cayor a une Linguère et une générale. Le conseil, qui ne peut contester la lettre, s'incline.",
        "  La paix est fragile ; elle tient à deux. Le Cayor respire. Il ne dort pas."]),
    "mariage": (7, "LE DAMEL ET LA LINGUÈRE", [
        "  Sokhna Diaw baisse les mains devant la lettre et les gris-gris rendus. Le Rab se retire ; la grotte redevient pierre et silence.",
        "  Ndéye Fatou lit la lettre devant le conseil, puis te cherche du regard. Tu as traversé le Cayor avec elle : l'ataya de cette nuit-là, le foulard qu'elle t'a noué dans la main, la ruelle où tu n'as pas hésité.",
        "  Tu demandes sa main. Elle sourit, cette fois sans fatigue : « Je ne veux pas régner seule. »",
        "  Le Cayor a un Damel et une Linguère. Le conseil, qui ne peut contester la lettre, s'incline. Nul ne dit que ce soit pour toujours.",
        "  La paix est fragile ; elle tient à deux. Le Cayor respire. Il ne dort pas."]),
}
NB_FINS = 7
SORT_SOKHNA = {
    "armes": "  La Lame de l'Ancêtre ouvre Sokhna Diaw. Elle s'effondre ; les symboles Rab s'effacent des murs.",
    "parole": "  Samba Laobé raconte l'histoire du clan Diaw. Chaque mot dissout un enchantement ; Sokhna s'agenouille.",
    "sceller": "  Tu scelles le Rab avec les trois gris-gris. La grotte se referme sur lui, et Sokhna Diaw s'effondre, vidée.",
}


def _fin_sans_faction(personnage, inventaire):
    """Sans camp : tu gardes la lettre → fin 5 ; Ndéye l'a (remise, ou prise dans les appartements) → fin 6."""
    return "seul" if inventaire.possede("lettre_scellee") else "mains_vides"


def _fichier_fins():
    from utils import chemin_donnees_utilisateur
    return chemin_donnees_utilisateur("fins.json")


def _fins_vues():
    try:
        import json
        with open(_fichier_fins(), encoding="utf-8") as f:
            return set(json.load(f).get("vues", []))
    except Exception:
        return set()


def _enregistrer_fin(cle):
    vues = _fins_vues()
    vues.add(cle)
    try:
        import json
        with open(_fichier_fins(), "w", encoding="utf-8") as f:
            json.dump({"vues": sorted(vues)}, f)
    except Exception:
        pass
    return vues


_GENRE_FIN = {"soldat": ("soldat", "guerrière"), "protecteur": ("protecteur", "protectrice"),
              "Gardien": ("Gardien", "Gardienne"), "le_seul": ("le seul", "la seule")}


def _respire(secondes):
    """Pause de lecture des fins : proportionnelle à la vitesse du texte, un appui sur une touche la saute."""
    import ui as _ui, threading, time as _t
    if _ui.FAST or _ui.VITESSE_TEXTE <= 0 or secondes <= 0:
        return
    if threading.current_thread() is threading.main_thread():
        _t.sleep(secondes * _ui.VITESSE_TEXTE)
    else:
        _ui._attendre(secondes * _ui.VITESSE_TEXTE)


def _son_fin(cle, volume=0.7):
    """Bruitage ponctuel d'une scène de fin."""
    try:
        import music
        music.jouer_son(cle, volume)
    except Exception:
        pass


def _ambiance_fin(canal, cle, volume=0.3):
    """Ambiance en boucle d'une scène de fin (canal 6 ou 7), à fond bas."""
    try:
        import music
        music.jouer_son_canal(cle, canal=canal, volume=volume, boucle=True)
    except Exception:
        pass


def _couper_ambiances_fin(fondu=1800):
    try:
        import music
        music.arreter_canal(6, fondu)
        music.arreter_canal(7, fondu)
    except Exception:
        pass


def _entree_pour_continuer():
    """Respiration entre deux blocs d'une grande scène : le joueur lit à son rythme."""
    import ui as _ui
    _ui.entree_pour_continuer()


def _chemin_voix(identifiant, femme):
    """Fichier de voix d'une réplique : voix/<id>_h|_f.ogg si le texte change selon le genre, sinon voix/<id>.ogg."""
    import os as _os, sys as _sys
    base = getattr(_sys, "_MEIPASS", _os.path.dirname(_os.path.abspath(__file__)))
    for nom in (f"{identifiant}_{'f' if femme else 'h'}.ogg", f"{identifiant}.ogg"):
        c = _os.path.join(base, "voix", nom)
        if _os.path.exists(c):
            return c
    return None


def _voix_replique(chemin):
    """Lance la voix d'une réplique (sans bloquer le texte)."""
    if not chemin:
        return
    try:
        import music
        music.couper_voix(120)
        music.jouer_voix(chemin)
    except Exception:
        pass


def _attendre_fin_voix():
    """Laisse la voix finir avant la réplique suivante (la touche Entrée/une vitesse nulle ne la saute pas)."""
    import time as _t
    try:
        import music, ui as _ui
        if _ui.FAST:
            music.couper_voix(50)
            return
        limite = _t.time() + 25
        while music.voix_en_cours() and _t.time() < limite:
            _t.sleep(0.05)
    except Exception:
        pass


def _jouer_texte_fin(items, personnage, pause_n=None, prefixe=None):
    """Joue une scène de fin (voir textes_fins.py) : narration, dialogues, pauses ; les conditions filtrent.
    Cadence lente pour pouvoir lire : la pause suit la longueur de la ligne, plus un temps d'impact après chaque réplique."""
    import ui as _ui
    drapeaux = getattr(personnage, "_flags_fin", set())
    femme = getattr(personnage, "genre", "") == "Femme"
    nom = getattr(personnage, "nom", "")

    def fmt(t):
        t = t.replace("{nom}", nom).replace("{e}", "e" if femme else "")
        for cle, (h, f) in _GENRE_FIN.items():
            t = t.replace("{" + cle + "}", f if femme else h)
        return t

    # Identifiants des répliques (même numérotation que outils/voix/extraire_repliques.py : toutes les « d » de la liste d'origine)
    ids_voix, _k, _kn = {}, 0, 0
    for it in items:
        if it[0] == "d":
            _k += 1
            ids_voix[id(it)] = f"{prefixe}_{_k:02d}" if prefixe else None
        elif it[0] in ("n", "p"):                      # narration : voix du narrateur, <section>_N<NNN>
            _kn += 1
            ids_voix[id(it)] = f"{prefixe}_N{_kn:03d}" if prefixe else None
    # Scène parlée : la musique passe au second plan pour que les voix restent claires (rétablie à la fin de la scène)
    vol_avant = None
    try:
        import music as _m
        if prefixe and _m.VOIX_ACTIVES and any(_chemin_voix(v, femme) for v in ids_voix.values() if v):
            vol_avant = _m.volume_musique_actuel()
            if vol_avant:
                _m.volume_musique(vol_avant * 0.55)
    except Exception:
        vol_avant = None
    ancien = _ui.DUREE_MAX_LIGNE
    _ui.DUREE_MAX_LIGNE = 24.0
    depuis_coupure = 0                           # éléments joués depuis la dernière coupure « Entrée »
    visibles = [it for it in items if it[0] in ("b", "s", "a", "v", "x", "l") or not (len(it) > 3 or (it[0] != "d" and len(it) > 2))
                or it[-1] in drapeaux]
    try:
        for n, it in enumerate(visibles):
            if it[0] == "b":                        # coupure : Entrée pour continuer
                _entree_pour_continuer()
                depuis_coupure = 0
                continue
            if it[0] == "s":                        # ("s", clé, volume) : bruitage
                _son_fin(it[1], it[2] if len(it) > 2 else 0.7)
                continue
            if it[0] == "a":                        # ("a", clé, volume) : ambiance en boucle, canal 6
                _ambiance_fin(6, it[1], it[2] if len(it) > 2 else 0.3)
                continue
            if it[0] == "v":                        # ("v", clé, volume) : seconde ambiance, canal 7
                _ambiance_fin(7, it[1], it[2] if len(it) > 2 else 0.3)
                continue
            if it[0] == "x":                        # ("x",) : coupe les ambiances en fondu
                _couper_ambiances_fin()
                continue
            if it[0] == "l":                        # ("l", "NOM DU LIEU") : le titre du lieu change
                _ui.definir_lieu(it[1])
                continue
            # Une scène longue sans coupure d'auteur : on en place une toutes les 9 interventions
            if depuis_coupure >= 9 and it[0] == "n" and len(visibles) > 20:
                _entree_pour_continuer()
                depuis_coupure = 0
            genre = it[0]
            if genre == "n":
                texte = fmt(it[1])
                ident = ids_voix.get(id(it))
                chemin_voix = _chemin_voix(ident, femme) if ident else None
                _voix_replique(chemin_voix)
                afficher_lent("  " + texte, Fore.WHITE, delai=0.03, mode="lecture", cps=22)
                if chemin_voix:
                    _attendre_fin_voix()
                    _respire(0.5)
                else:
                    _respire(1.2 + len(texte) / 90)
            elif genre == "d":
                qui, texte = fmt(it[1]), fmt(it[2])
                if qui == "Sokhna Diaw":
                    couleur = Fore.RED
                elif qui.startswith("Voix"):
                    couleur = Fore.MAGENTA
                else:
                    couleur = Fore.GREEN
                ident = ids_voix.get(id(it))
                chemin_voix = _chemin_voix(ident, femme) if ident else None
                _voix_replique(chemin_voix)
                afficher_lent(f"  {qui} : « {texte} »", couleur, delai=0.03, mode="lecture", cps=19)
                if chemin_voix:
                    _attendre_fin_voix()
                    _respire(0.8)
                else:
                    _respire(1.8 + len(texte) / 85)    # le temps que la réplique « résonne »
            elif genre == "p":
                afficher_message("", Fore.WHITE, mode="instant")
                _respire(1.6)
                chemin_voix = _chemin_voix(ids_voix.get(id(it)), femme) if ids_voix.get(id(it)) else None
                _voix_replique(chemin_voix)
                afficher_lent("  " + fmt(it[1]), Fore.YELLOW, delai=0.05, mode="lecture", cps=16)
                if chemin_voix:
                    _attendre_fin_voix()
                _respire(3.0)
            depuis_coupure += 1
            suite = next((x for x in visibles[n + 1:] if x[0] not in ("s", "a", "v", "x", "l")), None)
            if suite is not None and suite[0] != "b":
                afficher_message("", Fore.WHITE, mode="instant")      # ligne vide entre deux interventions
    finally:
        _ui.DUREE_MAX_LIGNE = ancien
        if vol_avant:
            try:
                import music as _m
                _m.volume_musique(vol_avant)
            except Exception:
                pass


def _drapeaux_fin(personnage, inventaire, gq, gpnj, combat=False, samba=False):
    """Mémorise ce qui colore les textes de fin (combat choisi, Samba, Ibou…)."""
    d = set()
    d.add("combat" if combat else "sans_combat")
    d.add("femme" if getattr(personnage, "genre", "") == "Femme" else "homme")
    if samba:
        d.add("samba")
    try:
        if gq.est_terminee("liberer_ibou"):
            d.add("ibou")
    except Exception:
        pass
    n = gpnj.pnj.get("ndeye_fatou")
    if n is not None and n.relation == "Allié":
        d.add("ndeye_allie")
    personnage._flags_fin = d


SCENE_DE_FIN = {"ceddos": "armes_ceddos", "marabouts": "priere", "pacte": "ecouter"}


def _afficher_bilan_partie(personnage):
    """Statistiques de fin : ce que ta route a laissé derrière elle."""
    try:
        import temps
        s = getattr(personnage, "suivi", {}) or {}
        afficher_message("", Fore.WHITE)
        afficher_separateur()
        afficher_lent("  TON PASSAGE EN CHIFFRES", Fore.YELLOW, delai=0.03)
        afficher_message(f"  Jours écoulés : {min(temps.jour_de(personnage), temps.JOURS_TOTAL)} sur {temps.JOURS_TOTAL}", Fore.WHITE)
        afficher_message(f"  Combats : {s.get('combats', 0)} (victoires {s.get('victoires', 0)}, fuites {s.get('fuites', 0)}, défaites {s.get('defaites', 0)})", Fore.WHITE)
        afficher_message(f"  Événements de route vécus : {len(getattr(personnage, '_evts', []) or [])}", Fore.WHITE)
        afficher_message(f"  Niveau {personnage.niveau} · {personnage.or_pieces} or · faction : {personnage.faction or 'aucune'}", Fore.WHITE)
        c = getattr(personnage, "compagnon", None)
        afficher_message("  Compagnon : " + (c["nom"] if c else "aucun (tu as marché seul)" if getattr(personnage, "solitaire", False) else "aucun"), Fore.WHITE)
        afficher_separateur()
    except Exception:
        pass


def _terminer_aventure(personnage, monde, cle_fin, methode=None, extras=None, scene=None):
    import textes_fins as TF
    numero, titre, lignes = FINS[cle_fin]
    personnage._fin = cle_fin
    zone = monde.obtenir_zone("sanctuaire_sokhna")
    if zone:
        zone["presents"] = []
    afficher_message("", Fore.WHITE)
    # ── 1. La scène dans la grotte (dialogues, narration) ──
    if scene is None:
        scene = SCENE_DE_FIN.get(cle_fin)
        if scene is None and cle_fin in ("seul", "mains_vides"):
            scene = "armes_seul" if methode == "armes" else methode
    if scene in TF.SCENES:
        _jouer_texte_fin(TF.SCENES[scene], personnage, prefixe=f"SC_{scene}")
    if methode != "armes" and cle_fin != "marabouts" and not (scene == "" and cle_fin in ("mariage", "garde")):      # fin sans combat : Sokhna souffre (la prière joue son propre cri)
        try:
            from music import jouer_son
            jouer_son("detresse_sokhna_2")
        except Exception:
            pass
        _respire(1.5)
    # ── 2. La carte de la fin ──
    _couper_ambiances_fin()
    for _ in range(3):
        afficher_message("", Fore.WHITE, mode="instant")
    afficher_message("                    ✦   ✦   ✦", Fore.YELLOW, mode="instant")
    _respire(1.5)
    afficher_separateur()
    try:
        from music import jouer_musique
        jouer_musique("fin_sombre" if cle_fin in FINS_SOMBRES else "fin", volume=0.35, boucle=True, fondu=1500, force=True)   # refrain de fin, en boucle jusqu'à la fin de l'épilogue
    except Exception:
        pass
    _respire(1.2)
    try:
        from music import jouer_son
        jouer_son("impact_sombre", 0.8)
    except Exception:
        pass
    afficher_lent(f"  ✦ FIN {numero} SUR {NB_FINS} — {titre} ✦", Fore.YELLOW, delai=0.05)
    afficher_separateur()
    _respire(3.5)
    # ── 3. L'épilogue ──
    if cle_fin in TF.EPILOGUES:
        _jouer_texte_fin(TF.EPILOGUES[cle_fin], personnage, prefixe=f"EP_{cle_fin}")
    else:
        for l in lignes:
            afficher_lent(l, Fore.WHITE, delai=0.03)
            pause(0.5)
    afficher_message("", Fore.WHITE)
    _couper_ambiances_fin(2500)
    _respire(1.0)
    _voix_replique(_chemin_voix("FIN_dernier", getattr(personnage, "genre", "") == "Femme"))     # « …guerrier / guerrière. »
    afficher_lent(f"  Le Cayor ne t'oubliera pas, {personnage.nom}. Et toi, tu ne l'oublieras jamais.", Fore.YELLOW, delai=0.04)
    _attendre_fin_voix()
    _afficher_bilan_partie(personnage)
    _respire(2.5)
    _sortie_musicale_fin()
    vues = _enregistrer_fin(cle_fin)
    _afficher_fins_decouvertes(vues, personnage)


FINS_SOMBRES = {"ceddos", "marabouts", "seul", "mains_vides"}     # refrain sombre ; les autres gardent le refrain d'origine


def _sortie_musicale_fin():
    """Fin de l'épilogue : le refrain s'éteint, le bruitage de victoire sonne, puis la musique de base du jeu repart."""
    try:
        import music, pygame
        if music._init_pygame():
            pygame.mixer.music.fadeout(3000)
        _respire(3.2)
        music.jouer_son("victoire", 0.8)
        _respire(2.6)
        music.jouer_musique("menu", volume=0.5, boucle=True, fondu=2000, force=True)
    except Exception:
        pass


def _fins_du_personnage(personnage):
    """Les 7 fins visibles pour ce personnage : les 6 communes + la fin 7 de son genre."""
    exclue = "mariage" if getattr(personnage, "genre", "") == "Femme" else "garde"
    return sorted(((k, v) for k, v in FINS.items() if k != exclue), key=lambda kv: kv[1][0])


def _afficher_fins_decouvertes(vues, personnage):
    import sys as _sys, os as _os, ui as _ui

    def _l(txt, couleur, pause=None):
        """Une ligne à la fois : affichage, flush, pause de lecture (une touche la saute ; muette en test)."""
        afficher_message(txt, couleur, mode="instant")
        _sys.stdout.flush()
        if _ui.FAST or _ui.VITESSE_TEXTE <= 0 or _os.environ.get("HISTOIRE_AUTO"):
            return
        _ui._attendre(pause if pause is not None else (0.45 if txt.strip() else 0.25))

    rang = _fins_du_personnage(personnage)
    nb = sum(1 for k, _ in rang if k in vues)
    afficher_separateur()
    _l(f"  FINS DÉCOUVERTES : {nb} sur {len(rang)}", Fore.CYAN, 4.0)
    _l("", Fore.WHITE, 1.0)
    def cellule(kv):
        k, (num, titre, _) = kv
        return f"{'✔' if k in vues else '✘'} {num}. {titre if k in vues else '???'}"

    # Deux fins par ligne (1-2, 3-4, 5-6, 7) ; chaque fin a sa propre pause de lecture : une fin découverte se savoure,
    # une fin à venir se laisse deviner. La ligne reste affichée pendant la somme des deux pauses.
    pause_fin = lambda kv: 3.8 if kv[0] in vues else 2.2
    for i in range(0, len(rang), 2):
        gauche = cellule(rang[i])
        droite = cellule(rang[i + 1]) if i + 1 < len(rang) else ""
        duree = pause_fin(rang[i]) + (pause_fin(rang[i + 1]) if i + 1 < len(rang) else 0)
        _l(f"    {gauche:<38}{droite}", Fore.CYAN, duree)
    _l("    ☠  " + ("Le Couronnement" if "couronnement" in vues else "???"), Fore.CYAN, 3.8 if "couronnement" in vues else 2.2)
    _l("", Fore.WHITE, 1.6)
    _l("    ✘ = pas encore découverte", Fore.WHITE, 3.5)
    _l("", Fore.WHITE)
    _l("  ✦ À savoir : les fins 1 à 6 sont les mêmes pour tous les joueurs.", Fore.YELLOW, 3.6)
    _l("    La fin 7 dépend de ton personnage : un homme et une femme", Fore.YELLOW, 1.6)
    _l("    n'ont pas la même. Elle ne se débloque que sous certaines conditions.", Fore.YELLOW, 4.5)
    afficher_separateur()
    _l("  ET MAINTENANT, QUE FAIS-TU ?", Fore.YELLOW, 3.2)
    _l("", Fore.WHITE)
    _l("    recommencer   Une nouvelle aventure. Tes fins découvertes sont conservées.", Fore.GREEN, 1.4)
    _l("    charger       Reprendre une partie sauvegardée.", Fore.GREEN, 1.4)
    _l("    quitter       Fermer le jeu.", Fore.GREEN, 1.8)
    _l("", Fore.WHITE)
    _l("  Tu peux aussi continuer d'explorer le Cayor.", Fore.WHITE, 1.6)
    _l("  ➜ Tape ce que tu veux faire : recommencer, charger ou quitter.", Fore.YELLOW)
    afficher_separateur()


def _conditions_pacte(personnage, inventaire, gq, gpnj):
    """Fin secrète : les trois offres refusées, les gris-gris réunis, Ibou libéré et de confiance."""
    if getattr(personnage, "faction", None):
        return False
    if len(getattr(personnage, "factions_refusees", set())) < 3:
        return False
    if not all(inventaire.possede(c) for c in ("gris_gris_1", "gris_gris_2", "gris_gris_3")):
        return False
    if not gq.est_terminee("liberer_ibou"):
        return False
    ibou = gpnj.pnj.get("prisonnier_ibou")
    return bool(ibou and ibou.relation in ("Confiant", "Allié"))


def scene_finale(personnage, monde, inventaire, journal, gq, gpnj):
    from combat import combat as lancer_combat, get_sous_type_arme
    if getattr(personnage, "_fin", None):
        afficher_message("  Le sanctuaire est silencieux. Sokhna Diaw n'est plus là.", Fore.WHITE)
        return
    faction = getattr(personnage, "faction", None)
    pacte = _conditions_pacte(personnage, inventaire, gq, gpnj)
    afficher_message("", Fore.WHITE)
    import textes_fins as TF
    _drapeaux_fin(personnage, inventaire, gq, gpnj)
    _jouer_texte_fin(TF.OUVERTURE.get(faction, TF.OUVERTURE[None]), personnage, prefixe=f"OUV_{faction or 'sans_camp'}")
    if pacte:
        _jouer_texte_fin(TF.OUVERTURE_PACTE, personnage, prefixe="OUV_pacte")

    while True:
        options = []
        if faction in (None, "ceddos"):
            options.append(("armes", "Affronter Sokhna Diaw par les armes."))
        if faction is None and gq.est_active("acte3_samba"):
            options.append(("parole", "Laisser Samba Laobé parler. (La Parole du Griot)"))
        if faction == "marabouts" and gq.est_active("acte3_marabout"):
            options.append(("priere", "Briser le pacte par la prière. (La Voie de la Foi)"))
        if faction == "sans_nom" and gq.est_active("acte3_reconciliation"):
            options.append(("reconciliation", "Négocier avec la lettre scellée et les trois gris-gris."))
        if faction is None and all(inventaire.possede(c) for c in ("gris_gris_1", "gris_gris_2", "gris_gris_3")):
            options.append(("sceller", "SCELLER le Rab avec les trois gris-gris. (Irréversible)"))
            if pacte:
                options.append(("ecouter", "ÉCOUTER la voix des Rab. (Irréversible)"))
        options.append(("partir", "Quitter le sanctuaire pour l'instant."))
        afficher_message("", Fore.WHITE)
        for i, (_, txt) in enumerate(options, 1):
            afficher_lent(f"  {i}. {txt}", Fore.GREEN, delai=0.02)
        choix = demander_commande()
        cle = None
        if choix.isdigit() and 1 <= int(choix) <= len(options):
            cle = options[int(choix) - 1][0]
        else:
            for k, txt in options:
                if len(choix) >= 3 and choix in txt.lower():
                    cle = k
                    break
        if cle is None:
            afficher_message("  Choix invalide.", Fore.RED)
            continue

        _couper_ambiances_fin(900)               # l'ambiance de la grotte ne doit pas traîner sous un combat ou hors du sanctuaire
        if cle == "partir":
            afficher_lent("  Tu recules. Sokhna Diaw te regarde partir sans bouger.", Fore.WHITE, 0.03)
            return

        if cle == "armes":
            if get_sous_type_arme(inventaire) != "anti_sokhna":
                afficher_lent("  Ta lame traverse Sokhna Diaw comme de la fumée. Son Rab éclate de rire.", Fore.RED, 0.03)
                afficher_lent("  ⚠  Seule la Lame de l'Ancêtre (Glaive sacré + plumes de Rab, forgée par Tëgg Moussa) peut la blesser. "
                              "Équipe-la, ou trouve une autre voie.", Fore.RED, 0.03)
                continue
            decalage = 0
            ibou = gpnj.pnj.get("prisonnier_ibou")
            if ibou and ibou.relation == "Allié":
                afficher_lent("  Ibou surgit de l'ombre et frappe Sokhna Diaw avant même que tu ne bouges !", Fore.GREEN, 0.03)
                decalage = 12
            allies = None
            if faction == "ceddos":
                _voix_replique(_chemin_voix("ENT_ceddos_demba", False))
                afficher_lent("  Demba Watt entre derrière toi, la main sur la poitrine : « Ngor. Je ne te laisserai pas seul avec elle. »", Fore.GREEN, 0.03, mode="lecture", cps=19)
                _attendre_fin_voix()
                allies = ["demba"]
            else:
                afficher_lent("  Personne ne se tient à tes côtés. Tu t'avances seul entre les bougies.", Fore.WHITE, 0.04)
            _voix_replique(_chemin_voix("ENT_armes_sokhna", False))
            afficher_lent("  Sokhna Diaw : \"Alors meurs, soldat.\"", Fore.RED, 0.03, mode="lecture", cps=19)
            _attendre_fin_voix()
            _drapeaux_fin(personnage, inventaire, gq, gpnj, combat=True)
            resultat = lancer_combat(personnage, "sokhna_diaw_boss", inventaire, degats_initiaux=decalage, allies=allies)
            if resultat == "victoire":
                if gq.est_active("acte3_ceddo"):
                    gq.completer_objectif("acte3_ceddo", 2)
                if faction == "ceddos":
                    _terminer_aventure(personnage, monde, "ceddos", "armes")
                else:
                    _fin_arrivee(personnage, monde, inventaire, gq, "armes")
                return
            if _gerer_issue_combat(resultat, personnage, monde):
                return
            continue

        if cle == "parole":
            _drapeaux_fin(personnage, inventaire, gq, gpnj, samba=True)
            gq.completer_objectif("acte3_samba", 2)
            _fin_arrivee(personnage, monde, inventaire, gq, "parole")
            return

        if cle == "priere":
            gq.completer_objectif("acte3_marabout", 2)
            _terminer_aventure(personnage, monde, "marabouts")
            return

        if cle == "reconciliation":
            import ndeye
            histoire = ndeye.H(personnage)
            manque = []
            if not histoire.get("lettre_remise") and not inventaire.possede("lettre_scellee"):
                manque.append("la lettre scellée du Damel")
            for n, c in enumerate(("gris_gris_1", "gris_gris_2", "gris_gris_3"), 1):
                if not inventaire.possede(c):
                    manque.append(f"le gris-gris n°{n}")
            if manque:
                afficher_lent("  Sokhna Diaw : \"Des mots ? Sans preuve ? Il te manque " + ", ".join(manque) + ".\"", Fore.RED, 0.03)
                continue
            if not histoire.get("lettre_remise"):         # elle doit être entre les mains de Ndéye Fatou
                inventaire.retirer("lettre_scellee")
                histoire["lettre_remise"] = True
                afficher_lent("  Avant d'entrer, tu as remis la lettre scellée à Ndéye Fatou, qui t'attendait à l'entrée du sanctuaire.", Fore.WHITE, 0.03)
            gq.completer_objectif("acte3_reconciliation", 3)
            import textes_fins as TF
            _jouer_texte_fin(TF.SCENES["reconciliation_negocie"], personnage, prefixe="SC_reconciliation_negocie")
            # Le héros (mariage) et l'héroïne (garde de la Linguère) ont la même scène de la lettre que la fin 3, puis une invitation de Ndéye
            proposition = ("mariage" if ndeye.conditions_mariage(personnage, gpnj)
                           else "garde" if ndeye.conditions_garde(personnage, gpnj) else None)
            if proposition:
                _jouer_texte_fin(TF.SCENES["reconciliation_fin"], personnage, prefixe="SC_reconciliation_fin")
                cle_inv = f"{proposition}_invitation"
                _jouer_texte_fin(TF.SCENES[cle_inv], personnage, prefixe=f"SC_{cle_inv}")
                afficher_message("", Fore.WHITE)
                if proposition == "mariage":
                    afficher_lent("  Rejoindre Ndéye Fatou sur la terrasse ce soir ? (O/N)   O : Je viens · N : Une autre fois", Fore.YELLOW, 0.03)
                else:
                    afficher_lent("  Veiller avec Ndéye Fatou cette nuit ? (O/N)   O : Je tiens la porte · N : Une autre fois", Fore.YELLOW, 0.03)
                if demander_commande().strip().lower() in ("o", "oui"):
                    _terminer_aventure(personnage, monde, proposition, scene="")      # scene="" : la scène a déjà été jouée
                    return
                afficher_lent("  Elle hoche la tête, et repart vers le conseil.", Fore.WHITE, 0.03)
                _terminer_aventure(personnage, monde, "sans_nom", scene="")
                return
            _terminer_aventure(personnage, monde, "sans_nom", scene="reconciliation_fin")
            return

        if cle in ("sceller", "ecouter"):
            verbe = "sceller le Rab" if cle == "sceller" else "écouter les Rab"
            afficher_lent(f"  Choisir de {verbe} est IRRÉVERSIBLE. Confirmer ? (O/N)", Fore.YELLOW, 0.03)
            if demander_commande() not in ("o", "oui"):
                if cle == "sceller":                  # reculer devant le sceau : Sokhna attaque, le combat se lance
                    afficher_lent("  Sokhna Diaw : \"Tu hésites ? Alors tu n'as rien à faire dans ma grotte.\"", Fore.RED, 0.03)
                    afficher_lent("  Les bougies se couchent d'un seul souffle. Elle se jette sur toi.", Fore.RED, 0.03)
                    _drapeaux_fin(personnage, inventaire, gq, gpnj, combat=True)
                    resultat = lancer_combat(personnage, "sokhna_diaw_boss", inventaire)
                    if resultat == "victoire":
                        _fin_arrivee(personnage, monde, inventaire, gq, "armes")
                        return
                    if _gerer_issue_combat(resultat, personnage, monde):
                        return
                continue
            if cle == "ecouter":
                _terminer_aventure(personnage, monde, "pacte")
            else:
                _fin_arrivee(personnage, monde, inventaire, gq, "sceller")
            return


def _fin_arrivee(personnage, monde, inventaire, gq, methode):
    """Fin sans camp (parole, sceau, armes en solitaire) : 5 si tu gardes la lettre, 6 si Ndéye l'a."""
    cle = _fin_sans_faction(personnage, inventaire)
    _terminer_aventure(personnage, monde, cle, methode)


# ══════════════════════════════════════════════════════════════════════════
#  TRAITEMENT DES COMMANDES
# ══════════════════════════════════════════════════════════════════════════
def traiter_commande(commande, personnage, monde, inventaire, journal, gq, gpnj):
    commande = commande.strip().lower()
    if commande in ("se reposer", "reposer", "se reposer."):
        commande = "repos"
    if commande.replace("’", "'") in ("où j'en suis", "ou j'en suis", "où j en suis", "ou j en suis"):
        commande = "ou"
    _m = commande.split(" ", 1)
    if len(_m) == 2 and _m[0] in ("regarder", "r", "voir", "observer") and _m[1].strip():
        commande = "examiner " + _m[1].strip()      # « regarder amulette » = « examiner amulette »
    try:
        res = _executer(commande, personnage, monde, inventaire, journal, gq, gpnj)
        # durée des petites actions (les déplacements, dialogues et combats comptent déjà)
        mot = commande.split(" ", 1)[0]
        if mot in ("examiner", "x"):
            _temps("examiner", personnage, gpnj)
        elif mot == "prendre":
            _temps("prendre", personnage, gpnj)
        # fin du temps imparti, effondrement par la fatigue
        if res not in ("quitter", "menu"):
            import besoins
            besoins.traiter(personnage, monde, inventaire, journal, gq, gpnj)
        return res
    finally:
        # Après chaque commande : objectifs rattrapés, passages d'acte, carte à jour
        gq.synchroniser()
        try:
            from ui import get_interface
            itf = get_interface()
            if itf is not None and hasattr(itf, "rafraichir_carte"):
                itf.rafraichir_carte(monde, personnage)
            if itf is not None and hasattr(itf, "mettre_a_jour_joueur"):
                itf.mettre_a_jour_joueur(personnage, inventaire, monde)
        except Exception:
            pass


POINTS_D_EAU = {"palais_royal", "place_marche", "auberge", "mosquee", "quartier_forgerons",
                "village_lebou", "bords_fleuve", "port_dakar"}


def _afficher_besoins(personnage):
    import besoins
    afficher_message("", Fore.WHITE)
    afficher_separateur()
    afficher_message("  TON ÉTAT", Fore.YELLOW, mode="info")
    for b in ("fatigue", "faim", "soif"):
        v = int(getattr(personnage, b, 0))
        coul = Fore.RED if v >= besoins.CRITIQUE else (Fore.YELLOW if v >= besoins.GENE else Fore.GREEN)
        pleins = v // 10
        afficher_segments([(f"  {besoins.NOMS[b]:<8} {v:>3}/100  ", Fore.WHITE), ("■" * pleins, coul),
                           ("□" * (10 - pleins), Fore.WHITE), (f"  {besoins.libelle(personnage, b)}", coul)], mode="fiche")
    afficher_message("  (DORMIR à l'auberge, MANGER, BOIRE.)", Fore.YELLOW, mode="info")
    afficher_separateur()


def _meilleur_aliment(inventaire, effet, manque):
    """Parmi les aliments/boissons portés, celui qui colle le mieux au manque : le plus gros qui ne
    gaspille pas (valeur <= manque + 10), sinon le plus petit."""
    portes = [(cle, o) for cle, o in inventaire.catalogue.items()
              if o.get("effet") == effet and inventaire.possede(cle)]
    if not portes:
        return None
    ok = [x for x in portes if x[1]["valeur_effet"] <= manque + 10]
    cle = max(ok, key=lambda x: x[1]["valeur_effet"])[0] if ok else min(portes, key=lambda x: x[1]["valeur_effet"])[0]
    return cle


def _fen(titre, fonction):
    """Journal, inventaire, aide, lexique… : le texte s'ouvre dans une fenêtre, comme la carte (Échap pour fermer)."""
    import ui
    ui.dans_fenetre(titre, fonction)


def _chercher_porte(inventaire, effet, nom):
    """Clé d'un aliment/boisson porté dont le nom contient ce qu'on a tapé, sinon None."""
    n = _norm(nom)
    for cle, o in inventaire.catalogue.items():
        if o.get("effet") == effet and inventaire.possede(cle) and (n in _norm(o["nom"]) or n in _norm(cle)):
            return cle
    return None


def _boire(personnage, inventaire, gpnj, nom=None):
    import besoins
    if nom:                                              # BOIRE <objet> : l'objet du sac, sinon l'eau du lieu
        cle = _chercher_porte(inventaire, "eau", nom)
        if cle:
            inventaire.utiliser(cle, personnage)
            return
        if not any(w in _norm(nom) for w in ("eau", "source", "puits", "fleuve")):
            afficher_message(f"  Tu n'as rien qui s'appelle « {nom} » à boire dans ton sac.", Fore.RED)
            return
    if personnage.zone_actuelle in POINTS_D_EAU:
        afficher_lent("  Tu bois longuement à l'eau fraîche.", Fore.GREEN, delai=0.03)
        besoins.boire(personnage, 60)
        _temps("objet", personnage, gpnj, 2)
        return
    cle = _meilleur_aliment(inventaire, "eau", getattr(personnage, "soif", 50))
    if cle:
        inventaire.utiliser(cle, personnage)
        return
    afficher_message("  Pas d'eau ici, et rien à boire dans ton sac. (En ville et aux points d'eau, BOIRE est gratuit.)", Fore.RED)


def _menu_mariama(inventaire, gpnj):
    """[(clé, nom, prix)] des aliments que Mariama sert à table."""
    m = gpnj.pnj.get("aubergiste_mariama") if gpnj else None
    res = []
    if not m:
        return res
    for dial in m.dialogues.values():
        for opt in dial.get("options", []):
            if opt.get("effet") == "boutique":
                for cle in opt.get("catalogue", []):
                    o = inventaire.catalogue.get(cle, {})
                    if o.get("effet") == "nourriture" and cle in opt.get("prix", {}):
                        res.append((cle, o["nom"], opt["prix"][cle]))
                return res
    return res


def _manger_a_table(personnage, inventaire, gpnj, nom=None):
    """À l'auberge, Mariama sert un repas directement (payé au comptoir)."""
    import besoins
    menu = _menu_mariama(inventaire, gpnj)
    if not menu:
        return False
    choix = None
    if nom:
        n = _norm(nom)
        choix = next((x for x in menu if n in _norm(x[1]) or n in _norm(x[0])), None)
        if not choix:
            afficher_message(f"  Mariama n'a pas de « {nom} » à table.", Fore.RED)
            return True
    else:
        afficher_message("  Mariama : \"Assieds-toi, je te sers ça tout de suite.\"", Fore.WHITE, mode="info")
        for i, (_, n_, prix) in enumerate(menu, 1):
            afficher_message(f"  {i}. {n_} : {personnage.prix_ajuste(prix)} or", Fore.GREEN, mode="liste")
        afficher_message(f"  {len(menu) + 1}. Finalement non", Fore.WHITE, mode="liste")
        while True:
            c = demander_commande().strip().lower()
            if c.isdigit() and 1 <= int(c) <= len(menu) + 1:
                break
            afficher_message("  Choix invalide.", Fore.RED)
        if int(c) == len(menu) + 1:
            afficher_message("  Tu renonces à manger.", Fore.WHITE)
            return True
        choix = menu[int(c) - 1]
    cle, nom_o, prix = choix
    prix = personnage.prix_ajuste(prix)
    if personnage.or_pieces < prix:
        afficher_message(f"  Mariama : \"Il me faut {prix} pièces.\" Tu n'as pas assez d'or.", Fore.RED)
        return True
    personnage.or_pieces -= prix
    valeur = inventaire.catalogue[cle].get("valeur_effet", 40)
    afficher_lent(f"  Tu t'installes et tu manges ton {nom_o.lower()}. (−{prix} or)", Fore.GREEN, delai=0.03)
    besoins.manger(personnage, valeur)
    _temps("objet", personnage, gpnj, 3)
    return True


def _manger(personnage, inventaire, gpnj, nom=None):
    if nom:
        cle = _chercher_porte(inventaire, "nourriture", nom)
        if cle:
            inventaire.utiliser(cle, personnage)
            return
        if personnage.zone_actuelle == "auberge" and _manger_a_table(personnage, inventaire, gpnj, nom):
            return
        afficher_message(f"  Tu n'as rien qui s'appelle « {nom} » à manger dans ton sac.", Fore.RED)
        return
    cle = _meilleur_aliment(inventaire, "nourriture", getattr(personnage, "faim", 50))
    if cle:
        inventaire.utiliser(cle, personnage)
        return
    if personnage.zone_actuelle == "auberge" and _manger_a_table(personnage, inventaire, gpnj):
        return
    afficher_message("  Tu n'as rien à manger. (Mariama, le Marché et le village Lébou vendent des vivres ; à l'auberge, tu peux manger à table.)", Fore.RED)


def _temps(action, personnage, gpnj, n=1):
    try:
        import temps
        temps.passer(personnage, action, n, gpnj)
    except Exception:
        pass


def _executer(commande, personnage, monde, inventaire, journal, gq, gpnj):
    action = COMMANDES.get(commande, None)

    if action is None:
        if commande.startswith(("manger ", "boire ")):
            verbe, _, reste = commande.partition(" ")
            (_manger if verbe == "manger" else _boire)(personnage, inventaire, gpnj, reste.strip())
            return "ok"
        if commande.startswith("remettre "):
            import ndeye
            ndeye.remettre_lettre(personnage, monde, inventaire, journal, gq, gpnj)
            return "ok"
        if commande.startswith("sauvegarder ") and commande.split()[1] in ("1", "2", "3"):
            import sauvegarde as _sv
            _sv.definir_slot(int(commande.split()[1]))
            return _executer("sauvegarder", personnage, monde, inventaire, journal, gq, gpnj)
        if commande.startswith("accuser "):
            import enquete
            enquete.accuser(_norm(commande[8:].strip()), personnage, gpnj, gq)
            return "ok"
        # ── PARLER ─────────────────────────────────────────────────────────
        if commande.startswith("parler "):
            nom_saisi = _norm(commande[7:].strip())
            pnj_trouve = None
            for cle, pnj in gpnj.pnj.items():
                if pnj.zone == personnage.zone_actuelle and nom_saisi and nom_saisi in _norm(pnj.nom):
                    pnj_trouve = cle
                    break

            if pnj_trouve is None and personnage.zone_actuelle == "sanctuaire_sokhna" and "sokhna" in nom_saisi:
                scene_finale(personnage, monde, inventaire, journal, gq, gpnj)
                return "ok"

            if pnj_trouve:
                zone_d = monde.obtenir_zone(personnage.zone_actuelle) or {}
                avant = (tuple(zone_d.get("presents", [])), tuple(zone_d.get("objets", [])), personnage.acte)
                _avant_dialogue(pnj_trouve, personnage, gq, gpnj)
                gpnj.parler_a(pnj_trouve, personnage, inventaire, journal, gq)
                if pnj_trouve == "prisonnier_ibou" and not gq.est_active("nourrir_ibou") and not gq.est_terminee("nourrir_ibou"):
                    afficher_message("", Fore.WHITE)          # la quête s'ouvre APRÈS avoir entendu Ibou
                    gq.activer_quete("nourrir_ibou")
                _apres_dialogue(pnj_trouve, personnage, gq, gpnj)
                import ndeye
                ndeye.apres_dialogue(pnj_trouve, personnage, monde, inventaire, journal, gq, gpnj)
                zone_d = monde.obtenir_zone(personnage.zone_actuelle) or {}
                apres = (tuple(zone_d.get("presents", [])), tuple(zone_d.get("objets", [])), personnage.acte)
                afficher_message("", Fore.WHITE)          # après toute conversation : on regarde autour de soi
                monde.afficher_zone(personnage.zone_actuelle)
            else:
                afficher_message("  Cette personne n'est pas ici.", Fore.RED)
            return "ok"

        # ── EXAMINER ───────────────────────────────────────────────────────
        if commande.startswith("examiner ") or commande.startswith("x "):
            terme = commande.split(" ", 1)[1].strip()
            zone = monde.obtenir_zone(personnage.zone_actuelle)
            cle_trouvee = _trouver_objet_zone(terme, zone, inventaire)
            if not cle_trouvee:
                afficher_message(f"  Tu ne vois pas '{terme}' ici.", Fore.RED)
                return "ok"
            objet = inventaire.obtenir_objet(cle_trouvee)
            if not objet:
                afficher_message(f"  Tu examines {cle_trouvee}.", Fore.WHITE)
                return "ok"
            afficher_message(f"  {objet['description']}", Fore.WHITE, mode="lecture")
            if not hasattr(personnage, "objets_examines"):
                personnage.objets_examines = set()
            personnage.objets_examines.add(cle_trouvee)
            journal.ajouter_indice(objet['description'], zone['nom'])

            if personnage.zone_actuelle == "appartements_damel":
                if gq.est_active("enquete_meurtre"):
                    gq.completer_objectif("enquete_meurtre", 2)
                if gq.est_active("trouver_document"):
                    gq.completer_objectif("trouver_document", 0)
                    gq.completer_objectif("trouver_document", 1)

            if cle_trouvee == "gris_gris_2" and personnage.zone_actuelle == "foret_thies":
                _recuperer_gris_gris_2(personnage, monde, zone, inventaire, journal, gq)
            elif cle_trouvee == "gris_gris_3" and personnage.zone_actuelle == "bords_fleuve":
                _recuperer_gris_gris_3(personnage, monde, zone, inventaire, journal, gq)
            elif cle_trouvee == "gris_gris_1":
                afficher_message("  (Tape PRENDRE AMULETTE pour la ramasser.)", Fore.YELLOW)
            return "ok"

        # ── UTILISER / ÉQUIPER ────────────────────────────────────────────
        if commande.startswith("utiliser ") or commande.startswith("equiper "):
            verbe, nom_saisi = commande.split(" ", 1)
            nom_saisi = _norm(nom_saisi.strip())
            objet_trouve = None
            for cle, objet in inventaire.catalogue.items():
                if nom_saisi in _norm(objet["nom"]) or nom_saisi in cle.lower():
                    if inventaire.possede(cle):
                        objet_trouve = cle
                        break
            if not objet_trouve:
                afficher_message(f"  Tu ne possèdes pas '{nom_saisi}'.", Fore.RED)
            elif verbe == "utiliser":
                inventaire.utiliser(objet_trouve, personnage)
            else:
                inventaire.equiper(objet_trouve)
            return "ok"

        # ── PRENDRE ────────────────────────────────────────────────────────
        if commande.startswith("prendre "):
            terme = commande[8:].strip()
            zone = monde.obtenir_zone(personnage.zone_actuelle)
            cle_trouvee = _trouver_objet_zone(terme, zone, inventaire, prenable=True)
            if not cle_trouvee:
                # décor (bougie…) : on le reconnaît pour dire qu'il ne se prend pas
                if _trouver_objet_zone(terme, zone, inventaire):
                    afficher_message("  Cet objet ne peut pas être pris.", Fore.RED)
                    return "ok"
            if not cle_trouvee:
                afficher_message(f"  Tu ne vois pas '{terme}' ici.", Fore.RED)
                return "ok"
            objet = inventaire.obtenir_objet(cle_trouvee)
            if not objet or objet.get("type") == "indice":
                afficher_message("  Cet objet ne peut pas être pris.", Fore.RED)
                return "ok"
            if cle_trouvee in ("gris_gris_2", "gris_gris_3"):
                afficher_message("  Utilise EXAMINER pour interagir avec cet objet.", Fore.YELLOW)
                return "ok"
            if personnage.zone_actuelle == "appartements_damel" \
                    and cle_trouvee not in getattr(personnage, "objets_examines", set()):
                afficher_message(f"  Tu n'as pas encore examiné {objet['nom']}. "
                                 f"Tape EXAMINER {objet['nom'].split()[0].upper()} d'abord : on ne ramasse pas "
                                 f"une pièce à conviction sans la regarder.", Fore.YELLOW)
                return "ok"
            if cle_trouvee == "lettre_scellee" and not (gq.est_active("trouver_document") or gq.est_terminee("trouver_document")):
                afficher_message("  Tu examines la lettre mais tu ne sais pas encore ce que tu cherches.", Fore.YELLOW)
                afficher_message("  (Ndéye Fatou, au palais, pourrait t'en dire plus.)", Fore.YELLOW)
                return "ok"
            if cle_trouvee == "minerai_hautes_terres" and not getattr(personnage, "loup_minerai_vaincu", False):
                afficher_lent("  Tes doigts se referment sur le minerai. Il vibre, froid comme une lame de nuit.", Fore.YELLOW, delai=0.03)
                afficher_lent("  Derrière toi, un souffle rauque. Quelque chose gardait cette pierre, et il n'aime pas qu'on la touche.", Fore.RED, delai=0.03)
                from combat import combat as lancer_combat
                resultat = lancer_combat(personnage, "loup_garou", inventaire)
                if resultat in ("defaite", "sauvegarde", "mort_permanente", "evanoui"):
                    monde.gerer_defaite(personnage, resultat)
                    return "ok"
                if resultat != "victoire":
                    afficher_message("  Tu lâches le minerai et recules : le gardien rôde encore.", Fore.YELLOW)
                    return "ok"
                personnage.loup_minerai_vaincu = True
                afficher_lent("  Le Loup-Garou s'effondre. Le minerai est à toi.", Fore.GREEN, delai=0.03)
            if inventaire.ajouter(cle_trouvee):
                zone["objets"].remove(cle_trouvee)
            return "ok"

        # ── LAISSER ────────────────────────────────────────────────────────
        if commande.startswith("laisser "):
            terme = _norm(commande[8:].strip())
            objet_trouve = None
            for cle, objet in inventaire.catalogue.items():
                if terme in _norm(objet["nom"]) or terme in cle.lower():
                    if inventaire.possede(cle):
                        objet_trouve = (cle, objet)
                        break
            if objet_trouve:
                cle_obj, objet = objet_trouve
                if objet.get("objet_quete"):
                    afficher_message("  Les objets de quête ne peuvent pas être abandonnés.", Fore.RED)
                else:
                    afficher_lent(f"  Abandonner {objet['nom']} définitivement ? Il disparaîtra. (O/N)",
                                  Fore.YELLOW, delai=0.03)
                    if demander_commande() in ("o", "oui"):
                        inventaire.retirer(cle_obj)
                        afficher_message(f"  Tu abandonnes {objet['nom']}.", Fore.WHITE)
                    else:
                        afficher_message("  Tu le gardes.", Fore.WHITE)
            else:
                afficher_message(f"  Tu ne portes pas '{terme}'.", Fore.RED)
            return "ok"

        afficher_message("Commande inconnue. Tapez AIDE.", Fore.RED)
        return "ok"

    match action:
        case "nord" | "sud" | "est" | "ouest":
            zone_actuelle = monde.obtenir_zone(personnage.zone_actuelle)
            dest_cle = zone_actuelle.get("sorties", {}).get(action) if zone_actuelle else None
            if not dest_cle:
                monde.se_deplacer(personnage, action, inventaire)
                return "ok"
            dest = monde.obtenir_zone(dest_cle)
            cle_requise = dest.get("cle_requise") if dest else None
            if cle_requise and not inventaire.possede(cle_requise):
                afficher_message("  Cette porte est verrouillée. Il te faut la clé de fer.", Fore.RED)
                afficher_message("  (Le Commandant Ibrahima pourrait te la confier s'il te fait confiance.)", Fore.YELLOW)
                return "ok"
            if dest["acte_requis"] <= personnage.acte and dest_cle == "sanctuaire_sokhna" \
               and not getattr(personnage, "_fin", None):
                afficher_lent("  ⚠  Le sanctuaire de Sokhna Diaw. Face à elle, la fuite sera impossible : il faudra l'affronter ou la convaincre.", Fore.RED, delai=0.04)
                afficher_lent("  Es-tu prêt (PV au maximum, arme sacrée, alliés) ? Entrer ? (O/N)", Fore.YELLOW, delai=0.03)
                if demander_commande() not in ("o", "oui"):
                    afficher_lent("  Tu t'arrêtes devant l'entrée.", Fore.WHITE)
                    return "ok"
            deplace = monde.se_deplacer(personnage, action, inventaire)
            if deplace:
                if personnage.zone_actuelle == "quartier_forgerons" and gq.est_active("apprehender_suspect"):
                    gq.completer_objectif("apprehender_suspect", 0)
                    if not getattr(personnage, "_indice_moussa", False):
                        personnage._indice_moussa = True
                        afficher_lent("  (Un agitateur qui paie pour faire parler, ça laisse des traces chez l'artisan du quartier. "
                                      "Tëgg Moussa travaille de 8h à 18h : interroge-le avant de t'en prendre à qui que ce soit.)",
                                      Fore.YELLOW, delai=0.025)
                if personnage.zone_actuelle == "appartements_damel" and gq.est_active("trouver_document"):
                    gq.completer_objectif("trouver_document", 0)
                if personnage.zone_actuelle != "sanctuaire_sokhna":
                    import ndeye
                    ndeye.verifier_evenements(personnage, monde, inventaire, journal, gq, gpnj)
                if personnage.zone_actuelle == "sanctuaire_sokhna":
                    gq.synchroniser()
                    scene_finale(personnage, monde, inventaire, journal, gq, gpnj)

        case "regarder":
            monde.afficher_zone(personnage.zone_actuelle)

        case "inventaire":
            _fen("Inventaire", lambda: inventaire.afficher(personnage.nom, personnage.or_pieces))

        case "journal":
            def _journal():
                journal.afficher_indices()
                gq.afficher_quetes_actives()
            _fen("Journal", _journal)

        case "stats":
            _fen("Fiche du personnage", personnage.afficher_stats)

        case "lexique":
            _fen("Lexique", journal.afficher_lexique)

        case "factions":
            _fen("Factions", lambda: _afficher_factions(personnage, gq))

        case "remettre":
            import ndeye
            ndeye.remettre_lettre(personnage, monde, inventaire, journal, gq, gpnj)

        case "carte":
            from carte import afficher_carte
            afficher_carte(monde, personnage)

        case "vitesse":
            import ui
            niveau = ui.basculer_vitesse()
            afficher_message(f"  Vitesse du texte : {niveau}. (VITESSE pour changer ; taper une touche affiche le texte d'un coup.)", Fore.GREEN)

        case "voix":
            import ui
            etat = ui.basculer_voix()
            afficher_message(f"  Voix des scènes de fin : {'activées' if etat else 'coupées'}. (VOIX pour changer.)", Fore.GREEN)

        case "repos":
            import besoins
            if personnage.zone_actuelle == "auberge":
                besoins.dormir_auberge(personnage, monde, inventaire, gpnj)
            else:
                afficher_message("  Dormir à la belle étoile est risqué : sommeil moins bon, risque de vol et de mauvaise rencontre.", Fore.YELLOW)
                afficher_lent("  Camper ici pour 5 heures ? (O/N)", Fore.YELLOW, delai=0.03)
                if demander_commande().strip().lower() in ("o", "oui"):
                    res = besoins.dormir_dehors(personnage, monde, inventaire, gpnj, heures=5, volontaire=True,
                                                journal=journal, gq=gq)
                    if res in ("defaite", "sauvegarde", "mort_permanente", "evanoui"):
                        pass

        case "boire":
            import besoins
            _boire(personnage, inventaire, gpnj)

        case "manger":
            import besoins
            _manger(personnage, inventaire, gpnj)

        case "forger":
            _forger(personnage, monde, inventaire, journal, gq)
            _temps("forger", personnage, gpnj)

        case "besoins":
            _fen("Besoins", lambda: _afficher_besoins(personnage))

        case "copier":
            from ui import get_interface, MODE_DEV
            itf = get_interface()
            if MODE_DEV and itf is not None and hasattr(itf, "copier_session"):
                itf.copier_session()
            else:
                afficher_message("  Commande inconnue. Tapez AIDE.", Fore.RED)

        case "aide":
            _fen("Aide", afficher_aide)

        case "enquete":
            import enquete
            _fen("Enquête", lambda: enquete.afficher_tableau(personnage, gpnj))

        case "accuser":
            afficher_message("  Accuser qui ? Exemple : ACCUSER SAMBA  (voir ENQUETE)", Fore.YELLOW)

        case "ouensuis":
            _fen("Où j'en suis", lambda: _ou_en_suis(personnage, monde, inventaire, journal, gq, gpnj))

        case "parler":
            afficher_message("  Parler à qui ? Exemple : PARLER SAMBA", Fore.YELLOW)

        case "examiner":
            afficher_message("  Examiner quoi ? Exemple : EXAMINER PANNEAU", Fore.YELLOW)

        case "sauvegarder":
            sauvegarder(personnage, inventaire, journal, gq, gpnj, monde)
            import sauvegarde as _sv
            afficher_message(f"  (Emplacement {_sv.SLOT}. SAUVEGARDER 2 ou 3 pour changer d'emplacement.)", Fore.WHITE)
            try:
                from music import jouer_son
                jouer_son("save")
            except Exception:
                pass
            afficher_lent("Partie sauvegardée.", Fore.GREEN)

        case "menu":
            afficher_message("", Fore.WHITE)
            afficher_lent("  Revenir à l'écran de départ (nouvelle partie ou chargement) ? "
                          "Pense à SAUVEGARDER d'abord. (O/N)", Fore.YELLOW, delai=0.03)
            if demander_commande().lower() in ("o", "oui"):
                return "menu"
            return "ok"

        case "quitter":
            afficher_message("", Fore.WHITE)
            afficher_lent("  Veux-tu sauvegarder avant de quitter ? (O/N)", Fore.YELLOW, delai=0.03)
            rep = demander_commande().lower()
            if rep in ("o", "oui"):
                sauvegarder(personnage, inventaire, journal, gq, gpnj, monde)
                afficher_lent("  Partie sauvegardée.", Fore.GREEN)
            afficher_lent("  À bientôt dans le Cayor.", Fore.YELLOW)
            return "quitter"

    return "ok"


# ══════════════════════════════════════════════════════════════════════════
#  EFFETS AVANT / APRÈS UN DIALOGUE
# ══════════════════════════════════════════════════════════════════════════
def _avant_dialogue(cle_pnj, personnage, gq, gpnj):
    """Ibou apprend sa libération avant que le dialogue ne s'ouvre."""
    if cle_pnj == "prisonnier_ibou" and gq.est_terminee("apprehender_suspect") and gq.est_active("liberer_ibou"):
        ibou = gpnj.pnj["prisonnier_ibou"]
        afficher_message("", Fore.WHITE)
        afficher_lent("  Le Gardien Oumar ouvre la cellule : l'ordre de libération est tombé.", Fore.WHITE, 0.03)
        afficher_lent("  Ibou ferme les yeux un instant. \"Libre... Xam nga, je n'y croyais plus. Merci, soldat. Tu as ma parole — je te dirai tout.\"", Fore.WHITE, 0.03)
        afficher_lent("  Il ne retourne pas dans sa cellule : il reste près de l'entrée, libre, à la disposition du Commandant.", Fore.WHITE, 0.03)
        ibou.nom = "Ibou"
        gq.completer_objectif("liberer_ibou", 2)
        if ibou.relation == "Neutre":
            ibou.ameliorer_relation()

def _apres_dialogue(cle_pnj, personnage, gq, gpnj):
    # Rencontre des chefs de faction (quête « Choisir ton camp ») : il faut avoir demandé « Parle-moi de ton camp »,
    # ou avoir été chassé par un chef hostile à ta classe
    _cocher_faction_rencontree(cle_pnj, gq, personnage, gpnj)

    pass


def _afficher_factions(personnage, gq):
    from pnj import AVANTAGES_FACTION, CHEFS_FACTION, NOMS_FACTIONS
    afficher_separateur()
    afficher_lent("  Les trois camps du Cayor", Fore.YELLOW, delai=0.03)
    afficher_separateur()
    objs = []
    if gq and "choisir_faction" in gq.quetes_actives:
        objs = [o.get("complete") for o in gq.quetes_actives["choisir_faction"]["quete"]["objectifs"][:3]]
    elif gq and gq.est_terminee("choisir_faction"):
        objs = [True, True, True]
    ordre = ["ceddos", "marabouts", "sans_nom"]
    refus = getattr(personnage, "factions_refusees", set())
    for i, fac in enumerate(ordre):
        if i < len(objs) and objs[i]:
            etat = "REFUSÉE" if fac in refus and personnage.faction != fac else ("TON CAMP" if personnage.faction == fac else "ouverte")
            afficher_rapide(f"  {NOMS_FACTIONS.get(fac, fac)} — {CHEFS_FACTION[fac]} — {etat}", Fore.YELLOW)
            afficher_rapide("    ＋ " + AVANTAGES_FACTION[fac][0], Fore.GREEN)
            afficher_rapide("    － " + AVANTAGES_FACTION[fac][1], Fore.RED)
        else:
            afficher_rapide(f"  ??? — tu n'as pas encore rencontré le chef de ce camp.", Fore.WHITE)
    afficher_message("  Choisir ou refuser une faction est IRRÉVERSIBLE.", Fore.YELLOW)


def _cocher_faction_rencontree(cle_pnj, gq, personnage=None, gpnj=None):
    mapping = {
        "demba_watt":     0,
        "thierno_kounta": 1,
        "ndeye_fatou":    2,
    }
    chef = gpnj.pnj.get(cle_pnj) if gpnj else None
    a_demande = f"camp_{cle_pnj}" in getattr(personnage, "_flags_dlg", set())
    hostile = bool(chef and chef.est_hostile_a_classe(personnage))
    if cle_pnj in mapping and gq.est_active("choisir_faction") and (a_demande or hostile):
        objs = gq.quetes_actives["choisir_faction"]["quete"]["objectifs"]
        avant = all(o.get("complete") for o in objs[:3])
        gq.completer_objectif("choisir_faction", mapping[cle_pnj])
        objs = gq.quetes_actives["choisir_faction"]["quete"]["objectifs"]
        if not avant and all(o.get("complete") for o in objs[:3]):
            afficher_message("", Fore.WHITE)
            afficher_lent("  ✦ Tu as rencontré les trois chefs : Demba Watt (Ceddos), Thierno Kounta (Marabouts) "
                          "et Ndéye Fatou (Sans-nom).", Fore.YELLOW, delai=0.03)
            afficher_lent("  Tu peux maintenant retourner voir celui dont tu veux rejoindre le camp, quand il te fera confiance, "
                          "ou les refuser tous et marcher seul. Tout choix, comme tout refus, est IRRÉVERSIBLE.", Fore.YELLOW, delai=0.03)
            afficher_message("  (Commande FACTIONS : avantages et inconvénients de chaque camp.)", Fore.GREEN)


def afficher_commandes_bas():
    afficher_message(
        "aide | n s e o | regarder | examiner | prendre | parler [nom] | inventaire | journal | carte | quitter",
        Fore.YELLOW
    )

def boucle_jeu(personnage, monde, inventaire, journal, gq, gpnj):
    import utils
    utils.synchroniser_nom_sokhna(personnage)
    monde.afficher_zone(personnage.zone_actuelle)
    monde.zones[personnage.zone_actuelle]["visite"] = True
    gq.synchroniser()
    try:
        from ui import get_interface
        itf0 = get_interface()
        if itf0 is not None and hasattr(itf0, "mettre_a_jour_joueur"):
            itf0.mettre_a_jour_joueur(personnage, inventaire, monde)
        if itf0 is not None and hasattr(itf0, "rafraichir_carte"):
            itf0.rafraichir_carte(monde, personnage)
    except Exception:
        pass
    try:
        while True:
            # La barre de commandes est déjà affichée en bas de la fenêtre
            from ui import get_interface as _gi
            if not _gi():
                afficher_commandes_bas()
            _itf = _gi()
            if _itf is not None:
                _itf.explo = True               # les boutons du dock ne servent que sur ce prompt
            try:
                commande = demander_commande()
            finally:
                if _itf is not None:
                    _itf.explo = False
            resultat = traiter_commande(commande, personnage, monde, inventaire, journal, gq, gpnj)
            if resultat == "menu":
                return "menu"                       # retour à l'écran de départ (main.py relance)
            if resultat == "quitter":
                break
    except FinDePartie as fin:
        afficher_message("", Fore.WHITE)
        try:
            from music import jouer_musique
            jouer_musique("scene_mort", volume=0.6, boucle=False, fondu=300, force=True)   # musique du Game Over, jouée une fois
        except Exception:
            pass
        afficher_lent("  ✦ FIN DE LA PARTIE ✦", Fore.RED, delai=0.05)
        if fin.raison == "couronnement":
            afficher_lent("  Le Cayor a perdu la course contre le temps.", Fore.RED, delai=0.04)
        if fin.raison == "mort":
            afficher_lent("  Le Cayor n'aura pas son héros.", Fore.RED, delai=0.04)
        afficher_lent("  [ Tape Entrée pour fermer le jeu ]", Fore.GREEN, delai=0.03)
        try:
            demander_commande()
        except Exception:
            pass
    try:
        from ui import get_interface
        interface = get_interface()
        if interface and hasattr(interface, "root") and interface.root is not None:
            interface.root.after(0, interface.root.destroy)
    except Exception:
        pass

if __name__ == "__main__":
    from creation import creer_personnage, afficher_prologue
    p = creer_personnage()
    afficher_prologue(p)
    monde, inv, j, gq, gpnj = initialiser_jeu(p)
    boucle_jeu(p, monde, inv, j, gq, gpnj)
