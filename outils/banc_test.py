"""
BANC DE TEST DE DAMEL — hors jeu, dans le terminal de VS Code.

Lancer :   python outils/banc_test.py        (depuis la racine du dépôt)

Rien ici n'est inclus dans l'exe et rien ne touche à ta sauvegarde.
Chaque lancement repart d'un état neuf auquel on applique TON scénario, donc
tu peux rejouer le même test autant de fois que tu veux après avoir corrigé le code.

  1. COMBAT     : choix de l'ennemi, de la classe, de l'arme, des PV, de l'heure, de la zone…
  2. DIALOGUE   : choix du PNJ, de la classe/race/genre, de la relation, et de CHAQUE condition
                  qui fait changer la conversation (quête, faction, objet, acte, indice…)
  3. FIN        : les 5 fins du sanctuaire, avec les objets/factions qu'il faut
  4. DÉPART LIBRE : lance le vrai jeu depuis un état de ton choix (zone, heure, besoins, or…)
"""
import os
import sys
import json
import re
import traceback

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
os.chdir(RACINE)
os.environ["DAMEL_FAST"] = "1"          # texte instantané
os.environ.setdefault("SDL_AUDIODRIVER", os.environ.get("SDL_AUDIODRIVER", ""))

ANSI = {"or": "\033[33m", "vert": "\033[32m", "rouge": "\033[31m", "blanc": "\033[0m",
        "gris": "\033[90m", "cyan": "\033[36m"}
RESET = "\033[0m"


def _proteger_sauvegarde():
    """Le banc n'écrit JAMAIS sauvegarde.json, ni les fins vues (fins.json)."""
    import sauvegarde, jeu
    vide = lambda *a, **k: print("  (banc de test : sauvegarde désactivée)")
    sauvegarde.sauvegarder = vide
    jeu.sauvegarder = vide
    jeu._enregistrer_fin = lambda cle: {cle}


class InterfaceConsole:
    """Interface minimale : tout ce que le jeu demande à la fenêtre Tk, ici dans le terminal."""
    root = None

    def ecrire(self, texte, couleur=None, tag=None, **k):
        if "\x1e" in texte or "\x1f" in texte:      # ligne multicolore
            morceaux = [m.split("\x1f", 1) if "\x1f" in m else [tag or "blanc", m] for m in texte.split("\x1e")]
            texte = "".join(ANSI.get(t, "") + s + RESET for t, s in morceaux)
            print(texte)
        else:
            print(ANSI.get(tag, "") + texte + RESET)

    def ecrire_lent(self, texte, tag=None, delai=0.02, **k):
        self.ecrire(texte, tag=tag)

    def obtenir_commande(self, prompt="> "):
        try:
            return input(ANSI["cyan"] + prompt + RESET)
        except (EOFError, KeyboardInterrupt):
            raise EOFError

    def __getattr__(self, nom):                    # barres, carte, musique d'interface… : rien à faire ici
        if nom.startswith("__"):
            raise AttributeError(nom)
        return lambda *a, **k: None


