"""Génère les répliques avec des voix STABLES (Qwen3-TTS : VoiceDesign pour créer la voix, Base pour la cloner).

Une voix = un fichier <refs>/<nom>.wav (la voix « dessinée » validée) lu avec le texte REF_TEXT.
Si une voix de référence manque (ex. « garde »), elle est dessinée ici d'après DESCRIPTIONS.

Usage (Colab, GPU) :
    python generer_voix_clone.py --refs essais --csv repliques.csv --filtre OUV_marabouts SC_priere EP_marabouts --sortie voix_sortie
Sortie : <sortie>/<id>.ogg ; les fichiers déjà faits sont ignorés (--refaire pour tout regénérer).
"""
import argparse, csv, os, subprocess
import torch, soundfile as sf
from qwen_tts import Qwen3TTSModel

REF_TEXT = "Le Damel m'a pris ma terre, mon nom, mon clan. Le Rab, lui, m'a tout rendu."
DESCRIPTIONS = {   # voix dessinées par le script quand le fichier de référence manque (ou avec --redessiner)
    "garde": "Homme africain d'environ 30 ans, voix neutre, ferme et lasse de soldat de garde, débit mesuré.",
    "demba": "Male voice. A grown African man, around 45 years old, deep baritone, low masculine chest voice, rough and powerful, authoritative and hard, slow measured speech. Clearly a man, not a woman. Speaks French with a West African accent.",
    "ibrahima": "Male voice. A grown African man, around 50 years old, commander of the royal guard, deep firm baritone, controlled and clipped military diction, calm and cold suspicion, never warm, never shouting, a hard watchful man who measures every word. Speaks French with a West African accent.",
    "ancien": "Male voice. A very old African elder around 70 years old, deep slow gravelly voice, grave and solemn, a wise councillor of the royal council, calm natural authority, measured speech with long pauses. Speaks French with a West African accent.",
    "tante": "Female voice. A mature African woman around 55 years old, warm and firm voice, motherly authority, affectionate gravity, speaking with the dignity of an aunt who gives advice to a bride. Speaks French with a West African accent.",
    "narrateur": "Male voice. An African storyteller, a griot, around 55 years old, warm medium-low voice, calm and slow, measured and expressive storytelling cadence, intimate and grave, like telling an ancient legend at night. Speaks French with a light West African accent.",
    "samba": "Male voice. An African griot around 45 years old, warm resonant tenor-baritone, lively and theatrical, melodic storytelling cadence with a playful ironic edge, expressive and charming, a showman of the market square who hides sharp wits behind jokes. Clearly different from an old solemn narrator. Speaks French with a West African accent.",
    "rokhaya": "Female voice. A young African woman around 22 years old, a palace servant, soft light voice, discreet and a little nervous, quick and quiet speech, polite and eager to be useful, lowers her voice when she speaks of the powerful. Speaks French with a West African accent.",
    "mame_diarra": "Female voice. A mature African woman around 45 years old, a market trader: adult, low and full-bodied chest voice, slightly husky, firm and confident, never girlish or childlike, brisk and shrewd with a bargaining tone, warm when she likes you, used to calling out over a crowd. Speaks clear standard French.",
    "mariama": "Female voice. A mature African woman around 52 years old, an innkeeper, warm and hearty voice, motherly and generous, unhurried, a tired but kind smile in the voice, who has heard every story told in her inn. Speaks French with a West African accent.",
    "amadou": "Male voice. An African nobleman around 40 years old, refined and haughty, smooth medium-low voice, languid and measured, polite but distrustful, a courtier who weighs every word and never raises his voice. Speaks French with a West African accent.",
    "moussa": "Male voice. A powerfully built blacksmith around 50 years old, very deep gravelly voice, slow and laconic, few words, blunt and honest. Speaks neutral standard French with a plain accent, no Scottish, English or regional accent.",
    "oumar": "Male voice. An African prison guard around 45 years old, heavy gravelly voice, gruff and bored, suspicious, speaks in short curt sentences, a tired man who has seen every excuse. Speaks French with a West African accent.",
    "abdou": "Male voice. A very old African man around 80 years old, thin cracked trembling voice, slow and hesitant, a frail witness who remembers too much and fears to say it. Speaks French with a West African accent.",
    "guerisseuse": "Female voice. A mature African healer around 60 years old, low calm raspy voice, wary and reserved toward strangers, slow measured speech, the quiet authority of a village herbalist. Speaks French with a West African accent.",
    "alioune": "Male voice. An African fisherman around 50 years old, weathered rough voice, laconic and superstitious, speaks slowly like a man used to silence and the river, a hint of dread when he mentions spirits. Speaks French with a West African accent.",
    "birane": "Male voice. An agitated African man around 30 years old, nervous sharp voice, quick and defensive, shifty and hostile, a street informer who spits his words. Speaks French with a West African accent.",
    "mourtada": "Male voice. An African merchant of charms and remedies around 50 years old, smooth honeyed medium voice, pious and ingratiating, a salesman who invokes God between every price. Speaks French with a West African accent.",
    "baye": "Male voice. An African trader around 55 years old, worried hurried voice, anxious and polite, speaks fast like a man afraid of the road, asks for help with embarrassment. Speaks French with a West African accent.",
    "kofi": "Male voice. An African trader around 35 years old, cheerful cunning voice, quick and jovial, a smooth talker always proposing a deal, a grin in the voice. Speaks French with a West African accent.",
    "serigne": "Male voice. A venerable African marabout around 65 years old, deep serene voice, calm and gentle, speaks slowly with spiritual gravity, never raises his voice. Speaks French with a West African accent.",
    "talibe": "Male voice. A young African student of the Quran around 17 years old, soft shy voice, polite and timid, respectful, speaks quietly and a little too fast when nervous. Speaks French with a West African accent.",
    "ngagne": "Male voice. An African army captain around 50 years old, loud firm commanding voice, proud and blunt, a veteran warrior who despises talkers, short martial sentences. Speaks French with a West African accent.",
    "meissa": "Male voice. An African scholar around 45 years old, dry cool precise voice, disdainful and intellectual, clipped diction, a bookish man who looks down on others. Speaks French with a West African accent.",
    "awa": "Female voice. An African woman around 40 years old, tired but alert voice, low and guarded, a former palace servant who speaks softly and watches who is listening. Speaks French with a West African accent.",
    "khady": "Female voice. An African woman around 38 years old, hushed wary voice, almost whispering, careful and tense, a former palace insider who never speaks loud. Speaks French with a West African accent.",
    "ibou": "Male voice. An African man around 35 years old, a tired prisoner, slightly hoarse medium voice, nervous and wary, quick and defensive speech, bitter humour, stubborn dignity under pressure, a man who talks too much and knows it. Speaks French with a West African accent.",
    "joueur_h": "Male voice. A young African man around 25 years old, clear medium voice, steady and determined, slightly tense, a soldier who keeps his calm. Speaks French with a West African accent.",
    "joueur_f": "Female voice. A young African woman around 25 years old, clear medium-low voice, firm and determined, controlled, a warrior who keeps her calm. Speaks French with a West African accent.",
    # ── Combattants qui parlent en combat ──
    "malal": "Male voice. An African man around 40 years old, cold and precise, medium-low voice, clipped and slow, quietly menacing, the calm of a professional executioner who has never raised his voice. Speaks French with a West African accent.",
    "maodo_ka": "Male voice. An African man around 55 years old, very deep and solemn voice, ritual and incantatory rhythm, a mystic guardian of a sacred chest, slow, resonant, grave and proud. Speaks French with a West African accent.",
    "mbayang": "Female voice. An ageless African woman, a river spirit, soft and liquid voice, whispering and airy, slow, slightly unreal and seductive-yet-cold, as if speaking from under the water. Speaks French with a West African accent.",
    "bandit": "Male voice. A rough African man around 30 years old, hoarse and mocking, street-wise bandit, quick and sarcastic, slightly out of breath. Speaks French with a West African accent.",
    "guilde": "Male voice. An African man around 35 years old, flat and cold, low voice, hired thug of a murderous guild, curt and threatening, no emotion. Speaks French with a West African accent.",
    "cultiste": "Male voice. An African man of uncertain age, low whispering voice, hypnotic and eerie, slow, devotional and sinister, a cultist murmuring in the dark. Speaks French with a West African accent.",
    "sokhna": "Female voice. A mature African woman around 50 years old, hoarse and weary but proud, low rasping voice, bitter and commanding, a sorceress consumed by old resentment. Speaks French with a West African accent.",
    "loup_garou": "Male voice. A monstrous beast-man, guttural and rasping, a werewolf half-transformed, snarling and breathless. Speaks French with a West African accent.",
    "damel_mort": "Male voice. An elderly African king around 65 years old, deep, weary, gravelly voice, slow and solemn, full of regret and tenderness, "
                  "speaking calmly as if from beyond the grave, a dying man's letter read aloud. Speaks French with a West African accent.",
    "rab":   "Female voice. An African woman of ageless, mysterious presence, low and breathy voice, calm and slow, ethereal and unearthly, speaking as if from far away, spirit of the ancestors. Speaks French with a West African accent.",
}
# Effets appliqués APRÈS génération (ffmpeg) : la voix des esprits = voix de femme plus grave, doublée, avec écho et ton sourd.
EFFETS = {
    "damel_mort": "[0:a]lowpass=f=4800,aecho=0.85:0.7:140|310:0.4|0.25,volume=2.2,alimiter=limit=0.95",     # voix du roi mort : lointaine, avec un écho de caveau
    "mbayang": "[0:a]asplit=2[d][p];[p]asetrate={sr}*0.9,aresample={sr},atempo=1.111,volume=0.5[pd];[d][pd]amix=inputs=2:normalize=0,aecho=0.8:0.85:90|180:0.35|0.25,lowpass=f=5000,volume=1.2",
    "rab": "[0:a]asplit=2[d][p];[p]asetrate={sr}*0.79,aresample={sr},atempo=1.266,volume=0.75[pd];"
           "[d][pd]amix=inputs=2:normalize=0,aecho=0.8:0.88:60|120|190:0.45|0.35|0.25,lowpass=f=4200,volume=1.3",
}
# Incantation de Sokhna : voix DOUBLE et hypnotique (la voix, une seconde plus grave et légèrement en retard, un fantôme aigu murmuré, écho)
# Incantation de Sokhna (annonces de techniques) : voix DOUBLE discrète, même timbre : une seconde voix à peine décalée (40 ms) et désaccordée
EFFETS["sokhna_incant"] = ("[0:a]asplit=2[d][p];[p]asetrate={sr}*0.985,aresample={sr},atempo=1.0152,adelay=40|40,volume=0.5[pd];"
                           "[d][pd]amix=inputs=2:normalize=0,volume=1.2")
