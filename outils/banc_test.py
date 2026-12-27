"""
BANC DE TEST DE DAMEL — hors jeu, dans le terminal de VS Code.

Lancer :   python outils/banc_test.py        (depuis la racine du dépôt)

Rien ici n'est inclus dans l'exe et ta sauvegarde n'est jamais touchée.
À chaque choix : 0 = revenir en arrière.   Texte : mêmes pauses que le jeu, et une touche quelconque les saute (Windows) ;
vitesse : celle de ton jeu par défaut ; --rapide / --normale / --lecture / --instantane pour forcer ; --sec = aucune pause

  1. COMBAT   : ennemi + classe + puissance du perso (minable … écrasant) + jour/nuit
  2. DIALOGUE : PNJ + classe, puis (option) relation et conditions qui changent la conversation
  3. FIN      : les 5 fins du sanctuaire (+ la Lame manquante)
  4. LIBRE    : le vrai jeu depuis un état préparé (zone, jour/nuit, besoins)
"""
import os
import sys
import json
import time
import traceback

_T0 = time.time()
print("Chargement du banc de test…", flush=True)      # affiché tout de suite : l'écran n'est plus vide


def _etape(nom):
    print(f"  · {nom} ({time.time() - _T0:.1f} s)", flush=True)


try:                                   # active les couleurs ANSI du terminal Windows (sans lancer de processus)
    import ctypes
    _k = ctypes.windll.kernel32
    _h = _k.GetStdHandle(-11)
    _m = ctypes.c_ulong()
    _k.GetConsoleMode(_h, ctypes.byref(_m))
    _k.SetConsoleMode(_h, _m.value | 0x0004)
except Exception:
    pass
EXE = bool(getattr(sys, "frozen", False))                 # True quand le banc tourne dans BANC.exe (voir BANC.spec)
RACINE = sys._MEIPASS if EXE else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER_SORTIE = os.path.dirname(sys.executable) if EXE else RACINE     # session_banc.txt : à côté de BANC.exe
sys.path.insert(0, RACINE)
os.chdir(RACINE)
# Vitesse du texte : par défaut celle de ton jeu (reglages.json, commande VITESSE). Pour forcer :
#   --rapide / --normale / --lecture / --instantane   ·   --sec : aucune pause du tout
RAPIDE = "--sec" in sys.argv
SAUT = "--sans-saut" not in sys.argv      # une touche saute les pauses (désactivable : --sans-saut)
VITESSE = next((n for n, f in (("lecture", "--lecture"), ("normale", "--normale"), ("rapide", "--rapide"),
                               ("instantanée", "--instantane")) if f in sys.argv), None)
if RAPIDE:
    os.environ["DAMEL_FAST"] = "1"

ANSI = {"or": "\033[33m", "vert": "\033[32m", "rouge": "\033[31m", "blanc": "\033[0m",
        "gris": "\033[90m", "cyan": "\033[36m", "violet": "\033[95m"}
RESET = "\033[0m"
BACK = object()          # « revenir en arrière »

# ── Session copiable : tout ce qui s'affiche (et ce que tu tapes) est gardé en mémoire ──────────
import random
import re as _re
_SESSION = []


class _Tee:
    def __init__(self, sortie):
        self._sortie = sortie

    def write(self, texte):
        _SESSION.append(texte)
        return self._sortie.write(texte)

    def flush(self):
        self._sortie.flush()

    def __getattr__(self, nom):
        return getattr(self._sortie, nom)


_ANSI_RE = _re.compile("\x1b\\[[0-9;]*m")


def _noter_saisie(prompt, reponse):
    _SESSION.append(_ANSI_RE.sub("", str(prompt)) + str(reponse) + "\n")


def copier_session():
    """Copie toute la session du banc dans le presse-papiers (sinon : fichier session_banc.txt)."""
    texte = _ANSI_RE.sub("", "".join(_SESSION)).replace("\r", "")
    ok = False
    try:
        import subprocess
        subprocess.run(["clip"], input=texte.encode("utf-16"), check=True)
        ok = True
    except Exception:
        try:
            import tkinter
            r = tkinter.Tk()
            r.withdraw()
            r.clipboard_clear()
            r.clipboard_append(texte)
            r.update()
            r.destroy()
            ok = True
        except Exception:
            pass
    if ok:
        print(f"\n  ✔ Session copiée dans le presse-papiers ({len(texte)} caractères). Colle-la avec Ctrl+V.")
    else:
        chemin = os.path.join(DOSSIER_SORTIE, "session_banc.txt")
        with open(chemin, "w", encoding="utf-8") as f:
            f.write(texte)
        print(f"\n  Presse-papiers indisponible : session enregistrée dans {chemin}")


INTERFACE_GUI = None      # la vraie fenêtre de DAMEL quand le banc tourne en mode fenêtre (BANC.exe ou --fenetre)


def _touche_pressee():
    """True si le joueur a appuyé sur une touche (Windows : n'importe laquelle ; ailleurs : Entrée)."""
    if INTERFACE_GUI is not None or not SAUT:
        return False
    try:
        import msvcrt
        if msvcrt.kbhit():
            while msvcrt.kbhit():
                msvcrt.getwch()
            return True
        return False
    except ImportError:
        pass
    try:
        if sys.stdin.isatty():
            import select
            if select.select([sys.stdin], [], [], 0)[0]:
                sys.stdin.readline()
                return True
    except Exception:
        pass
    return False


