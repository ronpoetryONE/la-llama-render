"""Dibuja los cuadros [a, b) de un capítulo. uso: render.py <cap> <tiempos.json> <parte> <partes> <salida.mp4>"""
import sys, os, json, subprocess, numpy as np; sys.path.insert(0, "eterno"); import multiprocessing as mp
n, tj, k, m, out = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; W, H = 1920, 1080; C = None
def ini():
    global C; import motor; C = motor.Capitulo(n, tj, f"eterno/guion/cap{n:02d}.txt")
def uno(i):
    su = C.cuadro(i / 30); a = np.ndarray((H, W, 4), np.uint8, su.get_data()); g = a[::4, ::4, 1].astype(np.int16); return a.tobytes(), int((g > 70).sum()), g
if __name__ == "__main__":
    N = round(json.load(open(tj))["dur"] * 30); a, b = N * k // m, N * (k + 1) // m
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "24" if N < 62000 else "26" if N < 94000 else "28" if N < 112000 else "30", "-tune", "animation", "-g", "120", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    vac = quieto = 0; pv = pq = (0, 0); ant = None
    with mp.get_context("spawn").Pool(4, ini) as p:
        for i, (x, t, g) in enumerate(p.imap(uno, range(a, b), 4), a):
            ff.stdin.write(x); vac = vac + 1 if t < 60 else 0; q = ant is not None and np.abs(g - ant).max() < 6; quieto = quieto + 1 if q else 0; ant = g; pv = max(pv, (vac, i)); pq = max(pq, (quieto, i))
    ff.stdin.close(); assert ff.wait() == 0
    json.dump(dict(cap=n, a=a, b=b, vacio_max=[round(pv[0] / 30, 2), round(pv[1] / 30, 1)], quieto_max=[round(pq[0] / 30, 2), round(pq[1] / 30, 1)]), open(out[:-4] + ".json", "w")); print(open(out[:-4] + ".json").read())
