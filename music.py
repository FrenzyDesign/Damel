import time
"""
music.py — Musique de fond + effets sonores avec pygame
FIX EXE : les chemins sont calculés À L'APPEL des fonctions,
pas à l'import — sinon sys._MEIPASS n'existe pas encore.
"""
import os
import threading
import sys

# ── Initialisation pygame différée ────────────────────────────────────────
_pygame_ok = False

def _log(msg):
    """Diagnostic : écrit dans musique_log.txt à côté du jeu (ou du .exe)."""
    try:
        import time
        base = os.path.dirname(sys.executable) if hasattr(sys, '_MEIPASS') else os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(base, "musique_log.txt"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + msg + "\n")
    except Exception:
        pass

def _init_pygame():
    global _pygame_ok
    if _pygame_ok:
        return True
    try:
        import pygame
    except Exception as e:
        _log(f"import pygame impossible : {e!r}")
        print(f"[Musique] pygame indisponible : {e}")
        return False
    essais = [dict(frequency=44100, size=-16, channels=2, buffer=512),
              dict(frequency=44100, size=-16, channels=2, buffer=2048),
              {}]
    for params in essais:
        try:
            if pygame.mixer.get_init():
                pygame.mixer.quit()
            if params:
                pygame.mixer.pre_init(**params)
            pygame.mixer.init()
            pygame.mixer.set_num_channels(16)
            pygame.mixer.set_reserved(8)      # canaux 0-7 : réservés aux appels explicites (voix = 5) ; les bruitages libres prennent 8-15
            _pygame_ok = True
            _log(f"mixer OK {pygame.mixer.get_init()} params={params} pygame={pygame.version.ver}")
            return True
        except Exception as e:
            _log(f"mixer.init échoue avec {params} : {e!r}")
    print("[Musique] aucune sortie audio disponible")
    return False

# ── Résolution des chemins À L'APPEL (pas à l'import) ────────────────────
# C'est le correctif clé : sys._MEIPASS n'est disponible qu'après le
# démarrage complet de PyInstaller, pas au moment de l'import du module.

def _base():
    """Retourne le dossier de base — _MEIPASS en exe, dossier source sinon."""
    if hasattr(sys, '_MEIPASS'):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))

def _chemin_musique(nom_fichier):
    """Cherche d'abord le .ogg (léger), puis le .mp3 d'origine."""
    base = os.path.splitext(nom_fichier)[0]
    for ext in (".ogg", ".mp3"):
        chemin = os.path.join(_base(), "music", base + ext)
        if os.path.exists(chemin):
            return chemin
    return os.path.join(_base(), "music", nom_fichier)

def _chemin_son(nom_fichier):
    return os.path.join(_base(), "sounds", nom_fichier)

# Noms de fichiers seulement — les chemins complets sont calculés à l'appel
MUSIQUES = {
    "menu":      "menu.mp3",
    "combat":    "combat.mp3",
    "tutoriel":  "tutoriel.mp3",
    "fin_sombre": "fin_sombre.mp3",   # remix plus sombre du refrain (Suno), fins 1, 2, 5, 6
    "fin":       "fin.mp3",           # musique de fin du jeu (refrain, Suno)
    "loup_garou": "loup_garou.mp3",   # Loup-Garou — ancien thème de boss
    "boss":      "boss.mp3",          # Sokhna Diaw — Queen of Sorcery
    "gardien":   "gardien.mp3",       # Gardien du gris-gris — Guardian's Awakening
    "rab_fleuve": "rab_fleuve.mp3",   # Rab du Fleuve — The Storm's Final Breath
    "executeur": "executeur.mp3",     # Exécuteur de la Guilde — The Executioner's March
    "demba":     "demba.mp3",         # Demba Watt, duel d'honneur — The Noble Exchange
    "histoire":  "histoire.mp3",
    "ville":     "ville.mp3",    # Palais, Place du Marché, Auberge
    "tension":   "tension.mp3",  # Prison, Appartements du Damel
    "nature":    "nature.mp3",   # Route Thiès, Forêt, Hautes Terres, Fleuve
    "mer":       "mer.mp3",      # Port, Village Lébou, Falaises
    "sanctuaire":"sanctuaire.mp3", # Sanctuaire de Sokhna
    "sombre": "sombre.mp3",  # Prologue + Palais royal
    "scene_mort":   "scene_mort.mp3",    # Prologue : montée jusqu'au coup (à 10 s)
}

