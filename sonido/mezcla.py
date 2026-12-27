"""Mezcla final. uso: mezcla.py <musica.wav> <efectos.wav> <salida.wav>  → también sonido/medidas.json (música y efectos bajo la voz)"""
import sys, glob, json, subprocess, os, numpy as np, soundfile as sf
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
SR = 48000; V = np.concatenate([sf.read(f, dtype="float32")[0] for f in sorted(glob.glob("voz/narracion/cap*.flac"))]); N = len(V)
def lee(p): x, _ = sf.read(p, dtype="float32"); x = x if x.ndim == 2 else np.stack([x, x], 1); return np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
M, E = lee(sys.argv[1]), lee(sys.argv[2]); tmp = os.environ.get("TMPDIR", "/tmp")
def lufs(x, n="t"):
    p = f"{tmp}/_{n}.wav"; sf.write(p, x, SR, subtype="FLOAT"); s = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; s = s[s.rindex("Summary"):]
    return float(s.split("I:")[1].split()[0]), float(s.split("Peak:")[1].split()[0])
v2 = np.stack([V, V], 1) * .7071 * 1.0; Lv, _ = lufs(v2); Lm, _ = lufs(M); M *= 10 ** ((Lv - 11.0 - Lm) / 20)
h = 480; e = np.sqrt(np.add.reduceat(V ** 2, np.arange(0, N, h)) / h); hab = maximum_filter1d((e > 10 ** (-45 / 20)).astype(float), 45); g = 10 ** (-6.5 * gaussian_filter1d(hab, 28) / 20)
M *= np.interp(np.arange(N), np.arange(len(g)) * h, g)[:, None]; Le, _ = lufs(E); E *= 10 ** ((Lv - 25.0 - Le) / 20)
on = np.repeat(hab > 0, h)[:N]; r = dict(voz=Lv, musica_bajo_voz=round(Lv - lufs(M[on])[0], 2), musica_total=round(Lv - lufs(M)[0], 2), efectos=round(Lv - lufs(E)[0], 2))
X = v2 + M + E; sf.write(f"{tmp}/_x.wav", X, SR, subtype="FLOAT"); g = -16 - lufs(X, "x")[0]
for _ in range(3):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{tmp}/_x.wav", "-af", f"volume={g}dB,aresample=192000:resampler=soxr,alimiter=limit=0.80:attack=4:release=70:level=0:latency=1,aresample=48000:resampler=soxr", "-c:a", "pcm_s24le", sys.argv[3]], check=True); Y, _ = sf.read(sys.argv[3], dtype="float32"); I, p = lufs(Y, "y")
    if abs(I + 16) < .15: break
    g += -16 - I
r.update(final_lufs=I, pico_dbtp=p, dura=len(Y) / SR); json.dump(r, open("sonido/medidas.json", "w"), indent=1); print("MEDIDAS", json.dumps(r))
