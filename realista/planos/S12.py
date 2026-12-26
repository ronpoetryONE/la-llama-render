from cosas import *
import P20
from bloque_c import cada_cuadro
AJUSTES = dict(muestras=24)
SONIDOS = [(114.42, 'libro_abre', 0.4), (116.32, 'laton_pone', 0.45, 'A4'), (117.08, 'laton_cae', 0.35), (118.22, 'orden', 0.7, 'D3'), (119.68, 'cuero_mesa', 0.55), (120.86, 'pisadas_hilo', 0.4)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.55)
    F = e.f
    P20.ORDEN = F(118.22) - 37
    P20.ASIENTA = F(118.22) + 4
    pl, mv = P20.libro(s)
    pl.rotation_euler = (0, 0, math.radians(-7))
    pl.location = (-0.1, 0.0, 0)
    cada_cuadro(mv)
    bpy.context.view_layer.update()
    w = lambda x, y, z: pl.matrix_world @ Vector((x, y, z))
    T1, T2 = ((1, F(116.16) - 1), (F(117.62), F(118.92) - 1))
    for o in pl.children_recursive:
        visible(o, [T1, T2])
    sl = luz('SPOT', (-1.1, 0.75, 0.62), 0, (-0.08, 0.02, 0), 0.018, (1, 0.76, 0.48), angulo=math.radians(19), mezcla=0.4)
    e.valor(sl.data, 'energy', [(114.1, 20), (114.36, 20), (114.48, 150, 'e'), (116.15, 150), (116.16, 0, 'h'), (117.61, 0), (117.62, 110, 'h'), (118.12, 110), (118.24, 330, 'e'), (118.9, 240), (118.92, 0, 'h')])
    cp = centrada(suelta(modelo('brass_goblets', '2k'), 'brass_goblet_01'), 0.52, True)
    cp.visible_shadow = True
    h = cp['h'] / 2
    V = Vector((-0.06, -0.1, 0))
    e.mueve(cp, loc=[(114.1, tuple(V + Vector((0, 0, h)))), (116.86, tuple(V + Vector((0, 0, h)))), (117.08, tuple(V + Vector((0.015, 0.01, h + 0.115))), 'f'), (117.7, tuple(V + Vector((0.022, 0.01, h + 0.122))))], rot=[(114.1, (0, 0, 20)), (116.86, (0, 0, 20)), (117.1, (0, 28, 24), 'f'), (117.7, (0, 34, 24))])
    visible(cp, [(F(116.16), F(117.62) - 1)])
    ag = aguja(0.12, 0.0017, mat('AceroCal', (0.95, 0.86, 0.72), 0.27, 1, emision=(1, 0.62, 0.28), fuerza=0.1))
    K = [(114.1, (0.2, -0.16, 0.28)), (116.16, (0.2, -0.15, 0.27)), (116.34, tuple(V + Vector((0.03, -0.01, 2 * h + 0.004))), 'e'), (116.5, tuple(V + Vector((0.06, -0.02, 2 * h + 0.05))), 'f'), (116.9, tuple(V + Vector((0.1, -0.03, 2 * h + 0.02)))), (117.08, tuple(V + Vector((0.13, -0.03, 2 * h + 0.115))), 'f'), (117.6, tuple(V + Vector((0.135, -0.03, 2 * h + 0.12))))]
    e.mueve(ag, loc=K, rot=[(114.1, (0, 30, 0)), (116.16, (0, 34, 0)), (116.34, (0, 24, 0), 'e'), (116.7, (0, 40, 0)), (117.08, (0, 62, 0), 'f'), (117.6, (0, 58, 0))])
    visible(ag, [(F(116.16), F(117.62) - 1)])
    hh = e.soga(lambda f: tuple(ag.matrix_basis @ Vector((0, 0, 0.105)) if 0 else Vector(e.curva(K, f)) + Vector((0.075, 0, 0.085))), lambda f: (0.55, 0.25, 0.55), 0.62, k=24, radio=0.0007, nombre='HiloAguja')
    visible(hh, [(F(116.16), F(117.62) - 1)])
    g = e.guante(loc=(-0.06, -0.03, 0.26), semilla=15)
    g.parche()
    g.K['gira'] = [(1, 20.0, 's')]
    g.K['dedos'] = [(1, 50.0, 's')]
    g.p(119.12, 'puno', brillo=2.4, gira=150, z=0.25, ant=8, dur=1)
    g.a(119.5, 'abierta', gira=360, z=0.24, ant=6, dur=0)
    g.p(119.68, 'puno', z=-0.012, gira=372, dobla=14, brillo=2.2, ant=4, dur=1)
    g.p(119.98, 'abierta', z=0.02, dobla=-8, brillo=1.8, hincha=0.35, ant=4)
    g.a(120.25, 'relajada', z=0.012, hincha=0, rueda=14, gira=350, brillo=1.3)
    g.a(120.6, rueda=-12, gira=372, dedos=4)
    g.a(121.7, rueda=8)
    g.hornea()
    es = estela(e, g, extra=[(119.14, 70, 1), (119.68, 60, 1)])
    g.solo((119.14, 120.52), mas=[es])
    polvareda(e, F(119.68), (-0.06, -0.03, 0.002), n=130, fuerza=0.42, semilla=4)
    N = 150
    T = np.zeros((n, N, 3))
    for f in range(1, n + 1):
        t = e.ini + (f - 1) / 24
        k = t - 118.92
        c = Vector(g.V[f - 1].mean(0))
        q = max(0, min(1, (k + 0.05) / 0.34))
        r = mezcla(0.24, 0.045, suave(q))
        u = np.linspace(0, 1, N)
        a = u * math.tau * 4.2 + k * 17
        T[f - 1] = np.stack([c.x + r * np.cos(a) * (1 - 0.25 * u), c.y + r * np.sin(a) * (1 - 0.25 * u), c.z - 0.11 + 0.24 * u + 0.0 * a], 1)
    ti = tubo(e, T, 0.0008, mat_hebra((0.8, 0.42, 0.12), 1.2, 0.006, 2.0), 'Espiral')
    visible(ti, [(F(118.92), F(119.2))])
    L = moldes_guante()
    rd = random.Random(2)
    for i, o in enumerate(L):
        a = i * math.tau / 6
        e.mueve(o, loc=[(114.1, (-0.06 + 0.22 * math.cos(a), -0.03 + 0.22 * math.sin(a), 0.24 + rd.uniform(-0.08, 0.08))), (118.92, (-0.06 + 0.2 * math.cos(a), -0.03 + 0.2 * math.sin(a), 0.24 + rd.uniform(-0.06, 0.06))), (119.13, (-0.06, -0.03, 0.25), 'e')], rot=[(114.1, (80, 0, a * 57)), (118.92, (80, rd.uniform(-50, 50), a * 57)), (119.13, (90, 0, a * 57 + 160), 'e')], esc=[(114.1, 1), (119.05, 1), (119.14, 0.55, 'e')])
        visible(o, [(F(118.92), F(119.14) - 1)])
    lg = luz('AREA', (-0.55, -0.55, 0.55), 0, (-0.06, 0, 0.15), 0.25, (1, 0.8, 0.56))
    lg.visible_camera = False
    e.valor(lg.data, 'energy', [(114.1, 0), (116.14, 0), (116.16, 9, 'h'), (117.61, 9), (117.62, 0, 'h'), (118.9, 0), (118.92, 5, 'h'), (119.12, 5), (119.18, 22, 'e'), (119.7, 8), (120.5, 6), (120.52, 0, 'h')])
    Q = Vector((0, 60, 20))
    from guante import cuero
    m = cuero((0.0085, 0.0076, 0.0074), 0.36)
    B = [(-0.09 + 0.18 * i / 60, -0.03) for i in range(60)] + [(0.09, -0.03 + 0.3 * i / 90) for i in range(90)] + [(0.09 - 0.18 * i / 60, 0.27) for i in range(60)] + [(-0.09, 0.27 - 0.3 * i / 90) for i in range(90)]
    c = pieza(B, m, 0.0036, 0.0011, 0.003, semilla=8, nombre='Duna')
    c.location = Q
    bpy.context.view_layer.update()
    bv = BVHTree.FromObject(c, bpy.context.evaluated_depsgraph_get())
    mh = mat_hebra((0.9, 0.55, 0.2), 0.55, 0.0022, 0.01)
    ho = mat('Hoyo', (0.002, 0.002, 0.002), 1)
    NP = 22
    for i in range(NP):
        y = 0.012 + 0.0092 * i
        x = 0.007 * math.sin(y * 26) + (0.0042 if i % 2 else -0.0042)
        x1 = 0.007 * math.sin((y + 0.004) * 26) + (0.0042 if i % 2 else -0.0042)
        z = bv.ray_cast(Vector((x, y, 0.1)), Vector((0, 0, -1)))[0]
        no = bv.ray_cast(Vector((x, y, 0.1)), Vector((0, 0, -1)))[1]
        cv = bpy.data.curves.new('Paso', 'CURVE')
        cv.dimensions = '3D'
        cv.bevel_depth = 0.00075
        cv.bevel_resolution = 4
        cv.materials.append(mh)
        sp = cv.splines.new('POLY')
        sp.points.add(20)
        [setattr(q, 'co', ((j / 20 - 0.5) * (x1 - x) * 1.0, (j / 20 - 0.5) * 0.0058, 0.0011 * math.sin(math.pi * j / 20) - 0.0003, 1)) for j, q in enumerate(sp.points)]
        o = bpy.data.objects.new('Paso', cv)
        s.collection.objects.link(o)
        t = 120.6 + 0.052 * i if i < 5 else 120.86 + (i - 5) * 0.05
        p = Q + z
        e.mueve(o, loc=[(114.1, tuple(p + Vector((0, 0, 0.01)))), (t - 0.09, tuple(p + Vector((0, 0, 0.01)))), (t, tuple(p), 'e')])
        visible(o, [(F(t - 0.07), n)])
        for d in (-1, 1):
            hh_ = torno([(0, 0.0), (0.0009, 0.0), (0.0011, -0.0004)], ho, 14, 'Hoyo')
            hh_.location = p + Vector((0, 0.0029 * d, 0.00025))
    for w_, l_, c_, t_ in ((0.42, (-0.16, 0.2, 0.06), (0.62, 0.76, 1), 0.03), (0.22, (0.13, 0.3, 0.05), (1, 0.64, 0.32), 0.05)):
        L_ = luz('AREA', tuple(Q + Vector(l_)), 0, tuple(Q + Vector((0, 0.08, 0))), t_, c_)
        L_.visible_camera = False
        e.valor(L_.data, 'energy', [(114.1, 0), (120.5, 0), (120.52, w_, 'h'), (121.8, w_)])
    al, _ = alma(e, lambda f: tuple(Q + Vector((0.007 * math.sin((0.012 + 0.0092 * max(0, (F(120.6) <= f) * ((f - F(120.6)) / 24 / 0.0505))) * 26), 0.012 + 0.0092 * max(0, (f - F(120.6)) / 24 / 0.0505) + 0.01, 0.022))), 0.8, energia=0.03, fuerza=lambda f: 1.0 if f >= F(120.52) else 0.0, cola=1.5, brillo=14)
    m1 = w(0.043, -0.004, 0.016)
    m2 = w(0.07, 0.024, 0.016)
    e.camara([(114.1, dict(ve=(), l=tuple(m1 + Vector((0.04, -0.3, 0.24))), m=tuple(m1), l2=tuple(m1 + Vector((0.03, -0.25, 0.2))), lente=50, f=8, foco=tuple(m1))), (116.16, dict(ve=(), con=[], l=(0.1, -0.6, 0.17), m=(0.0, -0.06, 0.1), l2=(0.07, -0.54, 0.15), m2=(0.0, -0.06, 0.095), lente=36, f=4.0, foco=(-0.06, -0.1, 0.06))), (117.62, dict(ve=(), l=tuple(m2 + Vector((0.03, -0.215, 0.2))), m=tuple(m2), l2=tuple(m2 + Vector((0.02, -0.165, 0.175))), lente=58, f=9, foco=tuple(m2))), (118.92, dict(con=[(-0.06, -0.03, 0.0)], l=(-0.02, -0.7, 0.1), m=(-0.06, 0.0, 0.19), l2=(-0.04, -0.52, 0.12), m2=(-0.06, 0.0, 0.13), lente=32, f=3.4, foco=(-0.06, -0.05, 0.14), golpes=[(119.68, 0.006)])), (120.52, dict(ve=(), l=tuple(Q + Vector((0.03, -0.06, 0.04))), m=tuple(Q + Vector((0.0, 0.055, 0.0))), l2=tuple(Q + Vector((0.012, -0.005, 0.036))), m2=tuple(Q + Vector((0.0, 0.13, 0.0))), lente=32, f=9, foco=tuple(Q + Vector((0, 0.03, 0))), foco2=tuple(Q + Vector((0, 0.105, 0)))))])