# Mapping zone → musique
MUSIQUE_PAR_ZONE = {
    "palais_royal":       "sombre",
    "quartier_nobles":    "ville",
    "quartier_forgerons": "ville",
    "place_marche":       "ville",
    "auberge":            "ville",
    "mosquee":            "ville",
    "prison_royale":      "tension",
    "appartements_damel": "tension",
    "route_thies":        "nature",
    "foret_thies":        "nature",
    "hautes_terres":      "nature",
    "bords_fleuve":       "nature",
    "port_dakar":         "mer",
    "village_lebou":      "mer",
    "falaises_dakar":     "mer",
    "sanctuaire_sokhna":  "sanctuaire",
}

SONS = {
    "attaque":     "attaque.wav",
    "degats":      "degats.wav",
    "victoire":    "victoire.wav",
    "defaite":     "defaite.wav",
    "capacite":    "capacite.wav",
    "pas":         "pas.wav",
    "fuite":       "fuite.wav",
    "sort":        "sort.wav",
    "soin":        "soin.wav",
    "inventaire":  "inventaire.wav",
    "journal":     "journal.wav",
    "check":       "check.wav",
    "gold":        "gold.wav",
    "drop":        "drop.wav",
    "equip":       "equip.wav",
    "save":        "save.wav",
    "up":          "up.wav",
    "xp":          "xp.wav",
    "act":         "act.wav",
    "couteau":     "couteau.wav",        # « …est mort. »
    "impact_sombre": "impact_sombre.wav",  # « Vous avez sept jours. »
    "rire_demon":  "rire_demon.wav",     # game over
}

_sons_charges = {}
_musique_actuelle = None
_musique_zone = "menu"      # musique de la zone où se trouve le joueur
_MUSIQUES_DE_ZONE = {"ville", "tension", "nature", "mer", "sanctuaire", "sombre"}


# ── Musique de fond ────────────────────────────────────────────────────────

def jouer_musique(cle, volume=0.5, boucle=True, fondu=500, force=False):
    global _musique_actuelle
    if not _init_pygame():
        return
    import pygame

    if _musique_actuelle == cle and not force:
        return

    nom = MUSIQUES.get(cle)
    if not nom:
        print(f"[Musique] Clé inconnue : {cle}")
        return

    chemin = _chemin_musique(nom)   # calculé ici, pas à l'import
    if not os.path.exists(chemin) and cle in _MUSIQUES_DE_ZONE:
        # Fichier de zone absent : on garde l'ambiance du menu plutôt que le silence
        if _musique_actuelle in (None, "combat", "tutoriel"):
            return jouer_musique("menu", volume, boucle)
        return
    if not os.path.exists(chemin):
        print(f"[Musique] Fichier introuvable : {chemin}")
        return

    _log(f"lecture {cle} -> {chemin}")
    try:
        pygame.mixer.music.fadeout(800 if fondu else 0)
        pygame.mixer.music.load(chemin)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(-1 if boucle else 0, fade_ms=fondu)
        _musique_actuelle = cle
        import threading, time as _t
        def _verif(c=cle):
            _t.sleep(1.5)
            try:
                _log(f"après 1,5 s : {c} busy={pygame.mixer.music.get_busy()} "
                     f"volume={pygame.mixer.music.get_volume():.2f} pos={pygame.mixer.music.get_pos()} ms")
            except Exception as e2:
                _log(f"vérif impossible : {e2!r}")
        threading.Thread(target=_verif, daemon=True).start()
    except Exception as e:
        _log(f"ERREUR lecture {chemin} : {e!r}")
        print(f"[Musique] Erreur lecture : {e}")

