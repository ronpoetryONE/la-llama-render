"""Música original por síntesis: evoluciona con los doce capítulos. uso: musica.py <salida.wav>"""
import functools, json, sys, numpy as np, soundfile as sf
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
SR = 48000; T = json.load(open("voz/tiempos.json")); C = {int(k): v for k, v in T["capitulos"].items()}; FIN = C[12]["fin"]
N = int((FIN + 6) * SR); L = np.zeros((N, 2)); RV = np.zeros((N, 2)); G = np.random.default_rng(47)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def pon(x, t, g=1., pan=0., rev=.4):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[:N - i] * g; a = (pan + 1) * np.pi / 4; s = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2; L[i:i + len(x)] += s * (1 - rev * .5); RV[i:i + len(x)] += s * rev
def env(n, a, r):
    e = np.ones(n); a = min(n, int(a * SR)); r = min(n, int(r * SR)); e[:a] = .5 - .5 * np.cos(np.linspace(0, np.pi, a)); e[n - r:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, r)); return e
def colchon(m, d, br=.5):
    """cuerdas suaves: parciales con batido lento"""
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n); f = hz(m)
    for k in range(1, 9):
        for dt in (-.0016, .0021): x += np.sin(2 * np.pi * f * k * (1 + dt * (1 + .2 * k)) * t + G.uniform(0, 6.28)) * br ** (k - 1) / k * (1 + .25 * np.sin(2 * np.pi * (.07 + .03 * k) * t + G.uniform(0, 6)))
    return x * env(n, min(2.2, d * .4), min(2.6, d * .45)) * .16
@functools.lru_cache(None)
def cuerda(m, d=3., br=.5):
    """cuerda pulsada (Karplus-Strong)"""
    f = hz(m); p = SR / f; P = int(p); n = int(d * SR); ex = np.zeros(n); ru = G.uniform(-1, 1, P); ru = lfilter([1 - (1 - br) * .8], [1, -(1 - br) * .8], ru); ex[:P] = ru - ru.mean(); a = np.zeros(P + 2); g = .5 ** (1 / (f * max(.5, 2.2 - m / 70)))
    fr = p - P; a[0] = 1; a[P] = -g * (1 - fr) * .5 - g * .25; a[P - 1] = -g * .25; a[P + 1] = -g * fr * .5
    x = lfilter([1.], a, ex); x = x / (np.abs(x).max() + 1e-9); return x * env(n, .001, d * .5) * .32
@functools.lru_cache(None)
def campana(m, d=4., br=1.):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m); x = np.sin(2 * np.pi * f * t + 1.6 * br * np.exp(-t * 3) * np.sin(2 * np.pi * f * 2.0 * t)) * np.exp(-t * 1.5) + .35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 3.2); return x * env(n, .004, d * .3) * .20
@functools.lru_cache(None)
def tecla(m, d=3.5, v=1.):
    """piano de fieltro"""
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m); x = sum(np.sin(2 * np.pi * f * k * np.sqrt(1 + .0004 * k * k) * t) * np.exp(-t * (.7 + .55 * k + m / 90)) * v ** k / k ** 1.5 for k in range(1, 8)); go = sosfilt(butter(2, [200, 900], "band", fs=SR, output="sos"), G.normal(size=n)) * np.exp(-t * 70) * .10
    return (x + go) * env(n, .003, d * .3) * .24
