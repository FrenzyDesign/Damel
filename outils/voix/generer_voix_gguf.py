"""Même rôle que generer_voix_clone.py, mais SANS GPU : Qwen3-TTS en GGUF via qwentts.cpp (CPU).
Les références sont les mêmes (restaurées depuis les répliques déjà publiées) ; les voix sans référence (ex. damel_mort)
sont dessinées avec VoiceDesign. Sortie : <sortie>/<id>.ogg (les fichiers déjà faits sont ignorés).

Usage (Colab CPU) : python generer_voix_gguf.py --bin qwentts.cpp/build --modeles qwentts.cpp/models --csv repliques.csv repliques_combat.csv --filtre @a_refaire_fin3_A.txt --sortie voix_fin3_A
"""
import argparse, csv, os, subprocess, sys, types, importlib.util

# On réutilise les constantes et la prononciation du script GPU sans avoir torch ni qwen_tts.
sys.modules.setdefault("torch", types.ModuleType("torch"))
_q = types.ModuleType("qwen_tts"); _q.Qwen3TTSModel = None
sys.modules.setdefault("qwen_tts", _q)
_spec = importlib.util.spec_from_file_location("gclone", os.path.join(os.path.dirname(os.path.abspath(__file__)), "generer_voix_clone.py"))
G = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(G)

