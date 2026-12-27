"""Tramos en que algo toca el borde del cuadro. uso: bordes.py <carpeta con ren-*>. Informa lado, segundos y tramo tocado (0 a 100 % del lado)."""
import sys, glob, subprocess, numpy as np; from multiprocessing import Pool
def f(p):
    c, i = p.split("/")[-1][1:-4].split("_"); W, H = 960, 540; R = []
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "1", "-i", p, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE); n = 0
    while len(b := q.stdout.read(W * H)) == W * H:
        a = np.frombuffer(b, np.uint8).reshape(H, W)
        for l, v in (("arriba", a[:2].max(0)), ("abajo", a[-2:].max(0)), ("izq", a[:, :2].max(1)), ("der", a[:, -2:].max(1))):
            k = np.where(v > 55)[0]
            if len(k): R.append((int(c), l, (int(i) + n) / 30, 100 * k.min() / len(v), 100 * k.max() / len(v)))
        n += 1
    return R
if __name__ == "__main__":
    with Pool(4) as P: R = sorted(sum(P.map(f, sorted(glob.glob(sys.argv[1] + "/*/c*.mp4"))), []))
    g = None
    for r in R + [(0, "", 0, 0, 0)]:
        if g and list(r[:2]) == g[:2] and r[2] - g[3] < .1: g[3] = r[2]; g[4] = min(g[4], r[3]); g[5] = max(g[5], r[4]); continue
        if g: print(f"cap {g[0]:2d} {g[1]:6s} {g[2]:6.2f}-{g[3]:6.2f}  {g[4]:.0f}-{g[5]:.0f} %")
        g = [r[0], r[1], r[2], r[2], r[3], r[4]]