ALIAS = {"figurant_h": "garde"}

# Voix à ÉMOTION : « <perso>_<ton> » = la même voix dessinée, mais jouée avec ce ton (le clonage recopie le ton de la référence :
# une référence plate donne des répliques plates). (suite de la description, texte lu pour la référence)
EMOTIONS = {
    "sokhna_menace": (" Now she speaks like a queen-sorceress who rules by fear: a deep, smooth, velvety voice, royal and razor-sharp diction, "
                      "each syllable detached and delivered with deliberate, calculated slowness, long cold pauses, haughty contempt for the listener, "
                      "never shouting and never rushed, icy authority, sudden dry controlled bursts of anger, "
                      "and a faint bitterness held back underneath the cruelty.",
                      "Quel honneur… Quelqu'un ose enfin franchir mon seuil. Approche, que je te regarde : "
                      "on ne vient pas ici sans que les ombres l'aient permis, et elles, ce soir, ont très faim."),
    "sokhna_incant": (" Now she recites an incantation like a hypnotic chant: slow, hushed, deep and velvety, a rhythmic sing-song recitation, "
                      "almost murmured, every syllable drawn out and measured like a ritual spell, trance-like and mesmerizing, "
                      "cold and calm, with an eerie enchanting cadence rising and falling like a lullaby of the dead.",
                      "Ombre sans visage, toi qui dors dans la pierre, éveille-toi… écoute ma voix… et obéis-moi."),
    "sokhna_rage": (" Now she is screaming with fury: ferocious, explosive anger, voice cracking and rising, shouting the words, "
                    "wild and terrifying, theatrical and majestic in her fury, a sorceress calling down a curse with all her force.",
                    "Vous voulez ma colère ? Alors goûtez-la ! Je vous ferai tous payer, jusqu'au dernier !"),
    "sokhna_brisee": (" Now she is broken and dying: trembling, breathless and tearful, voice cracking, almost whispering, "
                      "long sighs, overwhelmed by grief and exhaustion, raw and vulnerable emotion.",
                      "Ma mère… elle avait un nom. Je n'ai pas su garder son champ… Pardonne-moi, mère…"),
}

