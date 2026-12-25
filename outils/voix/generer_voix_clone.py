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
DESCRIPTIONS = {   # voix qui n'existent pas encore dans les essais
    "garde": "Homme africain d'environ 30 ans, voix neutre, ferme et lasse de soldat de garde, débit mesuré.",
}
ALIAS = {"figurant_h": "garde"}


def principal():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refs", default="essais")
    ap.add_argument("--csv", default="repliques.csv")
    ap.add_argument("--filtre", nargs="*", default=[""])
    ap.add_argument("--sortie", default="voix_sortie")
    ap.add_argument("--refaire", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.refs, exist_ok=True)
    os.makedirs(a.sortie, exist_ok=True)

    with open(a.csv, encoding="utf-8", newline="") as fh:
        lignes = [l for l in csv.DictReader(fh, delimiter=";") if l["voix"] and any(l["id"].startswith(f) for f in a.filtre)]
    a_faire = [l for l in lignes if a.refaire or not os.path.exists(os.path.join(a.sortie, l["id"] + ".ogg"))]
    print(f"{len(lignes)} répliques demandées, {len(a_faire)} à générer")
    if not a_faire:
        return
    noms = sorted({ALIAS.get(l["voix"], l["voix"]) for l in a_faire})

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
    prompts = {n: clone.create_voice_clone_prompt(ref_audio=os.path.join(a.refs, n + ".wav"), ref_text=REF_TEXT) for n in noms}

    for k, l in enumerate(a_faire, 1):
        n = ALIAS.get(l["voix"], l["voix"])
        w, sr = clone.generate_voice_clone(text=l["texte"], language="French", voice_clone_prompt=prompts[n])
        wav = os.path.join(a.sortie, l["id"] + ".wav")
        sf.write(wav, w[0], sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", wav[:-4] + ".ogg"], check=True)
        os.remove(wav)
        print(f"[{k}/{len(a_faire)}] {l['id']} ({n}, {len(w[0]) / sr:.1f}s)", flush=True)
    print("Terminé.")


if __name__ == "__main__":
    principal()
