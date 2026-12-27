"""Alineación forzada (MMS_FA): inicio y fin de cada palabra del guion en cada audio. uso: alinear.py <carpeta> <salida.json> [parte partes]
El nombre del archivo empieza con el id de la frase (c01f01...)."""
import sys, json, glob, os, re, unicodedata, torch, torchaudio, soundfile as sf
c, s = sys.argv[1:3]; k, n = (int(x) for x in sys.argv[3:5]) if len(sys.argv) > 4 else (0, 1)
F = {f["id"]: f["habla"].split() for f in json.load(open("guion/guion.json"))["frases"]}
B = torchaudio.pipelines.MMS_FA; m = B.get_model(with_star=False).eval(); D = B.get_dict(star=None); R = {}
lim = lambda w: "".join(x for x in unicodedata.normalize("NFD", w.lower()) if x in D and x not in "-*")
for f in sorted(glob.glob(f"{c}/**/*.wav", recursive=True))[k::n]:
    h = re.search(r"c\d\df\d\d", os.path.basename(f))
    if not h: continue
    W = F[h[0]]; y, sr = sf.read(f, dtype="float32"); y = torch.from_numpy(y if y.ndim == 1 else y.mean(1))[None]; y = torchaudio.functional.resample(y, sr, 16000)
    with torch.inference_mode(): e, _ = m(y)
    try: a, p = torchaudio.functional.forced_align(e, torch.tensor([[D[x] for w in W for x in lim(w)]]), blank=0)
    except Exception as x: R[os.path.basename(f)] = dict(error=str(x)); continue
    sp = torchaudio.functional.merge_tokens(a[0], p[0].exp()); q = y.shape[1] / 16000 / e.shape[1]; i = 0; r = []
    for w in W:
        L = len(lim(w)); z = sp[i:i + L]; i += L; r.append([round(z[0].start * q, 3), round(z[-1].end * q, 3), round(sum(t.score * len(t) for t in z) / sum(len(t) for t in z), 3)])
    R[os.path.basename(f)] = dict(palabras=r); print(os.path.basename(f), min(x[2] for x in r), flush=True)
json.dump(R, open(s, "w"))