class InterfaceConsole:
    """Ce que le jeu demande à la fenêtre Tk, ici dans le terminal (flush, machine à écrire,
    et une touche quelconque saute les pauses, comme dans la vraie fenêtre)."""
    root = None

    _t_ecrit = 0.0

    @property
    def _skip(self):                 # lu par ui._attendre à chaque pas de pause
        if time.time() - self._t_ecrit < 0.15:       # chaque ligne reste au moins un instant à l'écran
            return False
        return _touche_pressee()

    @_skip.setter
    def _skip(self, valeur):
        pass

    def ecrire(self, texte, couleur=None, tag=None, **k):
        self._t_ecrit = time.time()
        import ui
        texte = ui.symboles_surs(texte)              # cmd classique : symboles que sa police sait afficher
        from utils import masquer_nom
        texte = masquer_nom(texte)                   # comme la vraie fenêtre : le nom reste secret jusqu'à l'acte 3
        if "\x1e" in texte or "\x1f" in texte:      # ligne multicolore
            morceaux = [m.split("\x1f", 1) if "\x1f" in m else [tag or "blanc", m] for m in texte.split("\x1e")]
            print("".join(ANSI.get(t, "") + s + RESET for t, s in morceaux), flush=True)
        else:
            print(ANSI.get(tag, "") + texte + RESET, flush=True)

    def ecrire_lent(self, texte, tag=None, duree=None, delai=None, **k):
        import ui
        from utils import masquer_nom
        texte = masquer_nom(ui.symboles_surs(texte))
        if RAPIDE or not texte:
            return self.ecrire(texte, tag=tag)
        pas = (duree / len(texte)) if duree else (delai or 0.02)
        sys.stdout.write(ANSI.get(tag, ""))
        for i, c in enumerate(texte):
            if _touche_pressee():                      # touche = tout afficher d'un coup
                sys.stdout.write(texte[i:])
                break
            sys.stdout.write(c)
            sys.stdout.flush()
            time.sleep(min(pas, 0.05))
        sys.stdout.write(RESET + "\n")
        sys.stdout.flush()

    def obtenir_commande(self, prompt="> ", purger=True):
        try:
            _touche_pressee()                          # vide les touches tapées pendant l'animation
        except Exception:
            pass
        while True:
            try:
                r = input(ANSI["cyan"] + prompt + RESET)
            except (EOFError, KeyboardInterrupt):
                raise EOFError
            _noter_saisie(prompt, r)
            if r.strip().lower() in ("copier", "copy"):
                copier_session()
                continue
            return r

    def __getattr__(self, nom):                    # barres, carte… : rien à faire ici
        if nom.startswith("__"):
            raise AttributeError(nom)
        return lambda *a, **k: None


def _proteger_sauvegarde():
    """Le banc n'écrit JAMAIS sauvegarde.json, ni les fins vues (fins.json)."""
    import sauvegarde, jeu
    vide = lambda *a, **k: print("  (banc de test : sauvegarde désactivée)")
    sauvegarde.sauvegarder = vide
    jeu.sauvegarder = vide
    jeu._enregistrer_fin = lambda cle: {cle}


def dans_le_fil_du_jeu(fonction, *args):
    """Le jeu tourne dans un fil secondaire (comme avec la fenêtre) : sans ça, ui ignore ses pauses."""
    import threading
    res = {}
    def cible():
        try:
            res["v"] = fonction(*args)
        except EOFError:
            res["eof"] = True
        except Exception:
            print("\033[31m" + traceback.format_exc() + RESET, flush=True)
    t = threading.Thread(target=cible)
    t.start()
    t.join()
    return res.get("v")


