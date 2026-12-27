"""Une las tomas elegidas (voz/eleccion.json) en doce capítulos, con las pausas del guion ajustadas al rango humano, y escribe voz/tiempos.json.
uso: montar.py <carpeta de audios> <carpeta de mediciones>  → voz/narracion/capNN.flac"""
import sys, json, glob, os, subprocess, numpy as np, soundfile as sf, librosa
AUD, MED = sys.argv[1:3]; G = json.load(open("guion/guion.json")); E = json.load(open("voz/eleccion.json")); SR = 48000
def lee(t):
    d = {}
    for f in glob.glob(f"{MED}/**/*{t}*/*.json", recursive=True): d.update(json.load(open(f)))
    return d
AC, AL = lee("acustica"), lee("alinear"); RUTA = {os.path.basename(f): f for f in glob.glob(AUD + "/**/*.wav", recursive=True)}
VOL = dict(calma=-.8, curiosidad=.4, asombro=-.2, duda=-1.2, énfasis=1.4)   # dB respecto de la media: la interpretación, no una nivelación plana
CEDE = 14.0; ENTRA = .8
def activo(y, sr):
    h = int(.01 * sr); e = 20 * np.log10(librosa.feature.rms(y=y, frame_length=2 * h, hop_length=h)[0] + 1e-7); return 10 * np.log10(np.mean(10 ** (e[e > e.max() - 32] / 10)))
def pausas(y, sr):   # la misma cuenta que medir/acustica.py
    h = int(.01 * sr); e = librosa.feature.rms(y=y, frame_length=2 * h, hop_length=h)[0]; db = 20 * np.log10(e + 1e-7); v = db > np.percentile(db, 97) - 32; k = np.where(v)[0]; r = []; i = k[0]
    while i <= k[-1]:
        if v[i]: i += 1; continue
        j = i
        while not v[j]: j += 1
        if j - i >= 15: r.append((j - i) * .01)
        i = j
    return r, (k[-1] - k[0]) * .01
def frase(f):
    n = E[f["id"]]; y, sr = sf.read(RUTA[n], dtype="float32"); a, b = max(0, AC[n]["ini"] - .07), min(len(y) / sr, AC[n]["fin"] + .16); y = y[int(a * sr):int(b * sr)]
    y = librosa.resample(y, orig_sr=sr, target_sr=SR, res_type="soxr_vhq"); y *= 10 ** ((-20 + VOL[f["emocion"]] - activo(y, SR)) / 20)
    p, q = int(.02 * SR), int(.09 * SR); y[:p] *= np.linspace(0, 1, p); y[-q:] *= np.linspace(1, 0, q) ** 1.5; return y, a, AL[n]["palabras"], AC[n]["ini"], AC[n]["fin"]
os.makedirs("voz/narracion", exist_ok=True); T = 0.; C = {}; FR = {}; todo = []; k0 = json.load(open("voz/pausas.json")) if os.path.exists("voz/pausas.json") else {}
for c in G["capitulos"]:
    L = [f for f in G["frases"] if f["cap"] == c["n"]]; X = [frase(f) for f in L]; k = k0.get(str(c["n"]), 1.)
    while True:
        t = ENTRA; P = []
        for f, x in zip(L, X): P.append(t); t += len(x[0]) / SR + max(.12, f["pausa"] * k - .23)
        # respiro musical entre capítulos: ahí se completa la transición de la imagen
        t += 2.4; t += CEDE if c["n"] == 12 else 0; t = np.ceil(t * 30) / 30; y = np.zeros(int(round(t * SR)), "float32")
        for p, x in zip(P, X): i = int(round(p * SR)); y[i:i + len(x[0])] += x[0]
        ps, tot = pausas(y, SR); prop = sum(ps) / tot
        if (prop <= .205 and np.median(ps) <= .455 and 60 * len(ps) / tot <= 33) or k < .3: break
        k -= .03
    print(f"cap {c['n']:2d} {t:6.1f} s  escala de pausa {k:.2f}  proporción {prop:.3f}  mediana {np.median(ps):.2f}  máx {max(ps):.2f}  por minuto {60*len(ps)/tot:.1f}")
    for f, p, x in zip(L, P, X):
        ws = [[w, round(T + p + a - x[1], 3), round(T + p + b - x[1], 3)] for w, (a, b, _) in zip(f["texto"].split(), x[2])]; FR[f["id"]] = dict(ini=round(T + p + x[3] - x[1], 3), fin=round(T + p + x[4] - x[1], 3), palabras=ws)
    C[c["n"]] = dict(ini=round(T, 4), fin=round(T + t, 4)); T += t; todo.append(y)
Y = np.concatenate(todo); sf.write("/tmp/_n.wav", Y, SR, subtype="FLOAT")
def mide(p): s = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; s = s[s.rindex("Summary"):]; return float(s.split("I:")[1].split()[0]), float(s.split("Peak:")[1].split()[0])
I, pk = mide("/tmp/_n.wav"); print("antes", I, pk)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/_n.wav", "-af", f"volume={-16 - I}dB,aresample=192000:resampler=soxr,alimiter=limit=0.82:attack=4:release=60:level=0:latency=1,aresample=48000:resampler=soxr", "-c:a", "pcm_f32le", "/tmp/_m.wav"], check=True)
I, pk = mide("/tmp/_m.wav"); print("narración", I, "LUFS, pico", pk, "dBTP, dura", round(T, 2)); Z, _ = sf.read("/tmp/_m.wav", dtype="float32"); i = 0
for c, y in zip(G["capitulos"], todo): sf.write(f"voz/narracion/cap{c['n']:02d}.flac", Z[i:i + len(y)], SR, subtype="PCM_24"); i += len(y)
json.dump(dict(capitulos=C, frases=FR), open("voz/tiempos.json", "w"), ensure_ascii=False)
