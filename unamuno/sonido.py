"""Música original por síntesis y roce de tiza en cada trazo, mezclados bajo la voz. uso: sonido.py <cap> <voz.flac> <tiempos.json> <salida.wav> <medidas.json>"""
import sys, json, functools, subprocess, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve; from scipy.ndimage import gaussian_filter1d, maximum_filter1d
sys.path.insert(0, "unamuno"); import motor
n, fv, tj, out, med = int(sys.argv[1]), *sys.argv[2:6]; SR = 48000; V, _ = sf.read(fv, dtype="float32"); N = len(V); G = np.random.default_rng(100 + n); D = N / SR; J = json.load(open(tj))
M = np.zeros((N, 2), "float32"); R = np.zeros((N, 2), "float32"); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def pon(B, x, t, g=1., pan=0.):
    i = int(t * SR)
    if 0 <= i < N: x = x[:N - i]; a = (pan + 1) * np.pi / 4; B[i:i + len(x), 0] += x * g * np.cos(a); B[i:i + len(x), 1] += x * g * np.sin(a)
@functools.lru_cache(None)
def piano(m):   # piano de fieltro
    t = np.arange(int(5.5 * SR)) / SR; f = hz(m); x = sum(np.sin(6.2832 * f * k * np.sqrt(1 + 2.5e-4 * k * k) * t) * np.exp(-t * (.55 + .32 * k) * (1 + (m - 50) / 60)) * a for k, a in enumerate((1, .42, .17, .08, .03), 1)); return (x * np.minimum(1, t / .012) * np.minimum(1, (5.5 - t) / .5)).astype("float32") * .2
@functools.lru_cache(None)
def cuerda(m, d):   # cuerdas graves, con ataque lento
    t = np.arange(int(d * SR)) / SR; f = hz(m); x = sum(np.sin(6.2832 * f * z * k * t + .9 * np.sin(6.2832 * 4.6 * t + k) * .06 * k) / k ** 1.7 for z in (.9985, 1.0016) for k in range(1, 6)); e = np.minimum(1, t / (d * .38)) * np.minimum(1, (d - t) / (d * .42)); return (x * np.sin(np.pi / 2 * np.clip(e, 0, 1)) ** 2).astype("float32") * .07
