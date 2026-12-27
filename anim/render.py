"""Dibuja cuadros [INI, FIN) de un capítulo y los escribe en video casi sin pérdida, con datos de revisión.
uso: render.py <cap> <ini> <fin> <salida sin extensión>   (ANCHO=1920, PROC=4)
Deja <salida>.mp4, <salida>.json (por cuadro: textos, diferencia con el anterior, tinta en los bordes, luz) y un jpg de 640 px por segundo."""
import sys, os, json, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import multiprocessing as mp, numpy as np
cap, a, b, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; W = int(os.environ.setdefault("ANCHO", "1920")); H = W * 9 // 16
def uno(i):
    import importlib, motor; from ver import saca
    from PIL import Image
    im = saca(importlib.import_module(f"cap{cap:02d}"), i / 30); x = np.asarray(im)
    if i % 30 == 0: im.resize((640, 360), Image.LANCZOS).save(f"{out}_{i // 30:03d}.jpg", quality=92)
    return i, x.tobytes(), [dict(t) for t in motor.TEXTOS]
if __name__ == "__main__":
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv444p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", out + ".mp4"], stdin=subprocess.PIPE)
    D = []; ant = None; fondo = np.array([13, 17, 23])
    with mp.get_context("spawn").Pool(int(os.environ.get("PROC", 4))) as p:
        for i, x, tx in p.imap(uno, range(a, b), 2):
            ff.stdin.write(x); y = np.frombuffer(x, np.uint8).reshape(H, W, 3).astype(np.int16)[::2, ::2]
            tinta = (np.abs(y - fondo).max(2) > 60); m = max(2, W // 640)
            D.append(dict(i=i, textos=tx, dif=None if ant is None else round(float(np.abs(y - ant).mean()), 4), pix=None if ant is None else int((np.abs(y - ant).max(2) > 12).sum()),
                borde=[int(tinta[:m].sum()), int(tinta[-m:].sum()), int(tinta[:, :m].sum()), int(tinta[:, -m:].sum())], tinta=round(float(tinta.mean()), 5))); ant = y
    ff.stdin.close(); assert ff.wait() == 0; json.dump(D, open(out + ".json", "w"), ensure_ascii=False); print("listo", out, len(D))
