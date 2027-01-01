"""Ndéye Fatou : la lettre du Damel, les scènes qui rapprochent le joueur d'elle, le sauvetage, le mariage.

Tout l'état de l'histoire tient dans `personnage.histoire` (dict, sauvegardé avec la partie) :
  lettre_remise, lettre_prise_ndeye, s1 / s2 / s3 (scènes vues), s3_quete, sauvetage, blessee, ...
"""
import random
from colorama import Fore
from ui import afficher_statut as afficher_lent, afficher_message, demander_commande, pause, afficher_separateur

ORDRE = ["Inconnu", "Méfiant", "Neutre", "Confiant", "Allié"]
SCENES = ("s1", "s2", "s3", "sauvetage")
VILLE = {"place_marche", "quartier_nobles", "quartier_forgerons", "port_dakar", "village_lebou",
         "auberge", "mosquee", "palais_royal"}
HORS_VILLE = {"route_thies", "foret_thies", "hautes_terres", "bords_fleuve"}


def H(p):
    if getattr(p, "histoire", None) is None:
        p.histoire = {}
    return p.histoire


def _idx(pnj):
    return ORDRE.index(pnj.relation) if pnj.relation in ORDRE else 0


def nb_rapprochements(p):
    h = H(p)
    return sum(1 for k in SCENES if h.get(k))


