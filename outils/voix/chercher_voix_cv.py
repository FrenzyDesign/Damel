"""Cherche des voix candidates dans Common Voice français (CC0) SANS télécharger les 28 Go.

À lancer dans Google Colab (cellule de code, après `!pip install -q datasets soundfile librosa`) :
    from huggingface_hub import login; login()          # colle ton jeton HF (gratuit) ; accepte les conditions de la page du jeu
    %run chercher_voix_cv.py --accent seneg --max 12

Ce script lit le jeu en flux, garde les clips dont le champ « accents » contient le mot cherché (--accent),
de 6 à 15 s, et les écrit dans candidats/ avec leur genre/âge. ÉCOUTE-LES puis garde 1 clip par personnage.
Non testé par moi (réseau bloqué dans mon espace) : si le nom du jeu a changé, adapte DATASET.
"""
import argparse, os
import soundfile as sf

DATASET = "mozilla-foundation/common_voice_17_0"   # si absent/gated autrement, cherche « common_voice » sur huggingface.co/datasets

ap = argparse.ArgumentParser()
ap.add_argument("--accent", default="seneg", help="mot cherché dans le champ accents (ex. seneg, afrique, cote)")
ap.add_argument("--sexe", default="", help="male ou female (vide = tous)")
ap.add_argument("--max", type=int, default=12)
a = ap.parse_args()

from datasets import load_dataset
flux = load_dataset(DATASET, "fr", split="validated", streaming=True, trust_remote_code=True)
os.makedirs("candidats", exist_ok=True)
n = vus = 0
for ex in flux:
    vus += 1
    if a.accent.lower() not in (ex.get("accents") or "").lower():
        if vus % 20000 == 0:
            print(f"… {vus} clips parcourus, {n} trouvés")
        continue
    if a.sexe and ex.get("gender") != a.sexe:
        continue
    audio = ex["audio"]
    dur = len(audio["array"]) / audio["sampling_rate"]
    if not 6 <= dur <= 15:
        continue
    nom = f"candidats/{n+1:02d}_{ex.get('gender') or 'x'}_{ex.get('age') or 'x'}.wav"
    sf.write(nom, audio["array"], audio["sampling_rate"])
    print(nom, f"{dur:.1f}s", ex["accents"], "|", ex["sentence"][:60])
    n += 1
    if n >= a.max:
        break
print(f"\n{n} candidats dans candidats/ (sur {vus} clips parcourus).")
