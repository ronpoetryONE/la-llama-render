"""Narra una parte del libro y se corrige sola: genera, escucha, mide y repite solo lo que no cumple.
uso: voz.py <parte> <partes> <salida>   Deja <id>.flac de la mejor toma y datos_<parte>.json (medidas y tiempos por palabra)."""
import sys, json, os, re, time, random, unicodedata, dataclasses, glob, numpy as np, torch, torchaudio, soundfile as sf, librosa
sys.path.insert(0, "unamuno"); from comparar import errores
k, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True); torch.set_num_threads(4); INI = time.time(); LIM = float(os.environ.get("HORAS", 5.2)) * 3600
B = json.load(open("unamuno/libro.json")); F = []
for c in B:
    for p in c["parrafos"]:
        for f in p["frases"]:
            t = f["habla"]; e = "enfasis" if t.endswith("!") or p["tipo"] == "titulo" else ("duda" if "¿" in t and len(t) < 90 else "curiosidad" if "?" in t else "asombro" if p["tipo"] == "verso" else "calma"); F.append(dict(f, emo=e))
solo = os.environ.get("SOLO", "")
if solo: S = set(json.load(open(solo))); F = [f for f in F if f["id"] in S]
F = F[len(F) * k // n:len(F) * (k + 1) // n]; TX = json.load(open("voz/textos_identidad.json")); ID = "voz/identidad_lenta"
from qwen_tts import Qwen3TTSModel
m = Qwen3TTSModel.from_pretrained("/mnt/modelo", device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")
medio = torch.stack([m.create_voice_clone_prompt(ref_audio=r, x_vector_only_mode=True)[0].ref_spk_embedding for r in sorted(glob.glob(ID + "/*.wav"))]).mean(0); PR = {}
for e in TX: p = m.create_voice_clone_prompt(ref_audio=f"{ID}/{e}.wav", ref_text=TX[e])[0]; PR[e] = dataclasses.replace(p, ref_spk_embedding=.4 * p.ref_spk_embedding + .6 * medio)
from faster_whisper import WhisperModel
wh = WhisperModel("/mnt/whisper", device="cpu", compute_type="int8", cpu_threads=4)
mos = torch.hub.load(os.path.expanduser("~/mos"), "utmos22_strong", source="local").eval()
from speechbrain.inference.speaker import EncoderClassifier
spk = EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb", savedir=os.path.expanduser("~/ecapa"))
BU = torchaudio.pipelines.MMS_FA; fa = BU.get_model(with_star=False).eval(); D = BU.get_dict(star=None)
lim = lambda w: "".join(x for x in unicodedata.normalize("NFD", w.lower()) if x in D and x not in "-*")
def huella(y):
    v = spk.encode_batch(torch.from_numpy(y)[None])[0, 0].numpy(); return v / np.linalg.norm(v)
REF = np.mean([huella(librosa.load(r, sr=16000)[0]) for r in sorted(glob.glob(ID + "/*.wav"))], 0); REF /= np.linalg.norm(REF)
print(f"listo en {time.time()-INI:.0f} s, {len(F)} frases", flush=True)
def mide(f, y, sr):
    y16 = librosa.resample(y, orig_sr=sr, target_sr=16000); h = int(.01 * sr); e = 20 * np.log10(librosa.feature.rms(y=y, frame_length=2 * h, hop_length=h)[0] + 1e-7); v = np.where(e > np.percentile(e, 97) - 32)[0]
    if len(y) < sr * .35 or not len(v): return dict(nota=-99, falla=["vacía"])
    a, b = v[0] * .01, (v[-1] + 1) * .01; larga = float(np.max(np.diff(v), initial=1) * .01)
    with torch.inference_mode(): q = float(mos(torch.from_numpy(y16)[None], 16000)); em, _ = fa(torch.from_numpy(y16)[None])
    W = [w for w in f["habla"].split() if lim(w)]; pal = []; al = 0.
    try:
        A, P = torchaudio.functional.forced_align(em, torch.tensor([[D[x] for w in W for x in lim(w)]]), blank=0); sp = torchaudio.functional.merge_tokens(A[0], P[0].exp()); z = y16.shape[0] / 16000 / em.shape[1]; i = 0
        for w in W: L = len(lim(w)); s = sp[i:i + L]; i += L; pal.append([w, round(s[0].start * z, 3), round(s[-1].end * z, 3), round(sum(t.score * len(t) for t in s) / sum(len(t) for t in s), 3)])
        al = float(np.mean([x[3] for x in pal]))
    except Exception as x: print("alineación", f["id"], x)
    tx = " ".join(s.text.strip() for s in wh.transcribe(y16, language="es", beam_size=3, condition_on_previous_text=False, temperature=0)[0])
    err, dif = errores(f, tx); sim = float(huella(y16) @ REF); let = sum(len(lim(w)) for w in W); vel = let / max(.2, b - a); corto = let < 25
    falla = [x for x, c in (("texto", err > 0), ("mos", q < (3.0 if corto else 3.6)), ("voz", sim < (.3 if corto else .55)), ("alineación", al < .45), ("velocidad", not (6 if corto else 9.5) < vel < 18.5), ("pausa", larga > .85), ("cortada", len(y) / sr - b < .02)) if c]
    return dict(nota=1.6 * q + 3 * sim - 1.5 * err - 1.5 * len(falla) + al, falla=falla, err=err, dif=dif, oido=tx, mos=round(q, 3), sim=round(sim, 3), al=round(al, 3), vel=round(vel, 2), larga=round(larga, 2), ini=round(a, 3), fin=round(b, 3), dur=round(len(y) / sr, 3), palabras=pal)
R = {}; T0 = time.time(); aud = 0
def tanda(L, s):
    global aud
    random.seed(s); np.random.seed(s); torch.manual_seed(s); t0 = time.time()
    ws, sr = m.generate_voice_clone(text=[f["habla"] for f in L], language=["Spanish"] * len(L), voice_clone_prompt=[PR[f["emo"]] for f in L], max_new_tokens=int(max(80, max(len(f["habla"]) for f in L) * 1.7)))
    t1 = time.time(); du = 0
    for f, w in zip(L, ws):
        w = np.asarray(w, dtype=np.float32); du += len(w) / sr; d = mide(f, w, sr); d["semilla"] = s
        if f["id"] not in R or d["nota"] > R[f["id"]]["nota"]: d["tomas"] = R.get(f["id"], {}).get("tomas", 0) + 1; R[f["id"]] = d; sf.write(f"{out}/{f['id']}.flac", w, sr, subtype="PCM_24")
        else: R[f["id"]]["tomas"] += 1
    aud += du; print(f"s{s} {len(L)} frases audio {du:.0f} s, genera {t1-t0:.0f} s, mide {time.time()-t1:.0f} s; " + "; ".join(f"{f['id']} {R[f['id']]['falla']} {R[f['id']].get('dif','')}" for f in L if R[f["id"]]["falla"]), flush=True)
    json.dump(R, open(f"{out}/datos_{k:03d}.json", "w"), ensure_ascii=False)
TAM = int(os.environ.get("TAM", 5))
for v in range(int(os.environ.get("VUELTAS", 6))):
    Q = sorted((f for f in F if f["id"] not in R or R[f["id"]]["falla"]), key=lambda f: len(f["habla"]))
    for i in range(0, len(Q), TAM):
        if time.time() - INI > LIM: break
        tanda(Q[i:i + TAM], 1000 * v + i + 11)
    print(f"vuelta {v}: fallan {sum(bool(x['falla']) for x in R.values())} de {len(F)}, {(time.time()-T0)/60:.0f} min, {aud:.0f} s de audio", flush=True)
