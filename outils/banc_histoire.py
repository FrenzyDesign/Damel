"""Banc de test : suivre l'histoire d'une fin, de A à Z, sans les déplacements.

Chaque SCÈNE rejoue une vraie commande du jeu (parler, examiner, prendre, forger…) dans le vrai moteur,
avec des réponses programmées aux discussions : le texte affiché est donc exactement celui du jeu.
Une scène a des OBJECTIFS (conditions du jeu) : tant qu'ils ne sont pas remplis, on ne passe pas à la suivante.
Entre deux scènes : pause (Entrée). Les combats déclenchés se jouent à la main, comme d'habitude.

Ce module ne s'importe pas lui-même : banc_test lui passe son propre module (B) pour éviter un double chargement.
"""
import os
import sys

_JAUNE, _VERT, _ROUGE, _CYAN, _GRIS, _FIN = "\033[33m", "\033[32m", "\033[31m", "\033[36m", "\033[90m", "\033[0m"

FILE = []                       # réponses programmées hors choix de discussion (ex. « o » pour une confirmation O/N)
VOULUS = []                     # répliques voulues dans la discussion en cours, par ordre de priorité
COURANT = {"opts": None}        # options affichées par le moteur de dialogue (renseignées par obtenir_options)
AUTO = bool(os.environ.get("HISTOIRE_AUTO"))   # tests sans clavier : combats joués en « 1 »
MODE = {"manuel": True}         # manuel : TU choisis les répliques des discussions ; sinon le script les joue seul


def musique_sanctuaire():
    try:
        import music
        music.jouer_musique("sanctuaire", volume=0.5, boucle=True, fondu=800, force=True)
    except Exception:
        pass


def _sans_accent_min(t):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


ORDRE_REL = ["Inconnu", "Méfiant", "Neutre", "Confiant", "Allié"]


def _choisir_option(options, pnj=None):
    """Prend la première réplique voulue encore proposée ; sinon quitte la discussion (« Ma gui dem »).
    Une réplique voulue est un morceau de texte, ou ("relation", "Allié") : poser les questions
    d'information puis les suites jusqu'à ce que la relation du PNJ atteigne ce niveau."""
    for w in list(VOULUS):
        if isinstance(w, tuple):
            if pnj is not None and ORDRE_REL.index(pnj.relation) >= ORDRE_REL.index(w[1]):
                VOULUS.remove(w)
                continue
            for i, o in enumerate(options, 1):
                if o.get("effet") in ("info", "relation+", "objet") and not o.get("permanent"):
                    return i
            VOULUS.remove(w)
            continue
        mot = w[1:] if w.startswith("?") else w         # « ?x » : réplique facultative (selon la classe du héros)
        for i, o in enumerate(options, 1):
            if _sans_accent_min(mot) in _sans_accent_min(o["texte"]):
                VOULUS.remove(w)
                return i
    for i, o in enumerate(options, 1):
        if o.get("effet") == "quitter":
            return i
    return len(options)


def _noter_choix_manuel(opts, pnj, rep):
    """En mode manuel, ce que tu choisis compte comme « réplique voulue obtenue » (plus d'avertissement inutile)."""
    try:
        if opts and str(rep).strip().isdigit() and 1 <= int(rep) <= len(opts):
            texte = _sans_accent_min(opts[int(rep) - 1]["texte"])
            for w in list(VOULUS):
                if not isinstance(w, tuple) and _sans_accent_min(w.lstrip("?")) in texte:
                    VOULUS.remove(w)
        if pnj is not None:
            for w in list(VOULUS):
                if isinstance(w, tuple) and ORDRE_REL.index(pnj.relation) >= ORDRE_REL.index(w[1]):
                    VOULUS.remove(w)
    except Exception:
        pass


