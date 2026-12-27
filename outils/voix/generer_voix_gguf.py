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
# Voix à TIMBRE conservé mais INTONATION nouvelle : l'empreinte du locuteur (.spk) vient de la voix actuelle ; le « jeu » (rythme, diction)
# vient d'une référence VoiceDesign décrite par EMOTIONS[voix] (codes .rvq + texte). PROSODIE : voix -> voix dont on garde le timbre.
PROSODIE = {"sokhna_menace": "sokhna_menace", "sokhna_incant": "sokhna_menace"}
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
    pro = [n for n in noms if n in PROSODIE]
    noms = sorted({n for n in noms if n not in PROSODIE} | {PROSODIE[n] for n in pro})   # timbres à restaurer / encoder

    neuves = {x.strip() for x in a.redessiner.split(",") if x.strip()}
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

    import re as _re, numpy as _np, soundfile as _sf
    RYTHME = 0.96                          # débit de chaque morceau (1 = normal) : hauteur et timbre inchangés
    PAUSES = {",": 0.30, ";": 0.40, ":": 0.50, ".": 0.65, "?": 0.65, "!": 0.55, "…": 0.50}
    def _nettoyer(w, sr):
        """Chaque morceau brut commence par un « clac » de 20-40 ms puis un souffle très bas : on coupe le clac, on rogne le silence
        (fenêtres de 20 ms sous -40 dB) au début et à la fin, et on ajoute de courts fondus."""
        w = w[int(sr * 0.08):]
        h = int(sr * 0.02)
        niv = [20 * _np.log10(_np.sqrt(_np.mean(w[i:i + h] ** 2)) + 1e-9) for i in range(0, max(1, len(w) - h), h)]
        ok = [i for i, v in enumerate(niv) if v > -40]
        if not ok:
            return w
        d, f = max(0, ok[0] * h - int(sr * 0.02)), min(len(w), (ok[-1] + 1) * h + int(sr * 0.05))
        w = w[d:f].copy()
        fi, fo = int(sr * 0.02), int(sr * 0.08)
        w[:fi] *= _np.linspace(0, 1, fi); w[-fo:] *= _np.linspace(1, 0, min(fo, len(w)))[-len(w[-fo:]):]
        return w
    def dire_par_etapes(texte, spk, sortie, graine):
        """Sokhna parle étape par étape : un morceau de phrase à la fois, débit lent, vrai silence entre les morceaux."""
        morceaux = _re.findall(r"[^,;:.?!…]+[,;:.?!…]*", texte)
        audio, sr = [], SR
        for i, m in enumerate(morceaux):
            m = m.strip()
            if not _re.search(r"\w", m):
                continue
            import hashlib
            os.makedirs(os.path.join(a.refs, "segs"), exist_ok=True)
            cle = hashlib.md5((m + str(graine) + str(bool(os.environ.get("SOKHNA_ICL"))) + spk).encode()).hexdigest()[:12]
            brut = os.path.join(a.refs, "segs", cle + ".wav")      # morceau brut gardé : on peut régler le nettoyage sans tout régénérer
            if not os.path.exists(brut):
                with open("_seg.txt", "w", encoding="utf-8") as f:
                    f.write(m)
                icl = []
                if os.environ.get("SOKHNA_ICL"):      # on garde aussi le jeu de la référence actuelle (timbre exact)
                    b = spk[:-4]
                    icl = ["--ref-rvq", b + ".rvq", "--ref-text", os.path.join(a.refs, PROSODIE["sokhna_menace"] + ".txt")]
                sh([tts, "--model", m_base, "--codec", m_codec, "--ref-spk", spk, *icl, "--lang", "French", "--seed", str(graine),
                    "-o", brut], stdin=open("_seg.txt", encoding="utf-8"), stdout=subprocess.DEVNULL)
            w, sr = _sf.read(brut)
            w = _nettoyer(w, sr)
            _sf.write("_seg_n.wav", w, sr)
            sh(["ffmpeg", "-v", "error", "-y", "-i", "_seg_n.wav", "-af", f"atempo={RYTHME}", "_seg_l.wav"])
            w, sr = _sf.read("_seg_l.wav")
            audio.append(w)
            fin = m[-1] if m[-1] in PAUSES else ","
            audio.append(_np.zeros(int(sr * PAUSES[fin])))
        _sf.write(sortie, _np.concatenate(audio[:-1] if audio else [_np.zeros(1)]), sr)
    for k, l in enumerate(a_faire, 1):
        n = G.ALIAS.get(l["voix"], l["voix"])
        base = os.path.join(a.refs, n + "_24k")
        tref = texte_ref(n)
        if n in PROSODIE:        # timbre de la voix actuelle seul ; diction segmentée (voir dire_par_etapes)
            wav = os.path.join(a.sortie, l["id"] + ".wav")
            try:
                dire_par_etapes(G.prononcer(l["texte"]).replace("\n", " "), os.path.join(a.refs, PROSODIE[n] + "_24k.spk"), wav, a.seed)
                cmd = ["ffmpeg", "-v", "error", "-y", "-i", wav]
                if n in G.EFFETS:
                    cmd += ["-filter_complex", G.EFFETS[n].format(sr=SR)]
                sh(cmd + ["-c:a", "libvorbis", "-q:a", "4", wav[:-4] + ".ogg"])
                os.remove(wav)
                print(f"[{k}/{len(a_faire)}] {l['id']} ({n})", flush=True)
            except Exception as e:
                print(f"[{k}/{len(a_faire)}] ECHEC {l['id']} : {e}", flush=True)
            continue
        spk, rvq = base + ".spk", base + ".rvq"
        if tref is None:
            tref = os.path.join(a.refs, n + ".txt"); open(tref, "w", encoding="utf-8").write(G.REF_TEXT)
        wav = os.path.join(a.sortie, l["id"] + ".wav")
        with open("_t.txt", "w", encoding="utf-8") as f:
            f.write(G.prononcer(l["texte"]).replace("\n", " "))
        try:
            with open("_t.txt", encoding="utf-8") as fin:
                sh([tts, "--model", m_base, "--codec", m_codec, "--ref-spk", spk, "--ref-rvq", rvq,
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
