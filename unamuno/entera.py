"""Une los 12 capítulos en un solo video con marcas de capítulo, sin recomprimir la imagen. uso: entera.py <carpeta con unamuno_NN.mp4> <salida> [_liviano]"""
import sys, json, subprocess, os
D, o = sys.argv[1:3]; suf = sys.argv[3] if len(sys.argv) > 3 else ""; os.makedirs(o, exist_ok=True); B = json.load(open("unamuno/libro.json")); F = [f"{D}/unamuno_{n:02d}{suf}.mp4" for n in range(1, 13)]; t = 0; M = ";FFMETADATA1\ntitle=Del sentimiento trágico de la vida (videolibro completo)\nartist=Miguel de Unamuno\n"
def dur(f): return float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "json", f], capture_output=True, text=True).stdout)["streams"][0]["duration"])
T = []
for f, c in zip(F, B): d = dur(f); T.append(round(t, 2)); M += f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={int(t*1000)}\nEND={int((t+d)*1000)}\ntitle={c['n']}. {c['titulo']}\n"; t += d
open("/tmp/l.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in F)); open("/tmp/m.txt", "w").write(M); g = f"{o}/unamuno_completo{suf}.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/l.txt", "-i", "/tmp/m.txt", "-map", "0", "-map_metadata", "1", "-c", "copy", "-movflags", "+faststart", g], check=True)
R = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration", "-show_chapters", "-of", "json", g], capture_output=True, text=True).stdout); print("ENTERA", dict(esperado=round(t, 2), pistas=R["streams"], capitulos=len(R["chapters"]), MB=round(os.path.getsize(g) / 1e6), inicios=T))
