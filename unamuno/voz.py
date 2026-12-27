"""Narra una parte del libro y se corrige sola: genera, escucha, mide y repite solo lo que no cumple.
uso: voz.py <parte> <partes> <salida>   Deja <id>.flac de la mejor toma y datos_<parte>.json (medidas y tiempos por palabra).
Cada llamada es UNA etapa corta (ETAPA minutos de generar, luego medir): el flujo guarda la salida al terminar cada etapa y la siguiente sigue desde ahí.
Al acabar todo deja <salida>/LISTO. Lo guardado por ejecuciones anteriores se aprovecha con previas.py."""
import sys, json, os, re, time, random, unicodedata, dataclasses, glob, subprocess, numpy as np, torch, torchaudio, soundfile as sf, librosa
sys.path.insert(0, "unamuno"); from comparar import errores
k, n, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True); torch.set_num_threads(4); INI = time.time(); LIM = float(os.environ.get("ETAPA", 12)) * 60; TOMAS = int(os.environ.get("TOMAS", 6))
B = json.load(open("unamuno/libro.json")); F = []
for c in B:
    for p in c["parrafos"]:
        for f in p["frases"]:
            t = f["habla"]; e = "enfasis" if t.endswith("!") or p["tipo"] == "titulo" else ("duda" if "¿" in t and len(t) < 90 else "curiosidad" if "?" in t else "asombro" if p["tipo"] == "verso" else "calma"); F.append(dict(f, emo=e))
