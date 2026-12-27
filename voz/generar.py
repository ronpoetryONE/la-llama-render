"""Genera una parte de una lista de tareas de voz.
uso: generar.py <motor> <dir_modelo> <tareas.json> <parte> <partes> <salida>
motor: design | custom | base | chatterbox
tarea: {id, texto, instruct?, speaker?, ref?, ref_texto?, tomas:[semillas], temp?, exag?, cfg?}"""
import sys, json, os, time, torch, numpy as np, soundfile as sf, random
motor, dirm, fj, k, n, out = sys.argv[1:7]; k, n = int(k), int(n)
os.makedirs(out, exist_ok=True); torch.set_num_threads(4)
tareas = [t for t in json.load(open(fj)) if t["motor"] == motor]
tareas = [t for i, t in enumerate(tareas) if i % n == k]
def semilla(s): random.seed(s); np.random.seed(s); torch.manual_seed(s)
t0 = time.time()
if motor == "chatterbox":
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_local(dirm, "cpu")
else:
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained(dirm, device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")
print(f"modelo cargado en {time.time()-t0:.0f} s", flush=True)
prompts = {}
for t in tareas:
    faltan = [s for s in t["tomas"] if not os.path.exists(f"{out}/{t['id']}__{s}.wav")]
    if not faltan: continue
    t0 = time.time(); kw = dict(max_new_tokens=int(max(80, len(t["texto"]) * 2.2)))
    if "temp" in t: kw.update(temperature=t["temp"], subtalker_temperature=t["temp"])
    if motor == "chatterbox":
        ws = []
        for s in faltan:
            semilla(s)
            ws.append(m.generate(t["texto"], "es", audio_prompt_path=t.get("ref"), exaggeration=t.get("exag", .5),
                                 cfg_weight=t.get("cfg", .5), temperature=t.get("temp", .8)).squeeze(0).numpy())
        sr = m.sr
    else:
        semilla(faltan[0]); L = len(faltan); T = [t["texto"]] * L; E = ["Spanish"] * L
        if motor == "design": ws, sr = m.generate_voice_design(text=T, language=E, instruct=[t["instruct"]] * L, **kw)
        elif motor == "custom": ws, sr = m.generate_custom_voice(text=T, language=E, speaker=[t["speaker"]] * L, instruct=[t["instruct"]] * L, **kw)
        else:
            if t["ref"] not in prompts:
                prompts[t["ref"]] = m.create_voice_clone_prompt(ref_audio=t["ref"], ref_text=t["ref_texto"])
            pr = prompts[t["ref"]]
            if t.get("mezcla"):   # huella común: mitad del clip de la emoción, mitad del promedio de los cinco clips
                import dataclasses, glob
                if "medio" not in prompts:
                    prompts["medio"] = torch.stack([m.create_voice_clone_prompt(ref_audio=r, x_vector_only_mode=True)[0].ref_spk_embedding for r in sorted(glob.glob("voz/identidad/*.wav"))]).mean(0)
                w = t["mezcla"]; pr = [dataclasses.replace(pr[0], ref_spk_embedding=(1 - w) * pr[0].ref_spk_embedding + w * prompts["medio"])]
            ws, sr = m.generate_voice_clone(text=T, language=E, voice_clone_prompt=pr * L, **kw)
    dur = 0
    for s, w in zip(faltan, ws):
        w = np.asarray(w, dtype=np.float32); sf.write(f"{out}/{t['id']}__{s}.wav", w, sr, subtype="PCM_24"); dur += len(w) / sr
    d = time.time() - t0
    print(f"{t['id']} tomas={len(faltan)} audio={dur:.1f}s calculo={d:.0f}s factor={d/max(dur,.1):.1f}", flush=True)
