"""Hoja de cuadros de un guion gráfico. uso: ver.py <cap> <guion> <tiempos> <salida.png> <t,t,t | a-b/n | frase:idA-idB> [columnas]"""
import sys, re, numpy as np; sys.path.insert(0, "unamuno"); import motor
from PIL import Image, ImageDraw
def img(su): return Image.fromarray(np.ndarray((su.get_height(), su.get_width(), 4), np.uint8, su.get_data())[:, :, 2::-1].copy())
if __name__ == "__main__":
    n, g, tt, o, q = sys.argv[1:6]; col = int(sys.argv[6]) if len(sys.argv) > 6 else 3; C = motor.Capitulo(int(n), tt, g)
    if q.startswith("frase:"): a, b = q[6:].split("-"); T = [(C.fr[v["id"]]["ini"] * .12 + v["fin"] * .88) for v in C.V if a <= v["id"] <= b]
    elif "/" in q: a, b, k = re.split("[-/]", q); T = np.linspace(float(a), float(b), int(k))
    else: T = [float(x) for x in q.split(",")]
    W = 1920 // col; H = W * 9 // 16; R = Image.new("RGB", (W * col, H * -(-len(T) // col)))
    for i, t in enumerate(T): m = img(C.cuadro(float(t), W * 2 if W < 800 else W)).resize((W, H), Image.LANCZOS); ImageDraw.Draw(m).text((6, 4), f"{t:.1f}", fill=(130, 130, 130)); R.paste(m, (i % col * W, i // col * H))
    R.save(o); print(len(T), "cuadros; palabras no halladas:", C.sinpal)