SR = 24000
# Voix dont on garde le TIMBRE actuel (empreinte du locuteur seule, sans copier la prosodie de la référence) : l'intonation vient du texte et
# des effets (rythme posé, ton éloquent). TIMBRE_DE : voix -> voix dont on emprunte le timbre.
SANS_ICL = {"sokhna_menace", "sokhna_incant"}
TIMBRE_DE = {"sokhna_incant": "sokhna_menace"}
def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bin", required=True); ap.add_argument("--modeles", required=True)
    ap.add_argument("--refs", default="essais"); ap.add_argument("--csv", nargs="+", default=["repliques.csv"])
    ap.add_argument("--filtre", nargs="*", default=[""]); ap.add_argument("--sortie", default="voix_sortie")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--redessiner", default="", help="voix à redessiner (VoiceDesign) au lieu de restaurer leur référence : ex. sokhna_menace,sokhna_incant")
    a = ap.parse_args()
    os.makedirs(a.refs, exist_ok=True); os.makedirs(a.sortie, exist_ok=True)
    tts, codec = os.path.join(a.bin, "qwen-tts"), os.path.join(a.bin, "qwen-codec")
    m_codec = os.path.join(a.modeles, "qwen-tokenizer-12hz-Q8_0.gguf")
    m_base = os.path.join(a.modeles, "qwen-talker-1.7b-base-Q8_0.gguf")
    m_design = os.path.join(a.modeles, "qwen-talker-1.7b-voicedesign-Q8_0.gguf")

    toutes = []
    for f in a.csv:
        with open(f, encoding="utf-8-sig", newline="") as fh:
            toutes += list(csv.DictReader(fh, delimiter=";"))
    filtres = []
    for f in a.filtre:
        filtres += [x.strip() for x in open(f[1:], encoding="utf-8-sig") if x.strip()] if f.startswith("@") else [f]
    print(f"{len(toutes)} lignes CSV, filtres : {len(filtres)} (ex. {filtres[:2]})", flush=True)
    lignes = [l for l in toutes if l["voix"] and any(l["id"].startswith(f) for f in filtres or [""])]
    a_faire = [l for l in lignes if not os.path.exists(os.path.join(a.sortie, l["id"] + ".ogg"))]
    print(f"{len(lignes)} répliques demandées, {len(a_faire)} à générer", flush=True)
    noms = sorted({G.ALIAS.get(l["voix"], l["voix"]) for l in a_faire})

    neuves = {x.strip() for x in a.redessiner.split(",") if x.strip()}
    import shutil
    for n in noms:   # timbre emprunté à une autre voix (ex. incantation = timbre de Sokhna)
        src = TIMBRE_DE.get(n)
        if src:
            if not os.path.exists(os.path.join(a.refs, src + ".wav")):
                G.restaurer_ref(src, a.csv, a.refs)
            for ext in (".wav", ".txt"):
                if os.path.exists(os.path.join(a.refs, src + ext)):
                    shutil.copyfile(os.path.join(a.refs, src + ext), os.path.join(a.refs, n + ext))
    for n in noms:   # références : réplique déjà publiée de cette voix (sauf les voix à redessiner)
        if n not in neuves and not os.path.exists(os.path.join(a.refs, n + ".wav")):
            G.restaurer_ref(n, a.csv, a.refs)
    for n in noms:   # voix sans référence : dessinée (VoiceDesign)
        w = os.path.join(a.refs, n + ".wav")
        if os.path.exists(w):
            continue
        print("Voix à dessiner :", n, flush=True)
        if n in G.EMOTIONS:
            suite, ref = G.EMOTIONS[n]; desc = G.DESCRIPTIONS[n.split("_")[0]] + suite
        else:
            ref, desc = G.REF_TEXT, G.DESCRIPTIONS[n]
        open(os.path.join(a.refs, n + ".txt"), "w", encoding="utf-8").write(ref)
        open("_ref.txt", "w", encoding="utf-8").write(ref)
        with open("_ref.txt", encoding="utf-8") as fin:
            sh([tts, "--model", m_design, "--codec", m_codec, "--lang", "French", "--seed", str(a.seed), "--instruct", desc,
                "-o", w], stdin=fin)
    for n in noms:   # encodage des références (.spk / .rvq)
        w24 = os.path.join(a.refs, n + "_24k.wav")
        if not os.path.exists(w24):
            sh(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(a.refs, n + ".wav"), "-ar", str(SR), "-ac", "1", w24])
            sh([codec, "--model", m_codec, "--talker", m_base, "-i", w24], stdout=subprocess.DEVNULL)
    def texte_ref(n):
        t = os.path.join(a.refs, n + ".txt")
        return t if os.path.exists(t) else None

    for k, l in enumerate(a_faire, 1):
        n = G.ALIAS.get(l["voix"], l["voix"])
        base = os.path.join(a.refs, n + "_24k")
        tref = texte_ref(n)
        if tref is None:
            tref = os.path.join(a.refs, n + ".txt"); open(tref, "w", encoding="utf-8").write(G.REF_TEXT)
        wav = os.path.join(a.sortie, l["id"] + ".wav")
        with open("_t.txt", "w", encoding="utf-8") as f:
            txt = G.prononcer(l["texte"]).replace("\n", " ")
            if n in SANS_ICL:        # diction de sorcière : pauses marquées après chaque virgule, point et deux-points
                txt = txt.replace(", ", ", … ").replace(" : ", " : … ").replace(". ", ". … ").replace("? ", "? … ").replace("! ", "! … ")
            f.write(txt)
        try:
            with open("_t.txt", encoding="utf-8") as fin:
                if n in SANS_ICL:       # timbre seul : l'intonation n'est pas recopiée de la référence
                    sh([tts, "--model", m_base, "--codec", m_codec, "--ref-spk", base + ".spk",
                        "--lang", "French", "--seed", str(a.seed), "-o", wav], stdin=fin, stdout=subprocess.DEVNULL)
                else:
                    sh([tts, "--model", m_base, "--codec", m_codec, "--ref-spk", base + ".spk", "--ref-rvq", base + ".rvq",
                        "--ref-text", tref, "--lang", "French", "--seed", str(a.seed), "-o", wav], stdin=fin, stdout=subprocess.DEVNULL)
            cmd = ["ffmpeg", "-v", "error", "-y", "-i", wav]
            if n in G.EFFETS:
                cmd += ["-filter_complex", G.EFFETS[n].format(sr=SR)]
            sh(cmd + ["-c:a", "libvorbis", "-q:a", "4", wav[:-4] + ".ogg"])
            os.remove(wav)
            print(f"[{k}/{len(a_faire)}] {l['id']} ({n})", flush=True)
        except Exception as e:
            print(f"[{k}/{len(a_faire)}] ECHEC {l['id']} : {e}", flush=True)
    print("Terminé.")

if __name__ == "__main__":
    main()
