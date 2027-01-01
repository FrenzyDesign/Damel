"""
tutoriel.py — Tutoriel DAMEL complet
- Nouvelles étapes : prendre, laisser, équiper, utiliser par nom
- Fuite probabiliste selon difficulté expliquée
- Objets de départ : sabre_garde + potion_soin
"""
import time
from colorama import Fore
from music import arreter_musique, jouer_musique
from personnage import Personnage
from ui import afficher_statut as _afficher_statut, afficher_message as _afficher_message, afficher_separateur, demander_commande, pause
import voix_texte as VT


def afficher_lent(texte, *a, **k):
    """Comme avant, mais la voix du narrateur dit la ligne (si elle est « parlable » et que son fichier existe)."""
    VT.dire(VT.parlable(texte))
    return _afficher_statut(texte, *a, **k)


def afficher_message(texte, *a, **k):
    VT.dire(VT.parlable(texte))
    return _afficher_message(texte, *a, **k)
from jeu import initialiser_jeu, traiter_commande


def titre_etape(texte):
    afficher_message("", Fore.WHITE)
    afficher_separateur()
    afficher_lent(f"  {texte}", Fore.YELLOW, delai=0.04)
    afficher_separateur()
    afficher_message("", Fore.WHITE)

def _cmd_explo():
    """Comme dans la vraie partie : pendant le tuto, les boutons du bas (N/O/E/S, Regarder, Inventaire…) sont actifs."""
    from ui import get_interface
    itf = get_interface()
    if itf is not None:
        itf.explo = True
    try:
        return demander_commande()
    finally:
        if itf is not None:
            itf.explo = False


def pause_ok():
    afficher_message("", Fore.WHITE)
    afficher_lent("  ─── Tape OK pour continuer ───", Fore.YELLOW, delai=0.02)
    while True:
        if demander_commande(choix=[("ok", "OK, continuer")]).lower() in ("ok", "o", "oui", ""):
            break
        afficher_message("  Tape OK pour continuer.", Fore.RED)


# ── Étape 1 — Déplacement ──────────────────────────────────────────────────
def etape_deplacement(personnage, monde, inventaire, journal, gq, gpnj):
    personnage.zone_actuelle = "mosquee"
    titre_etape("ÉTAPE 1 — SE DÉPLACER")
    afficher_lent("  Dans DAMEL, tu te déplaces avec des lettres :", Fore.WHITE, delai=0.03)
    afficher_message("", Fore.WHITE)
    afficher_lent("    N  → Nord       S  → Sud", Fore.GREEN, delai=0.02)
    afficher_lent("    E  → Est        O  → Ouest", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Les sorties disponibles sont affichées après 'Sorties :'.", Fore.WHITE, delai=0.03)
    afficher_lent("  Tu peux aussi cliquer les boutons N / O / E / S du bas : ils s'allument quand une sortie existe.", Fore.WHITE, delai=0.03)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Astuce : CARTE (ou M) ouvre la carte du Cayor, mise à jour à chaque déplacement.", Fore.WHITE, delai=0.03)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Va vers le SUD. Tape S ou SUD.", Fore.YELLOW, delai=0.04)
    while True:
        cmd = _cmd_explo()
        if cmd in ("s", "sud"):
            monde.se_deplacer(personnage, "sud", inventaire)
            break
        afficher_message("  ✗ Tape S ou SUD.", Fore.RED)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ✓ Bien. Tu es à la Place du Marché.", Fore.GREEN, delai=0.03)
    pause_ok()


