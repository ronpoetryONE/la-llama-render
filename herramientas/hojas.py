"""Hojas de contacto con un cuadro por segundo. uso: hojas.py <carpeta con jpg> <salida> <cap> [columnas filas ancho]"""
import sys, glob, os, re; from PIL import Image, ImageDraw
d, o, c = sys.argv[1:4]; n, m, W = (int(x) for x in sys.argv[4:7]) if len(sys.argv) > 4 else (6, 6, 320); H = W * 9 // 16
L = sorted(glob.glob(f"{d}/**/c{int(c):02d}_*.jpg", recursive=True), key=lambda f: int(f[-7:-4]))
for k in range(0, len(L), n * m):
    P = L[k:k + n * m]; f = Image.new("RGB", (n * W, -(-len(P) // n) * H)); q = ImageDraw.Draw(f)
    for i, x in enumerate(P): f.paste(Image.open(x).resize((W, H), Image.LANCZOS), (i % n * W, i // n * H)); q.text((i % n * W + 4, i // n * H + 3), x[-7:-4], fill="#999")
    f.save(f"{o}_{int(c):02d}_{k // (n * m)}.png")
