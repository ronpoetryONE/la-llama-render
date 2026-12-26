from preparado import *
AJUSTES = dict(muestras=28)
SONIDOS = [(361.1, 'silla_madera', 0.5), (363.24, 'tela_roza', 0.3), (363.74, 'madera_toca', 0.45), (364.06, 'cuenco_toca', 0.45), (364.5, 'dedos_mesa', 0.35), (364.98, 'dedos_mesa', 0.35), (365.12, 'dedos_ritmo', 0.45), (366.44, 'tela_cae', 0.4), (366.72, 'cuerda_tensa', 0.5, 'D4'), (367.2, 'cadena_clic', 0.6), (367.8, 'foco_grande', 0.7), (373.14, 'campanita', 0.25, 'D5'), (375.5, 'campanita', 0.35, 'F#5')]
DO = Vector((0.45, 4.02, 1.045))

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.55)
    F = e.f
    TL = 367.62
    CU = Vector((-0.3, -0.05, 0))
    SI = Vector((0.085, -0.1, 0))
    S, ND = mesa_puesta(e, (0.255, -0.06, 0), tuple(SI), 0)
    cu = cuenco(tuple(CU), 0.07, bronce(0.15, (0.72, 0.46, 0.17)))
    ob = objetos(e, dict(violin=(-0.12, 0.2, -62), busto=(-0.52, 0.26, 24), reloj=(0.4, 0.2, 40)))
    tira = [(359.9, 0), (366.9, 0), (367.2, 0.055, 'e'), (367.32, 0.05), (367.6, 0.0, 'b'), (377, 0)]
    AN, LG = lampara_grande(e, (0.13, 0.02, 1.06), 0.52, tira, [(359.9, 0), (TL, 0), (TL + 0.05, 0.55, 'e'), (TL + 0.1, 0.15), (TL + 0.16, 0.8, 'e'), (TL + 0.28, 1.0), (377, 1.0)], 38)
    g = e.guante(loc=(-0.1, -0.16, 0.0), semilla=171)
    g.parche()
    g.K['gira'] = [(1, -70.0, 's')]
    g.p(360.6, 'abierta', dobla=22, x=-0.08, vuelca=-10, ant=6)
    g.p(361.0, 'abierta', dobla=26, x=-0.045, gira=-84, ant=6, dur=0)
    g.p(361.12, 'susto', dobla=-18, x=-0.1, z=0.02, ant=1)
    g.p(361.8, 'relajada', dobla=6, z=0.0, ant=6)
    g.p(362.5, 'abierta', dobla=20, gira=-60, ant=6)
    g.a(363.08, 'abierta', x=SI.x - 0.21, y=SI.y + 0.0, z=0.0, gira=-88, vuelca=-34, dobla=10, ant=1, dur=0)
    g.p(363.26, 'relajada', x=SI.x - 0.165, ant=3, dur=0)
    g.p(363.56, 'relajada', z=0.012, ant=3)
    g.p(363.74, 'puno', x=SI.x - 0.15, vuelca=-40, ant=2, dur=0)
    g.a(363.92, 'relajada', x=CU.x + 0.2, y=CU.y - 0.02, z=0.02, gira=88, vuelca=-46, dobla=10, ant=1, dur=0)
    g.p(364.06, 'puno', x=CU.x + 0.15, ant=2, dur=0)
    g.p(364.24, 'abierta', x=CU.x + 0.19, ant=3)
    g.a(364.4, 'abierta', x=-0.24, y=-0.2, z=-0.062, gira=-88, vuelca=-96, dobla=0, ant=1, dur=0)
    for i, (t, x) in enumerate(((364.54, -0.2), (364.74, -0.165), (364.98, -0.125))):
        g.p(t - 0.09, 'pinza', x=x - 0.02, z=-0.045, dobla=16, ant=2, dur=0)
        g.p(t, 'abierta', x=x, z=-0.066, dobla=0, ant=2, dur=0)
    for i in range(7):
        t = 365.12 + i * 0.155
        for k, c in enumerate(('indice', 'medio', 'anular', 'menique')):
            g.K[c] += [(F(t + 0.035 * k), 0.0, 's'), (F(t + 0.035 * k + 0.05), 20.0, 's'), (F(t + 0.035 * k + 0.1), 0.0, 's')]
    g.a(365.12, 'plana', dobla=6, ant=2, dur=0)
    g.a(366.2, 'plana', dobla=6)
    g.a(366.26, 'relajada', x=-0.12, y=-0.2, z=0.0, gira=-70, vuelca=0, dobla=10, ant=1, dur=0)
    g.p(366.44, 'susto', ladea=-24, dobla=30, x=-0.15, ant=1)
    g.p(366.72, 'susto', x=-0.27, y=-0.24, ladea=-58, z=-0.02, dobla=20, ant=2, dur=0, modo='f')
    g.p(367.0, 'abierta', x=-0.29, ladea=-50, ant=2)
    g.a(367.4, 'abierta', x=-0.27, ladea=-34, dobla=10)
    g.p(367.66, 'susto', x=-0.22, ladea=0, z=0.0, dobla=-16, gira=-30, ant=3)
    g.p(368.4, 'relajada', gira=-60, dobla=-4, x=-0.17, y=-0.18, ant=7)
    g.p(369.0, 'abierta', gira=-84, dobla=6, x=-0.13, ant=5)
    g.p(369.6, 'relajada', gira=-86, x=-0.055, y=-0.12, dobla=14, ant=7)
    g.p(370.0, 'relajada', dobla=4, ant=3)
    g.a(370.2, 'relajada', x=-0.02, y=-0.22, z=0.0, gira=-120, dobla=6, vuelca=0, ladea=0, ant=1, dur=0)
    g.p(370.42, 'susto', gira=176, dobla=-12, z=0.02, ant=3)
    g.p(370.95, 'abierta', dobla=-18, z=0.03, ant=6)
    g.a(371.92, 'relajada', x=-0.14, y=-0.18, z=0.0, gira=40, dobla=14, ant=1, dur=0)
    g.p(372.64, 'relajada', dobla=24, ant=6)
    g.a(373.08, 'relajada', x=0.09, y=0.05, gira=84, dobla=16, ant=1, dur=0)
    g.p(373.3, 'abierta', dobla=2, ant=3)
    g.a(374.04, 'relajada', x=-0.1, y=-0.13, gira=-88, dobla=14, ant=1, dur=0)
    g.p(374.62, 'senala', x=-0.1, vuelca=-36, z=0.0, ant=5)
    g.a(375.02, 'senala', x=-0.085)
    g.a(375.08, 'relajada', x=-0.03, y=-0.24, z=0.0, gira=-20, vuelca=0, dobla=10, ant=1, dur=0)
    g.p(375.52, 'susto', dobla=-14, z=0.03, brillo=1.8, gira=0, ant=3)
    g.p(376.3, 'abierta', dobla=-4, z=0.045, rueda=6, ant=8)
    g.a(377, 'abierta', rueda=-4, dobla=0)
    g.hornea()
    estela(e, g, ritmo=0.9, extra=[(375.52, 30, 1)])
    pun = lambda f: Vector(g.puno(f)) + Vector((0, -0.004, -0.002))
    FL = [(359.9, 1.05), (366.44, 1.03), (366.88, 1.0004, 'e'), (367.34, 1.0004), (367.8, 1.05), (377, 1.05)]

    def ruta(f):
        a = AN(f)
        k = e.curva(FL, f)
        p = pun(f)
        return [tuple(v) for v in cuelga(DO, a, (DO - a).length * (1 + (k - 1) * 0.4), 18) + cuelga(a, p, (a - p).length * (1 + (k - 1) * 3), 18)[1:]]
    h = hilo(e, ruta, 0.0011, brillo=1.4)
    visible(h, [(F(366.24), F(370.18) - 1), (F(375.06), n)])
    AP = lambda v, a, b: [(359.9, v * a), (TL, v * a), (TL + 0.05, v * b * 0.6, 'e'), (TL + 0.1, v * a * 2), (TL + 0.18, v * b, 'e'), (377, v * b)]
    for o in list(s.objects):
        if o.type == 'LIGHT' and o.data.type in ('AREA', 'SPOT') and (not o.data.animation_data) and (o.parent is None):
            v = o.data.energy
            e.valor(o.data, 'energy', AP(v, *((0.16, 0.5) if o in g.estrella else (0.3, 0.7) if o.name == e.luna.name else (0.05, 1.0))))
    e.valor(e.luz_puerta.data, 'energy', [(359.9, 3), (366.7, 3), (366.9, 60, 'e'), (367.7, 80), (377, 80)])
    lp = next((m for m in bpy.data.materials if m.name.startswith('LuzPuerta'))).node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    v = lp.default_value
    e.valor(lp, 'default_value', [(359.9, v * 0.04), (366.7, v * 0.04), (366.9, v * 0.7, 'e'), (377, v)])
    r1 = luz('AREA', (-0.8, 0.75, 0.5), 0, (-0.05, -0.1, 0.08), 0.35, (0.42, 0.6, 1))
    r2 = luz('AREA', (0.95, 0.55, 0.45), 0, (0.0, -0.1, 0.08), 0.3, (0.55, 0.66, 1))
    [setattr(L, 'visible_camera', False) for L in (r1, r2)]
    for L, v in ((r1, 3.2), (r2, 2.2)):
        e.valor(L.data, 'energy', [(359.9, v * 0.45), (360.6, v), (TL, v), (TL + 0.1, 0, 'e'), (377, 0)])
    cl = luz('AREA', (-0.9, -1.5, 1.3), 0, (0.1, 0, 0.1), 1.0, (1, 0.8, 0.58))
    cl.visible_glossy = False
    cl.visible_camera = False
    e.valor(cl.data, 'energy', AP(13, 0, 1))
    X, G = pared_dibujos(e)
    [visible(o, [(F(370.16), F(371.92) - 1)]) for o in X]
    lw = luz('AREA', (0.1, -1.25, 1.9), 0, (0.1, -2.35, 0.65), 0.9, (1, 0.8, 0.55))
    lw2 = luz('SPOT', (-0.9, -0.9, 1.5), 0, (0.1, -2.35, 0.75), 0.05, (1, 0.76, 0.48), angulo=math.radians(62), mezcla=0.9)
    for L, v in ((lw, 13), (lw2, 26)):
        L.visible_camera = False
        e.valor(L.data, 'energy', [(359.9, 0), (370.14, 0), (370.18, v * 0.35), (370.4, v, 'e'), (371.9, v), (371.94, 0, 'e'), (377, 0)])
    en = lambda t: [(359.9, 0), (t - 0.02, 0), (t + 0.05, 1.3, 'e'), (t + 0.4, 0.85), (377, 0.9)]
    nudo_vivo(e, tuple(CU + Vector((0.004, -0.0715, 0.046))), 0.006, (80, 0, 0), en(372.64), 0.07)
    nudo_vivo(e, (-0.071, 0.188, 0.049), 0.0075, (12, 0, 30), en(373.16), 0.07)
    nudo_vivo(e, tuple(ND['silla'] + Vector((-0.0032, 0, 0.0))), 0.005, (90, 0, -90), en(374.62), 0.07)
    nudo_vivo(e, (-0.52, 0.155, 0.055), 0.008, (90, 0, 0), en(375.5), 0.07)
    nudo_vivo(e, (0.4, 0.2, 0.026), 0.0075, (30, 0, 0), en(375.56), 0.07)
    nudo_vivo(e, (0.255, -0.1262, 0.07), 0.0034, (90, 0, 0), en(375.52), 0.07)
    polvo(300, (0.0, -0.05, 0.3), (1.0, 0.5, 0.5), 0.0009, (0.004, 0.008, 0.004), (1, 0.8, 0.55), 0, 6)
    cv = Vector((-0.16, 0.1, 0.05))
    e.camara([(359.9, dict(ve=(), l=(-0.02, -0.92, 0.17), m=(-0.02, -0.05, 0.115), l2=(0.0, -0.84, 0.16), lente=33, f=3.2, foco=(-0.08, -0.16, 0.11), golpes=[(361.1, 0.004)])), (363.04, dict(ve=(), l=(0.02, -0.52, 0.12), m=(-0.005, -0.09, 0.09), l2=(0.03, -0.48, 0.12), lente=36, f=3.4, foco=(-0.02, -0.1, 0.09))), (363.9, dict(ve=(), l=(-0.22, -0.5, 0.15), m=(-0.21, -0.07, 0.08), l2=(-0.23, -0.46, 0.15), lente=36, f=3.4, foco=(-0.22, -0.08, 0.08))), (364.36, dict(ve=(), l=(0.0, -0.62, 0.12), m=(-0.06, -0.22, 0.055), l2=(0.06, -0.6, 0.12), lente=36, f=3.4, foco=(-0.06, -0.24, 0.05))), (366.22, dict(ve=(), l=(-0.02, -1.28, 0.26), m=(0.0, 0.0, 0.235), l2=(0.0, -1.22, 0.26), lente=30, f=4.5, foco=(-0.15, -0.18, 0.12), golpes=[(366.72, 0.004)])), (366.92, dict(ve=(), l=tuple(AN(1) + Vector((-0.1, -0.36, -0.05))), m=tuple(AN(1) + Vector((-0.02, 0, -0.015))), l2=tuple(AN(1) + Vector((-0.09, -0.33, -0.06))), lente=40, f=4.5, foco=tuple(AN(1)))), (367.46, dict(ve=(), l=(-0.06, -1.02, 0.23), m=(0.02, 0.0, 0.15), l2=(0.02, -1.34, 0.34), m2=(0.03, 0.1, 0.2), lente=30, lente2=28, f=5.6, foco=(-0.1, -0.1, 0.12), curva='f')), (368.92, dict(ve=(), l=(0.14, -0.56, 0.17), m=(0.1, -0.05, 0.085), l2=(0.12, -0.52, 0.165), lente=36, f=4.5, foco=(0.1, -0.09, 0.07))), (370.16, dict(ve=(), l=(0.2, 0.46, 0.2), m=(0.02, -2.3, 0.6), l2=(0.14, 0.34, 0.24), m2=(0.05, -2.3, 0.7), lente=27, f=7, foco=(-0.02, -0.22, 0.13), foco2=(0.05, -2.3, 0.7), cambio=370.4)), (371.08, dict(ve=(), l=(0.1, -1.35, 0.8), m=(0.1, -2.35, 0.72), l2=(0.1, -1.52, 0.78), lente=36, f=6, foco=(0.1, -2.34, 0.72))), (371.9, dict(ve=(), l=(-0.17, -0.56, 0.18), m=(-0.24, -0.06, 0.085), l2=(-0.2, -0.5, 0.17), lente=36, f=4, foco=(-0.27, -0.11, 0.06))), (373.04, dict(ve=(), l=(-0.02, -0.34, 0.21), m=(cv.x + 0.02, cv.y + 0.04, cv.z + 0.04), l2=(-0.04, -0.28, 0.19), lente=36, f=4, foco=tuple(cv))), (374.0, dict(ve=(), l=(-0.1, -0.46, 0.17), m=(0.035, -0.08, 0.09), l2=(-0.09, -0.42, 0.165), lente=36, f=4.5, foco=(0.05, -0.1, 0.09))), (375.04, dict(ve=(), l=(-0.02, -1.02, 0.24), m=(-0.03, 0.02, 0.155), l2=(-0.02, -1.22, 0.29), m2=(-0.02, 0.06, 0.185), lente=29, f=5.6, foco=(-0.03, -0.2, 0.13)))])
