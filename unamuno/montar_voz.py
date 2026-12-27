"""Une las frases narradas de un capítulo con pausas naturales y escribe unamuno/tiempos/capNN.json y la voz del capítulo (FLAC 48 kHz, -16 LUFS).
uso: montar_voz.py <cap> <carpeta con los audios y datos_*.json> <salida.flac>"""
import sys, json, glob, os, subprocess, zlib, numpy as np, soundfile as sf, librosa
n, D, out = int(sys.argv[1]), sys.argv[2], sys.argv[3]; SR = 48000; M = {}; RU = {}; REH = set(json.load(open("unamuno/rehechas.json"))); H = {f["id"]: f["habla"] for p in json.load(open("unamuno/libro.json"))[n - 1]["parrafos"] for f in p["frases"]}
for d in glob.glob(f"{D}/**/datos_*.json", recursive=True):   # la mejor toma de cada frase; solo valen las que leyeron el texto actual
    for k, v in json.load(open(d)).items():
        a = f"{os.path.dirname(d)}/{k}.flac"
        if k in H and (v["habla"] == H[k] if "habla" in v else k not in REH or "/extra-" in d) and os.path.exists(a) and (k not in M or v["nota"] > M[k]["nota"]): M[k] = v; RU[k] = a
print("con falla:", {k: (v["falla"], v.get("dif")) for k, v in M.items() if v["falla"]})
c = json.load(open("unamuno/libro.json"))[n - 1]; F = [(p, f, i == len(p["frases"]) - 1) for p in c["parrafos"] for i, f in enumerate(p["frases"])]; falta = [f["id"] for _, f, _ in F if f["id"] not in RU]; assert not falta, f"faltan {falta}"
def activo(y):
    h = int(.01 * SR); e = 20 * np.log10(librosa.feature.rms(y=y, frame_length=2 * h, hop_length=h)[0] + 1e-7); return 10 * np.log10(np.mean(10 ** (e[e > e.max() - 32] / 10)))
def toma(f):
    d = M[f["id"]]; y, sr = sf.read(RU[f["id"]], dtype="float32"); a, b = max(0, d["ini"] - .06), min(len(y) / sr, d["fin"] + .14); y = librosa.resample(y[int(a * sr):int(b * sr)], orig_sr=sr, target_sr=SR, res_type="soxr_hq"); y *= 10 ** ((-20 - activo(y)) / 20)
    p, q = int(.015 * SR), int(.07 * SR); y[:p] *= np.linspace(0, 1, p); y[-q:] *= np.linspace(1, 0, q) ** 1.5; return y, a, d
t = 1.6; X = []; T = {}
for p, f, ult in F:
    y, a, d = toma(f); X.append((t, y)); W = [[w, round(t + i - a, 3), round(t + j - a, 3)] for w, i, j, _ in d["palabras"]]; T[f["id"]] = dict(ini=round(t + d["ini"] - a, 3), fin=round(t + d["fin"] - a, 3), palabras=W)
    h = f["habla"]; v = (zlib.crc32(f["id"].encode()) % 100 / 100 - .5) * .12   # la respiración no es un metrónomo
    s = .2 if h[-1] in ",;:" else .5 if h[-1] in "?!" else .46
    if ult: s = 1.5 if p["tipo"] == "titulo" else .95
    if p["tipo"] == "titulo" and not ult: s = 1.0
    t += len(y) / SR + max(.05, s + v - .18)
dur = np.ceil((t + 8) * 30) / 30; Z = np.zeros(int(round(dur * SR)), "float32")
for p, y in X: i = int(round(p * SR)); Z[i:i + len(y)] += y
sf.write(out + ".w.wav", Z, SR, subtype="FLOAT"); mide = lambda p: float(subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("I:", 1)[1].split()[0])
g = -16 - mide(out + ".w.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".w.wav", "-af", f"volume={g}dB,aresample=192000:resampler=soxr,alimiter=limit=0.8:attack=4:release=60:level=0:latency=1,aresample=48000:resampler=soxr", "-sample_fmt", "s32", out], check=True); os.remove(out + ".w.wav")
os.makedirs("unamuno/tiempos", exist_ok=True); json.dump(dict(dur=round(float(dur), 4), frases=T), open(f"unamuno/tiempos/cap{n:02d}.json", "w"), ensure_ascii=False)
q = [M[f["id"]] for _, f, _ in F]; print(f"cap {n}: {dur/60:.1f} min, {len(F)} frases, sonoridad {mide(out)}, alineación media {np.mean([x['al'] for x in q]):.2f} mín {min(x['al'] for x in q):.2f}, con falla: {[(f['id'], M[f['id']]['falla'], M[f['id']].get('dif')) for _, f, _ in F if M[f['id']]['falla']]}")