# ── saisies (0 = retour) ─────────────────────────────────────────────────────
def lire(prompt, defaut=None):
    while True:
        try:
            r = input(f"\033[36m{prompt}\033[0m ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            raise SystemExit
        _noter_saisie(prompt + " ", r)
        if r.lower() in ("copier", "copy"):
            copier_session()
            continue
        return r if r else defaut


def choisir(titre, options, defaut=0, colonnes=1):
    """options : [(valeur, libellé)]. Retourne la valeur, ou BACK si on tape 0."""
    print(f"\n── {titre} ──   (0 = retour)")
    lignes = [f"  {i + 1:>2}. {lib}" for i, (_, lib) in enumerate(options)]
    if colonnes > 1:
        l = max(len(x) for x in lignes) + 2
        for i in range(0, len(lignes), colonnes):
            print("".join(x.ljust(l) for x in lignes[i:i + colonnes]))
    else:
        print("\n".join(lignes))
    while True:
        r = lire(f"Choix [Entrée = {defaut + 1}] :", str(defaut + 1))
        if r in ("0", "b", "B"):
            return BACK
        if r.isdigit() and 1 <= int(r) <= len(options):
            return options[int(r) - 1][0]
        print("  Numéro invalide.")


def assistant(etapes, sc):
    """Enchaîne les étapes ; 0 revient à l'étape précédente. False si on quitte au tout début."""
    i = 0
    while i < len(etapes):
        if etapes[i](sc) is BACK:
            if i == 0:
                return False
            i -= 1
        else:
            i += 1
    return True


CLASSES = ["Ceddo", "Griot", "Marabout", "Borom Xam-Xam", "Gaïndé", "Tëgg"]
PUISSANCES = [  # clé, libellé, ratio PV / baseline, FOR, potions
    ("minable", "Minable (≈ 1/3 des PV, FOR 6, 0 potion)", 0.35, 6, 0),
    ("faible", "Plus faible que l'ennemi", 0.7, 8, 0),
    ("egal", "Au niveau de l'ennemi", 1.0, 10, 1),
    ("fort", "Plus fort que l'ennemi", 1.8, 14, 2),
    ("ecrasant", "Totalement plus fort", 4.0, 22, 3),
]


def donnees(nom):
    with open(os.path.join(RACINE, "data", nom), encoding="utf-8") as f:
        return json.load(f)


def etape_classe(sc):
    r = choisir("Classe (pour tester ses techniques)", [(c, c) for c in CLASSES], CLASSES.index(sc.get("classe", "Ceddo")), 3)
    if r is not BACK:
        sc["classe"] = r
    return r


def etape_jour_nuit(sc):
    r = choisir("Moment", [("jour", "Jour (midi)"), ("nuit", "Nuit (hors de la ville : ennemis +1 dégât)")],
                0 if sc.get("moment", "jour") == "jour" else 1)
    if r is not BACK:
        sc["moment"] = r
    return r


def nouvel_etat(sc, zone=None, extra=None):
    """État de jeu neuf. sc : classe, moment, puissance/ennemi, objets… (race/genre fixes, sauf demande)."""
    import ui, io, contextlib
    from personnage import Personnage
    from jeu import initialiser_jeu
    ui.set_interface(INTERFACE_GUI or InterfaceConsole())
    p = Personnage("Testeur", sc.get("genre", "Homme"), sc.get("race", "Wolof"), sc.get("classe", "Ceddo"), "Guerrier")
    p.or_pieces = 20
    p.compte_actif = True
    with contextlib.redirect_stdout(io.StringIO()):
        ctx = initialiser_jeu(p)
    monde, inv, j, gq, gpnj = ctx
    if "acte" in (extra or {}):
        p.acte = int(extra["acte"])                 # départ libre : acte 1, comme une vraie partie
    else:
        p.acte = max(getattr(p, "acte", 1), 3)      # banc : acte 3 → le nom de Sokhna est connu (plus de « celle qu'on ne nomme pas »)
    import utils
    utils.synchroniser_nom_sokhna(p)
    z = zone or ("foret_thies" if sc.get("moment") else "palais_royal")
    if z in monde.zones:
        p.zone_actuelle = z
        monde.zones[z]["visite"] = True
    if sc.get("moment") == "nuit":
        p.minutes = 23 * 60                       # jour 1, 23h
    else:
        p.minutes = 12 * 60
    for k in ("fatigue", "faim", "soif"):
        if k in (extra or {}):
            setattr(p, k, float(extra[k]))
    try:
        import temps
        temps.maj_presences(p, gpnj)
    except Exception:
        pass
    return p, ctx


# ── 1. COMBAT ────────────────────────────────────────────────────────────────
def regler_perso_pour(p, inv, monstre, puissance):
    cle, _, ratio, force, potions = next(x for x in PUISSANCES if x[0] == puissance)
    base = max(14, round(monstre["pv"] * 1.5))
    p.pv_max = p.pv = max(5, round(base * ratio))
    if monstre.get("type") == "sokhna":                  # 60–80 PV : le combat doit se jouer à la limite, pas à 225 PV
        p.pv_max = p.pv = max(5, round(80 * ratio))
    p.stats["FOR"] = force
    for _ in range(potions):
        inv.ajouter("potion_soin")
    # arme adaptée au niveau ET capable d'atteindre l'ennemi (esprits : glaive sacré ; Sokhna : lame)
    type_m = monstre.get("type", "humain")
    if type_m == "sokhna":
        arme = "lame_ibou"
    elif type_m in ("rab", "esprit"):
        arme = "glaive_rab"
    else:
        arme = {"minable": "serpe_guerisseur", "faible": "sabre_garde"}.get(puissance, "lance_ceddo")
    inv.ajouter(arme)
    inv.equiper(arme)
    return inv.catalogue[arme]["nom"]


def menu_combat_test(mem):
    mons = donnees("monstres.json")
    sc = mem.setdefault("combat", {"puissance": "egal", "moment": "jour", "classe": "Ceddo"})

    def e_allie(s):
        a = choisir("CONTRE SOKHNA DIAW : avec qui ?", [
            ("seul", "Seul (fins 5 et 6 : personne à tes côtés)"),
            ("demba", "Avec Demba Watt à tes côtés (fin 1 : Jàpp, Du la laal, Feyu, Bokk)")],
            1 if s.get("allie") == "demba" else 0)
        if a is not BACK:
            s["allie"] = a
        return a

    def e_ennemi(s):
        while True:
            r = choisir("ENNEMI", [(k, f"{v['nom']:<28} {v['type']:<8} {v['pv']:>3} PV") for k, v in mons.items()],
                        list(mons).index(s["cle"]) if s.get("cle") in mons else 0)
            if r is BACK:
                return r
            s["cle"] = r
            if r == "sokhna_diaw_boss":
                if e_allie(s) is BACK:
                    continue                      # retour à la liste des ennemis
            else:
                s["allie"] = "seul"
            return r

    def e_puiss(s):
        r = choisir("Puissance de ton personnage face à cet ennemi", [(x[0], x[1]) for x in PUISSANCES],
                    [x[0] for x in PUISSANCES].index(s["puissance"]))
        if r is not BACK:
            s["puissance"] = r
        return r

    etapes = [e_ennemi, etape_classe, e_puiss, etape_jour_nuit]
    if not assistant(etapes, sc):
        return
    while True:
        m = mons[sc["cle"]]
        print(f"\n▶ {m['nom']} | {sc['classe']} | {sc['puissance']} | {sc['moment']}"
              + ((" | " + ("avec Demba" if sc.get("allie") == "demba" else "seul")) if sc["cle"] == "sokhna_diaw_boss" else ""))
        r = lire("[Entrée] lancer · [e] ennemi · [k] classe · [p] puissance · [j] jour/nuit"
                 + (" · [a] seul / avec Demba" if sc["cle"] == "sokhna_diaw_boss" else "") + " · [0] menu :", "")
        if r == "0":
            return
        fn = {"e": e_ennemi, "k": etape_classe, "p": e_puiss, "j": etape_jour_nuit,
              "a": (e_allie if sc["cle"] == "sokhna_diaw_boss" else None)}.get(r.lower())
        if fn:
            fn(sc)
            continue
        p, ctx = nouvel_etat(sc)
        arme = regler_perso_pour(p, ctx[1], m, sc["puissance"])
        print(f"   Arme équipée : {arme}")
        print(f"   Ton perso : {p.pv}/{p.pv_max} PV, FOR {p.stats['FOR']}, {sum(1 for o in ctx[1].objets if 'potion' in o['nom'].lower())} potion(s)")
        pv0 = p.pv
        res = dans_le_fil_du_jeu(_lancer_combat, p, ctx, sc["cle"], ["demba"] if sc.get("allie") == "demba" else None)
        print(f"\n■ RÉSULTAT : {res} | PV {p.pv}/{p.pv_max} (début {pv0}) | or {p.or_pieces}")


# ── 1 bis. CAMPAGNE : plusieurs ennemis à la suite ─────────────────────────────────────────────
HISTOIRE = ["chien_errant", "singe_agressif", "serpent_venimeux", "hyene", "bandit", "sbire_guilde", "soldat_ronde",
            "garde_palais", "aigle_falaise", "cultiste", "homme_main_guilde", "lion_foret", "rab_mauvais",
            "duel_demba", "gardien_coffre", "rab_fleuve", "loup_garou", "executeur_guilde", "sokhna_diaw_boss"]
BOSS_SPECIAUX = ["duel_demba", "gardien_coffre", "rab_fleuve", "loup_garou", "executeur_guilde", "sokhna_diaw_boss"]
# où on les rencontre dans l'histoire (pour l'affichage de la campagne)
ACTE_ENNEMI = {"duel_demba": "acte 1 · Quartier des Nobles (duel du Ngor)",
               "gardien_coffre": "acte 2 · Thiès (gris-gris de Maodo Ka)",
               "rab_fleuve": "acte 2 · fleuve (gris-gris, Mbayang)",
               "loup_garou": "rencontre de nuit, hors de la ville",
               "executeur_guilde": "acte 3 · Falaises de Dakar (Malal)",
               "sokhna_diaw_boss": "acte 3 · sanctuaire de Sokhna"}


def menu_campagne_test(mem):
    """Enchaîne les combats choisis : quand l'un se termine (victoire, défaite, fuite), le suivant démarre."""
    mons = donnees("monstres.json")
    jouables = [k for k, v in mons.items() if not v.get("compagnon")]       # sans Rab bu Ñuul ni le loup appelé
    sc = mem.setdefault("campagne", {"puissance": "egal", "moment": "jour", "classe": "Ceddo",
                                     "selection": "tous", "ordre": "histoire", "allie": "seul", "pause": "auto"})

    def e_selection(s):
        r = choisir("QUELS ENNEMIS ?", [
            ("tous", f"Tous ({len(jouables)} ennemis)"),
            ("boss", "Les boss à techniques spéciales (Demba, Maodo Ka, Mbayang, Loup-Garou, Malal, Sokhna)"),
            ("type", "Un type : humains, rabs, animaux, esprit…"),
            ("main", "Je les choisis un par un (numéros séparés par des virgules)"),
            ("histoire", "Le parcours de l'histoire : des bêtes aux boss, jusqu'à Sokhna")], 0)
        if r is BACK:
            return r
        if r == "type":
            types = sorted({mons[k]["type"] for k in jouables})
            t = choisir("QUEL TYPE ?", [(t, f"{t} ({sum(1 for k in jouables if mons[k]['type'] == t)})") for t in types])
            if t is BACK:
                return t
            s["type"] = t
        if r == "main":
            print("\n── ENNEMIS ──")
            for i, k in enumerate(jouables, 1):
                print(f"  {i:>2}. {mons[k]['nom']:<28} {mons[k]['type']:<8} {mons[k]['pv']:>3} PV")
            saisie = lire("Numéros (ex : 6,9,14) :", "")
            idx = [int(x) for x in saisie.replace(" ", "").split(",") if x.isdigit() and 1 <= int(x) <= len(jouables)]
            if not idx:
                return BACK
            s["liste"] = [jouables[i - 1] for i in idx]
        s["selection"] = r
        return r

    def e_ordre(s):
        r = choisir("DANS QUEL ORDRE ?", [
            ("histoire", "Progression de l'histoire (du plus banal au boss final)"),
            ("pv_asc", "PV croissants (les plus fragiles d'abord)"),
            ("pv_desc", "PV décroissants (les plus coriaces d'abord)"),
            ("type", "Regroupés par type (humains, rabs, animaux…)"),
            ("alea", "Aléatoire"),
            ("liste", "Ordre de la liste (ou de ta saisie)")], 0)
        if r is not BACK:
            s["ordre"] = r
        return r

    def e_puiss(s):
        r = choisir("Puissance de ton personnage face à CHAQUE ennemi (personnage neuf à chaque combat)",
                    [(x[0], x[1]) for x in PUISSANCES], [x[0] for x in PUISSANCES].index(s["puissance"]))
        if r is not BACK:
            s["puissance"] = r
        return r

    def e_rythme(s):
        r = choisir("ENTRE DEUX COMBATS", [("auto", "Enchaîner tout de suite"),
                                            ("pause", "Attendre Entrée (et pouvoir arrêter avec q)")], 0)
        if r is not BACK:
            s["pause"] = r
        return r

    def e_allie(s):
        a = choisir("CONTRE SOKHNA DIAW : avec qui ?", [("seul", "Seul"), ("demba", "Avec Demba Watt")], 0)
        if a is not BACK:
            s["allie"] = a
        return a

    def construire(s):
        sel = s["selection"]
        if sel == "tous":
            liste = list(jouables)
        elif sel == "boss":
            liste = list(BOSS_SPECIAUX)
        elif sel == "type":
            liste = [k for k in jouables if mons[k]["type"] == s["type"]]
        elif sel == "histoire":
            liste = list(HISTOIRE)
        else:
            liste = list(s.get("liste", []))
        o = s["ordre"]
        if o == "histoire":
            liste.sort(key=lambda k: (HISTOIRE.index(k) if k in HISTOIRE else 99, mons[k]["pv"]))
        elif o == "pv_asc":
            liste.sort(key=lambda k: mons[k]["pv"])
        elif o == "pv_desc":
            liste.sort(key=lambda k: -mons[k]["pv"])
        elif o == "type":
            liste.sort(key=lambda k: (mons[k]["type"], mons[k]["pv"]))
        elif o == "alea":
            random.shuffle(liste)
        return liste

    if not assistant([e_selection, e_ordre, etape_classe, e_puiss, etape_jour_nuit, e_rythme], sc):
        return
    while True:
        liste = construire(sc)
        if "sokhna_diaw_boss" in liste and not sc.get("allie_demande"):
            if e_allie(sc) is not BACK:
                sc["allie_demande"] = True
        print(f"\n▶ CAMPAGNE : {len(liste)} combats | {sc['classe']} | {sc['puissance']} | {sc['moment']}"
              + (f" | Sokhna {'avec Demba' if sc['allie'] == 'demba' else 'seul'}" if "sokhna_diaw_boss" in liste else ""))
        for i, k in enumerate(liste, 1):
            print(f"   {i:>2}. {mons[k]['nom']:<28} {mons[k]['type']:<8} {mons[k]['pv']:>3} PV"
                  + (f"   ← {ACTE_ENNEMI[k]}" if k in ACTE_ENNEMI else ""))
        r = lire("[Entrée] lancer · [s] sélection · [o] ordre · [k] classe · [p] puissance · [j] jour/nuit · [r] rythme · [0] menu :", "")
        if r == "0":
            return
        fn = {"s": e_selection, "o": e_ordre, "k": etape_classe, "p": e_puiss, "j": etape_jour_nuit, "r": e_rythme}.get(r.lower())
        if fn:
            fn(sc)
            continue
        if not liste:
            print("  Aucun ennemi dans la campagne.")
            continue
        bilan = []
        for n, cle in enumerate(liste, 1):
            m = mons[cle]
            print(f"\n{'═' * 60}\n  COMBAT {n}/{len(liste)} : {m['nom']}\n{'═' * 60}")
            c = dict(sc, cle=cle)
            p, ctx = nouvel_etat(c)
            arme = regler_perso_pour(p, ctx[1], m, sc["puissance"])
            print(f"   Arme équipée : {arme} | Ton perso : {p.pv}/{p.pv_max} PV, FOR {p.stats['FOR']}")
            pv0 = p.pv
            allies = ["demba"] if (cle == "sokhna_diaw_boss" and sc.get("allie") == "demba") else None
            res = dans_le_fil_du_jeu(_lancer_combat, p, ctx, cle, allies)
            print(f"\n■ RÉSULTAT : {res} | PV {p.pv}/{p.pv_max} (début {pv0})")
            bilan.append((m["nom"], str(res), p.pv, pv0))
            if n < len(liste) and sc["pause"] == "pause":
                if lire("[Entrée] combat suivant · [q] arrêter la campagne :", "").lower() == "q":
                    break
        print(f"\n{'═' * 60}\n  BILAN DE LA CAMPAGNE\n{'═' * 60}")
        for i, (nom, res, pv, pv0) in enumerate(bilan, 1):
            print(f"  {i:>2}. {nom:<28} {res:<14} PV {pv}/{pv0}")
        vict = sum(1 for b in bilan if b[1] == "victoire")
        print(f"  → {vict} victoire(s) sur {len(bilan)} combat(s).  (Tape « copier » pour copier toute la session.)")


def _lancer_combat(p, ctx, cle, allies=None):
    from combat import combat
    return combat(p, cle, ctx[1], cle == "sokhna_diaw_boss", allies=allies)


# ── 2. DIALOGUE ──────────────────────────────────────────────────────────────
RELATIONS = ["Méfiant", "Neutre", "Confiant", "Allié", "Quête"]
FLAGS = {"ingredients_achetes": "_ingredients_achetes", "escorte_au_fleuve": "_escorte_active"}


def conditions_du_pnj(pnj):
    trouvees = {}
    def balayer(bloc):
        for o in bloc.get("options", []) + list(bloc.get("options_exclusives", {}).values()):
            for c in (o.get("condition") or "").split("&"):
                if c:
                    trouvees.setdefault(c, set()).add(o["texte"][:40])
        for a in bloc.get("textes_alt", []):
            for c in (a.get("condition") or "").split("&"):
                if c:
                    trouvees.setdefault(c, set()).add("(accueil) " + a["texte"][:30])
    for bloc in pnj.dialogues.values():
        balayer(bloc)
    return trouvees


def appliquer_condition(cond, valeur, p, ctx, pnj):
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
        elif inv.possede(arg):
            inv.retirer(arg)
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
        if valeur and ordre.index(pnj.relation) < ordre.index(arg):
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
    elif cond == "sans_flag:tissu_achete":
        p._tissu_samba_achete = not valeur
    elif cond in FLAGS:
        setattr(p, FLAGS[cond], bool(valeur))
    elif cond == "histoire_a_ecouter":
        p._tissu_samba_achete = bool(valeur)
        p._tissu_demande = not valeur
    elif cond == "prison_visitee":
        monde.zones["prison_royale"]["visite"] = bool(valeur)


def etat_condition(cond, p, ctx, pnj):
    return bool(pnj._evaluer_condition({"condition": cond}, p, ctx[3], ctx[0], ctx[1]))


def menu_dialogue_test(mem):
    from pnj import GestionnairePNJ
    liste = GestionnairePNJ().pnj
    sc = mem.setdefault("dialogue", {"moment": "jour", "classe": "Ceddo", "relation": None, "conds": {}})

    def e_pnj(s):
        r = choisir("PNJ", [(k, f"{v.nom:<26} {v.zone}") for k, v in liste.items()],
                    list(liste).index(s["cle"]) if s.get("cle") in liste else 0)
        if r is not BACK:
            s["cle"] = r
            s["relation"] = None
            s["conds"] = {}
        return r

    if not assistant([e_pnj, etape_classe], sc):
        return

    def preparer():
        pnj0 = liste[sc["cle"]]
        p, ctx = nouvel_etat(sc, zone=pnj0.zone)
        pnj = ctx[4].pnj[sc["cle"]]
        niv = [n for n in RELATIONS if n in pnj0.dialogues]
        if sc["relation"] not in niv:
            sc["relation"] = pnj.relation if pnj.relation in niv else niv[0]
        pnj.relation = sc["relation"]
        for c, v in sc["conds"].items():
            appliquer_condition(c, v, p, ctx, pnj)
        return pnj0, p, ctx, pnj, niv

    while True:
        pnj0, p, ctx, pnj, niv = preparer()
        print(f"\n▶ {pnj0.nom} | {sc['classe']} | {sc['moment']} | relation {sc['relation']}"
              f"{'  | conditions forcées : ' + str(len(sc['conds'])) if sc['conds'] else ''}")
        r = lire("[Entrée] parler · [c] relation & conditions · [k] classe · [j] jour/nuit · [n] autre PNJ · [0] menu :", "")
        if r == "0":
            return
        if r.lower() == "k":
            etape_classe(sc)
        elif r.lower() == "j":
            etape_jour_nuit(sc)
        elif r.lower() == "n":
            assistant([e_pnj, etape_classe], sc)
        elif r.lower() == "c":
            sous_menu_conditions(sc, pnj0, p, ctx, pnj, niv)
        elif r == "":
            print("\n" + "─" * 60)
            dans_le_fil_du_jeu(lambda: pnj.parler(p, ctx[1], ctx[2], ctx[3], ctx[0]))
            print("─" * 60)
            print(f"■ Relation : {pnj.relation} | or {p.or_pieces} | faction {p.faction} | quêtes : "
                  f"{', '.join(k + ('✔' if v['statut'] == 'terminée' else '') for k, v in ctx[3].quetes_actives.items())}")


def sous_menu_conditions(sc, pnj0, p, ctx, pnj, niv):
    while True:
        conds = conditions_du_pnj(pnj0)
        cles = sorted(conds)
        print(f"\n── Relation & conditions de {pnj0.nom} ──   (0 = retour)")
        print(f"   r. Relation : {sc['relation']}   (blocs : {', '.join(niv)})")
        if pnj0.restriction_classe:
            print(f"      (hostile aux classes : {', '.join(pnj0.restriction_classe)})")
        for i, c in enumerate(cles, 1):
            voulu = sc["conds"].get(c)
            marque = {True: "forcée VRAIE", False: "forcée FAUSSE", None: "défaut"}[voulu]
            actuel = "✔" if etat_condition(c, p, ctx, pnj) else "✘"
            print(f"  {i:>2}. [{actuel}] {c:<40} {marque:<13} → {' | '.join(sorted(conds[c]))[:50]}")
        print("   a. tout remettre par défaut")
        r = lire("Numéro à basculer (vrai → faux → défaut) :", "0").lower()
        if r == "0":
            return
        if r == "a":
            sc["conds"] = {}
        elif r == "r":
            v = choisir("Relation", [(n, n) for n in niv])
            if v is not BACK:
                sc["relation"] = v
                pnj.relation = v
        elif r.isdigit() and 1 <= int(r) <= len(cles):
            c = cles[int(r) - 1]
            cour = sc["conds"].get(c)
            nouv = True if cour is None else (False if cour else None)
            if nouv is None:
                sc["conds"].pop(c, None)
            else:
                sc["conds"][c] = nouv
                appliquer_condition(c, nouv, p, ctx, pnj)
        # on reconstruit un état neuf avec les conditions forcées
        p2, ctx2 = nouvel_etat(sc, zone=pnj0.zone)
        pnj2 = ctx2[4].pnj[sc["cle"]]
        pnj2.relation = sc["relation"]
        for c, v in sc["conds"].items():
            appliquer_condition(c, v, p2, ctx2, pnj2)
        p, ctx, pnj = p2, ctx2, pnj2


# ── 3. FINS ──────────────────────────────────────────────────────────────────
FINS_TEST = [
    ("ceddos", "Fin 1 · Ceddos (avec la Lame, Demba à tes côtés)", dict(faction="ceddos", lame=True, refus=False, ibou=False)),
    ("ceddos_sans", "Fin 1 · Ceddos SANS la Lame (doit être refusée)", dict(faction="ceddos", lame=False, refus=False, ibou=False)),
    ("marabouts", "Fin 2 · Marabouts (prière)", dict(faction="marabouts", lame=False, refus=False, ibou=False)),
    ("sans_nom", "Fin 3 · Sans-nom (réconciliation, lettre remise à la porte)", dict(faction="sans_nom", lame=False, refus=False, ibou=False)),
    ("pacte", "Fin 4 · Pacte (trois refus, Ibou libéré)", dict(faction=None, lame=False, refus=True, ibou=True)),
    ("seul", "Fin 5 · Damel seul (voie libre + Lame, tu gardes la lettre)", dict(faction=None, lame=True, refus=True, ibou=False)),
    ("mains_vides", "Fin 6 · Mains vides (Lame, la lettre est chez Ndéye)", dict(faction=None, lame=True, refus=True, ibou=True, lettre="ndeye")),
    ("mariage", "Fin 7 · Le Damel et la Linguère (HOMME : Sans-nom, Ndéye Alliée, sauvetage fait)", dict(faction="sans_nom", lame=False, refus=False, ibou=False, mariage=True, genre="Homme")),
    ("garde", "Fin 7 · La Garde de la Linguère (FEMME : Sans-nom, Ndéye Alliée, sauvetage fait)", dict(faction="sans_nom", lame=False, refus=False, ibou=False, mariage=True, genre="Femme")),
    ("sceller_refus", "Sceau refusé · Sokhna attaque (sans la Lame)", dict(faction=None, lame=False, refus=True, ibou=False)),
]


def musique_sanctuaire():
    try:
        import music
        music.jouer_musique("sanctuaire", volume=0.5, boucle=True, fondu=800, force=True)
    except Exception:
        pass


def menu_fin_test(mem):
    sc = mem.setdefault("fin", {"classe": "Ceddo", "moment": "jour"})
    def e_fin(s):
        r = choisir("Quelle fin tester ?", [(k, lib) for k, lib, _ in FINS_TEST])
        if r is not BACK:
            s["fin"] = r
        return r
    if not assistant([e_fin, etape_classe], sc):
        return
    while True:
        cfg = next(c for k, _, c in FINS_TEST if k == sc["fin"])
        r = lire("[Entrée] lancer · [f] autre fin · [k] classe · [0] menu :", "")
        if r == "0":
            return
        if r.lower() == "f":
            e_fin(sc)
            continue
        if r.lower() == "k":
            etape_classe(sc)
            continue
        p, ctx = nouvel_etat(sc, zone="sanctuaire_sokhna")
        musique_sanctuaire()                     # comme en jeu : la musique du sanctuaire dès l'arrivée
        monde, inv, j, gq, gpnj = ctx
        if cfg.get("genre"):
            p.genre = cfg["genre"]
        p.acte = 3
        p.faction = cfg["faction"]
        tous = {"ceddos", "marabouts", "sans_nom"}
        p.factions_refusees = tous if cfg["refus"] else (tous - {cfg["faction"]} if cfg["faction"] else set())
        for c in ("gris_gris_1", "gris_gris_2", "gris_gris_3", "lettre_scellee"):
            if c == "lettre_scellee" and cfg.get("lettre") == "ndeye":
                continue
            inv.ajouter(c)
        if cfg.get("lettre") == "ndeye" or cfg.get("mariage"):
            p.histoire = {"lettre_remise": True}
        if cfg.get("mariage"):
            gpnj.pnj["ndeye_fatou"].relation = "Allié"
            p.histoire.update({"s1": True, "s2": True, "s3": True, "sauvetage": True})
        if cfg["lame"]:
            inv.ajouter("lame_ibou")
            inv.equiper("lame_ibou")
        if cfg["ibou"]:
            gpnj.pnj["prisonnier_ibou"].relation = "Confiant"
            gq.activer_quete("liberer_ibou", silencieux=True)
            gq.quetes_actives["liberer_ibou"]["statut"] = "terminée"
        for q in ("acte3_samba", "acte3_marabout", "acte3_reconciliation", "acte3_ceddo"):
            gq.activer_quete(q, silencieux=True)
        p.pv_max = p.pv = 200
        p.stats["FOR"] = 20
        from jeu import scene_finale
        dans_le_fil_du_jeu(lambda: scene_finale(p, *ctx))
        print(f"\n■ Fin atteinte : {getattr(p, '_fin', None)}")


# ── 4. DÉPART LIBRE ──────────────────────────────────────────────────────────
ETATS_BESOINS = [
    ("frais", "Frais (0 / 0 / 0)", dict(fatigue=0, faim=0, soif=0)),
    ("gene", "Gêné (55 / 55 / 55)", dict(fatigue=55, faim=55, soif=55)),
    ("critique", "Critique (80 / 80 / 80)", dict(fatigue=80, faim=80, soif=80)),
    ("limite", "À la limite de l'effondrement (97 / 60 / 60)", dict(fatigue=97, faim=60, soif=60)),
]


def menu_depart_libre(mem):
    from monde import Monde
    zones = list(Monde().zones)
    sc = mem.setdefault("libre", {"classe": "Ceddo", "moment": "jour", "zone": "palais_royal", "besoins": "frais"})
    def e_zone(s):
        from journal import nom_zone_affichable
        r = choisir("Zone de départ", [(z, nom_zone_affichable(z)) for z in zones], zones.index(s["zone"]), 3)
        if r is not BACK:
            s["zone"] = r
        return r
    def e_besoins(s):
        r = choisir("Besoins au départ", [(k, l) for k, l, _ in ETATS_BESOINS])
        if r is not BACK:
            s["besoins"] = r
        return r
    if not assistant([etape_classe, e_zone, etape_jour_nuit, e_besoins], sc):
        return
    extra = next(d for k, _, d in ETATS_BESOINS if k == sc["besoins"])
    p, ctx = nouvel_etat(sc, zone=sc["zone"], extra=dict(extra, acte=1))
    from jeu import boucle_jeu
    print("\n(Tape QUITTER pour revenir au menu ; réponds N à « sauvegarder ».)")
    dans_le_fil_du_jeu(lambda: boucle_jeu(p, *ctx))


def _regler_vitesse():
    """Impose la vitesse du banc (sans toucher à reglages.json du jeu)."""
    import ui
    ui._sauver_reglages = lambda: None           # le banc ne modifie jamais tes réglages
    niveaux = dict(ui._NIVEAUX_VITESSE)
    if VITESSE in niveaux:
        ui.VITESSE_TEXTE = niveaux[VITESSE]


def main():
    global SAUT
    mem = {}
    if not isinstance(sys.stdout, _Tee):
        sys.stdout = _Tee(sys.stdout)
    _etape("démarrage Python")
    _proteger_sauvegarde()
    _etape("jeu chargé")
    try:                                  # sons et musique prêts avant le premier combat
        import music
        music.prechauffer(["debut_animal_3", "debut_humain_epee", "attaque", "degats", "capacite", "equip"],
                          ["combat", "boss", "gardien", "rab_fleuve", "executeur", "demba", "loup_garou"])
        music.prechauffer(["loup_hurlement", "cri_demba", "cri_rage_sokhna", "alerte"], [])
        _etape("audio prêt")
    except Exception:
        pass
    _regler_vitesse()
    _etape("prêt")
    print("\n════════ BANC DE TEST DAMEL ════════" + ("  (sans aucune pause)" if RAPIDE else "  (vitesse " + (VITESSE or __import__("ui").nom_vitesse()) + (")" if VITESSE else " : celle de ton jeu)")))
    while True:
        import ui
        choix = choisir("MENU PRINCIPAL", [
            ("combat", "Combats (un ennemi)"), ("campagne", "Campagne : plusieurs ennemis à la suite"),
            ("dialogue", "Dialogues"),
            ("histoire", "Histoire : suivre une fin de A à Z (discussions, objectifs, combats)"),
            ("fin", "Les fins du sanctuaire"), ("libre", "Départ libre dans le vrai jeu"),
            ("vitesse", f"Vitesse du texte : {ui.nom_vitesse()}  (changer)"),
            ("saut", f"Une touche saute les pauses : {'OUI' if SAUT else 'NON'}  (changer)"),
            ("copier", "Copier toute ma session (presse-papiers)  —  tape aussi « copier » à n'importe quelle invite"),
            ("quitter", "Quitter")], 0)
        if choix in ("quitter", BACK):
            return
        if choix == "vitesse":
            niveaux = [n for n, _ in ui._NIVEAUX_VITESSE]
            ui.VITESSE_TEXTE = dict(ui._NIVEAUX_VITESSE)[niveaux[(niveaux.index(ui.nom_vitesse()) + 1) % len(niveaux)]]
            continue
        if choix == "saut":
            SAUT = not SAUT
            continue
        if choix == "copier":
            copier_session()
            continue
        if choix == "histoire":
            try:
                sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
                import banc_histoire
                banc_histoire.menu_histoire(mem, sys.modules[__name__])
            except SystemExit:
                return
            continue
        try:
            {"combat": menu_combat_test, "campagne": menu_campagne_test, "dialogue": menu_dialogue_test,
             "fin": menu_fin_test, "libre": menu_depart_libre}[choix](mem)
        except SystemExit:
            return


# ── Mode fenêtre : le banc dans l'interface de DAMEL.exe (print / input redirigés vers la fenêtre Tk) ──────────
_ANSI_TAG = {"33": "or", "32": "vert", "31": "rouge", "0": "blanc", "90": "dim", "36": "vert", "95": "violet"}
_PRINT_ORIG = print
_GUI_SORTIE = None


def _segments_ansi(ligne):
    segs, tag = [], "blanc"
    for m in _re.split("(\x1b\\[[0-9;]*m)", ligne):
        if m.startswith("\x1b["):
            tag = _ANSI_TAG.get(m[2:-1].split(";")[-1], tag)
        elif m:
            segs.append((tag, m))
    return segs


def _gui_print(*args, sep=" ", end="\n", file=None, flush=False):
    if file is not None or sys.stdout is not _GUI_SORTIE:          # redirect_stdout du banc : on laisse faire
        return _PRINT_ORIG(*args, sep=sep, end=end, file=file, flush=flush)
    texte = sep.join(str(a) for a in args) + end
    _SESSION.append(texte)
    for ligne in (texte[:-1] if texte.endswith("\n") else texte).split("\n"):
        segs = _segments_ansi(ligne)
        if len(segs) <= 1:
            INTERFACE_GUI.ecrire(segs[0][1] if segs else "", tag=segs[0][0] if segs else "blanc")
        else:
            INTERFACE_GUI.ecrire("\x1e".join(f"{t}\x1f{x}" for t, x in segs), tag="blanc")


def _gui_input(prompt=""):
    clair = _ANSI_RE.sub("", str(prompt))
    if clair.strip():
        INTERFACE_GUI.ecrire(clair, tag="vert")
    r = INTERFACE_GUI.obtenir_commande(clair)
    _SESSION.append(clair + r + "\n")
    return r


def lancer_fenetre():
    """Ouvre la fenêtre de DAMEL (celle de DAMEL.exe) et y fait tourner le banc."""
    global INTERFACE_GUI, _GUI_SORTIE
    import builtins, io, ui
    from interface import InterfaceJeu
    INTERFACE_GUI = InterfaceJeu()
    try:
        INTERFACE_GUI.root.title("DAMEL — BANC DE TEST")
    except Exception:
        pass
    ui.set_interface(INTERFACE_GUI)
    # une touche tapée dans la fenêtre saute les pauses et finit le texte (comme dans le jeu), sauf si l'option est sur NON
    INTERFACE_GUI.saisie.bind("<Key>", lambda e: INTERFACE_GUI._touche() if SAUT else None)
    _GUI_SORTIE = sys.stdout = _Tee(io.StringIO())
    builtins.print, builtins.input = _gui_print, _gui_input

    def corps():
        try:
            main()
        except SystemExit:
            pass
        except Exception:
            print(traceback.format_exc())
        print("\n  Banc terminé — ferme la fenêtre.")

    INTERFACE_GUI.lancer(corps)


if __name__ == "__main__":
    if EXE or "--fenetre" in sys.argv:       # BANC.exe : toujours dans l'interface de DAMEL ; sinon : python outils/banc_test.py --fenetre
        lancer_fenetre()
    else:
        main()
