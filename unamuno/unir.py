"""Une los trozos de un capítulo con su audio, revisa el resultado y hace la versión liviana. uso: unir.py <cap> <carpeta de trozos> <audio.wav> <tiempos.json> <salida>"""
import sys, glob, json, subprocess, os
n, D, au, tj, o = int(sys.argv[1]), *sys.argv[2:6]; os.makedirs(o, exist_ok=True); F = sorted(glob.glob(D + "/**/*.mp4", recursive=True), key=os.path.basename); J = [json.load(open(f[:-4] + ".json")) for f in F]; dur = json.load(open(tj))["dur"]
assert J[0]["a"] == 0 and all(x["b"] == y["a"] for x, y in zip(J, J[1:])) and J[-1]["b"] == round(dur * 30), "faltan trozos"
open("/tmp/l.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in F)); tit = json.load(open("unamuno/libro.json"))[n - 1]["titulo"]; g = f"{o}/unamuno_{n:02d}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/l.txt", "-i", au, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-metadata", f"title=Del sentimiento trágico de la vida, {n}. {tit}", "-metadata", "artist=Miguel de Unamuno", "-movflags", "+faststart", g], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", g, "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264", "-preset", "medium", "-crf", "25", "-tune", "animation", "-g", "150", "-c:a", "aac", "-b:a", "96k", "-ac", "1", "-movflags", "+faststart", f"{o}/unamuno_{n:02d}_liviano.mp4"], check=True)
P = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=codec_type,width,height,nb_read_packets,duration,r_frame_rate", "-of", "json", g], capture_output=True, text=True).stdout)["streams"]; dec = subprocess.run(["ffmpeg", "-v", "error", "-i", g, "-f", "null", "-"], capture_output=True, text=True).stderr
R = dict(cap=n, pistas=P, esperado=round(dur * 30), errores_decodificacion=dec[:300], vacio_max=max(x["vacio_max"] for x in J), quieto_max=max(x["quieto_max"] for x in J), MB=round(os.path.getsize(g) / 1e6), MB_liviano=round(os.path.getsize(f"{o}/unamuno_{n:02d}_liviano.mp4") / 1e6)); json.dump(R, open(f"{o}/revision_{n:02d}.json", "w"), indent=1); print("REVISION", json.dumps(R))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", g, "-vf", f"fps=1/{max(4, dur/160):.2f},scale=384:-1,tile=8x10", f"{o}/hoja_{n:02d}_%d.jpg"], check=True)

# subtítulos con el texto del libro, en trozos de hasta dos líneas
T = json.load(open(tj))["frases"]; h = lambda t: f"{int(t//3600):02d}:{int(t//60%60):02d}:{int(t%60):02d},{int(t*1000%1000):03d}"; S = []
for p in json.load(open("unamuno/libro.json"))[n - 1]["parrafos"]:
    for f in p["frases"]:
        a, b = T[f["id"]]["ini"], T[f["id"]]["fin"]; W = f["texto"].replace("_", "").split(); C = [[]]
        for w in W:
            if len(" ".join(C[-1] + [w])) > 84: C.append([])
            C[-1].append(w)
        L = sum(len(" ".join(c)) for c in C); t = a
        for c in C: d = (b - a) * len(" ".join(c)) / L; S.append((t, t + d, " ".join(c))); t += d
open(f"{o}/unamuno_{n:02d}.srt", "w").write("\n".join(f"{i}\n{h(a)} --> {h(b)}\n{x}\n" for i, (a, b, x) in enumerate(S, 1)))
