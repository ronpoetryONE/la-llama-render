"""Mide si algo se dibuja fuera de cuadro, queda a medio trazar o se corta al cerrar la escena. uso: encuadre.py <cap> <tiempos.json>"""
import sys, math; sys.path.insert(0, "unamuno"); import motor
n = int(sys.argv[1]); C = motor.Capitulo(n, sys.argv[2], f"unamuno/guion/cap{n:02d}.txt"); fuera = []; medias = []; cierre = []; N = 0
def vista(t): x, y, z = C.cam[min(len(C.cam) - 1, int(t * 30))]; h = math.exp(z) / 2; return x, y, h, h * 16 / 9
for v in C.V:
    for f in v["filas"]:
        for e in f:
            x, y, h, w = vista(min(e.t + C.tarda(e) / e.q * .35, v["fin"] - .1)); m = max((abs(v["x"] + e.x - x) + e.w / 2 - w) / max(1, e.w), (abs(v["y"] + e.y - y) + e.h / 2 - h) / max(1, e.h)); N += 1
            if m > .12: fuera.append((v["id"], f"{e.tipo}.{e.n}", round(float(m), 2)))
    medias += [(v["id"], f"{e.tipo}.{e.n}") for e in motor.plano(v["filas"]) if (v["fin"] - .1 - e.t + .08) * e.q < C.tarda(e)]
    x, y, h, w = vista(v["fin"] - .12)
    if any(abs(v["x"] + e.x - x) + e.w * .5 - w > .15 * e.w or abs(v["y"] + e.y - y) + e.h * .5 - h > .15 * e.h for f in v["filas"][-2:] for e in f): cierre.append(v["id"])
print(f"cap {n}: {len(C.V)} escenas, {N} dibujos | fuera de cuadro {len(fuera)} {fuera[:8]} | a medio trazar {len(medias)} {medias[:8]} | cortadas al cerrar {len(cierre)} {cierre[:10]} | palabras sin hallar {len(C.sinpal)}")