# Voix de CRI : « <perso>_cri » = la même voix dessinée, mais criant un nom de technique façon anime (puissant, qui résonne).
CRI_DESC = (" Now the speaker is SHOUTING a technique name at the top of their lungs, like an anime hero or villain calling out "
            "a special attack: explosive, powerful, resonant and dramatic, with a long echoing final syllable.")
CRI_REF_TEXT = "Que la sentence tombe ! Le sang du Cayor ne s'éteindra jamais !"
CRI_FILTRE = ("aecho=0.8:0.7:120|260:0.35|0.2,equalizer=f=140:t=q:w=1:g=4,"
              "acompressor=threshold=-20dB:ratio=4:attack=5:release=120,volume=1.5,alimiter=limit=0.95")

# Prononciation : orthographe lue par la synthèse (le texte affiché dans le jeu ne change pas)
PRONONCIATION = [("Ma gui dem", "Ma gui dèm"), ("Linguère", "Lingaire"), ("Ceddos", "Tiéddos"), ("Ceddo", "Tiéddo"), ("Sokhna", "Sorkna"), ("Ndéye", "Ndaye"), ("Ndèye", "Ndaye"), ("Diaw", "Dyaw"), ("Wolof", "Ouolofe"), ("Diola", "Dyola"), ("Peul", "Peule")]
# (validé à l'oreille : Tiéddo, Sorkna, Ndaye, Dyaw)


