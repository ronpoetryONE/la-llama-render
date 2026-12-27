"""Narra una parte del libro con Kokoro (voz liviana, licencia Apache 2.0), alinea cada palabra y comprueba lo dicho.
uso: voz_rapida.py <parte> <partes> <salida>   Deja <id>.flac y datos_<parte>.json, con el mismo formato que voz.py."""
import sys, json, os, time, unicodedata, difflib, re, numpy as np, torch, torchaudio, soundfile as sf, librosa
sys.path.insert(0, "unamuno"); from comparar import errores
from kokoro import KModel, KPipeline; from faster_whisper import WhisperModel
k, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True); torch.set_num_threads(4); INI = time.time(); K = os.environ.get("KOKORO", "/mnt/kokoro"); VOZ = os.environ.get("VOZ", "em_alex")
F = [f for c in json.load(open("unamuno/libro.json")) for p in c["parrafos"] for f in p["frases"]]; F = F[len(F) * k // n:len(F) * (k + 1) // n]; R = {}
m = KModel(repo_id="hexgrad/Kokoro-82M", config=f"{K}/config.json", model=f"{K}/kokoro-v1_0.pth").eval(); P = KPipeline(lang_code="e", repo_id="hexgrad/Kokoro-82M", model=m)
wh = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4); BU = torchaudio.pipelines.MMS_FA; fa = BU.get_model(with_star=False).eval(); D = BU.get_dict(star=None)
lim = lambda w: "".join(x for x in unicodedata.normalize("NFD", w.lower()) if x in D and x not in "-*")
def di(t, v): return np.concatenate([r.audio.numpy() for r in P(t, voice=f"{K}/voices/{VOZ}.pt", speed=v)] or [np.zeros(2400, "float32")])
def mide(f, y, sr=24000):
    y16 = librosa.resample(y, orig_sr=sr, target_sr=16000); h = int(.01 * sr); e = 20 * np.log10(librosa.feature.rms(y=y, frame_length=2 * h, hop_length=h)[0] + 1e-7); v = np.where(e > np.percentile(e, 97) - 38)[0]
    a, b = v[0] * .01, (v[-1] + 1) * .01; W = [w for w in f["habla"].split() if lim(w)]; pal = []
    with torch.inference_mode(): em, _ = fa(torch.from_numpy(y16)[None])
    A, S = torchaudio.functional.forced_align(em, torch.tensor([[D[x] for w in W for x in lim(w)]]), blank=0); sp = torchaudio.functional.merge_tokens(A[0], S[0].exp()); z = y16.shape[0] / 16000 / em.shape[1]; i = 0
    for w in W: L = len(lim(w)); s = sp[i:i + L]; i += L; pal.append([w, round(s[0].start * z, 3), round(s[-1].end * z, 3), round(sum(t.score * len(t) for t in s) / sum(len(t) for t in s), 3)])
    tx = " ".join(s.text.strip() for s in wh.transcribe(y16, language="es", beam_size=1, condition_on_previous_text=False, temperature=0)[0]); err, dif = errores(f, tx); al = float(np.mean([x[3] for x in pal])); vel = sum(len(lim(w)) for w in W) / max(.2, b - a)
    falla = [x for x, c in (("texto", err > max(1, .08 * len(W))), ("alineación", al < .35), ("velocidad", not 6 < vel < 21 and len(W) > 4)) if c]
    return dict(habla=f["habla"], voz="kokoro:" + VOZ, nota=3 * al - err / max(4, len(W)) * 4 - len(falla), falla=falla, err=err, dif=dif, oido=tx, al=round(al, 3), vel=round(vel, 2), ini=round(a, 3), fin=round(b, 3), dur=round(len(y) / sr, 3), palabras=pal, tomas=1)
for f in F:
    for v in (.95, .88, 1.0):
        try: y = di(f["habla"], v).astype("float32"); d = mide(f, y)
        except Exception as x: print(f["id"], "ERROR", repr(x)[:200], flush=True); continue
        if f["id"] not in R or d["nota"] > R[f["id"]]["nota"]: R[f["id"]] = d; sf.write(f"{out}/{f['id']}.flac", y, 24000, subtype="PCM_16")
        if not d["falla"]: break
    if f["id"] in R and R[f["id"]]["falla"]: print(f["id"], R[f["id"]]["falla"], R[f["id"]]["dif"], flush=True)
json.dump(R, open(f"{out}/datos_{k:03d}.json", "w"), ensure_ascii=False); fa_ = [f["id"] for f in F if f["id"] not in R]
print(f"HECHO {len(R)}/{len(F)}, con falla {sum(bool(x['falla']) for x in R.values())}, audio {sum(x['dur'] for x in R.values()):.0f} s en {time.time()-INI:.0f} s", fa_); sys.exit(bool(fa_))