# ─────────────────────────────────────────────────────────────────────────────
def lire(prompt, defaut=None):
    try:
        r = input(f"\033[36m{prompt}\033[0m ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        raise SystemExit
    return r if r else defaut


def choisir(titre, options, defaut=0, colonnes=1):
    """options : liste de (valeur, libellé). Retourne la valeur choisie."""
    print(f"\n── {titre} ──")
    lignes = [f"  {i + 1:>2}. {lib}" for i, (_, lib) in enumerate(options)]
    if colonnes > 1:
        l = max(len(x) for x in lignes) + 2
        for i in range(0, len(lignes), colonnes):
            print("".join(x.ljust(l) for x in lignes[i:i + colonnes]))
    else:
        print("\n".join(lignes))
    while True:
        r = lire(f"Choix [Entrée = {defaut + 1}] :", str(defaut + 1))
        if r.isdigit() and 1 <= int(r) <= len(options):
            return options[int(r) - 1][0]
        print("  Numéro invalide.")


def oui(question, defaut=False):
    r = lire(f"{question} ({'O/n' if defaut else 'o/N'}) :", "o" if defaut else "n")
    return r.lower().startswith("o")


def nombre(question, defaut, mini=0, maxi=10 ** 6):
    while True:
        r = lire(f"{question} [{defaut}] :", str(defaut))
        try:
            v = int(r)
            if mini <= v <= maxi:
                return v
        except ValueError:
            pass
        print("  Nombre invalide.")


CLASSES = ["Ceddo", "Griot", "Marabout", "Borom Xam-Xam", "Gaïndé", "Tëgg"]
RACES = ["Wolof", "Sérère", "Peul", "Mandingue", "Lébou", "Soninké", "Diola"]
DIFFS = ["Initié", "Guerrier", "Damel"]


def donnees(nom):
    with open(os.path.join(RACINE, "data", nom), encoding="utf-8") as f:
        return json.load(f)


# ── Construction d'un état de jeu neuf ───────────────────────────────────────
def nouvel_etat(profil, tutoriel_ok=True):
    """profil : dict(classe, race, genre, diff, pv, force, niveau, or, heure, zone, besoins…)"""
    import ui
    from personnage import Personnage
    from jeu import initialiser_jeu
    import utils
    ui.set_interface(InterfaceConsole())
    p = Personnage("Testeur", profil.get("genre", "Homme"), profil.get("race", "Wolof"),
                   profil.get("classe", "Ceddo"), profil.get("diff", "Initié"))
    if profil.get("pv"):
        p.pv_max = p.pv = profil["pv"]
    if profil.get("force"):
        p.stats["FOR"] = profil["force"]
    p.or_pieces = profil.get("or", 20)
    p.compte_actif = True
    # on tait l'affichage de l'initialisation (annonces de quêtes, équipement)
    import io, contextlib
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        ctx = initialiser_jeu(p)
    monde, inv, j, gq, gpnj = ctx
    if profil.get("zone") and profil["zone"] in monde.zones:
        p.zone_actuelle = profil["zone"]
        monde.zones[p.zone_actuelle]["visite"] = True
    if profil.get("heure") is not None:                    # heure 0-23 du jour 1
        p.minutes = int(profil["heure"]) * 60
        if profil["heure"] < 8:
            p.minutes += 1440
    for k in ("fatigue", "faim", "soif"):
        if k in profil:
            setattr(p, k, float(profil[k]))
    for cle in profil.get("objets", []):
        inv.ajouter(cle)
    if profil.get("arme") == "aucune":
        inv.arme_equipee = None
    elif profil.get("arme"):
        inv.ajouter(profil["arme"])
        inv.equiper(profil["arme"])
    try:
        import temps
        temps.maj_presences(p, gpnj)
    except Exception:
        pass
    return p, ctx


def profil_personnage(titre="PERSONNAGE", avance=True):
    print(f"\n════ {titre} ════")
    prof = {}
    prof["classe"] = choisir("Classe", [(c, c) for c in CLASSES], colonnes=3)
    prof["race"] = choisir("Race", [(r, r) for r in RACES], colonnes=4)
    prof["genre"] = choisir("Genre", [("Homme", "Homme"), ("Femme", "Femme")])
    prof["diff"] = choisir("Difficulté", [(d, d) for d in DIFFS])
    if avance and oui("Régler PV / force / or ?", False):
        prof["pv"] = nombre("PV max", 20, 1, 9999)
        prof["force"] = nombre("FOR", 10, 1, 40)
        prof["or"] = nombre("Or", 20, 0, 9999)
    return prof


# ── 1. COMBAT ────────────────────────────────────────────────────────────────
def menu_combat_test(mem):
    mons = donnees("monstres.json")
    objets = donnees("objets.json")
    armes = [("", "Arme de départ de la classe")] + [("aucune", "Aucune (à mains nues)")] + \
            [(k, f"{v.get('nom', k)}") for k, v in objets.items() if v.get("type") == "arme"]
    while True:
        sc = mem.setdefault("combat", {})
        if not sc.get("cle"):
            sc["cle"] = choisir("ENNEMI", [(k, f"{k:<20} {v['nom']} ({v['type']}, {v['pv']} PV)") for k, v in mons.items()], colonnes=1)
            sc["profil"] = profil_personnage("TON PERSONNAGE", True)
            sc["arme"] = choisir("Arme équipée", armes, 0, colonnes=2)
            sc["heure"] = nombre("Heure du jour (0-23, 22 = nuit)", 12, 0, 23)
            sc["zone"] = lire("Zone (clé, vide = palais_royal ; ex: foret_thies, bords_fleuve) :", "palais_royal")
            sc["potions"] = nombre("Potions de soin", 1, 0, 9)
        m = mons[sc["cle"]]
        print(f"\n▶ {m['nom']} | {sc['profil']['classe']} {sc['profil']['race']} {sc['profil']['diff']} | arme={sc['arme'] or 'départ'} | {sc['heure']}h | {sc['zone']}")
        r = lire("[Entrée] lancer · [c] changer le scénario · [m] menu principal :", "")
        if r.lower() == "m":
            return
        if r.lower() == "c":
            mem["combat"] = {}
            continue
        profil = dict(sc["profil"])
        profil.update(arme=sc["arme"], heure=sc["heure"], zone=sc["zone"])
        p, ctx = nouvel_etat(profil)
        monde, inv, j, gq, gpnj = ctx
        for _ in range(sc["potions"]):
            inv.ajouter("potion_soin")
        from combat import combat
        pv0 = p.pv
        try:
            res = combat(p, sc["cle"], inv, sc["cle"] == "sokhna_diaw_boss")
        except EOFError:
            return
        except Exception:
            print("\033[31m" + traceback.format_exc() + RESET)
            continue
        print(f"\n■ RÉSULTAT : {res} | PV {p.pv}/{p.pv_max} (début {pv0}) | or {p.or_pieces} | XP {getattr(p, 'xp', '?')}"
              f" | inventaire : {', '.join(o['nom'] for o in inv.objets) or '—'}")


# ── 2. DIALOGUE ──────────────────────────────────────────────────────────────
RELATIONS = ["Méfiant", "Neutre", "Confiant", "Allié", "Quête"]
FLAGS = {
    "sans_flag:tissu_achete": "_tissu_samba_achete",
    "ingredients_achetes": "_ingredients_achetes",
    "escorte_au_fleuve": "_escorte_active",
}


def conditions_du_pnj(pnj):
    """Toutes les conditions utilisées par les options de ce PNJ (toutes relations confondues)."""
    trouvees = {}
    def balayer(bloc):
        for o in bloc.get("options", []) + list(bloc.get("options_exclusives", {}).values()):
            for c in (o.get("condition") or "").split("&"):
                if c:
                    trouvees.setdefault(c, set()).add(o["texte"][:40])
        for a in bloc.get("textes_alt", []):
            for c in (a.get("condition") or "").split("&"):
                if c:
                    trouvees.setdefault(c, set()).add("(texte d'accueil) " + a["texte"][:30])
    for bloc in pnj.dialogues.values():
        balayer(bloc)
    return trouvees


def appliquer_condition(cond, valeur, p, ctx, pnj):
    """Rend la condition vraie (valeur=True) ou fausse (valeur=False) dans l'état de jeu."""
    monde, inv, j, gq, gpnj = ctx
    ordre = ["Inconnu", "Méfiant", "Neutre", "Confiant", "Allié"]
    t, _, arg = cond.partition(":")
    def etat_quete(cle, etat):
        if etat == "absente":
            gq.quetes_actives.pop(cle, None)
            return
        gq.activer_quete(cle, silencieux=True)
        gq.quetes_actives[cle]["statut"] = "terminée" if etat == "terminee" else "active"
        if etat == "terminee":
            for o in gq.quetes_actives[cle]["quete"]["objectifs"]:
                o["complete"] = True
    if t == "faction":
        p.faction = arg if valeur else None
    elif t == "offre_faction":
        refus = getattr(p, "factions_refusees", set())
        (refus.discard if valeur else refus.add)(arg)
        p.factions_refusees = refus
    elif t == "acte":
        p.acte = int(arg) if valeur else max(1, int(arg) - 1)
    elif t == "avant_acte":
        p.acte = int(arg) - 1 if valeur else int(arg)
    elif t == "possede":
        if valeur:
            inv.ajouter(arg)
        else:
            inv.retirer(arg) if inv.possede(arg) else None
    elif t == "sans_possede":
        appliquer_condition("possede:" + arg, not valeur, p, ctx, pnj)
    elif t == "quete_active":
        etat_quete(arg, "active" if valeur else "absente")
    elif t == "quete_terminee":
        etat_quete(arg, "terminee" if valeur else "absente")
    elif t == "quete_absente":
        etat_quete(arg, "absente" if valeur else "active")
    elif t in ("objectif_complete", "objectif_incomplet"):
        _, q, i = cond.split(":")
        gq.activer_quete(q, silencieux=True)
        vrai = valeur if t == "objectif_complete" else not valeur
        if q in gq.quetes_actives:
            gq.quetes_actives[q]["quete"]["objectifs"][int(i)]["complete"] = vrai
    elif t == "relation_min":
        if valeur:
            if ordre.index(pnj.relation) < ordre.index(arg):
                pnj.relation = arg
    elif t == "indice":
        if arg == "sokhna":
            import utils
            utils.definir_nom_sokhna_connu(bool(valeur))
        elif valeur:
            j.ajouter_indice(f"Indice de test : {arg}", p.zone_actuelle)
    elif t == "sans_indice":
        appliquer_condition("indice:" + arg, not valeur, p, ctx, pnj)
    elif cond == "trois_chefs_rencontres":
        gq.activer_quete("choisir_faction", silencieux=True)
        for o in gq.quetes_actives["choisir_faction"]["quete"]["objectifs"][:3]:
            o["complete"] = bool(valeur)
    elif cond in FLAGS:
        setattr(p, FLAGS[cond], bool(valeur) if cond != "sans_flag:tissu_achete" else not valeur)
    elif cond == "histoire_a_ecouter":
        p._tissu_samba_achete = bool(valeur)
        p._tissu_demande = not valeur
    elif cond == "prison_visitee":
        monde.zones["prison_royale"]["visite"] = bool(valeur)


def etat_condition(cond, p, ctx, pnj):
    monde, inv, j, gq, gpnj = ctx
    return bool(pnj._evaluer_condition({"condition": cond}, p, gq, monde, inv))


def menu_dialogue_test(mem):
    from pnj import GestionnairePNJ
    liste = GestionnairePNJ().pnj
    while True:
        sc = mem.setdefault("dialogue", {})
        if not sc.get("cle"):
            sc["cle"] = choisir("PNJ", [(k, f"{k:<20} {v.nom} — {v.zone}") for k, v in liste.items()], colonnes=1)
            sc["profil"] = profil_personnage("TON PERSONNAGE", False)
            sc["relation"] = None
            sc["conds"] = {}
            sc["heure"] = 10
        pnj0 = liste[sc["cle"]]
        niveaux = [n for n in RELATIONS if n in pnj0.dialogues]
        if sc["relation"] not in niveaux:
            sc["relation"] = pnj0.relation if pnj0.relation in niveaux else niveaux[0]
        conds = conditions_du_pnj(pnj0)
        print(f"\n════ {pnj0.nom} ({sc['cle']}) · {sc['profil']['classe']} {sc['profil']['race']} {sc['profil']['genre']} ════")
        print(f"  Blocs de dialogue : {', '.join(niveaux)}")
        print(f"  [r] Relation / bloc  : {sc['relation']}")
        hor = donnees("pnj.json").get(sc["cle"], {}).get("horaires")
        print(f"  [h] Heure            : {sc['heure']}h  (ouvert de {hor[0]}h à {hor[1]}h)" if hor else f"  [h] Heure            : {sc['heure']}h  (toujours disponible)")
        if pnj0.restriction_classe:
            print(f"  (hostile aux classes : {', '.join(pnj0.restriction_classe)})")
        # état courant des conditions (calculé sur un état de test)
        p, ctx = nouvel_etat(dict(sc["profil"], heure=sc["heure"], zone=pnj0.zone))
        pnj = ctx[4].pnj[sc["cle"]]
        pnj.relation = sc["relation"]
        for c, v in sc["conds"].items():
            appliquer_condition(c, v, p, ctx, pnj)
        cles = sorted(conds)
        if cles:
            print("  Conditions qui changent la conversation (taper le numéro pour basculer) :")
        for i, c in enumerate(cles, 1):
            voulu = sc["conds"].get(c)
            marque = {True: "forcée VRAIE", False: "forcée FAUSSE", None: "défaut"}[voulu]
            actuel = "✔" if etat_condition(c, p, ctx, pnj) else "✘"
            print(f"   {i:>2}. [{actuel}] {c:<42} ({marque})  → {' | '.join(sorted(conds[c]))[:60]}")
        print("  [Entrée] lancer · [c] autre scénario · [m] menu principal · [a] tout remettre par défaut")
        r = lire("Choix :", "")
        if r.lower() == "m":
            return
        if r.lower() == "c":
            mem["dialogue"] = {}
            continue
        if r.lower() == "a":
            sc["conds"] = {}
            continue
        if r.lower() == "r":
            sc["relation"] = choisir("Relation", [(n, n) for n in niveaux])
            continue
        if r.lower() == "h":
            sc["heure"] = nombre("Heure (0-23)", sc["heure"], 0, 23)
            continue
        if r.isdigit() and 1 <= int(r) <= len(cles):
            c = cles[int(r) - 1]
            cour = sc["conds"].get(c)
            sc["conds"][c] = True if cour is None else (False if cour else None)
            if sc["conds"][c] is None:
                del sc["conds"][c]
            continue
        if r:
            continue
        # lancement
        print("\n" + "─" * 60)
        try:
            pnj.parler(p, ctx[1], ctx[2], ctx[3], ctx[0])
        except EOFError:
            return
        except Exception:
            print("\033[31m" + traceback.format_exc() + RESET)
        print("─" * 60)
        print(f"■ Relation après conversation : {pnj.relation} | or {p.or_pieces} | faction {p.faction}"
              f" | quêtes : {', '.join(k + ('✔' if v['statut'] == 'terminée' else '') for k, v in ctx[3].quetes_actives.items())}")


# ── 3. FINS ──────────────────────────────────────────────────────────────────
def menu_fin_test(mem):
    sc = {}
    sc["faction"] = choisir("Faction du joueur", [(None, "Aucune (voie libre)"), ("ceddos", "Ceddos"),
                                                  ("marabouts", "Marabouts"), ("sans_nom", "Sans-nom")])
    sc["refus"] = oui("A refusé les trois camps ?", sc["faction"] is None)
    sc["items"] = oui("Possède les 3 gris-gris + la lettre scellée ?", True)
    sc["lame"] = oui("Possède et équipe la Lame de l'Ancêtre ?", False)
    sc["ibou"] = oui("Ibou libéré et Confiant (condition du Pacte) ?", True)
    profil = profil_personnage("TON PERSONNAGE", True)
    p, ctx = nouvel_etat(profil)
    monde, inv, j, gq, gpnj = ctx
    p.acte = 3
    p.faction = sc["faction"]
    p.factions_refusees = {"ceddos", "marabouts", "sans_nom"} if sc["refus"] else (
        {"ceddos", "marabouts", "sans_nom"} - {sc["faction"]} if sc["faction"] else set())
    if sc["items"]:
        for c in ("gris_gris_1", "gris_gris_2", "gris_gris_3", "lettre_scellee"):
            inv.ajouter(c)
    if sc["lame"]:
        inv.ajouter("lame_ibou")
        inv.equiper("lame_ibou")
    if sc["ibou"]:
        gpnj.pnj["prisonnier_ibou"].relation = "Confiant"
        gq.activer_quete("liberer_ibou", silencieux=True)
        gq.quetes_actives["liberer_ibou"]["statut"] = "terminée"
    for q in ("acte3_samba", "acte3_marabout", "acte3_reconciliation", "acte3_ceddo"):
        gq.activer_quete(q, silencieux=True)
    p.zone_actuelle = "sanctuaire_sokhna"
    from jeu import scene_finale
    try:
        scene_finale(p, *ctx)
    except EOFError:
        return
    except Exception:
        print("\033[31m" + traceback.format_exc() + RESET)
    print(f"\n■ Fin atteinte : {getattr(p, '_fin', None)}")


# ── 4. DÉPART LIBRE ──────────────────────────────────────────────────────────
def menu_depart_libre(mem):
    from monde import Monde
    zones = list(Monde().zones)
    profil = profil_personnage("TON PERSONNAGE", True)
    profil["zone"] = choisir("Zone de départ", [(z, z) for z in zones], colonnes=3)
    profil["heure"] = nombre("Heure (0-23)", 8, 0, 23)
    profil["fatigue"] = nombre("Fatigue (0-100)", 10, 0, 100)
    profil["faim"] = nombre("Faim (0-100)", 15, 0, 100)
    profil["soif"] = nombre("Soif (0-100)", 0, 0, 100)
    objets = lire("Objets à ajouter (clés séparées par des espaces, ex: potion_soin pain_mil lame_ibou) :", "")
    profil["objets"] = objets.split() if objets else []
    p, ctx = nouvel_etat(profil)
    p.acte = nombre("Acte (1-3)", 1, 1, 3)
    from jeu import boucle_jeu
    print("\n(Tape QUITTER pour revenir ici.)")
    try:
        boucle_jeu(p, *ctx)
    except (EOFError, SystemExit):
        pass
    except Exception:
        print("\033[31m" + traceback.format_exc() + RESET)


def main():
    mem = {}
    _proteger_sauvegarde()
    print("\n════════ BANC DE TEST DAMEL ════════")
    while True:
        choix = choisir("MENU PRINCIPAL", [
            ("combat", "Combats (tous les ennemis, toutes les classes)"),
            ("dialogue", "Dialogues (PNJ, relation, conditions)"),
            ("fin", "Les 5 fins du sanctuaire"),
            ("libre", "Départ libre : le vrai jeu depuis un état choisi"),
            ("quitter", "Quitter"),
        ])
        if choix == "quitter":
            return
        try:
            {"combat": menu_combat_test, "dialogue": menu_dialogue_test,
             "fin": menu_fin_test, "libre": menu_depart_libre}[choix](mem)
        except SystemExit:
            return
        except EOFError:
            pass


if __name__ == "__main__":
    main()