def arreter_musique(fondu=500):
    global _musique_actuelle
    if not _init_pygame():
        return
    import pygame
    pygame.mixer.music.fadeout(fondu)
    _musique_actuelle = None

def volume_musique(volume):
    if not _init_pygame():
        return
    import pygame
    pygame.mixer.music.set_volume(max(0.0, min(1.0, volume)))


# ── Effets sonores ─────────────────────────────────────────────────────────

def _charger_son(cle):
    if not _init_pygame():
        return None
    import pygame
    if cle not in _sons_charges:
        nom = SONS.get(cle) or f"{cle}.wav"      # tout fichier de sounds/ est utilisable par son nom
        chemin = _chemin_son(nom)   # calculé ici, pas à l'import
        if os.path.exists(chemin):
            try:
                _sons_charges[cle] = pygame.mixer.Sound(chemin)
            except Exception as e:
                print(f"[Son] Erreur chargement {cle} : {e}")
                return None
        else:
            print(f"[Son] Fichier introuvable : {chemin}")
            return None
    return _sons_charges.get(cle)

def jouer_son(cle, volume=0.7):
    son = _charger_son(cle)
    if son:
        son.set_volume(volume)
        son.play()

def fondu_sortie_son(cle, ms):
    """Éteint en fondu un bruitage en cours."""
    try:
        son = _charger_son(cle)
        if son:
            son.fadeout(int(ms))
    except Exception:
        pass


def duree_son(cle):
    """Durée en secondes d'un bruitage (0 si inconnu)."""
    try:
        son = _charger_son(cle)
        return son.get_length() if son else 0.0
    except Exception:
        return 0.0

CANAL_VOIX = 5
VOIX_ACTIVES = True          # réglable : commande VOIX on/off (voir jeu.py)

def jouer_voix(chemin, volume=1.0, fondu=0):
    """Joue un fichier de voix (.ogg) sur le canal 5. Renvoie True si la voix part."""
    if not VOIX_ACTIVES or not os.path.exists(chemin) or not _init_pygame():
        return False
    import pygame
    try:
        c = pygame.mixer.Channel(CANAL_VOIX)
        c.set_volume(volume)
        son = pygame.mixer.Sound(chemin)
        c.play(son, fade_ms=int(fondu))
        global _voix_fin_prevue
        _voix_fin_prevue = time.time() + son.get_length()
        _baisser_musique_voix()
        return True
    except Exception as e:
        print(f"[Voix] Erreur lecture {chemin} : {e}")
        return False

_voix_fin_prevue = 0.0

# ── La musique baisse pendant une voix (discussion, scène de fin) puis remonte doucement ──
FACTEUR_MUSIQUE_VOIX = 0.35      # volume de la musique pendant une voix, par rapport à son volume normal
_duck = {"base": None, "bas": None, "actif": False}
_duck_verrou = threading.Lock()

def _baisser_musique_voix():
    """Baisse la musique tant qu'une voix parle ; elle remonte 1,5 s après la dernière voix (les répliques s'enchaînent)."""
    if not _pygame_ok:
        return
    import pygame
    try:
        with _duck_verrou:
            if _duck["actif"]:
                return
            vol = pygame.mixer.music.get_volume()
            if vol <= 0.02:
                return
            _duck["base"], _duck["bas"], _duck["actif"] = vol, vol * FACTEUR_MUSIQUE_VOIX, True
            pygame.mixer.music.set_volume(_duck["bas"])
        threading.Thread(target=_remonter_musique_voix, daemon=True).start()
    except Exception:
        _duck["actif"] = False

