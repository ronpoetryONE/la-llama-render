"""Mide todos los audios de una carpeta con las mismas herramientas (narración y referencia humana).
uso: acustica.py <carpeta> <salida.json> [parte partes]
Por archivo: UTMOS, fonemas con tiempos, F0, energía, sílabas/s, pausas, huella de hablante, clics, saturación."""
import sys, json, glob, os, numpy as np, torch, soundfile as sf, librosa, parselmouth
torch.set_num_threads(os.cpu_count())
carpeta, salida = sys.argv[1:3]; k, n = (int(x) for x in sys.argv[3:5]) if len(sys.argv) > 4 else (0, 1)
DF = os.environ.get("FONEMAS", "/mnt/modelo")
from transformers import Wav2Vec2ForCTC, Wav2Vec2FeatureExtractor
fe = Wav2Vec2FeatureExtractor.from_pretrained(DF); fon = Wav2Vec2ForCTC.from_pretrained(DF).eval()
voc = {v: k for k, v in json.load(open(DF + "/vocab.json")).items()}
mos = torch.hub.load("tarepan/SpeechMOS:v1.2.0", "utmos22_strong", trust_repo=True).eval()
from speechbrain.inference.speaker import EncoderClassifier
spk = EncoderClassifier.from_hparams("speechbrain/spkrec-ecapa-voxceleb", savedir=os.path.expanduser("~/ecapa"))
VOC = set("aeiouɐɑɒɔəɛɜɪʊʌæøœyɨ")

def fonemas(y):
    with torch.inference_mode():
        lo = fon(fe(y, sampling_rate=16000, return_tensors="pt").input_values).logits[0]
    p = lo.softmax(-1); ids = p.argmax(-1).tolist(); r = []; ant = None; paso = len(y) / 16000 / len(ids)
    for i, c in enumerate(ids):
        s = voc[c]
        if c != ant and not s.startswith("<"): r.append([s, round(i * paso, 3), round(float(p[i, c]), 2)])
        ant = c
    return r

def pausas(y, sr):
    h = int(.01 * sr); e = librosa.feature.rms(y=y, frame_length=2 * h, hop_length=h, center=True)[0]
    db = 20 * np.log10(e + 1e-7); piso = np.percentile(db, 97) - 32
    v = db > piso; idx = np.where(v)[0]
    if not len(idx): return 0, len(db) * .01, [], db
    a, b = idx[0], idx[-1]; ps = []; i = a
    while i <= b:
        if not v[i]:
            j = i
            while not v[j]: j += 1
            if (j - i) >= 15: ps.append([round(i * .01, 2), round((j - i) * .01, 2)])
            i = j
        else: i += 1
    return a * .01, (b + 1) * .01, ps, db

R = {}
for f in sorted(x for e in ("wav", "flac") for x in glob.glob(f"{carpeta}/**/*.{e}", recursive=True))[k::n]:
    y, sr = sf.read(f, dtype="float32")
    if y.ndim > 1: y = y.mean(1)
    if len(y) < sr * .4: R[os.path.basename(f)] = dict(malo="corto"); continue
    y16 = librosa.resample(y, orig_sr=sr, target_sr=16000) if sr != 16000 else y
    ini, fin, ps, db = pausas(y, sr)
    fo = fonemas(y16); sil = sum(1 for s, _, _ in fo if any(c in VOC for c in s))
    habla = max(.2, fin - ini - sum(p for _, p in ps))
    s = parselmouth.Sound(y.astype("float64"), sr)
    F = s.to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]; F = F[F > 0]
    if len(F) > 5: med = float(np.median(F)); F = F[(F > med / 1.9) & (F < med * 1.9)]
    st = 12 * np.log2(F / 100) if len(F) > 5 else np.zeros(1)
    with torch.inference_mode():
        m = float(mos(torch.from_numpy(y16)[None], 16000)); em = spk.encode_batch(torch.from_numpy(y16)[None])[0, 0].numpy()
    d2 = np.abs(np.diff(y, 2)); loc = librosa.util.maximum_filter1d(d2, 1) if False else d2
    env = np.convolve(d2, np.ones(int(.01 * sr)) / int(.01 * sr), "same") + 1e-5
    clic = int(((d2 / env) > 14).sum() if len(d2) else 0)
    act = db[int(ini * 100):int(fin * 100)]
    R[os.path.basename(f)] = dict(dur=len(y) / sr, ini=ini, fin=fin, mos=m, f0=float(np.median(st)), f0_sd=float(st.std()),
        f0_rango=float(np.percentile(st, 95) - np.percentile(st, 5)), db=float(10 * np.log10(np.mean(10 ** (act[act > act.max() - 32] / 10)))),
        db_sd=float(act[act > act.max() - 32].std()), silabas=sil, vel=sil / habla, vel_total=sil / (fin - ini), pausas=ps,
        ruido=float(np.percentile(db, 5)), pico=float(np.abs(y).max()), clics=clic, cola=float(len(y) / sr - fin),
        fonemas=fo, voz=[round(float(x), 4) for x in em / np.linalg.norm(em)])
    print(os.path.basename(f), f"mos {m:.2f} f0sd {st.std():.2f} vel {sil/habla:.2f}", flush=True)
json.dump(R, open(salida, "w"), ensure_ascii=False)