def _installer_saisies(B):
    """Les réponses programmées passent avant le clavier ; le reste (combats…) se joue à la main."""
    if getattr(B.InterfaceConsole, "_histoire_installee", False):
        return
    import pnj as _pnj
    orig_opts = _pnj.PNJ.obtenir_options

    def obtenir_options(self, *a, **k):
        opts = orig_opts(self, *a, **k)
        COURANT["opts"], COURANT["pnj"] = opts, self
        return opts

    _pnj.PNJ.obtenir_options = obtenir_options
    orig = B.InterfaceConsole.obtenir_commande

    def obtenir(self, prompt="> ", purger=True):
        rep = None
        if MODE["manuel"] and not AUTO:           # mode manuel : tu saisis toi-même (les réponses programmées sont ignorées)
            opts, pn = COURANT["opts"], COURANT.get("pnj")
            COURANT["opts"] = None
            rep = orig(self, prompt)
            _noter_choix_manuel(opts, pn, rep)
            return rep
        if COURANT["opts"] is not None:
            opts, COURANT["opts"] = COURANT["opts"], None
            rep = str(_choisir_option(opts, COURANT.get("pnj")))
        elif FILE:
            rep = FILE.pop(0)
        if rep is not None:
            print(_CYAN + prompt + _FIN + rep, flush=True)
            try:
                B._noter_saisie(prompt, rep)
            except Exception:
                pass
            return rep
        if AUTO:
            print(_CYAN + prompt + _FIN + "1  (auto)", flush=True)
            return "1"
        return orig(self, prompt)

    B.InterfaceConsole.obtenir_commande = obtenir
    B.InterfaceConsole._histoire_installee = True


# ── Conditions : celles du jeu, plus quelques-unes propres au banc ──────────────────────────────
def _verifier(cond, p, ctx):
    """cond : une condition du moteur de dialogue (« possede:x », « faction:ceddos »,
    « objectif_complete:quete:i », « quete_terminee:x », « acte:n »…) ou « relation:pnj:Niveau »,
    « histoire:cle », « fin ». Plusieurs séparées par « & »."""
    monde, inv, _j, gq, gpnj = ctx
    for c in cond.split("&"):
        if c.startswith("relation:"):
            _, cle, niv = c.split(":")
            ordre = ["Inconnu", "Méfiant", "Neutre", "Confiant", "Allié"]
            rel = gpnj.pnj[cle].relation
            if rel not in ordre or ordre.index(rel) < ordre.index(niv):
                return False
        elif c.startswith("histoire:"):
            if not getattr(p, "histoire", {}).get(c.split(":", 1)[1]):
                return False
        elif c.startswith("fin:"):
            if getattr(p, "_fin", None) != c.split(":", 1)[1]:
                return False
        elif c.startswith("refus:"):
            if c.split(":", 1)[1] not in getattr(p, "factions_refusees", set()):
                return False
        elif c.startswith("zone:"):
            if p.zone_actuelle != c.split(":", 1)[1]:
                return False
        elif c.startswith("sans:"):
            if _verifier(c[5:], p, ctx):
                return False
        else:
            pnj = next(iter(gpnj.pnj.values()))
            if not pnj._evaluer_condition({"condition": c}, p, gq, monde, inv):
                return False
    return True


# ── Mise en scène ──────────────────────────────────────────────────────────────────────────────
def _largeur_txt(texte, marge="    "):
    import textwrap
    return "\n".join(textwrap.fill(l, 86, initial_indent=marge, subsequent_indent=marge) if l.strip() else ""
                     for l in texte.split("\n"))


def _aller(p, ctx, zone):
    """Le déplacement n'est pas joué : on pose le personnage dans la zone (marquée visitée)."""
    monde = ctx[0]
    if zone and zone in monde.zones:
        p.zone_actuelle = zone
        monde.zones[zone]["visite"] = True


def _indices(etape):
    """Mode manuel : ce qu'il faut choisir pour remplir l'objectif (c'est toi qui tapes)."""
    voulus = list(etape[2]) if len(etape) > 2 else []
    reps = list(etape[3]) if len(etape) > 3 else []
    morceaux = []
    for w in voulus:
        if isinstance(w, tuple):
            morceaux.append(f"pose les questions et les suites jusqu'à ce que la relation soit « {w[1]} »")
        elif w.startswith("?"):
            morceaux.append(f"si elle est proposée (selon ta classe), la réplique contenant « {w[1:]} »")
        else:
            morceaux.append(f"une réplique contenant « {w} »")
    if morceaux:
        print(f"{_JAUNE}  ➤ À toi de jouer. Pour l'objectif, choisis, dans l'ordre : " + " ; ".join(morceaux) + f".{_FIN}", flush=True)
    else:
        print(f"{_JAUNE}  ➤ À toi de jouer : discute librement.{_FIN}", flush=True)
    if reps:
        print(f"{_GRIS}    (si une confirmation O/N ou un choix est demandé : « {' », « '.join(reps)} »){_FIN}", flush=True)


