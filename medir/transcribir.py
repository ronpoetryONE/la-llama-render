"""Whisper large-v3 completo, con tiempos por palabra. uso: transcribir.py <carpeta> <salida.json> [parte partes]"""
import sys, json, glob, os
from faster_whisper import WhisperModel
c, s = sys.argv[1:3]; k, n = (int(x) for x in sys.argv[3:5]) if len(sys.argv) > 4 else (0, 1)
m = WhisperModel(os.environ.get("WHISPER", "/mnt/modelo"), device="cpu", compute_type="float32", cpu_threads=4)
R = {}
for f in sorted(x for e in ("wav", "flac") for x in glob.glob(f"{c}/**/*.{e}", recursive=True))[k::n]:
    seg, _ = m.transcribe(f, language="es", beam_size=5, word_timestamps=True, condition_on_previous_text=False, temperature=0,
                          vad_filter=False)
    seg = list(seg)
    R[os.path.basename(f)] = dict(texto=" ".join(x.text.strip() for x in seg),
        palabras=[[w.word.strip(), round(w.start, 3), round(w.end, 3), round(w.probability, 3)] for x in seg for w in x.words])
    print(os.path.basename(f), "|", R[os.path.basename(f)]["texto"], flush=True)
json.dump(R, open(s, "w"), ensure_ascii=False)