def _remonter_musique_voix():
    import pygame
    silence = 0.0
    while silence < 1.5:                      # attendre la fin de toutes les voix enchaînées
        time.sleep(0.1)
        silence = 0.0 if voix_en_cours() else silence + 0.1
    try:
        with _duck_verrou:
            base, bas = _duck["base"], _duck["bas"]
            _duck["actif"] = False
        if base is None or abs(pygame.mixer.music.get_volume() - bas) > 0.02:
            return                            # la musique a changé entre-temps (autre morceau, autre réglage) : on n'y touche pas
        for i in range(1, 11):                # remontée douce, environ 1 s
            if abs(pygame.mixer.music.get_volume() - (bas + (base - bas) * (i - 1) / 10)) > 0.05:
                return
            pygame.mixer.music.set_volume(bas + (base - bas) * i / 10)
            time.sleep(0.1)
    except Exception:
        pass

def voix_restante():
    """Secondes qu'il reste à la voix en cours (None si aucune) : le texte s'y cale pour rester en harmonie."""
    if not voix_en_cours():
        return None
    r = _voix_fin_prevue - time.time()
    return r if r > 0.4 else None

def voix_en_cours():
    if not _pygame_ok:
        return False
    import pygame
    try:
        return pygame.mixer.Channel(CANAL_VOIX).get_busy()
    except Exception:
        return False

def couper_voix(fondu=250):
    if not _pygame_ok:
        return
    import pygame
    try:
        pygame.mixer.Channel(CANAL_VOIX).fadeout(fondu)
    except Exception:
        pass

def volume_musique_actuel():
    if not _pygame_ok:
        return None
    import pygame
    try:
        return pygame.mixer.music.get_volume()
    except Exception:
        return None

def jouer_son_canal(cle, canal=1, volume=0.7, boucle=False):
    if not _init_pygame():
        return
    import pygame
    son = _charger_son(cle)
    if son:
        c = pygame.mixer.Channel(canal)
        c.set_volume(volume)
        c.play(son, loops=-1 if boucle else 0)


def arreter_canal(canal=1, fondu=600):
    if not _init_pygame():
        return
    import pygame
    try:
        pygame.mixer.Channel(canal).fadeout(fondu)
    except Exception:
        pass

def prechauffer(cles_sons=(), musiques=()):
    """Initialise le mixeur et charge à l'avance sons et musiques : le premier son joué en jeu
    (début de combat…) part alors sans retard. Sans effet si l'audio est indisponible."""
    if not _init_pygame():
        return
    for c in cles_sons:
        try:
            _charger_son(c)
        except Exception:
            pass
    import pygame
    for m in musiques:                     # lit le fichier une fois : il reste en cache disque
        try:
            nom = MUSIQUES.get(m)
            if nom:
                with open(_chemin_musique(nom), "rb") as f:
                    while f.read(1 << 20):
                        pass
        except Exception:
            pass


# ── Musique de zone : mémorisée pour être reprise après un combat ─────────

def musique_de_zone(cle_zone):
    """Joue (et mémorise) la musique de la zone donnée."""
    global _musique_zone
    global _zone_cle
    _zone_cle = cle_zone
    _musique_zone = MUSIQUE_PAR_ZONE.get(cle_zone, "ville")
    jouer_musique(_musique_zone)

_zone_cle = None

def musique_zone_actuelle():
    return _zone_cle

def reprendre_musique_zone():
    """À appeler en sortie de combat : remet la musique du lieu."""
    jouer_musique(_musique_zone)


# ── Variantes aléatoires : voix_homme_grave -> voix_homme_grave_1..N ────────
_variantes = {}

def variantes(prefixe):
    if prefixe not in _variantes:
        import re
        try:
            noms = os.listdir(os.path.join(_base(), "sounds"))
        except OSError:
            noms = []
        motif = re.compile(re.escape(prefixe) + r"(_\d+)?\.wav$")
        _variantes[prefixe] = sorted(n[:-4] for n in noms if motif.fullmatch(n))
    return _variantes[prefixe]

def jouer_son_alea(prefixe, volume=0.7, canal=None):
    """Joue au hasard une variante du préfixe (ou le fichier du même nom). Silence si absent."""
    import random
    v = variantes(prefixe)
    if not v:
        return
    if canal is None:
        jouer_son(random.choice(v), volume)
    else:
        jouer_son_canal(random.choice(v), canal, volume)
