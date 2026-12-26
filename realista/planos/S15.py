from pano import *
AJUSTES = dict(muestras=26)
SONIDOS = [(143.82, 'cuenco', 0.5, 'D3'), (146.42, 'toque', 0.3), (146.64, 'tela_corre', 0.5), (147.28, 'tela_cae', 0.45), (150.62, 'golpe_madera', 0.6), (150.9, 'golpe_madera', 0.6)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.45)
    F = e.f
    mu = pbr('clay_plaster', '2k', 0.55, 1.1, tinte=(0.7, 0.76, 0.86))
    caja((5.4, 0.05, 4.2), (0, -2.7, 1.3), mu)
    Y = -0.3
    L, cj, alto = espejo((0, Y, 0))
    W = 0.4
    nx = 46
    X0, ps, jt = colgado(0.285, 0.165, W, Y - 0.008, alto, 0.24, 0.36, 0.036, nx, pliegues=5)

    def fijos(f):
        t = (f - 1) / 24 + e.ini
        a = e.curva([(142, 0.0), (146.44, 0), (146.52, 0.03, 'e'), (146.66, 0.05), (147.26, 1, 'i'), (151.6, 1)], f)
        b = 0.03 * math.exp(-max(0, t - 147.26) * 5) * math.sin(max(0, t - 147.26) * 22)
        x1 = 0.165 - (0.165 + 0.012) * (a + b * 0.5)
        return {(jt, i): (0.285 + (x1 - 0.285) * i / (nx - 1), Y - 0.008, alto + 0.005) for i in range(0, nx, 5)}
    pa, V = pano(e, X0, ps, fijos, [cj], mat_lino((0.03, 0.046, 0.09)), previo=46)
    cu = cuenco((0.02, 0.17, 0), 0.056)
    cu.rotation_mode = 'XYZ'
    ondas(e, (0.02, 0.17, 0.052), [(143.84, 1.0), (144.06, 0.6), (144.72, 0.7)], r0=0.06, r1=0.07, giro=(90, 0, 0), mota=0.0031, fuerza=11, hasta=145.38, semilla=15, cuantas=420)
    for f in range(F(143.82), F(145.6)):
        t = (f - F(143.82)) / 24
        cu.rotation_euler = (math.radians(1.5) * math.sin(t * 34) * math.exp(-t * 1.8), math.radians(1.1) * math.cos(t * 31) * math.exp(-t * 1.8), 0)
        cu.keyframe_insert('rotation_euler', frame=f)
    lc = luz('SPOT', (0.1, -0.1, 0.34), 0, (0.02, 0.17, 0.02), 0.02, (1, 0.7, 0.38), angulo=math.radians(34), mezcla=0.6)
    e.valor(lc.data, 'energy', [(142, 0.8), (143.78, 0.8), (143.86, 4.2, 'e'), (145.3, 2.0), (147, 0.8), (147.4, 0.1)])
    g = e.guante(loc=(-0.16, 0.06, 0.02), semilla=41)
    g.parche()
    g.K['gira'] = [(1, 150.0, 's')]
    g.a(142.5, 'relajada', x=-0.125, y=-0.04, z=0.035, gira=20, dobla=10)
    g.p(143.14, 'pinza', dobla=22, rueda=10, gira=8, ant=5)
    g.a(143.75, rueda=-6, dobla=14)
    g.a(144.8, 'relajada', gira=14)
    g.p(145.44, 'abierta', dobla=2, rueda=0, gira=0, ant=4)
    g.p(146.4, 'senala', y=-0.075, dobla=16, gira=-8, x=-0.1, ant=7, dur=1)
    g.p(146.66, 'susto', y=-0.03, dobla=-10, x=-0.125, ant=1, dur=2)
    g.a(147.1, 'relajada', gira=-14, dobla=0)
    g.p(147.32, 'susto', dobla=-14, ant=2)
    g.a(147.95, 'triste', dobla=12, gira=0, brillo=0.7)
    g.a(148.6, rueda=-7)
    g.p(149.3, 'triste', dobla=24, brillo=0.32, ant=6, dur=5)
    g.a(149.86, 'triste', dobla=44, z=0.012, rueda=4, brillo=0.18, ant=8, dur=6)
    g.p(150.64, 'susto', z=0.05, dobla=-4, ant=0, dur=2, brillo=0.6)
    g.p(150.92, 'susto', gira=96, z=0.045, rueda=-8, ant=1, dur=3)
    g.a(151.4, 'relajada', gira=112, dobla=4, brillo=0.9)
    g.hornea()
    estela(e, g, ritmo=1.4)
    re = luz('AREA', (0.08, Y + 0.03, 0.25), 0, (-0.125, -0.02, 0.13), 0.16, (1, 0.66, 0.34))
    re.visible_camera = False
    re.visible_glossy = False
    e.valor(re.data, 'energy', [(142, 1.5), (146.66, 1.5), (147.28, 0.1, 'i'), (149.2, 0.06), (149.5, 0.0), (151.6, 0.0)])
    fr = luz('AREA', (-0.42, Y - 0.1, 0.52), 0, (-0.125, -0.02, 0.12), 0.2, (0.5, 0.66, 1))
    fr.visible_camera = False
    fr.visible_glossy = False
    e.valor(fr.data, 'energy', [(142, 1.5), (146.66, 1.5), (147.3, 0.7), (149.2, 0.45), (149.5, 0.12), (151.6, 0.12)])
    for q in e.relleno + [e.luna, e.ventana]:
        v = q.data.energy
        e.valor(q.data, 'energy', [(142, v), (147.2, v), (149.1, v * 0.5), (149.45, v * 0.1), (151.6, v * 0.1)])
    e.camara([(142.0, dict(ve=(), l=(0.07, 0.52, 0.225), m=(-0.01, Y, 0.225), l2=(0.06, 0.45, 0.225), lente=30, f=4.5, foco=(-0.06, Y - 0.35, 0.15))), (143.74, dict(ve=(), l=(0.17, -0.02, 0.115), m=(0.015, 0.17, 0.03), l2=(0.15, -0.005, 0.105), lente=46, f=11, foco=(0.02, 0.13, 0.04))), (145.38, dict(ve=(), l=(0.06, 0.46, 0.22), m=(-0.01, Y, 0.225), l2=(0.055, 0.41, 0.22), lente=31, f=4.5, foco=(-0.06, Y - 0.35, 0.15))), (148.8, dict(ve=(), l=(0.02, 0.46, 0.205), m=(-0.085, Y, 0.19), l2=(0.015, 0.4, 0.2), m2=(-0.09, Y, 0.18), lente=39, f=4.5, foco=(-0.11, Y - 0.3, 0.13)))])