# Noms de techniques et mots wolof : respelling à la française (règles du wolof : ë = « eu », x = « kh », c = « tch »,
# j = « dj », ñ = « gn », w = « ou », g toujours dur, voyelle doublée = longue, consonne doublée = appuyée).
# « Dérétte », « Dogal » et « Rab bou nioul » sont validés par l'auteur ; les autres suivent ces règles.
TECHNIQUES_PHONETIQUE = {
    "Rab bu Ñuul": "Rab bou nioul", "Rab bu Nuul": "Rab bou nioul",
    "Dogal": "Dogal", "Deret": "Dérétte", "Poson": "Possone", "Aar": "Âre", "Tëj": "Teudj", "Ndëpp": "N'deupe",
    "Lëndëm": "Leundeume", "Woote": "Ouôté", "Feyu": "Fèyou", "Duma dee": "Douma dé", "Tàng-xol": "Tangue khol",
    "Gaañ": "Gâgne", "Mbott": "Mbotte", "Dagg": "Dague", "Rey": "Rèye", "Simb": "Simbe", "Khirou": "Khirou",
    "Door": "Dôr", "Weñ": "Ouègne", "Moytu": "Moytou", "Loxo-weñ": "Lokho-ouègne", "Tagg": "Tague", "Xas": "Khasse",
    "Safara": "Safara", "Ñaan": "Gnane", "Garab": "Garab", "Setlou": "Setlou",
    "Jàpp": "Djappe", "Du la laal": "Dou la lâl", "Bokk": "Bokke",
    "Fall": "Fâl", "Tëgg": "Tègue", "Borom Xam-Xam": "Borome Kham-Kham",
    "Jàmbaar": "Djambâr", "Dëgër": "Deugueur", "Ngor": "N'gor", "Baraka": "Baraka",
}


