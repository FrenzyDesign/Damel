"""Génère les bruitages de quêtes/forge (synthèse maison : aucun droit d'auteur, rien à créditer).
Usage : python outils/sons/generer_sons_quetes.py   → écrit dans sounds/
Pour les remplacer par d'autres sons, dépose simplement des .wav du même nom dans sounds/."""
import os, wave
import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "sounds")
rng = np.random.default_rng(7)


def env(n, attaque=0.004, tau=0.35):
    t = np.arange(n) / SR
    e = np.exp(-t / tau)
    a = int(attaque * SR)
    e[:a] *= np.linspace(0, 1, a)
    return e


def cloche(f, dur, amp=0.5, tau=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (tau / (1 + 0.6 * i)))
            for i, (r, a) in enumerate([(1, 1), (2.01, .45), (2.76, .3), (4.2, .12)]))
    return amp * s * env(n, tau=1e9) / 1.6


def corne(f, dur, amp=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 7))
    e = np.minimum(1, t / 0.08) * np.exp(-t / (dur * 0.7))
    return amp * s * e / 2


def place(buf, son, debut):
    i = int(debut * SR)
    buf[i:i + len(son)] += son[:len(buf) - i]


def reverb(x, delai=0.045, gain=0.28, n=3):
    y = x.copy()
    for k in range(1, n + 1):
        d = int(delai * k * SR)
        y[d:] += x[:-d] * gain ** k
    return y


def ecrire(nom, x):
    x = x / max(1e-9, np.max(np.abs(x))) * 0.8
    st = np.stack([x, np.roll(x, 90)], 1)                  # léger écart gauche/droite
    with wave.open(os.path.join(OUT, nom + ".wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())
    print("écrit", nom + ".wav", round(len(x) / SR, 2), "s")


def nouvel_objectif():
    b = np.zeros(int(1.3 * SR)); place(b, cloche(659.3, .9, .6, .3), 0); place(b, cloche(987.8, 1.0, .7, .4), 0.16)
    ecrire("nouvel_objectif", reverb(b))


def objectif_complete():
    b = np.zeros(int(1.5 * SR))
    for i, f in enumerate((523.3, 659.3, 784.0)):
        place(b, cloche(f, .7, .55, .22), i * 0.09)
    place(b, cloche(1568, .6, .25, .15), 0.3)
    ecrire("objectif_complete", reverb(b))


def quete_nouvelle():
    b = np.zeros(int(2.0 * SR))
    place(b, corne(293.7, .5, .5), 0); place(b, corne(440.0, 1.0, .55), 0.28)
    place(b, cloche(880, 1.0, .35, .4), 0.34)
    ecrire("quete_nouvelle", reverb(b, .06, .3))


def quete_terminee():
    b = np.zeros(int(3.0 * SR))
    for i, f in enumerate((523.3, 659.3, 784.0, 1046.5)):
        place(b, cloche(f, 1.6, .6, .5), i * 0.13)
    place(b, corne(261.6, 1.8, .45), 0.4); place(b, corne(392.0, 1.8, .35), 0.4)
    ecrire("quete_terminee", reverb(b, .07, .32))


def forge():
    """Quatre coups de marteau sur l'enclume, puis un chuintement de trempe."""
    b = np.zeros(int(4.2 * SR))
    for k, d in enumerate((0.0, 0.7, 1.35, 1.9, 2.6)):
        n = int(1.2 * SR); t = np.arange(n) / SR
        f0 = 880 * (1 + 0.03 * (k % 2))
        frappe = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t / (0.5 / (1 + .5 * i)))
                     for i, (r, a) in enumerate([(1, 1), (2.32, .7), (4.07, .45), (6.7, .25)]))
        clac = rng.standard_normal(n) * np.exp(-t / 0.012) * 1.8
        place(b, (frappe * 0.5 + clac) * env(n, 0.001, 9), d)
    n = int(1.3 * SR); t = np.arange(n) / SR
    chuit = rng.standard_normal(n) * np.exp(-((t - 0.35) ** 2) / 0.08) * 0.35
    k = 40; chuit = np.convolve(chuit, np.ones(k) / k, "same") * 3
    place(b, chuit, 2.9)
    ecrire("forge", reverb(b, .05, .25))


if __name__ == "__main__":
    nouvel_objectif(); objectif_complete(); quete_nouvelle(); quete_terminee(); forge()