@functools.lru_cache(None)
def bajo(m, d): n = int(d * SR); t = np.arange(n) / SR; f = hz(m); return (np.sin(2 * np.pi * f * t) + .28 * np.sin(4 * np.pi * f * t) * np.exp(-t)) * env(n, .05, d * .5) * .30
@functools.lru_cache(None)
def latido(): n = int(.5 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * (46 * t + 5 * (1 - np.exp(-t * 26)))) * np.exp(-t * 9) * .55
def tic(): n = int(.06 * SR); return sosfilt(butter(2, [2400, 6000], "band", fs=SR, output="sos"), G.normal(size=n)) * np.exp(-np.arange(n) / SR * 110) * .16
# acordes por capítulo (MIDI), de re menor hacia re mayor
A = dict(Dm=[50, 57, 65, 69, 76], Bb=[46, 53, 62, 65, 69], F=[41, 57, 60, 65, 67], C=[48, 55, 64, 67, 74], Gm=[43, 55, 62, 70, 74], Am=[45, 57, 60, 64, 71], G=[43, 59, 62, 67, 74], D=[50, 57, 66, 69, 76], Bm=[47, 54, 62, 66, 73], A7=[45, 55, 61, 64, 69], Em=[52, 59, 67, 71, 74], Fs=[42, 57, 61, 64, 69], Asus=[45, 57, 62, 64, 69], Gmaj=[43, 55, 59, 66, 69])
PL = {1: "Dm Bb F C Dm Bb Gm Asus", 2: "Dm Dm Bb C Dm F Gm Am", 3: "F C Dm Bb F C G D", 4: "Dm F Bb C", 5: "Dm Am Bb Am", 6: "Bb F Gm Dm Bb F C D", 7: "Dm Bb F C", 8: "Gm Dm Bb F Gm Dm Asus A7", 9: "D Bm G Asus D Fs G Em", 10: "G D Em Bm G D Asus D", 11: "Gmaj Fs Bm Em Gmaj D Asus Bm", 12: "Dm Bb F C G Bm Em Asus D G D D"}
DENS = {1: .5, 2: .7, 3: .7, 4: .75, 5: .8, 6: .6, 7: .85, 8: .6, 9: .9, 10: .85, 11: .8, 12: .9}
def capitulo(c):
    global L, RV, G
    L = np.zeros((N, 2)); RV = np.zeros((N, 2)); G = np.random.default_rng(47 + c)
    t0, t1 = C[c]["ini"], C[c]["fin"]; D_ = t1 - t0; nb = max(2, round(D_ / 5.2)); bar = D_ / nb; pro = PL[c].split()
    if c == 12: pro = [pro[min(len(pro) - 1, int(i * len(pro) / nb))] for i in range(nb)]
    for b in range(nb):
        t = t0 + b * bar; ac = A[pro[b % len(pro)]]; av = b / max(1, nb - 1); q = bar / 8; ult = c == 12 and b >= nb - 1
        for j, m in enumerate(ac[1:4 if c in (1, 5, 8) else 5]): pon(colchon(m, bar * 1.42 + (3 if ult else 0), .34 if c == 5 else .46), t - .3, .5 + .15 * av, (-.5, .45, -.2, .3)[j], .6)
        pon(bajo(ac[0] - (12 if ac[0] > 45 else 0) + 0, bar * 1.05), t, .55 if c not in (1, 8) else .35, 0, .15)
        ar = ac[1:] + [ac[2] + 12]
        if c == 1:      # motivo de las fichas: notas que caen una tras otra
            for i, k in enumerate((4, 3, 2, 1)): pon(tecla(ac[k] + 12, 3.2, .7), t + bar * .25 + i * q * .55, .55 * .86 ** i, -.4 + .25 * i, .55)
        elif c == 2:    # avance parejo, en una sola dirección
            for i in range(8): pon(cuerda(ar[i % 5] + (12 if i > 4 else 0), 2.2, .35), t + i * q, .34 + .1 * (i == 0), -.6 + .16 * i, .4)
        elif c == 3:    # crecimiento: cada compás suma una nota
            for i in range(1 + int(av * 7)): pon(cuerda(ar[(i * 2) % 5] + 12 * (i % 3 == 2), 2.8, round(.3 + .25 * av, 1)), t + i * q, .34, .5 * (-1) ** i, .5)
            if b % 2: pon(campana(ac[4] + 12, 4, .6), t + bar * .5, .35, .3, .7)
        elif c == 4:    # cuatro causas: cuatro voces que entran de a una
            v = min(4, 1 + b // max(1, nb // 5))
            for i in range(8):
                if v >= 1 and i % 4 == 0: pon(cuerda(ac[1], 3, .3), t + i * q, .42, -.5, .4)
                if v >= 2 and i % 4 == 1: pon(tecla(ac[2], 3, .6), t + i * q, .42, -.15, .45)
                if v >= 3 and i % 4 == 2: pon(cuerda(ac[3] + 12, 2.6, .5), t + i * q, .32, .2, .45)
                if v >= 4 and i % 4 == 3: pon(campana(ac[4] + 12, 3.4, .7), t + i * q, .34, .5, .7)
        elif c == 5:    # mecanismo exacto; la voz aguda desaparece
            for i in range(16): pon(tic(), t + i * q / 2, .55 + .3 * (i % 4 == 0), .4 * (-1) ** i, .15)
            for i in range(8): pon(cuerda(ac[1 + (i % 2)] + 0, 1.2, .25), t + i * q, .36, -.3 + .6 * (i % 2), .25)
            if av < .45: pon(campana(ac[4] + 12, 4, .6), t + bar * .5, .4 * (1 - av * 2.2), .4, .8)
        elif c == 6:    # respiración y latido
            for i in (0, .42): pon(latido(), t + i, .40, 0, .2); pon(latido(), t + bar / 2 + i, .34, 0, .2)
            for i in (1, 3, 4, 6): pon(tecla(ar[i % 5] + 12, 3.6, .55), t + i * q, .36, .5 * np.sin(i), .6)
        elif c == 7:    # canon circular de cuatro notas: a b c d y vuelve
            mo = [ac[1], ac[2], ac[3], ac[2]]
            for i in range(8):
                pon(cuerda(mo[i % 4] + 12, 2.4, .4), t + i * q, .38, np.cos(i * np.pi / 2) * .7, .45)
                if av > .3: pon(tecla(mo[(i + 2) % 4] + 24, 2.4, .5), t + (i + .5) * q, .22 * av, -np.cos(i * np.pi / 2) * .7, .6)
        elif c == 8:    # el motivo y su espejo
            for i, k in enumerate((1, 2, 3, 4)): pon(tecla(ac[k] + 12, 3.4, .6), t + i * q, .40, -.55, .5); pon(tecla(ac[5 - k if k < 5 else 1] + 12, 3.4, .5), t + bar / 2 + i * q, .32, .55, .7)
        elif c == 9:    # tres niveles que se suman
            for i in range(8): pon(cuerda(ar[(i * 3) % 5] + 12, 2.6, round(.35 + .2 * av, 1)), t + i * q, .30 + .08 * av, .6 * np.sin(i * 1.3), .45)
            for i in (0, .42): pon(latido(), t + i, .32, 0, .2)
            if av > .35 and b % 2 == 0:
                for i, k in enumerate((2, 4, 3)): pon(campana(ac[k] + 12, 4.5, .7), t + (1 + 2 * i) * q, .30, -.4 + .4 * i, .75)
            if av > .68:
                for i in range(4): pon(tecla(ac[1 + i] + 12, 3.2, .7), t + (2 * i + .5) * q, .30, .4 - .25 * i, .5)
        elif c == 10:
            for i in range(8): pon(tecla(ar[[0, 2, 3, 4, 2, 3, 5 - 1, 1][i]] + 12, 3.2, .65), t + i * q, .34, .5 * np.cos(i), .5)
            pon(cuerda(ac[1], 4, .4), t, .4, -.3, .4)
        elif c == 11:   # muchas voces a la vez, cada una con su pulso
            for z, (n_, k) in enumerate(((3, 1), (4, 2), (5, 3), (7, 4))):
                if z <= 1 + av * 4:
                    for i in range(n_): pon((campana, tecla)[z % 2](ac[k] + 12, 3.2, .6), t + i * bar / n_, .24, -.75 + .5 * z, .7)
        else:           # vuelven las fichas, ahora en círculo
            for i in range(8): pon(tecla(ar[[4, 3, 2, 1, 2, 3, 4, 3][i]] + 12, 3.4, round(.6 + .1 * av, 1)), t + i * q, .36, np.sin(i * np.pi / 4) * .7, .55)
            if av > .5: pon(campana(ac[4] + 12, 5, .6), t + bar * .5, .34, .2, .8); pon(cuerda(ac[1], 4, .4), t, .4, -.3, .4)
    q0 = max(0, int((t0 - 2) * SR)); q1 = min(N, int((t1 + 14) * SR)); return q0, L[q0:q1], RV[q0:q1]
import multiprocessing as mp
with mp.Pool() as p:
    for q0, a, b in p.imap(capitulo, range(1, 13)): L[q0:q0 + len(a)] += a; RV[q0:q0 + len(b)] += b
# reverberación sintética
n = int(3.4 * SR); t = np.arange(n) / SR; ir = G.normal(size=(n, 2)) * (np.exp(-t * 2.0) * np.clip(t / .02, 0, 1))[:, None]; ir = sosfilt(butter(2, [180, 5200], "band", fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
R = np.stack([fftconvolve(RV[:, i], ir[:, i])[:N] for i in (0, 1)], 1); x = L + .75 * R
# hueco en la zona de la voz y techo suave
x = x - .45 * sosfilt(butter(1, [900, 3600], "band", fs=SR, output="sos"), x, axis=0); x = sosfilt(butter(2, 32, "high", fs=SR, output="sos"), x, axis=0)
f = int((FIN) * SR); x = x[:f]; e = np.ones(f); a = int(1.2 * SR); e[:a] = np.linspace(0, 1, a) ** 1.5; r = int(4.5 * SR); e[-r:] = np.linspace(1, 0, r) ** 1.4; x *= e[:, None]
x = np.tanh(x / np.percentile(np.abs(x), 99.9) * .8) * .5; sf.write(sys.argv[1], x, SR, subtype="PCM_24"); print("música", f / SR, "s")