def prononcer(texte):
    import re
    for a, b in PRONONCIATION:
        texte = texte.replace(a, b)
    for a, b in sorted(TECHNIQUES_PHONETIQUE.items(), key=lambda kv: -len(kv[0])):
        texte = re.sub(r"(?<!\w)" + re.escape(a) + r"(?!\w)", b, texte, flags=re.IGNORECASE)
    return texte


DEPOT = "https://raw.githubusercontent.com/FrenzyDesign/Damel/main/outils/voix/../../voix/"


def restaurer_ref(nom, fichiers_csv, dossier_refs):
    """Recrée essais/<nom>.wav (+ .txt) à partir d'une réplique déjà générée de cette voix (récupérée sur GitHub)."""
    import urllib.request, io
    cands = []
    for f in fichiers_csv:
        with open(f, encoding="utf-8", newline="") as fh:
            cands += [l for l in csv.DictReader(fh, delimiter=";") if ALIAS.get(l["voix"], l["voix"]) == nom]
    FIN1 = ("OUV_ceddos", "SC_armes_ceddos", "EP_ceddos")      # voix Chatterbox plates : jamais comme référence tant qu'une autre existe
    cands.sort(key=lambda l: (l["id"].startswith(FIN1), l["id"].startswith("CB_"), abs(len(l["texte"]) - 130)))   # d'abord les répliques déjà publiées (Fin 2…)
    for l in cands[:40]:
        try:
            data = urllib.request.urlopen(DEPOT.replace("outils/voix/../../", "") + l["id"] + ".ogg", timeout=30).read()
            w, sr = sf.read(io.BytesIO(data))
        except Exception:
            continue
        sf.write(os.path.join(dossier_refs, nom + ".wav"), w, sr)
        with open(os.path.join(dossier_refs, nom + ".txt"), "w", encoding="utf-8") as f:
            f.write(l["texte"])
        print(f"Référence restaurée : {nom} <- {l['id']}")
        return True
    return False


