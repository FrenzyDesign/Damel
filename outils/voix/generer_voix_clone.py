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
    "narrateur": "Male voice. An African storyteller, a griot, around 55 years old, warm medium-low voice, calm and slow, measured and expressive storytelling cadence, intimate and grave, like telling an ancient legend at night. Speaks French with a light West African accent.",
    "joueur_h": "Male voice. A young African man around 25 years old, clear medium voice, steady and determined, slightly tense, a soldier who keeps his calm. Speaks French with a West African accent.",
    "joueur_f": "Female voice. A young African woman around 25 years old, clear medium-low voice, firm and determined, controlled, a warrior who keeps her calm. Speaks French with a West African accent.",
    # ── Combattants qui parlent en combat ──
    "malal": "Male voice. An African man around 40 years old, cold and precise, medium-low voice, clipped and slow, quietly menacing, the calm of a professional executioner who has never raised his voice. Speaks French with a West African accent.",
    "maodo_ka": "Male voice. An African man around 55 years old, very deep and solemn voice, ritual and incantatory rhythm, a mystic guardian of a sacred chest, slow, resonant, grave and proud. Speaks French with a West African accent.",
    "mbayang": "Female voice. An ageless African woman, a river spirit, soft and liquid voice, whispering and airy, slow, slightly unreal and seductive-yet-cold, as if speaking from under the water. Speaks French with a West African accent.",
    "bandit": "Male voice. A rough African man around 30 years old, hoarse and mocking, street-wise bandit, quick and sarcastic, slightly out of breath. Speaks French with a West African accent.",
    "guilde": "Male voice. An African man around 35 years old, flat and cold, low voice, hired thug of a murderous guild, curt and threatening, no emotion. Speaks French with a West African accent.",
    "cultiste": "Male voice. An African man of uncertain age, low whispering voice, hypnotic and eerie, slow, devotional and sinister, a cultist murmuring in the dark. Speaks French with a West African accent.",
    "rab":   "Female voice. An African woman of ageless, mysterious presence, low and breathy voice, calm and slow, ethereal and unearthly, speaking as if from far away, spirit of the ancestors. Speaks French with a West African accent.",
}
# Effets appliqués APRÈS génération (ffmpeg) : la voix des esprits = voix de femme plus grave, doublée, avec écho et ton sourd.
EFFETS = {
    "mbayang": "[0:a]asplit=2[d][p];[p]asetrate={sr}*0.9,aresample={sr},atempo=1.111,volume=0.5[pd];[d][pd]amix=inputs=2:normalize=0,aecho=0.8:0.85:90|180:0.35|0.25,lowpass=f=5000,volume=1.2",
    "rab": "[0:a]asplit=2[d][p];[p]asetrate={sr}*0.79,aresample={sr},atempo=1.266,volume=0.75[pd];"
           "[d][pd]amix=inputs=2:normalize=0,aecho=0.8:0.88:60|120|190:0.45|0.35|0.25,lowpass=f=4200,volume=1.3",
}
ALIAS = {"figurant_h": "garde"}

# Prononciation : orthographe lue par la synthèse (le texte affiché dans le jeu ne change pas)
PRONONCIATION = [("Ceddos", "Tiéddos"), ("Ceddo", "Tiéddo"), ("Sokhna", "Sokhna"), ("Ndéye", "Ndèye")]


def prononcer(texte):
    for a, b in PRONONCIATION:
        texte = texte.replace(a, b)
    return texte


DEPOT = "https://raw.githubusercontent.com/FrenzyDesign/Damel/main/outils/voix/../../voix/"


def restaurer_ref(nom, fichier_csv, dossier_refs):
    """Recrée essais/<nom>.wav (+ .txt) à partir d'une réplique déjà générée de cette voix (récupérée sur GitHub)."""
    import urllib.request, io
    with open(fichier_csv, encoding="utf-8", newline="") as fh:
        cands = [l for l in csv.DictReader(fh, delimiter=";") if ALIAS.get(l["voix"], l["voix"]) == nom]
    cands.sort(key=lambda l: abs(len(l["texte"]) - 130))
    for l in cands[:12]:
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
    ap.add_argument("--csv", default="repliques.csv")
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
        pa, pb = (os.path.join(a.refs, n + ".wav") for n in a.echanger)
        os.replace(pa, pa + ".tmp"); os.replace(pb, pa); os.replace(pa + ".tmp", pb)
        print("Voix échangées :", a.echanger)
    for n in a.redessiner:
        p = os.path.join(a.refs, n + ".wav")
        if os.path.exists(p):
            os.remove(p)

    with open(a.csv, encoding="utf-8", newline="") as fh:
        lignes = [l for l in csv.DictReader(fh, delimiter=";") if l["voix"] and any(l["id"].startswith(f) for f in a.filtre) and (not a.voix or l["voix"] in a.voix)]
    a_faire = [l for l in lignes if a.refaire or not os.path.exists(os.path.join(a.sortie, l["id"] + ".ogg"))]
    print(f"{len(lignes)} répliques demandées, {len(a_faire)} à générer")
    if not a_faire:
        return
    noms = sorted({ALIAS.get(l["voix"], l["voix"]) for l in a_faire})

    # Session Colab perdue : les références (essais/<nom>.wav) sont reconstruites depuis une réplique déjà publiée dans le dépôt
    for n in noms:
        if not os.path.exists(os.path.join(a.refs, n + ".wav")) and n not in ("rab",):
            restaurer_ref(n, a.csv, a.refs)
    manquantes = [n for n in noms if not os.path.exists(os.path.join(a.refs, n + ".wav"))]
    if manquantes:
        print("Voix à dessiner :", manquantes)
        design = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cuda:0", dtype=torch.bfloat16)
        for n in manquantes:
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
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", wav]
        if n in EFFETS:
            cmd += ["-filter_complex", EFFETS[n].format(sr=sr)]
        subprocess.run(cmd + ["-c:a", "libvorbis", "-q:a", "4", wav[:-4] + ".ogg"], check=True)
        os.remove(wav)
        print(f"[{k}/{len(a_faire)}] {l['id']} ({n}, {len(w[0]) / sr:.1f}s)", flush=True)
    print("Terminé.")


if __name__ == "__main__":
    principal()
