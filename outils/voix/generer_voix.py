"""Génère un fichier audio par réplique avec Chatterbox Multilingual (licence MIT).

À lancer sur Google Colab (GPU) ou sur un PC avec carte NVIDIA :
    python generer_voix.py --csv repliques.csv --refs voix_refs --sortie voix_sortie [--filtre SC_priere]

Entrées  : repliques.csv (voir extraire_repliques.py) et voix_refs/<voix>.wav (10 à 20 s de voix claire par personnage)
Sorties  : voix_sortie/<id>.ogg  (+ <id>.wav conservé avec --garder-wav)
Les fichiers déjà générés sont ignorés : on peut relancer sans tout refaire. Ajoute --refaire pour tout regénérer.
"""
import argparse, csv, os, re, subprocess, sys


# Prononciation : orthographe lue par la synthèse (le texte affiché dans le jeu ne change pas). Validée à l'oreille.
PRONONCIATION = [("Ceddos", "Tiéddos"), ("Ceddo", "Tiéddo"), ("Sokhna", "Sorkna"), ("Ndéye", "Ndaye"), ("Ndèye", "Ndaye"), ("Diaw", "Dyaw")]


def prononcer(texte):
    for a, b in PRONONCIATION:
        texte = texte.replace(a, b)
    return texte


def decouper(texte, maxi=240):
    """Découpe un texte long en phrases (le modèle supporte mal plus de ~300 caractères d'un coup)."""
    if len(texte) <= maxi:
        return [texte]
    morceaux, courant = [], ""
    for phrase in re.split(r"(?<=[.!?…])\s+", texte):
        if courant and len(courant) + len(phrase) + 1 > maxi:
            morceaux.append(courant)
            courant = phrase
        else:
            courant = (courant + " " + phrase).strip()
    if courant:
        morceaux.append(courant)
    return morceaux


def principal():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="repliques.csv")
    ap.add_argument("--refs", default="voix_refs")
    ap.add_argument("--sortie", default="voix_sortie")
    ap.add_argument("--filtre", default="", help="ne génère que les ids qui commencent par ce texte")
    ap.add_argument("--refaire", action="store_true")
    ap.add_argument("--garder-wav", action="store_true")
    a = ap.parse_args()

    import torch, torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cpu":
        print("⚠ Pas de GPU : ce sera très lent. Sur Colab : Exécution > Modifier le type d'exécution > GPU.")
    modele = ChatterboxMultilingualTTS.from_pretrained(device=device)
    os.makedirs(a.sortie, exist_ok=True)

    with open(a.csv, encoding="utf-8", newline="") as fh:
        lignes = list(csv.DictReader(fh, delimiter=";"))
    fait = manque = 0
    for l in lignes:
        if not l["voix"] or not l["id"].startswith(a.filtre):
            continue
        ogg = os.path.join(a.sortie, l["id"] + ".ogg")
        if os.path.exists(ogg) and not a.refaire:
            continue
        ref = os.path.join(a.refs, l["voix"] + ".wav")
        if not os.path.exists(ref):
            manque += 1
            print(f"  (voix absente : {ref}) → {l['id']} ignorée")
            continue
        morceaux = []
        for t in decouper(prononcer(l["texte"])):
            w = modele.generate(t, language_id="fr", audio_prompt_path=ref,
                                exaggeration=float(l["exaggeration"]), cfg_weight=float(l["cfg_weight"]))
            morceaux.append(w)
            morceaux.append(torch.zeros(1, int(modele.sr * 0.3), device=w.device))   # souffle entre deux phrases
        audio = torch.cat(morceaux[:-1], dim=1).cpu()
        wav = os.path.join(a.sortie, l["id"] + ".wav")
        ta.save(wav, audio, modele.sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "libvorbis", "-q:a", "4", ogg], check=True)
        if not a.garder_wav:
            os.remove(wav)
        fait += 1
        print(f"✔ {l['id']}  ({l['personnage']})")
    print(f"\nTerminé : {fait} répliques générées, {manque} ignorées faute de voix de référence.")


if __name__ == "__main__":
    principal()