def principal():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refs", default="essais")
    ap.add_argument("--csv", nargs="+", default=["repliques.csv"])
    ap.add_argument("--filtre", nargs="*", default=[""])
    ap.add_argument("--sortie", default="voix_sortie")
    ap.add_argument("--refaire", action="store_true")
    ap.add_argument("--redessiner", nargs="*", default=[], help="voix à redessiner (supprime leur référence puis la recrée)")
    ap.add_argument("--echanger", nargs=2, metavar=("A", "B"), help="échange les voix de référence de deux personnages (ex. thierno demba)")
    ap.add_argument("--voix", nargs="*", default=[], help="ne régénère que les répliques de ces personnages (ex. thierno demba)")
    a = ap.parse_args()
    os.makedirs(a.refs, exist_ok=True)
    os.makedirs(a.sortie, exist_ok=True)
    if a.echanger:
        marque = os.path.join(a.refs, ".echange_" + "_".join(sorted(a.echanger)))
        pa, pb = (os.path.join(a.refs, n + ".wav") for n in a.echanger)
        if os.path.exists(marque):
            print("Voix déjà échangées (une seule fois) :", a.echanger)
        elif os.path.exists(pa) and os.path.exists(pb):
            os.replace(pa, pa + ".tmp"); os.replace(pb, pa); os.replace(pa + ".tmp", pb)
            for ext in (".txt",):
                ta, tb = pa[:-4] + ext, pb[:-4] + ext
                if os.path.exists(ta) and os.path.exists(tb):
                    os.replace(ta, ta + ".tmp"); os.replace(tb, ta); os.replace(ta + ".tmp", tb)
            open(marque, "w").close()
            print("Voix échangées :", a.echanger)
        else:
            print("Échange impossible : références absentes", a.echanger)
    for n in a.redessiner:
        p = os.path.join(a.refs, n + ".wav")
        if os.path.exists(p):
            os.remove(p)

    toutes = []
    for f in a.csv:
        with open(f, encoding="utf-8", newline="") as fh:
            toutes += list(csv.DictReader(fh, delimiter=";"))
    filtres = []
    for f in a.filtre:                       # « @fichier.txt » : un identifiant (ou préfixe) par ligne
        if f.startswith("@"):
            filtres += [x.strip() for x in open(f[1:], encoding="utf-8") if x.strip()]
        else:
            filtres.append(f)
    a.filtre = filtres or [""]
    lignes = [l for l in toutes if l["voix"] and any(l["id"].startswith(f) for f in a.filtre) and (not a.voix or l["voix"] in a.voix)]
    a_faire = [l for l in lignes if a.refaire or not os.path.exists(os.path.join(a.sortie, l["id"] + ".ogg"))]
    print(f"{len(lignes)} répliques demandées, {len(a_faire)} à générer")
    if not a_faire:
        return
    noms = sorted({ALIAS.get(l["voix"], l["voix"]) for l in a_faire})

    # Session Colab perdue : les références (essais/<nom>.wav) sont reconstruites depuis une réplique déjà publiée dans le dépôt
    for n in noms:
        if not os.path.exists(os.path.join(a.refs, n + ".wav")) and n not in ("rab",) and n not in a.redessiner:
            restaurer_ref(n, a.csv, a.refs)
    manquantes = [n for n in noms if not os.path.exists(os.path.join(a.refs, n + ".wav"))]
    if manquantes:
        print("Voix à dessiner :", manquantes)
        design = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cuda:0", dtype=torch.bfloat16)
        for n in manquantes:
            if n in EMOTIONS:
                suite, ref = EMOTIONS[n]
                w, sr = design.generate_voice_design(text=ref, language="French", instruct=DESCRIPTIONS[n.split("_")[0]] + suite)
                open(os.path.join(a.refs, n + ".txt"), "w", encoding="utf-8").write(ref)
            elif n.endswith("_cri"):
                w, sr = design.generate_voice_design(text=CRI_REF_TEXT, language="French", instruct=DESCRIPTIONS[n[:-4]] + CRI_DESC)
                open(os.path.join(a.refs, n + ".txt"), "w", encoding="utf-8").write(CRI_REF_TEXT)
            else:
                w, sr = design.generate_voice_design(text=REF_TEXT, language="French", instruct=DESCRIPTIONS[n])
            sf.write(os.path.join(a.refs, n + ".wav"), w[0], sr)
        del design
        torch.cuda.empty_cache()

    clone = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0", dtype=torch.bfloat16)
    def texte_ref(n):
        t = os.path.join(a.refs, n + ".txt")
        return open(t, encoding="utf-8").read() if os.path.exists(t) else REF_TEXT
    prompts = {n: clone.create_voice_clone_prompt(ref_audio=os.path.join(a.refs, n + ".wav"), ref_text=texte_ref(n)) for n in noms}

    for k, l in enumerate(a_faire, 1):
        n = ALIAS.get(l["voix"], l["voix"])
        w, sr = clone.generate_voice_clone(text=prononcer(l["texte"]), language="French", voice_clone_prompt=prompts[n])
        wav = os.path.join(a.sortie, l["id"] + ".wav")
        sf.write(wav, w[0], sr)
        base = n[:-4] if n.endswith("_cri") else n
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", wav]
        if base in EFFETS:
            cmd += ["-filter_complex", EFFETS[base].format(sr=sr)]
        if n.endswith("_cri"):
            if base in EFFETS:                      # effet propre à la voix, puis effet de cri (2e passe)
                tmp = wav[:-4] + "_b.wav"
                subprocess.run(cmd + [tmp], check=True)
                cmd = ["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", CRI_FILTRE]
            else:
                cmd += ["-af", CRI_FILTRE]
        subprocess.run(cmd + ["-c:a", "libvorbis", "-q:a", "4", wav[:-4] + ".ogg"], check=True)
        os.remove(wav)
        if os.path.exists(wav[:-4] + "_b.wav"):
            os.remove(wav[:-4] + "_b.wav")
        print(f"[{k}/{len(a_faire)}] {l['id']} ({n}, {len(w[0]) / sr:.1f}s)", flush=True)
    print("Terminé.")


if __name__ == "__main__":
    principal()