TON = [50, 45, 52, 48, 43, 47, 53, 50, 55, 46, 48, 50][n - 1]; MODO = [(0, 2, 3, 5, 7, 9, 10), (0, 2, 3, 5, 7, 8, 10), (0, 2, 4, 5, 7, 9, 11), (0, 1, 3, 5, 7, 8, 10), (0, 2, 4, 5, 7, 9, 10)]; t = .4; sec = 0
gra = lambda M_, g: TON + 12 * (g // 7) + M_[g % 7]
while t < D - 9:   # secciones de 4 a 6 minutos, cada una con su modo, densidad y un respiro de silencio
    mo = MODO[(n + sec * 2) % (5 if sec % 3 == 2 else 4)]; lar = min(D - 6 - t, G.uniform(230, 350)); fin = t + lar; den = [.5, .8, .35, .65][sec % 4]; ac = [[0, 3, 4, 0], [0, 5, 2, 4], [0, 2, 5, 3], [0, 6, 3, 4]][(n + sec) % 4]; i = 0; mel = 9
    while t < fin:
        d = G.uniform(8.5, 11.5); r = ac[i % 4]; pon(R, cuerda(gra(mo, r) - 12, 14.), t, .9, -.15)
        for q, p in ((r + 2, .35), (r + 4, -.35)): pon(R, cuerda(gra(mo, q), 13.), t + G.uniform(0, .8), .55, p)
        pon(M, piano(gra(mo, r) - 12), t + .05, .8, -.1)
        for k in range(int(G.poisson(5 * den)) + 1): mel = int(np.clip(mel + G.integers(-2, 3), 6, 15)); g = min([r + 7, r + 9, r + 11], key=lambda z: abs(z - mel)) if k % 2 == 0 else mel; pon(M, piano(gra(mo, g)), t + 1.1 + d * .88 * (k + G.uniform(0, .5)) / 6, G.uniform(.4, .8), G.uniform(-.4, .4))
        t += d; i += 1
    t += G.uniform(14, 26); sec += 1
ir = G.normal(size=(int(3.2 * SR), 2)) * np.exp(-np.arange(int(3.2 * SR)) / SR * 2.1)[:, None]; ir = sosfilt(butter(1, [180, 3800], "band", fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0)); B = 60 * SR; X = M + R
for a in range(0, N, B):   # reverberación por bloques
    for c in (0, 1): y = fftconvolve(X[a:a + B, c], ir[:, c])[:N - a].astype("float32"); M[a:a + len(y), c] += .38 * y
M += R; del R, X
C = motor.Capitulo(n, tj, f"unamuno/guion/cap{n:02d}.txt"); E = np.zeros((N, 2), "float32")
def tiza(d): t = np.arange(int(d * SR)) / SR; return sosfilt(butter(2, [1700, 6200], "band", fs=SR, output="sos"), G.normal(size=len(t))) * (.45 + .55 * np.abs(np.sin(6.28 * G.uniform(2.6, 4.2) * t + G.uniform(0, 3)))) * np.sin(np.pi * t / d) ** .6 * .1
TZ = [[tiza(d).astype("float32") for _ in range(7)] for d in (.35, .6, .95)]
for v in C.V:
    for e in motor.plano(v["filas"]): pon(E, TZ[0 if e.tipo in ("t", "rel") else 2 if e.tipo in ("r", "cont") else 1][G.integers(7)], e.t - .04, G.uniform(.6, 1), float(np.clip(e.x / 300, -.6, .6)))
tmp = os.path.dirname(out) or "."
def lufs(x, pico=False):
    p = f"{tmp}/_m.wav"; sf.write(p, x, SR, subtype="FLOAT"); s = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true" if pico else "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; s = s[s.rindex("Summary"):]; os.remove(p); return float(s.split("I:")[1].split()[0]), float(s.split("Peak:")[1].split()[0]) if pico else None
v2 = np.stack([V, V], 1) * .7071; Lv = lufs(v2)[0]; M *= 10 ** ((Lv - 12.5 - lufs(M)[0]) / 20); h = 480; e = np.sqrt(np.add.reduceat(V ** 2, np.arange(0, N, h)) / h); hab = maximum_filter1d((e > 10 ** (-45 / 20)).astype(float), 60); g = 10 ** (-6.5 * gaussian_filter1d(hab, 30) / 20)
M *= np.interp(np.arange(N), np.arange(len(g)) * h, g)[:, None].astype("float32"); f = np.minimum(1, np.minimum(np.arange(N) / SR / 1.2, (N - np.arange(N)) / SR / 3)).astype("float32")[:, None]; M *= f; E *= 10 ** ((Lv - 25 - lufs(E)[0]) / 20)
on = np.repeat(hab > 0, h)[:N]; r = dict(cap=n, musica_bajo_voz=round(Lv - lufs(M[on])[0], 2)); X = v2 + M + E; del M, E; sf.write(out + ".x.wav", X, SR, subtype="FLOAT"); g = -16 - lufs(X)[0]; del X
for _ in range(3):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".x.wav", "-af", f"volume={g}dB,aresample=192000:resampler=soxr,alimiter=limit=0.8:attack=4:release=70:level=0:latency=1,aresample=48000:resampler=soxr", "-c:a", "pcm_s24le", out], check=True); I, p = lufs(sf.read(out, dtype="float32")[0], True)
    if abs(I + 16) < .15: break
    g += -16 - I
os.remove(out + ".x.wav"); r.update(lufs=I, pico_dbtp=p, dura=N / SR); json.dump(r, open(med, "w")); print(r)