def _jouer_etape(B, etape, p, ctx):
    import jeu
    genre = etape[0]
    if genre == "aller":
        _aller(p, ctx, etape[1])
        return
    if genre == "etat":                      # ajustement silencieux de l'état (donné en « entre-temps »)
        etape[1](p, ctx)
        ctx[3].synchroniser()
        return
    commande = etape[1]
    VOULUS[:] = list(etape[2]) if len(etape) > 2 else []
    FILE[:] = list(etape[3]) if len(etape) > 3 else []
    COURANT["opts"] = None
    print(f"{_GRIS}  ▷ commande : {commande}{_FIN}", flush=True)
    if MODE["manuel"] and not AUTO:
        _indices(etape)
    B.dans_le_fil_du_jeu(lambda: jeu.traiter_commande(commande, p, *ctx))
    COURANT["opts"] = None
    VOULUS[:] = [w for w in VOULUS if not (isinstance(w, str) and w.startswith("?"))]
    if VOULUS:
        print(f"{_GRIS}  (répliques voulues non proposées : {VOULUS}){_FIN}", flush=True)
    VOULUS.clear()
    FILE.clear()


def jouer_scene(B, sc, p, ctx, num, total):
    """Retourne « ok », « stop » ou « saute ». Tant que les objectifs ne sont pas remplis, on retourne
    parler (jusqu'à 3 essais) comme le ferait un joueur ; au-delà, le chemin est bloqué."""
    manuel = MODE["manuel"] and not AUTO
    essais = 99 if manuel else sc.get("essais", 3)
    print("\n" + "▌" * 3 + f" {sc['acte']} · SCÈNE {num}/{total} — {sc['titre']}", flush=True)
    print(_JAUNE + "  Origine :" + _FIN + "\n" + _largeur_txt(sc["origine"]), flush=True)
    if sc.get("entre"):
        print(_JAUNE + "  Entre-temps :" + _FIN + "\n" + _largeur_txt(sc["entre"]), flush=True)
    print(_GRIS + "  Objectif(s) de la scène : " + " ; ".join(l for l, _ in sc["objectifs"]) + _FIN, flush=True)
    while True:
        for essai in range(1, essais + 1):
            auto_cette_fois = False
            if essai > 1:
                if manuel:
                    print(f"\n{_JAUNE}  Objectif pas encore rempli : " + " ; ".join(l for l, _ in manque) + f".{_FIN}", flush=True)
                    r = B.lire("[Entrée] retourner lui parler · [a] laisser le script jouer cette discussion · [q] arrêter :", "").lower()
                    if r == "q":
                        return "stop"
                    auto_cette_fois = (r == "a")
                else:
                    print(f"\n{_JAUNE}  Objectif pas encore rempli : tu retournes lui parler (essai {essai}/{essais}).{_FIN}", flush=True)
            avant = MODE["manuel"]
            if auto_cette_fois:
                MODE["manuel"] = False
            try:
                for e in sc["etapes"]:
                    _jouer_etape(B, e, p, ctx)
            finally:
                MODE["manuel"] = avant
            ctx[3].synchroniser()
            manque = [(l, c) for l, c in sc["objectifs"] if not _verifier(c, p, ctx)]
            if not manque:
                break
        print("\n" + _GRIS + "  ── Bilan ──" + _FIN)
        for l, c in sc["objectifs"]:
            ok = (l, c) not in manque
            print(f"  {_VERT + '✔' if ok else _ROUGE + '✘'}{_FIN} {l}")
        if sc.get("bilan"):
            print(_largeur_txt(sc["bilan"]))
        if not manque:
            return "ok"
        print(f"\n{_ROUGE}  ⚠ OBJECTIF NON REMPLI : le chemin de cette fin est bloqué ici.{_FIN}")
        if AUTO:
            return "stop"
        r = B.lire("[r] rejouer cette scène · [s] passer quand même · [q] arrêter :", "r").lower()
        if r == "q":
            return "stop"
        if r == "s":
            return "saute"