solo = os.environ.get("SOLO", "")
if solo: S = set(json.load(open(solo))); F = [f for f in F if f["id"] in S]
F = F[len(F) * k // n:len(F) * (k + 1) // n]; TX = json.load(open("voz/textos_identidad.json")); ID = "voz/identidad_lenta"
FASE = sys.argv[4] if len(sys.argv) > 4 else ""; V = int(sys.argv[5]) if FASE else 0; CAND = f"{out}_cand"; os.makedirs(CAND, exist_ok=True); DA = f"{out}/datos_{k:03d}.json"; R = json.load(open(DA)) if os.path.exists(DA) else {}
# primero lo que no tiene toma, después lo que falló (hasta TOMAS intentos); dentro, por largo, para que cada tanda sea pareja
hechas = lambda f: R.get(f["id"], {}).get("tomas", 0); falta = lambda f: f["id"] not in R or (R[f["id"]]["falla"] and hechas(f) < TOMAS)
Q = sorted((f for f in F if falta(f)), key=lambda f: (hechas(f), len(f["habla"]))); TAM = int(os.environ.get("TAM", 6)); LETRAS = int(os.environ.get("LETRAS", 420))   # tope de tamaño de la tanda: la memoria crece con el largo
# generar y medir van en procesos separados: juntos no caben en la memoria del ejecutor
if FASE == "genera":
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained("/mnt/modelo", device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")
    medio = torch.stack([m.create_voice_clone_prompt(ref_audio=r, x_vector_only_mode=True)[0].ref_spk_embedding for r in sorted(glob.glob(ID + "/*.wav"))]).mean(0); PR = {}
    for e in TX: p = m.create_voice_clone_prompt(ref_audio=f"{ID}/{e}.wav", ref_text=TX[e])[0]; PR[e] = dataclasses.replace(p, ref_spk_embedding=.4 * p.ref_spk_embedding + .6 * medio)
    print(f"generador listo en {time.time()-INI:.0f} s, {len(Q)} frases", flush=True)
    i = 0
    while i < len(Q) and time.time() < float(os.environ["TOPE"]):
        L = [Q[i]]
        while len(L) < TAM and i + len(L) < len(Q) and hechas(Q[i + len(L)]) == hechas(L[0]) and (len(L) + 1) * len(Q[i + len(L)]["habla"]) <= LETRAS: L.append(Q[i + len(L)])
        i += len(L); s = 1000 * (hechas(L[0]) + 1) + sum(map(ord, L[0]["id"])) + 11; random.seed(s); np.random.seed(s); torch.manual_seed(s); t0 = time.time()
        ws, sr = m.generate_voice_clone(text=[f["habla"] for f in L], language=["Spanish"] * len(L), voice_clone_prompt=[PR[f["emo"]] for f in L], max_new_tokens=int(max(80, max(len(f["habla"]) for f in L) * 1.7)))
        mem = int(open("/proc/self/statm").read().split()[1]) * 4096 / 2 ** 30
        for f, w in zip(L, ws): sf.write(f"{CAND}/{f['id']}.flac", np.asarray(w, dtype=np.float32), sr, subtype="PCM_24")
        print(f"{i}/{len(Q)}: audio {sum(len(w) for w in ws)/sr:.0f} s en {time.time()-t0:.0f} s, memoria {mem:.1f} GB", flush=True)
elif FASE == "mide":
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
    def mide(f, y, sr):
        y16 = librosa.resample(y, orig_sr=sr, target_sr=16000); h = int(.01 * sr); e = 20 * np.log10(librosa.feature.rms(y=y, frame_length=2 * h, hop_length=h)[0] + 1e-7); v = np.where(e > np.percentile(e, 97) - 32)[0]
        if len(y) < sr * .35 or not len(v): return dict(habla=f["habla"], nota=-99, falla=["vacía"])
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
        return dict(habla=f["habla"], nota=1.6 * q + 3 * sim - 1.5 * err - 1.5 * len(falla) + al, falla=falla, err=err, dif=dif, oido=tx, mos=round(q, 3), sim=round(sim, 3), al=round(al, 3), vel=round(vel, 2), larga=round(larga, 2), ini=round(a, 3), fin=round(b, 3), dur=round(len(y) / sr, 3), palabras=pal)
    print(f"medidores listos en {time.time()-INI:.0f} s", flush=True)
    for f in Q:
        p = f"{CAND}/{f['id']}.flac"
        if not os.path.exists(p): continue
        w, sr = sf.read(p, dtype="float32"); d = mide(f, w, sr); d["tomas"] = R.get(f["id"], {}).get("tomas", 0) + 1
        if f["id"] not in R or d["nota"] > R[f["id"]]["nota"]: R[f["id"]] = d; os.replace(p, f"{out}/{f['id']}.flac")
        else: R[f["id"]]["tomas"] += 1; os.remove(p)
        if R[f["id"]]["falla"]: print(f["id"], R[f["id"]]["falla"], R[f["id"]].get("dif", ""), flush=True)
        json.dump(R, open(DA + ".x", "w"), ensure_ascii=False); os.replace(DA + ".x", DA)
else:
    if Q:
        fallo = f"{CAND}/letras"; let = int(open(fallo).read()) if os.path.exists(fallo) else LETRAS
        corre = lambda fase: subprocess.run([sys.executable, __file__, str(k), str(n), out, fase, "0"], env=dict(os.environ, TOPE=str(INI + LIM), LETRAS=str(let)), preexec_fn=lambda: open("/proc/self/oom_score_adj", "w").write("1000")).returncode
        if corre("genera"): print(f"la generación murió con tandas de {let} letras: la próxima etapa usa la mitad", flush=True); open(fallo, "w").write(str(max(150, let // 2)))
        if corre("mide"): raise SystemExit("falló la medición")
        R = json.load(open(DA)) if os.path.exists(DA) else {}
    if not any(falta(f) for f in F): open(f"{out}/LISTO", "w").write("sí")
    print(f"ETAPA: {len(F)} frases, {sum(f['id'] in R and not R[f['id']]['falla'] for f in F)} aprobadas, {sum(f['id'] in R and bool(R[f['id']]['falla']) for f in F)} con falla, {sum(f['id'] not in R for f in F)} sin hacer, {(time.time()-INI)/60:.0f} min", flush=True)
