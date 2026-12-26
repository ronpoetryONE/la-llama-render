from cosas import *
AJUSTES = dict(muestras=24)
SONIDOS = [(95.54, 'chispa', 0.5, 'A4'), (98.28, 'puntada', 0.45, 'D4'), (99.76, 'hilo_tension', 0.45), (100.8, 'acorde_puerta', 0.4)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.45)
    F = e.f
    po = polvo_mesa((-0.12, 0.0), math.radians(14), (1.3, 0.75), denso=0.5)
    O = Vector((0.34, 0.02, 0.045))
    ov, cu = ovillo(0.045, 0.0011, 150, (0.62, 0.52, 0.38), 0.0, loc=tuple(O))
    ov.rotation_euler = (0.4, 0.2, 1.0)
    A = Vector((-0.143, 0.098, 0.0))
    B = Vector((0.185, -0.085, 0.0016))
    lo = [O + Vector((-0.02, -0.035, -0.026)), O + Vector((-0.05, -0.055, -0.0405)), (0.26, -0.1, 0.0012), (0.235, -0.075, 0.0012), (0.21, -0.07, 0.0012), tuple(B)]
    pu = suaviza(lo[::-1])
    hilo_vivo(e, pu, 0.001, 0.1, [(98.28, 0, 98.75, 1.05)], 0.1, 10)
    P = subida(e, tuple(O + Vector((0.03, 0.035, -0.0435))))
    _, pt = hilo_vivo(e, P, 0.001, 0.12, [(98.95, 0, 100.72, 1.0)], 0.022, 26)
    L = luz('POINT', (0, 0, 0), 0, tam=0.02, color=(1, 0.6, 0.26))
    L.visible_camera = False
    for f in range(1, n + 1):
        u = min(1, max(0, (f - F(98.95)) / (F(100.72) - F(98.95))))
        L.location = pt(u) + Vector((-0.02, -0.03, 0.03))
        L.data.energy = 0.5 * math.sin(math.pi * min(1, u * 1.0)) ** 0.4 if 0 < u < 1 else 0
        L.keyframe_insert('location', frame=f)
        L.data.keyframe_insert('energy', frame=f)
    e._lin(L)
    K = [(95.3, tuple(A + Vector((0, 0, 0.006)))), (95.54, tuple(A + Vector((0, 0, 0.006)))), (96.2, tuple(A + Vector((0.004, -0.004, 0.022)))), (96.92, tuple(A + Vector((0.0, -0.004, 0.026)))), (97.1, tuple(A + Vector((-0.012, 0.0, 0.022)))), (97.55, tuple(A + Vector((0.1, -0.09, 0.075)))), (98.02, tuple(B + Vector((-0.02, -0.006, 0.045)))), (98.28, tuple(B + Vector((0, 0, 0.003))), 'i')]

    def ca(f):
        p = Vector(e.curva(K, f)) if f <= F(98.28) else B + Vector((0, 0, 0.003))
        w = 0.0022 * max(0, min(1, (F(98.0) - f) / 12))
        return tuple(p + Vector((w * math.sin(f * 0.31), w * math.cos(f * 0.23), w * math.sin(f * 0.41) * 0.6)))

    def fz(f):
        t = f - F(95.54)
        if t < 0:
            return 0.0
        y = min(1, (t + 1) / 3) * (1 + 1.4 * math.exp(-t / 5))
        q = f - F(98.28)
        return y * (1 + 1.2 * math.exp(-q / 5)) if q >= 0 else y
    alma(e, ca, 1.15, energia=0.1, fuerza=fz, cola=1.0, brillo=22)
    e.quieto = polvo(300, (A.x, A.y, 0.05), (0.5, 0.4, 0.12), 0.00022, (0.004, 0.002, 0.004))
    e.valor(e.luz_puerta.data, 'energy', [(95.3, 60), (100.7, 60), (100.82, 92, 'e'), (102.3, 66)])
    e.camara([(95.3, dict(ve=(), l=tuple(A + Vector((0.055, -0.15, 0.055))), m=tuple(A + Vector((0.008, 0.0, 0.008))), l2=tuple(A + Vector((0.045, -0.122, 0.046))), m2=tuple(A + Vector((0.004, 0.0, 0.02))), lente=40, f=4.0, foco=tuple(A + Vector((0, 0, 0.006))), foco2=tuple(A + Vector((0, 0, 0.024))))), (97.1, dict(ve=(), l=(0.02, -0.44, 0.1), m=(0.06, 0.0, 0.05), l2=(0.12, -0.34, 0.075), m2=(0.21, -0.03, 0.03), lente=36, f=3.4, foco=(-0.05, 0.0, 0.05), foco2=(0.19, -0.08, 0.01))), (98.88, dict(ve=(), l=(0.2, -0.42, 0.16), m=(0.36, 0.45, 0.02), l2=(0.16, 2.05, 0.86), m2=(0.46, 4.1, 1.1), lente=26, f=4.5, foco=(0.36, 0.2, 0.0), foco2=(0.45, 4.0, 1.03), curva='es')), (100.72, dict(ve=(), l=(0.14, 2.62, 0.92), m=(0.45, 4.12, 1.16), l2=(0.18, 2.78, 0.97), m2=(0.45, 4.12, 1.18), lente=30, f=3.6, foco=(0.45, 4.05, 1.04)))])