# ── Étape 2 — Examiner + Prendre ──────────────────────────────────────────
def etape_examiner_prendre(personnage, monde, inventaire, journal, gq, gpnj):
    jouer_musique("tutoriel")
    titre_etape("ÉTAPE 2 — EXAMINER ET PRENDRE UN OBJET")
    afficher_lent("  Tape : EXAMINER [nom ou partie du nom]  — ou clique un objet dans la liste « Objets » en bas.", Fore.WHITE, delai=0.03)
    afficher_lent("  Exemple : 'examiner panneau'", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Les indices trouvés sont ajoutés automatiquement à ton JOURNAL.", Fore.WHITE, delai=0.03)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Tape : examiner panneau", Fore.YELLOW, delai=0.04)
    while True:
        cmd = _cmd_explo()
        if cmd.startswith("examiner ") and len(cmd.strip()) > len("examiner "):
            traiter_commande(cmd, personnage, monde, inventaire, journal, gq, gpnj)
            break
        if cmd == "examiner":
            afficher_message("  ✗ Précise quoi examiner. Tape : examiner panneau", Fore.RED)
        else:
            afficher_message("  ✗ Tape : examiner panneau", Fore.RED)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ✓ L'indice a été ajouté à ton journal.", Fore.GREEN, delai=0.03)
    afficher_message("", Fore.WHITE)

    # ── PRENDRE ────────────────────────────────────────────────────────────
    afficher_lent("  Un caillou poli traîne sur la place.", Fore.WHITE, delai=0.03)
    afficher_lent("  Tape : PRENDRE [nom ou partie du nom]", Fore.WHITE, delai=0.03)
    afficher_lent("  Exemple : 'prendre caillou'", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Tape : prendre caillou", Fore.YELLOW, delai=0.04)
    while True:
        cmd = _cmd_explo()
        if cmd.startswith("prendre "):
            traiter_commande(cmd, personnage, monde, inventaire, journal, gq, gpnj)
            if inventaire.possede("caillou_marche"):
                break
        afficher_message("  ✗ Tape : prendre caillou", Fore.RED)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ✓ Objet ramassé : il est dans ton inventaire. Chaque objet pèse : ta CHARGE (panneau de gauche, ex. 0/9) a une limite qui dépend de ta race. Les objets de quête ne pèsent rien.", Fore.GREEN, delai=0.03)
    pause_ok()


# ── Étape 3 — Parler ──────────────────────────────────────────────────────
def etape_parler(personnage, monde, inventaire, journal, gq, gpnj):
    titre_etape("ÉTAPE 3 — PARLER À UN PNJ")
    afficher_lent("  Tape : PARLER [nom ou partie du nom]", Fore.WHITE, delai=0.03)
    afficher_lent("  Exemple : 'parler samba'", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Les dialogues proposent des choix numérotés : tape le numéro, ou clique le bouton.", Fore.WHITE, delai=0.03)
    afficher_lent("  Améliorer la relation débloque de nouvelles répliques.", Fore.WHITE, delai=0.02)
    afficher_lent("  Relation : Méfiant → Neutre → Confiant → Allié", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Parle à Samba Laobé. Tape : parler samba", Fore.YELLOW, delai=0.04)
    while True:
        cmd = _cmd_explo()
        if cmd.startswith("parler ") and len(cmd.strip()) > len("parler "):
            traiter_commande(cmd, personnage, monde, inventaire, journal, gq, gpnj)
            break
        if cmd == "parler":
            afficher_message("  ✗ Précise le nom. Tape : parler samba", Fore.RED)
        else:
            afficher_message("  ✗ Tape : parler samba", Fore.RED)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ✓ Tu as parlé à Samba Laobé.", Fore.GREEN, delai=0.03)
    afficher_message("", Fore.WHITE)
    afficher_lent("  La commande REGARDER (ou R) réaffiche la zone actuelle.", Fore.WHITE, delai=0.03)
    afficher_lent("  ➤ Tape REGARDER ou R.", Fore.YELLOW, delai=0.04)
    while True:
        cmd = _cmd_explo()
        if cmd in ("regarder", "r"):
            monde.afficher_zone(personnage.zone_actuelle)
            break
        afficher_message("  ✗ Tape REGARDER ou R.", Fore.RED)
    pause_ok()


# ── Étape 4 — Inventaire, Équiper, Utiliser, Laisser ─────────────────────
def etape_inventaire(personnage, monde, inventaire, journal, gq, gpnj):
    titre_etape("ÉTAPE 4 — TON INVENTAIRE")

    # Ajouter un sabre et une potion pour démonstration
    from personnage import Personnage as _P
    arme_cle = _P.KITS.get(personnage.classe, ("sabre_garde", []))[0]
    nom_arme = inventaire.catalogue[arme_cle]["nom"]
    mot = nom_arme.split()[0].lower() if nom_arme.split()[0].lower() not in ("de", "la", "le") else nom_arme.split()[-1].lower()
    mot = mot.replace("â", "a")
    if not inventaire.possede(arme_cle):
        inventaire.ajouter(arme_cle)
    if not inventaire.possede("potion_soin"):
        inventaire.ajouter("potion_soin")

    afficher_lent("  Tape INVENTAIRE (ou I) pour voir :", Fore.WHITE, delai=0.03)
    afficher_lent("    → Ton arme et armure équipées", Fore.GREEN, delai=0.02)
    afficher_lent("    → Tes objets, ton or, ton poids", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Tape INVENTAIRE ou I.", Fore.YELLOW, delai=0.04)
    while True:
        cmd = _cmd_explo()
        if cmd in ("inventaire", "i"):
            inventaire.afficher(personnage.nom, personnage.or_pieces)
            break
        afficher_message("  ✗ Tape INVENTAIRE ou I.", Fore.RED)
    afficher_message("", Fore.WHITE)

    # ── ÉQUIPER ────────────────────────────────────────────────────────────
    afficher_lent(f"  Tu as : {nom_arme}, ton arme de départ, dans l'inventaire.", Fore.WHITE, delai=0.03)
    afficher_lent("  Tape : EQUIPER [nom ou partie du nom]", Fore.WHITE, delai=0.03)
    afficher_lent(f"  Exemple : 'equiper {mot}'", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent(f"  ➤ Tape : equiper {mot}", Fore.YELLOW, delai=0.04)
    while True:
        cmd = _cmd_explo()
        if cmd.startswith("equiper "):
            traiter_commande(cmd, personnage, monde, inventaire, journal, gq, gpnj)
            if inventaire.arme_equipee:
                break
        afficher_message(f"  ✗ Tape : equiper {mot}", Fore.RED)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ✓ Ton arme est maintenant équipée. Ses dégâts s'ajoutent en combat.", Fore.GREEN, delai=0.03)
    afficher_message("", Fore.WHITE)

    # ── LAISSER ────────────────────────────────────────────────────────────
    afficher_lent("  Si ton inventaire est plein et tu es loin d'un marchand :", Fore.WHITE, delai=0.03)
    afficher_lent("  Tape : LAISSER [nom ou partie du nom]", Fore.WHITE, delai=0.03)
    afficher_lent("  ⚠  L'objet disparaît définitivement. Les objets de quête ne peuvent pas être laissés.", Fore.RED, delai=0.03)
    afficher_lent("  Exemple : 'laisser caillou'", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Tape : laisser caillou (puis confirme avec O)", Fore.YELLOW, delai=0.04)
    while True:
        cmd = _cmd_explo()
        if cmd.startswith("laisser "):
            traiter_commande(cmd, personnage, monde, inventaire, journal, gq, gpnj)
            if not inventaire.possede("caillou_marche"):
                break
            # L'utilisateur a peut-être refusé — réessayer
        afficher_message("  ✗ Tape : laisser caillou puis confirme avec O.", Fore.RED)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ✓ Le caillou a disparu de ton inventaire.", Fore.GREEN, delai=0.03)
    pause_ok()


# ── Étape 5 — Journal ─────────────────────────────────────────────────────
def etape_journal(personnage, monde, inventaire, journal, gq, gpnj):
    titre_etape("ÉTAPE 5 — TON JOURNAL")
    afficher_lent("  Tape JOURNAL (ou J) pour consulter :", Fore.WHITE, delai=0.03)
    afficher_lent("    → Tes indices (regroupés par sujet)", Fore.GREEN, delai=0.02)
    afficher_lent("    → Tes quêtes actives et leurs objectifs", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Tape JOURNAL ou J.", Fore.YELLOW, delai=0.04)
    while True:
        cmd = _cmd_explo()
        if cmd in ("journal", "j"):
            journal.afficher_journal()
            break
        afficher_message("  ✗ Tape JOURNAL ou J.", Fore.RED)
    afficher_lent("  Tu peux aussi taper LEXIQUE (ou L) pour les mots wolof.", Fore.WHITE, delai=0.03)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Tape LEXIQUE ou L.", Fore.YELLOW, delai=0.04)
    while True:
        cmd = _cmd_explo()
        if cmd in ("lexique", "l"):
            journal.afficher_lexique()
            break
        afficher_message("  ✗ Tape LEXIQUE ou L.", Fore.RED)
    pause_ok()


# ── Étape 6 — Combat (avec utiliser par nom) ──────────────────────────────
def etape_combat(personnage, inventaire, difficulte="Guerrier"):
    from combat import (charger_monstre, calculer_degats_joueur, calculer_degats_monstre,
                        decrire_attaque_joueur, decrire_attaque_monstre,
                        appliquer_capacite, afficher_etat_combat, distribuer_butin,
                        CAPACITES_COMBAT, CAPACITES_SECONDE, UTILISATIONS_MAX)
    try:
        jouer_musique("combat")
    except Exception:
        pass

    titre_etape("ÉTAPE 6 — LE COMBAT")
    afficher_lent("  Un sbire de la Guilde surgit des ombres !", Fore.RED, delai=0.04)
    afficher_lent("  Ce combat est guidé. Suis les instructions à chaque tour.", Fore.WHITE, delai=0.03)
    afficher_message("", Fore.WHITE)

    # Règles de fuite selon difficulté
    afficher_lent("  ── Règles de fuite ──", Fore.YELLOW, delai=0.03)
    if difficulte == "Initié":
        afficher_lent("  En mode Initié : la fuite est TOUJOURS possible (sauf contre le boss final).", Fore.GREEN, delai=0.03)
    elif difficulte == "Guerrier":
        afficher_lent("  En mode Guerrier : la fuite a 65% de chances de réussir.", Fore.YELLOW, delai=0.03)
        afficher_lent("  En cas d'échec, l'ennemi attaque quand même.", Fore.WHITE, delai=0.03)
    else:
        afficher_lent("  En mode Damel : la fuite n'a que 35% de chances de réussir.", Fore.RED, delai=0.03)
    afficher_lent("  ⚠  Contre le boss final, la fuite est IMPOSSIBLE quelle que soit la difficulté.", Fore.RED, delai=0.03)
    afficher_message("", Fore.WHITE)

    monstre = charger_monstre("sbire_guilde")
    if not monstre:
        afficher_message("  Erreur : monstre introuvable.", Fore.RED)
        return

    utilisations = dict(UTILISATIONS_MAX)
    capacite = CAPACITES_COMBAT.get(personnage.classe, "capacite")
    capacite2 = CAPACITES_SECONDE.get(personnage.classe, "capacite")

    # Potion pour l'étape
    if not inventaire.possede("potion_soin"):
        inventaire.ajouter("potion_soin")

    # ─── TOUR 1 : ATTAQUER ───────────────────────────────────────────────
    afficher_etat_combat(personnage, monstre)
    afficher_separateur()
    afficher_lent("  TOUR 1 — ATTAQUER", Fore.YELLOW, delai=0.04)
    afficher_lent("  Choix 1 = Attaquer : inflige dégâts (arme + modificateur FOR).", Fore.WHITE, delai=0.03)
    afficher_lent("  Choix 2 = Garde : tu te protèges ce tour-ci et tu encaisses moins (à ne pas enchaîner).", Fore.WHITE, delai=0.03)
    afficher_lent("  ⚠  Sans arme contre un Rab/esprit : 0 dégâts — équipe une arme adaptée !", Fore.RED, delai=0.03)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Tape 1 ou ATTAQUER.", Fore.YELLOW, delai=0.04)
    while True:
        cmd = demander_commande(choix=[("1", "1  Attaquer")])
        if cmd in ("1", "attaquer"):
            break
        afficher_message("  ✗ Tape 1 ou ATTAQUER.", Fore.RED)
    degats = calculer_degats_joueur(personnage, inventaire)
    monstre["pv"] = max(0, monstre["pv"] - degats)
    try:
        from music import jouer_son; jouer_son("attaque")
    except Exception:
        pass
    afficher_lent(f"  → {decrire_attaque_joueur(degats, monstre['nom'])}", Fore.GREEN, delai=0.025)
    pause(1)
    afficher_lent(f"  → Tu infliges {degats} dégâts.", Fore.GREEN, delai=0.025)
    pause(2)
    if monstre["pv"] <= 0:
        monstre["pv"] = 1
        afficher_lent("  (Le sbire revient à la vie pour la suite du tutoriel.)", Fore.YELLOW, delai=0.025)
    _tour_monstre(monstre, personnage)
    if not personnage.est_vivant():
        personnage.pv = 1
    pause_ok()

    # ─── TOUR 2 : CAPACITÉ ───────────────────────────────────────────────
    afficher_etat_combat(personnage, monstre)
    afficher_separateur()
    afficher_lent(f"  TOUR 2 — CAPACITÉ : {capacite.upper()}", Fore.YELLOW, delai=0.04)
    afficher_lent("  Choix 3 = Utiliser ta capacité de classe.", Fore.WHITE, delai=0.03)
    afficher_lent("  Plus puissante qu'une attaque — mais utilisations limitées [Nx].", Fore.WHITE, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent(f"  ➤ Tape 3 ou {capacite.upper()}.", Fore.YELLOW, delai=0.04)
    while True:
        cmd = demander_commande(choix=[("3", capacite.upper())])
        if cmd in ("3", capacite.lower()):
            break
        afficher_message(f"  ✗ Tape 3 ou {capacite.upper()}.", Fore.RED)
    try:
        from music import jouer_son; jouer_son("capacite")
    except Exception:
        pass
    appliquer_capacite(personnage, monstre, capacite.lower(), inventaire, utilisations)
    if monstre["pv"] <= 0:
        monstre["pv"] = 1
        afficher_lent("  (Le sbire revient à la vie.)", Fore.YELLOW, delai=0.025)
    _tour_monstre(monstre, personnage)
    if not personnage.est_vivant():
        personnage.pv = 1
    pause_ok()

    # ─── TOUR 3 : SECONDE CAPACITÉ ───────────────────────────────────────
    afficher_etat_combat(personnage, monstre)
    afficher_separateur()
    afficher_lent(f"  TOUR 3 — SECONDE CAPACITÉ : {capacite2.upper()}", Fore.YELLOW, delai=0.04)
    afficher_lent("  Choix 4 = Ta seconde capacité de classe, avec ses propres utilisations.", Fore.WHITE, delai=0.03)
    afficher_lent(f"  Tu as donc deux techniques : {capacite.upper()} (choix 3) et {capacite2.upper()} (choix 4).", Fore.WHITE, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent(f"  ➤ Tape 4 ou {capacite2.upper()}.", Fore.YELLOW, delai=0.04)
    while True:
        cmd = demander_commande(choix=[("4", capacite2.upper())])
        if cmd in ("4", capacite2.lower()):
            break
        afficher_message(f"  ✗ Tape 4 ou {capacite2.upper()}.", Fore.RED)
    try:
        from music import jouer_son; jouer_son("capacite")
    except Exception:
        pass
    appliquer_capacite(personnage, monstre, capacite2.lower(), inventaire, utilisations)
    if monstre["pv"] <= 0:
        monstre["pv"] = 1
        afficher_lent("  (Le sbire revient à la vie pour la suite du tutoriel.)", Fore.YELLOW, delai=0.025)
    _tour_monstre(monstre, personnage)
    if not personnage.est_vivant():
        personnage.pv = 1
    pause_ok()

    # ─── TOUR 4 : UTILISER UN OBJET PAR NOM ──────────────────────────────
    afficher_etat_combat(personnage, monstre)
    afficher_separateur()
    afficher_lent("  TOUR 4 — UTILISER UN OBJET", Fore.YELLOW, delai=0.04)
    afficher_lent("  Choix 5 = Utiliser un consommable. ", Fore.WHITE, delai=0.03)
    afficher_lent("  ✦ NOUVEAU : tape le nom ou une partie du nom !", Fore.YELLOW, delai=0.03)
    afficher_lent("  Exemples : 'potion soin', 'potion', 'soin' — tout fonctionne.", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Tape 5 ou UTILISER.", Fore.YELLOW, delai=0.04)
    while True:
        cmd = demander_commande(choix=[("5", "5  Utiliser un objet")])
        if cmd in ("5", "utiliser"):
            afficher_lent("  Quel objet ? (nom ou partie du nom)", Fore.YELLOW, delai=0.025)
            inventaire.afficher(personnage.nom, personnage.or_pieces)
            saisie = demander_commande("Objet > ", choix=[("potion", "Potion de soin")]).lower()
            # Chercher par nom
            objet_trouve = None
            for cle, objet in inventaire.catalogue.items():
                if saisie in objet["nom"].lower() or saisie in cle.lower():
                    if inventaire.possede(cle):
                        objet_trouve = cle
                        break
            if objet_trouve:
                inventaire.utiliser(objet_trouve, personnage)
                break
            else:
                afficher_lent("  Objet introuvable. Essaie 'potion' ou 'soin'.", Fore.RED, delai=0.025)
        else:
            afficher_message("  ✗ Tape 5 ou UTILISER.", Fore.RED)
    if monstre["pv"] <= 0:
        monstre["pv"] = 1
    _tour_monstre(monstre, personnage)
    if not personnage.est_vivant():
        personnage.pv = 1
    pause_ok()

    # ─── TOUR 5 : FUIR ───────────────────────────────────────────────────
    afficher_etat_combat(personnage, monstre)
    afficher_separateur()
    afficher_lent("  TOUR 5 — FUIR", Fore.YELLOW, delai=0.04)
    afficher_lent("  Choix 6 = Tenter de fuir.", Fore.WHITE, delai=0.03)
    if difficulte == "Initié":
        afficher_lent("  En Initié : la fuite est garantie. Tu quittes sans XP ni butin.", Fore.GREEN, delai=0.02)
    else:
        afficher_lent("  La fuite n'est pas garantie — selon ta difficulté.", Fore.YELLOW, delai=0.02)
    afficher_lent("  ⚠  La fuite est IMPOSSIBLE contre le boss final.", Fore.RED, delai=0.03)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Tape 6 ou FUIR.", Fore.YELLOW, delai=0.04)
    while True:
        cmd = demander_commande(choix=[("6", "6  Fuir")])
        if cmd in ("6", "fuir"):
            arreter_musique()
            try:
                from music import jouer_son; jouer_son("fuite")
            except Exception:
                pass
            afficher_lent("  Tu prends tes jambes à ton cou.", Fore.YELLOW, delai=0.03)
            break
        if cmd in ("1", "attaquer"):
            d = calculer_degats_joueur(personnage, inventaire)
            monstre["pv"] = max(0, monstre["pv"] - d)
            afficher_lent(f"  → Tu infliges {d} dégâts.", Fore.GREEN, delai=0.025)
            if monstre["pv"] <= 0:
                _fin_combat_victoire(monstre, personnage, inventaire)
                return
        afficher_message("  ✗ Pour ce tutoriel, tape 6 ou FUIR.", Fore.RED)
    try:
        jouer_musique("menu")
    except Exception:
        pass
    pause_ok()


def _tour_monstre(monstre, personnage):
    from combat import calculer_degats_monstre, decrire_attaque_monstre
    if monstre["pv"] > 0:
        afficher_message("", Fore.WHITE)
        pause(0.5)
        d = calculer_degats_monstre(monstre, personnage)
        personnage.prendre_degats(d)
        try:
            from music import jouer_son; jouer_son("degats")
        except Exception:
            pass
        afficher_lent(f"  → {decrire_attaque_monstre(d, monstre['nom'])}", Fore.RED, delai=0.025)
        pause(1)
        afficher_lent(f"  → Tu reçois {d} dégâts.", Fore.RED, delai=0.025)
        pause(2)

def _fin_combat_victoire(monstre, personnage, inventaire):
    from combat import distribuer_butin
    arreter_musique()
    try:
        from music import jouer_son; jouer_son("victoire")
    except Exception:
        pass
    afficher_lent("  ⚔  VICTOIRE !", Fore.GREEN, delai=0.04)
    try:
        from music import jouer_son; jouer_son("xp")
    except Exception:
        pass
    personnage.gagner_xp(monstre["xp"])
    afficher_lent(f"  +{monstre['xp']} XP", Fore.YELLOW, delai=0.025)
    distribuer_butin(monstre, personnage, inventaire)
    pause_ok()
    try:
        jouer_musique("menu")
    except Exception:
        pass

# ── Étape 7 — Le temps et tes besoins ─────────────────────────────────────
def etape_besoins(personnage, monde, inventaire, journal, gq, gpnj):
    titre_etape("ÉTAPE 7 — LE TEMPS ET TES BESOINS")
    L = lambda t, c=Fore.WHITE: afficher_lent(t, c, delai=0.02, mode="lecture")
    L("  Le jeu a une horloge : tout déplacement coûte des minutes (affichées sur les liens de la carte).")
    L("  Le bandeau en haut compte les jours avant le couronnement ; l'heure est en petit sur la carte.")
    L("  La nuit tombe : l'écran s'assombrit, et dehors le voyage use davantage.", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    L("  Trois besoins montent avec le temps (panneau TES BESOINS, à gauche de l'écran) :", Fore.YELLOW)
    L("    • Fatigue → REPOS (lit à l'auberge ; dehors, c'est risqué)", Fore.GREEN)
    L("    • Faim    → MANGER", Fore.GREEN)
    L("    • Soif    → BOIRE", Fore.GREEN)
    L("  Barre verte sous 50, jaune sous 75, rouge au-delà : tu perds alors des forces.")
    L("  MANGER et BOIRE choisissent tout seuls, dans ton sac, ce qui convient le mieux.")
    afficher_message("", Fore.WHITE)
    L("  Où trouver à manger ? Achète d'abord (PARLER, puis « boutique »), puis MANGER / BOIRE :", Fore.YELLOW)
    L("    • Auberge, Mariama : Thieboudienne (12 or, copieux), Thiéré (3), Ataya (2), eau (1)", Fore.GREEN)
    L("    • Marché, Mame Diarra : Pain, Soow, Lakh, Bissap, Bouye, Gerte, eau", Fore.GREEN)
    L("    • Village lébou, Ndéye : Kéthiakh (poisson fumé), Gerte, Bouye — bon pour la route", Fore.GREEN)
    L("  Ta CHARGE compte aussi : trop porter te ralentit. Pense à emporter des vivres avant de partir.")
    pause_ok()


# ── Étape 8 — L'écran, les boutons et les autres commandes ────────────────
def etape_ecran(personnage, monde, inventaire, journal, gq, gpnj):
    titre_etape("ÉTAPE 8 — L'ÉCRAN, LES BOUTONS ET LES AUTRES COMMANDES")
    L = lambda t, c=Fore.WHITE: afficher_lent(t, c, delai=0.02, mode="lecture")
    L("  À GAUCHE : ton profil (PV, XP), tes besoins, ton sac et tes relations avec les PNJ.", Fore.GREEN)
    L("  À DROITE : la mini-carte (clique-la pour l'agrandir) et tes quêtes en cours.", Fore.GREEN)
    L("  AU CENTRE : le récit. En bas : la ligne de commande et les boutons.")
    afficher_message("", Fore.WHITE)
    L("  Les boutons du bas font la même chose que le clavier :", Fore.YELLOW)
    L("    • N / O / E / S, Regarder (R), Parler (P), Inventaire (I), Journal (J), Carte (M), Aide, Quitter", Fore.GREEN)
    L("    • Dans un dialogue, un combat ou un choix (O/N, 1/2/3…), les choix deviennent des boutons à cliquer.", Fore.GREEN)
    L("    • Ils sont grisés quand le jeu écrit : attends la fin du texte.")
    afficher_message("", Fore.WHITE)
    L("  Pour aller plus vite : appuie sur n'importe quelle touche pendant qu'un texte s'écrit,", Fore.YELLOW)
    L("  il s'affiche en entier tout de suite. Une touche saute aussi les pauses de l'introduction.", Fore.YELLOW)
    afficher_message("", Fore.WHITE)
    L("  Le temps presse : tu as SEPT JOURS avant le couronnement (compte à rebours en haut).", Fore.RED)
    L("  Chaque déplacement et chaque action coûte du temps. Enquête, mais ne traîne pas.")
    afficher_message("", Fore.WHITE)
    L("  Autres commandes utiles :", Fore.YELLOW)
    L("    STATS (ta fiche)  •  FACTIONS (Ceddos, Marabouts, Rab… et ce qu'ils pensent de toi)", Fore.GREEN)
    L("    REPOS (dormir : à l'auberge, ou camper dehors, risqué)  •  FORGER (si tu es Tëgg)", Fore.GREEN)
    L("    SAUVEGARDER (à faire souvent !)  •  MENU (retour à l'écran de départ)  •  AIDE (la liste complète)", Fore.GREEN)
    afficher_message("", Fore.WHITE)
    afficher_lent("  ➤ Essaie : tape STATS.", Fore.YELLOW, delai=0.04)
    while True:
        cmd = _cmd_explo()
        if cmd == "stats":
            traiter_commande(cmd, personnage, monde, inventaire, journal, gq, gpnj)
            break
        afficher_message("  ✗ Tape : stats", Fore.RED)
    pause_ok()


# ── Lancement principal ────────────────────────────────────────────────────
def lancer_tutoriel(personnage, monde, inventaire, journal, gq, gpnj):
    jouer_musique("tutoriel")

    diff = getattr(personnage, 'difficulte', 'Guerrier')

    # Le tutoriel ne doit rien laisser dans la vraie partie (XP, or, niveau...)
    import copy
    avant = {"xp": personnage.xp, "or_pieces": personnage.or_pieces, "niveau": personnage.niveau,
             "pv_max": personnage.pv_max, "stats": copy.deepcopy(personnage.stats)}
    attrs_avant = {}                                   # drapeaux « _xxx » posés par le tutoriel : à effacer ensuite
    for _k, _v in list(personnage.__dict__.items()):
        if _k.startswith("_"):
            try:
                attrs_avant[_k] = copy.deepcopy(_v)
            except Exception:
                attrs_avant[_k] = _v

    ETAPES = {
        "1": lambda: etape_deplacement(personnage, monde, inventaire, journal, gq, gpnj),
        "2": lambda: etape_examiner_prendre(personnage, monde, inventaire, journal, gq, gpnj),
        "3": lambda: etape_parler(personnage, monde, inventaire, journal, gq, gpnj),
        "4": lambda: etape_inventaire(personnage, monde, inventaire, journal, gq, gpnj),
        "5": lambda: etape_journal(personnage, monde, inventaire, journal, gq, gpnj),
        "6": lambda: etape_combat(personnage, inventaire, diff),
        "7": lambda: etape_besoins(personnage, monde, inventaire, journal, gq, gpnj),
        "8": lambda: etape_ecran(personnage, monde, inventaire, journal, gq, gpnj),
    }

    afficher_message("", Fore.WHITE)
    afficher_lent("  Bienvenue dans DAMEL, soldat.", Fore.YELLOW, delai=0.04, mode="lecture")
    afficher_lent("  Ce tutoriel va t'apprendre à survivre dans le Cayor.", Fore.WHITE, delai=0.03, mode="lecture")
    afficher_lent("  Lis chaque instruction et suis-la à la lettre.", Fore.WHITE, delai=0.03, mode="lecture")
    pause_ok()

    for k in sorted(ETAPES.keys()):
        ETAPES[k]()

    for champ, valeur in avant.items():
        setattr(personnage, champ, valeur)
    for _k in [k for k in list(personnage.__dict__) if k.startswith("_") and k not in attrs_avant]:
        delattr(personnage, _k)                            # ex. _tissu_demande : sinon l'« Histoire du Cayor » reste cachée
    for _k, _v in attrs_avant.items():
        setattr(personnage, _k, _v)
    personnage.pv = personnage.pv_max

    # ── Récapitulatif ─────────────────────────────────────────────────────
    titre_etape("FIN DU TUTORIEL")
    afficher_lent("  Tu as appris :", Fore.YELLOW, delai=0.03)
    afficher_lent("    1. Se déplacer (N, S, E, O)", Fore.GREEN, delai=0.02)
    afficher_lent("    2. Examiner les objets + Prendre dans une zone", Fore.GREEN, delai=0.02)
    afficher_lent("    3. Parler aux PNJ", Fore.GREEN, delai=0.02)
    afficher_lent("    4. Inventaire — Équiper / Utiliser / Laisser par nom", Fore.GREEN, delai=0.02)
    afficher_lent("    5. Journal (J) et Lexique (L)", Fore.GREEN, delai=0.02)
    afficher_lent("    6. Combat — 1 Attaquer, 2 Garde, 3/4 capacités, 5 objet/équiper, 6 Fuir", Fore.GREEN, delai=0.02)
    afficher_lent("    7. Le temps, la nuit, et tes besoins (REPOS / MANGER / BOIRE)", Fore.GREEN, delai=0.02)
    afficher_lent("    8. L'écran, les boutons, les 7 jours et les autres commandes", Fore.GREEN, delai=0.02)
    afficher_message("", Fore.WHITE)
    afficher_lent("  Tes PV sont restaurés. Tu es prêt pour le Cayor.", Fore.YELLOW, delai=0.04)

    while True:
        afficher_message("", Fore.WHITE)
        afficher_lent("  As-tu tout compris ? (O/N)", Fore.YELLOW, delai=0.04)
        rep = demander_commande(choix=[("o", "Oui, tout compris"), ("n", "Non, refaire une étape")])
        if rep in ("o", "oui"):
            afficher_lent("  Bonne chance, soldat.", Fore.YELLOW, delai=0.04)
            personnage.zone_actuelle = "palais_royal"
            personnage._bouclier = 0
            pause_ok()
            break
        elif rep in ("n", "non"):
            afficher_lent("  Quelle étape veux-tu refaire ? (1 à 8)", Fore.YELLOW, delai=0.03)
            afficher_lent("    1-Déplacement   2-Examiner/Prendre   3-Parler", Fore.GREEN, delai=0.02)
            afficher_lent("    4-Inventaire    5-Journal            6-Combat   7-Besoins", Fore.GREEN, delai=0.02)
            afficher_lent("    8-Écran et commandes", Fore.GREEN, delai=0.02)
            num = demander_commande(choix=[(str(i), n) for i, n in enumerate(
                ("Déplacement", "Examiner", "Parler", "Inventaire", "Journal", "Combat", "Besoins", "Écran"), 1)])
            if num in ETAPES:
                ETAPES[num]()
            else:
                afficher_message("  Numéro invalide (1 à 8).", Fore.RED)
        else:
            afficher_message("  Tape O ou N.", Fore.RED)


if __name__ == "__main__":
    p = Personnage("Bamba Diop", "homme", "Mandingue", "Ceddo", "Guerrier")
    monde, inv, j, gq, gpnj = initialiser_jeu(p)
    lancer_tutoriel(p, monde, inv, j, gq, gpnj)