def jouer_histoire(B, scenes, p, ctx, titre):
    print("\n" + "═" * 64 + f"\n  HISTOIRE · {titre}\n" + "═" * 64, flush=True)
    bloques = []
    for i, sc in enumerate(scenes, 1):
        if sc.get("pause", True) and i > 1 and not AUTO:
            r = B.lire("\n[Entrée] scène suivante · [q] arrêter :", "").lower()
            if r == "q":
                break
        res = jouer_scene(B, sc, p, ctx, i, len(scenes))
        if res == "stop":
            break
        if res == "saute":
            bloques.append(sc["titre"])
    else:
        fin = getattr(p, "_fin", None)
        print("\n" + "═" * 64)
        print(f"  FIN DU SCRIPT · fin atteinte : {fin or 'aucune'}")
        if bloques:
            print(f"  Scènes passées malgré un objectif manqué : {', '.join(bloques)}")
        print("═" * 64)
        return
    print(f"\n{_JAUNE}  Script arrêté.{_FIN}")


# ── Menu du banc ───────────────────────────────────────────────────────────────────────────────
FACTION_DE_FIN = {"ceddos": "Ceddo", "ceddos_sans": "Ceddo", "marabouts": "Marabout", "sans_nom": None, "mariage": None}
# classe dont la faction est hostile à la fin choisie (voir les inconvénients de classe)
CLASSE_HOSTILE = {"ceddos": "Marabout", "ceddos_sans": "Marabout", "marabouts": "Ceddo", "sans_nom": None}


def menu_histoire(mem, B):
    from histoire_scripts import FINS_HISTOIRE, preparer_etat
    _installer_saisies(B)
    sc = mem.setdefault("histoire", {"classe": "Ceddo", "moment": "jour"})

    def e_fin(s):
        choix = []
        for cle, lib, _cfg in B.FINS_TEST:
            ecrite = cle in FINS_HISTOIRE
            choix.append((cle, lib + ("" if ecrite else "   [pas encore écrite]")))
        r = B.choisir("Quelle fin suivre, de A à Z ?", choix)
        if r is not B.BACK:
            if r not in FINS_HISTOIRE:
                print(f"{_JAUNE}  Cette fin n'est pas encore écrite dans le script : choisis-en une marquée sans mention.{_FIN}")
                return e_fin(s)
            s["fin"] = r
        return r

    if not B.assistant([e_fin, B.etape_classe], sc):
        return
    while True:
        lib, fabrique = FINS_HISTOIRE[sc["fin"]]
        mode = "MANUEL (tu choisis les répliques)" if MODE["manuel"] else "AUTO (le script joue les discussions)"
        print(f"\n  {lib} · classe {sc['classe']} · mode {mode}")
        hostile = CLASSE_HOSTILE.get(sc["fin"])
        if hostile and sc["classe"] == hostile:
            print(f"{_ROUGE}  ⚠ Un {hostile} est hostile à cette faction : le script risque de rester bloqué. "
                  f"Prends plutôt une autre classe.{_FIN}")
        r = B.lire("[Entrée] lancer · [f] autre fin · [k] classe · [m] manuel/auto · [0] menu :", "")
        if r == "0":
            return
        if r.lower() == "f":
            e_fin(sc)
            continue
        if r.lower() == "k":
            B.etape_classe(sc)
            continue
        if r.lower() == "m":
            MODE["manuel"] = not MODE["manuel"]
            continue
        p, ctx = B.nouvel_etat(sc, zone="palais_royal")
        preparer_etat(p, ctx)
        scenes = fabrique()
        jouer_histoire(B, scenes, p, ctx, lib)