def _heure(p):
    return (getattr(p, "minutes", 480) // 60) % 24


# ══════════════════════════════════════════════════════════════════════════
#  LA LETTRE
# ══════════════════════════════════════════════════════════════════════════
def lettre_lue_ou_prise(p, inv):
    return inv.possede("lettre_scellee") or "lettre_scellee" in getattr(p, "objets_examines", set())


def lettre_acquise_pour_quete(p, inv):
    """Objectifs de « trouver_document » : Sans-nom → remise obligatoire ; les autres → lue ou prise."""
    if getattr(p, "faction", None) == "sans_nom":
        return bool(H(p).get("lettre_remise"))
    return lettre_lue_ou_prise(p, inv)


def signaux_lettre(p, inv):
    """Rappels (une fois chacun) : Sans-nom doit la remettre ; sans camp, une lettre laissée sera prise."""
    h = H(p)
    if not lettre_lue_ou_prise(p, inv) or h.get("lettre_remise"):
        return
    if getattr(p, "faction", None) == "sans_nom":
        if inv.possede("lettre_scellee") and not h.get("rappel_remise"):
            h["rappel_remise"] = True
            afficher_lent("  (Tu es des Sans-nom : remets la lettre à Ndéye Fatou, en main propre. Commande : REMETTRE.)",
                          Fore.YELLOW, delai=0.02)
    elif getattr(p, "faction", None) is None and not inv.possede("lettre_scellee") and not h.get("rappel_laissee"):
        h["rappel_laissee"] = True
        afficher_lent("  (Ndéye Fatou cherche aussi cette lettre. Ce qui n'est pas pris peut être perdu.)", Fore.YELLOW, delai=0.02)


def _remise(ndeye, personnage, inventaire, journal, gq, confession=False):
    """La lettre passe des mains du joueur à celles de Ndéye Fatou."""
    h = H(personnage)
    inventaire.retirer("lettre_scellee")
    h["lettre_remise"] = True
    afficher_lent("  Tu remets la lettre scellée à Ndéye Fatou. Elle la lit, longuement, puis la glisse contre sa poitrine.", Fore.WHITE, delai=0.03)
    if confession and h.get("lettre_mensonge"):
        afficher_lent("  Ndéye Fatou : « Tu l'avais, depuis le début… Je le savais, je crois. Mais tu es revenu : cela compte. »", Fore.CYAN, delai=0.03)
    else:
        afficher_lent("  Ndéye Fatou : « Mon père m'a reconnue. Il l'a écrit… et personne ne l'a su. Merci. »", Fore.CYAN, delai=0.03)
    if ndeye.relation != "Allié":
        ndeye.ameliorer_relation()
    try:
        journal.ajouter_indice("Ndéye Fatou détient maintenant la lettre scellée du Damel", "palais_royal")
    except Exception:
        pass
    try:
        gq.synchroniser()
    except Exception:
        pass


def remise_en_dialogue(ndeye, personnage, inventaire, journal, gq):
    """Option de dialogue « J'ai trouvé la lettre » : pas de confirmation, la parole suffit."""
    if not inventaire.possede("lettre_scellee"):
        afficher_message("  Tu n'as pas la lettre scellée sur toi.", Fore.RED)
        return
    _remise(ndeye, personnage, inventaire, journal, gq, confession=True)


def remettre_lettre(personnage, monde, inventaire, journal, gq, gpnj):
    ndeye = gpnj.pnj.get("ndeye_fatou")
    if not inventaire.possede("lettre_scellee"):
        afficher_message("  Tu n'as pas la lettre scellée.", Fore.RED)
        return
    if ndeye is None or ndeye.zone != personnage.zone_actuelle:
        afficher_message("  Ndéye Fatou n'est pas ici.", Fore.RED)
        return
    if getattr(personnage, "faction", None) != "sans_nom":
        afficher_lent("  Elle gardera la lettre : tu ne l'auras plus avec toi. Confirmer ? (O/N)", Fore.YELLOW, delai=0.03)
        if demander_commande().strip().lower() not in ("o", "oui"):
            afficher_message("  Tu gardes la lettre.", Fore.WHITE)
            return
    _remise(ndeye, personnage, inventaire, journal, gq, confession=True)


def lettre_prise_par_ndeye(personnage, monde):
    """Acte 3, sans camp : une lettre laissée dans les appartements est prise par Ndéye, quelle que soit la garde."""
    h = H(personnage)
    if h.get("lettre_verifiee") or personnage.acte < 3:
        return
    h["lettre_verifiee"] = True
    if getattr(personnage, "faction", None) is not None:
        return
    zone = monde.obtenir_zone("appartements_damel")
    if zone and "lettre_scellee" in zone.get("objets", []):
        zone["objets"].remove("lettre_scellee")
        h["lettre_prise_ndeye"] = True
        afficher_message("", Fore.WHITE)
        afficher_separateur()
        afficher_lent("  ══ RUMEUR AU PALAIS ══", Fore.YELLOW, delai=0.04)
        afficher_lent("  Pendant que tu enquêtais, la porte des appartements du Damel a été forcée une seconde fois.", Fore.WHITE, delai=0.03)
        afficher_lent("  Des gardes ont vu Ndéye Fatou en repartir, un pli scellé contre elle.", Fore.WHITE, delai=0.03)
        afficher_lent("  La lettre du Damel n'est plus là.", Fore.YELLOW, delai=0.03)
        afficher_separateur()
        try:
            from ui import pause_annonce
            pause_annonce(3.0)
        except Exception:
            pass


# ══════════════════════════════════════════════════════════════════════════
#  LES SCÈNES QUI RAPPROCHENT
# ══════════════════════════════════════════════════════════════════════════
def apres_dialogue(cle_pnj, personnage, monde, inventaire, journal, gq, gpnj):
    if cle_pnj != "ndeye_fatou":
        return
    h = H(personnage)
    n = gpnj.pnj.get("ndeye_fatou")
    if n is None:
        return
    # S3 : retour du bracelet
    if h.get("s3_quete") and not h.get("s3") and inventaire.possede("bracelet_ndeye"):
        inventaire.retirer("bracelet_ndeye")
        h["s3"] = True
        afficher_message("", Fore.WHITE)
        afficher_lent("  Tu lui tends le bracelet de cauris. Ses doigts tremblent.", Fore.WHITE, delai=0.03)
        afficher_lent("  Ndéye Fatou : « Mon père me l'avait noué au poignet le jour de mes sept ans… Tiens. »", Fore.CYAN, delai=0.03)
        afficher_lent("  Elle dénoue son foulard indigo et le glisse dans ta main : « Garde-le. Là où il y a ce tissu, tu as un abri chez moi. »", Fore.WHITE, delai=0.03)
        inventaire.ajouter("foulard_ndeye")
        if n.relation != "Allié":
            n.ameliorer_relation()
        return
    # S1 : un service discret
    if not h.get("s1") and _idx(n) >= ORDRE.index("Neutre"):
        h["s1"] = True
        afficher_message("", Fore.WHITE)
        afficher_lent("  Avant que tu ne partes, Ndéye Fatou te glisse une petite fiole dans la paume, sans un regard.", Fore.WHITE, delai=0.03)
        afficher_lent("  Ndéye Fatou : « Pour la route. Je n'ai rien dit, tu n'as rien vu. »", Fore.CYAN, delai=0.03)
        inventaire.ajouter("potion_soin")
        return
    # S2 : l'ataya, la nuit
    if not h.get("s2") and personnage.acte >= 2 and _idx(n) >= ORDRE.index("Confiant") \
            and (_heure(personnage) >= 19 or _heure(personnage) <= 5):
        h["s2"] = True
        afficher_message("", Fore.WHITE)
        afficher_lent("  La nuit est tombée sur le palais. Ndéye Fatou verse l'ataya, trois fois, comme le veut la coutume.", Fore.WHITE, delai=0.03)
        afficher_lent("  Ndéye Fatou : « Le premier verre est amer comme la vie, le deuxième doux comme l'amitié, le troisième léger comme la mort. »", Fore.CYAN, delai=0.03)
        afficher_lent("  Elle parle de son père, qui la voyait en secret par le couloir des cuisines, et du clan Diaw dont on a pris la terre.", Fore.WHITE, delai=0.03)
        afficher_lent("  « Je ne veux pas le trône par vengeance. Je le veux pour qu'on cesse de se cacher. »", Fore.CYAN, delai=0.03)
        for k, v in (("fatigue", 25), ("soif", 30)):
            try:
                setattr(personnage, k, max(0, getattr(personnage, k, 0) - v))
            except Exception:
                pass
        if n.relation != "Allié":
            n.ameliorer_relation()
        return
    # S3 : l'objet d'un souvenir
    if not h.get("s3_quete") and personnage.acte >= 2 and h.get("s1") and _idx(n) >= ORDRE.index("Confiant"):
        h["s3_quete"] = True
        afficher_message("", Fore.WHITE)
        afficher_lent("  Ndéye Fatou serre son poignet nu. « J'ai perdu le bracelet de cauris que mon père m'avait donné, quelque part", Fore.CYAN, delai=0.03)
        afficher_lent("  au village lébou, le jour où je me suis enfuie du palais. Si tu repasses par là… je ne te demande rien. »", Fore.CYAN, delai=0.03)
        zone = monde.obtenir_zone("village_lebou")
        if zone is not None and "bracelet_ndeye" not in zone.get("objets", []):
            zone.setdefault("objets", []).append("bracelet_ndeye")
        try:
            journal.ajouter_indice("Ndéye Fatou a perdu le bracelet de cauris de son père, au village lébou", "village_lebou")
        except Exception:
            pass


# ══════════════════════════════════════════════════════════════════════════
#  LE SAUVETAGE
# ══════════════════════════════════════════════════════════════════════════
def verifier_evenements(personnage, monde, inventaire, journal, gq, gpnj):
    """Appelé après chaque déplacement."""
    h = H(personnage)
    lettre_prise_par_ndeye(personnage, monde)
    n = gpnj.pnj.get("ndeye_fatou")
    zone = personnage.zone_actuelle
    if n is None or h.get("sauvetage_traite") or personnage.acte < 2:
        return
    if zone not in VILLE and zone not in HORS_VILLE:
        return
    if _idx(n) < ORDRE.index("Confiant") or not h.get("s1"):
        return
    h["attente_sauvetage"] = h.get("attente_sauvetage", 0) + 1
    if h["attente_sauvetage"] < 4 or not (_heure(personnage) >= 18 or _heure(personnage) <= 5):
        return
    h["sauvetage_traite"] = True
    ville = zone in VILLE
    nom = personnage.nom
    fac = getattr(personnage, "faction", None)
    afficher_message("", Fore.WHITE)
    lent = lambda t, c=Fore.WHITE: afficher_lent("  " + t, c, delai=0.03, mode="lecture", cps=40)
    if ville:
        lent("La nuit tombe sur Mbacké. Derrière le marché, dans une ruelle que les marchands ont désertée, un cri étouffé :", Fore.RED)
        lent("une voix que tu connais.", Fore.RED)
        lent("Ndéye Fatou est acculée contre un mur de banco. Trois hommes de la Guilde l'entourent, un couteau à la main. "
             "Elle ne crie pas. Elle les regarde, très droite, comme on regarde des créanciers.")
        afficher_lent("  Ndéye Fatou : « Ma mère n'a pas eu de sœur, mon père n'a pas eu d'armée. Vous croyez que ça m'effraie ? »",
                      Fore.CYAN, delai=0.03, mode="lecture", cps=40)
        afficher_lent("  Sbire de la Guilde : « Taisez-vous, Linguère. On nous a payés pour qu'il n'y ait pas de couronne à poser sur vous. »",
                      Fore.RED, delai=0.03, mode="lecture", cps=40)
        cle_m, titre_indice = "sbire_embuscade", "quartier_nobles"
    else:
        lent("Sur le sentier, des branches craquent, des pas qui courent, puis un cri de femme que tu reconnais :", Fore.RED)
        lent("Ndéye Fatou.", Fore.RED)
        lent("Son escorte s'est dispersée dans les fourrés. Elle est adossée à un tronc, une branche cassée en guise d'arme. "
             "Trois hommes en loques, la lame courte, avancent vers elle sans se presser.")
        afficher_lent("  Ndéye Fatou : « Reculez. Mon père était le Damel du Cayor. »", Fore.CYAN, delai=0.03, mode="lecture", cps=40)
        afficher_lent("  Bandit : « Ton père est mort, petite. Et les morts ne paient pas leurs gardes. »",
                      Fore.RED, delai=0.03, mode="lecture", cps=40)
        cle_m, titre_indice = "bandit_embuscade", "foret_thies"
    afficher_lent("  Intervenir ? (O/N)", Fore.YELLOW, delai=0.03)
    if demander_commande().strip().lower() in ("o", "oui"):
        from combat import combat as lancer_combat
        resultat = lancer_combat(personnage, cle_m, inventaire, compagnons=[cle_m, cle_m])    # trois hommes en même temps
        if resultat == "victoire":
            h["sauvetage"] = True
            afficher_message("", Fore.WHITE)
            lent("Le dernier tombe. Le silence revient d'un coup, plus lourd que le bruit. Ndéye Fatou lâche sa branche et "
                 "saisit ton avant-bras ; ses doigts tremblent, mais sa voix ne tremble pas.", Fore.GREEN)
            afficher_lent("  Ndéye Fatou : « Tu n'as pas hésité. Personne ne l'avait fait pour moi, depuis la mort de mon père. »",
                          Fore.CYAN, delai=0.03, mode="lecture", cps=40)
            afficher_lent(f"  {nom} : « Tu tenais debout sans moi. Je n'ai fait que gagner du temps. »",
                          Fore.GREEN, delai=0.03, mode="lecture", cps=40)
            afficher_lent("  Ndéye Fatou : « Tu te trompes. Je tenais debout parce que tu arrivais. »", Fore.CYAN, delai=0.03, mode="lecture", cps=40)
            if fac == "ceddos":
                afficher_lent("  Ndéye Fatou : « Demba Watt dit que le Cayor appartient à ceux qui portent la lance. "
                              "Ce soir, tu l'as portée pour moi, pas pour lui. Je m'en souviendrai. »",
                              Fore.CYAN, delai=0.03, mode="lecture", cps=40)
            elif fac == "marabouts":
                afficher_lent("  Ndéye Fatou : « Thierno Kounta dit que le Livre protège les faibles. Ce soir, c'est ton bras qui l'a fait. "
                              "Je m'en souviendrai. »", Fore.CYAN, delai=0.03, mode="lecture", cps=40)
            else:
                afficher_lent("  Ndéye Fatou : « Tu n'es d'aucun camp, et c'est toi qui es venu. Je m'en souviendrai. »",
                              Fore.CYAN, delai=0.03, mode="lecture", cps=40)
            lent("Elle ramasse, sur le sol, la lame courte de l'un des hommes. Le manche est gravé du signe de la Guilde. "
                 "Elle te la montre sans un mot, puis la jette à tes pieds.")
            afficher_lent("  Ndéye Fatou : « Quelqu'un paie pour que je ne règne pas. Souviens-toi de ce signe : on finira par savoir qui. »",
                          Fore.CYAN, delai=0.03, mode="lecture", cps=40)
            try:
                journal.ajouter_indice("Trois hommes ont attaqué Ndéye Fatou, armés de lames courtes de la Guilde — "
                                       "quelqu'un veut l'écarter du trône", titre_indice)
            except Exception:
                pass
            if n.relation != "Allié":
                n.ameliorer_relation()
            return
        if resultat in ("evanoui", "sauvegarde", "mort_permanente"):
            h["blessee"] = True
            from jeu import _gerer_issue_combat
            _gerer_issue_combat(resultat, personnage, monde)
            return
    h["blessee"] = True
    afficher_lent("  Tu arrives trop tard. On la ramène au palais, blessée, le regard fermé.", Fore.YELLOW, delai=0.03)
    afficher_lent("  Entre vous, quelque chose s'est brisé.", Fore.YELLOW, delai=0.03)


# ══════════════════════════════════════════════════════════════════════════
#  LE MARIAGE (fin 7)
# ══════════════════════════════════════════════════════════════════════════
def _lien_ndeye(personnage, gpnj):
    h = H(personnage)
    n = gpnj.pnj.get("ndeye_fatou")
    return bool(getattr(personnage, "faction", None) == "sans_nom" and n is not None and n.relation == "Allié"
                and h.get("sauvetage") and not h.get("blessee") and nb_rapprochements(personnage) >= 3)


def conditions_mariage(personnage, gpnj):
    """Fin 7 du héros : Le Damel et la Linguère."""
    return getattr(personnage, "genre", "") != "Femme" and _lien_ndeye(personnage, gpnj)


def conditions_garde(personnage, gpnj):
    """Fin 7 de l'héroïne : La Garde de la Linguère (même lien avec Ndéye Fatou, sans romance)."""
    return getattr(personnage, "genre", "") == "Femme" and _lien_ndeye(personnage, gpnj)
