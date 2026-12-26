from amiga import *
from despierto import *
from vapor import vapor
from cafe import taza
from sabios import blanco
from efectos_a import haz
AJUSTES = dict(muestras=28)
SONIDOS = [(399.72, 'taza_mesa', 0.25), (401.3, 'tela_roza', 0.3), (402.88, 'dedos_mesa', 0.3), (403.86, 'nudo_campana', 0.55), (404.84, 'cuerda_tensa', 0.5, 'D4'), (406.08, 'tiron_suave', 0.45), (406.82, 'luz_baja', 0.65), (409.56, 'tela_roza', 0.25), (412.34, 'calibre_clic', 0.35), (414.76, 'puntada', 0.4, 'A4'), (416.62, 'puerta_luz', 0.5)]

def construir(s, n):
    e = Escena(s, n)
    r = cuarto(e, alba=[(398.1, 0.6), (417.2, 0.85)], mesa=False, sitios=dict(violin=(-0.24, 0.3, -60), busto=(-0.66, 0.26, 24), reloj=(0.4, 0.22, 40)), copa=False, claves=[(398.1, 0.3), (404.7, 0.28), (405.4, 0.12), (408.4, 0.12), (409.6, 0.26), (417.2, 0.2)])
    F = e.f
    T1, T2 = ((-0.075, 0.1, 0), (0.215, 0.09, 0))
    k = 0.86
    for c, ro, se in ((T1, 150, 1), (T2, 20, 2)):
        q = taza(c, ro, se, False)
        q.scale = (k,) * 3
    for i, c in enumerate((T1, T2)):
        vapor((c[0], c[1], 0.046), 0.18, 0.055, n, (0, -0.9, 0.25), 0.26, (1, 0.9, 0.76), i + 1)
    cuadernillo(e, (0.43, -0.17, 0.0004), -14)
    g = e.guante(loc=(-0.115, -0.1, 0.0), semilla=201)
    g.parche()
    a = amiga(e, loc=(0.155, -0.09, 0.0), semilla=202)
    Bq = blanco(e, loc=(-0.05, 0.02, 0.0), semilla=203)
    g.K['gira'] = [(1, -40.0, 's')]
    a.K['gira'] = [(1, 52.0, 's')]
    a.p(399.02, 'relajada', rueda=-10, dobla=16, ant=5)
    g.p(399.2, 'relajada', gira=-62, dobla=8, ant=5)
    a.p(399.72, 'relajada', rueda=0, ladea=12, dobla=6, ant=7)
    a.a(400.6, ladea=4, dobla=10)
    g.a(400.4, 'relajada', dobla=14, ladea=-6)
    a.p(401.3, 'abierta', vuelca=-46, dobla=-10, gira=120, z=0.02, ladea=0, ant=6)
    g.p(401.44, 'susto', dobla=-4, ant=3)
    a.p(401.96, 'abierta', vuelca=-54, ant=5)
    g.a(402.3, 'relajada', dobla=10, ladea=0, gira=-58)
    NX = Vector((-0.115, -0.1, 0))
    g.a(402.46, 'relajada', x=NX.x, y=NX.y, z=0.045, gira=-30, dobla=10, vuelca=0, ladea=0, ant=1, dur=0)
    a.a(402.46, 'relajada', x=0.1, y=-0.165, z=-0.02, gira=88, vuelca=-52, dobla=14, ant=1, dur=0)
    a.p(402.9, 'senala', x=0.058, y=-0.15, z=-0.045, gira=88, vuelca=-84, dobla=10, ant=4, dur=0)
    a.a(403.6, 'senala', x=0.066, ant=6)
    a.p(403.88, 'senala', x=0.048, ant=3, dur=0)
    g.p(404.0, 'pecho', dobla=22, brillo=1.3, ant=4)
    a.a(404.66, 'relajada', x=0.12, vuelca=-40, dobla=16)
    g.a(404.7, 'relajada', x=-0.02, y=-0.1, z=0.0, gira=-8, dobla=16, brillo=0.6, ant=1, dur=0)
    a.a(404.7, 'relajada', x=0.24, y=-0.05, z=0.0, gira=40, vuelca=0, dobla=10, ant=1, dur=0)
    g.p(404.92, 'susto', dobla=-10, z=0.012, ant=2)
    g.a(405.6, 'abierta', dobla=-2, z=0.01)
    g.p(406.1, 'relajada', z=0.075, dobla=-14, ladea=8, ant=3, dur=1)
    g.a(406.6, 'relajada', z=0.05, dobla=4, ladea=2)
    g.p(406.92, 'abierta', z=0.062, dobla=-16, ladea=0, brillo=2.4, ant=4)
    g.a(407.6, 'abierta', z=0.075, dobla=-10, rueda=6, brillo=2.6)
    g.a(408.4, 'relajada', z=0.05, dobla=6, rueda=0, brillo=2.0)
    a.p(406.96, 'abierta', dobla=-6, ant=4)
    a.a(408.2, 'relajada', dobla=12)
    g.a(408.52, 'relajada', x=-0.12, y=-0.09, z=0.02, gira=-20, dobla=22, brillo=1.5, ant=1, dur=0)
    a.a(408.52, 'relajada', x=0.12, y=-0.05, z=0.0, gira=46, dobla=10, ant=1, dur=0)
    g.p(409.1, 'pecho', dobla=30, ant=6)
    g.p(409.6, 'susto', dobla=-6, gira=-56, z=0.045, ant=3)
    g.p(410.2, 'abierta', dobla=4, gira=-74, z=0.02, ant=5)
    a.p(410.56, 'relajada', ladea=10, rueda=6, ant=5)
    g.p(411.12, 'relajada', dobla=16, ladea=-8, ant=6)
    a.a(411.5, 'relajada', ladea=0, rueda=0)
    Bq.K['gira'] = [(1, 172.0, 's')]
    Bq.a(412.14, 'pinza', gira=150, dobla=22, ant=1, dur=0)
    Bq.p(412.52, 'pinza', dobla=30, ant=5)
    Bq.p(412.94, 'pinza', dobla=24, ant=3)
    Bq.p(413.3, 'pinza', dobla=34, ant=5)
    g.a(413.78, 'relajada', x=-0.1, y=-0.05, z=0.0, gira=4, dobla=2, vuelca=0, ladea=0, rueda=0, brillo=1.3, ant=1, dur=0)
    a.a(413.78, 'relajada', x=0.16, y=-0.12, z=0.0, gira=80, vuelca=-24, dobla=10, ant=1, dur=0)
    a.p(414.42, 'senala', x=0.085, y=-0.125, z=-0.02, gira=90, vuelca=-76, dobla=6, ant=6, dur=0)
    a.p(414.78, 'senala', x=0.036, ant=3, dur=0)
    a.a(415.4, 'senala', x=0.038, z=-0.006, ant=8, dur=0)
    g.p(414.86, 'relajada', dobla=10, brillo=1.8, ant=3)
    g.a(415.64, 'relajada', x=-0.13, y=-0.2, z=0.0, gira=6, dobla=10, ant=1, dur=0, brillo=1.3)
    a.a(415.64, 'senala', x=0.1, y=-0.18, z=0.0, gira=30, vuelca=-20, dobla=8, ladea=0, rueda=0, ant=1, dur=0)
    a.p(415.98, 'senala', gira=8, vuelca=-46, dobla=-4, z=0.03, ant=5, dur=1)
    a.a(416.7, 'senala', z=0.045, dobla=-6)
    g.p(416.2, 'relajada', gira=-4, dobla=-6, ant=4)
    g.p(416.66, 'abierta', dobla=-14, z=0.02, brillo=2.0, ant=3)
    g.hornea()
    a.hornea()
    Bq.hornea()
    estela(e, g, ritmo=1.0, extra=[(406.95, 46, 1.1)])
    visible(Bq.o, [(F(412.1), F(413.74) - 1)])
    [visible(o, [(F(412.1), F(413.74) - 1)]) for o, *_ in Bq.pegados]
    [e.valor(L.data, 'energy', [(398.1, 0), (412.08, 0), (412.1, 0.4, 'h'), (413.72, 0.4), (413.74, 0, 'h'), (417.2, 0)]) for L in Bq.luces + Bq.estrella]
    for z in (g, a):
        for o in [z.o] + [q[0] for q in z.pegados]:
            visible(o, [(1, F(412.1) - 1), (F(413.74), n)])
    C = calibre_(e)
    C.location = (-0.135, -0.045, 0.0)
    C.rotation_euler = (0, 0.1, -0.4)
    [visible(q, [(F(412.1), F(413.74) - 1)]) for q in C.children]
    NU = lambda f: Vector(g.puno(f)) + Vector((0.0, -0.006, 0.0))
    TS = [(398.1, 1.02), (404.7, 1.02), (404.88, 1.0001, 'e'), (406.0, 1.002), (406.1, 1.0001, 'e'), (406.9, 1.0008), (408.5, 1.004), (408.54, 1.015, 'h'), (415.6, 1.015), (416.0, 1.004), (417.2, 1.002)]
    ca = lambda f: cuelga(DO, NU(f), (DO - NU(f)).length * e.curva(TS, f), 60)
    h = hilo(e, ca, 0.0011, brillo=0.55)
    visible(h, [(1, F(412.1) - 1), (F(413.74), n)])
    nu = nudo(e, (0, 0, 0), 0.0095, (90, 0, 0), 2.2)
    m = nu.data.materials[0] = nu.data.materials[0].copy()
    [(setattr(nu, 'location', NU(f) + Vector((0, -0.004, 0))), nu.keyframe_insert('location', frame=f)) for f in range(1, n + 1)]
    e._lin(nu)
    visible(nu, [(1, F(412.1) - 1), (F(413.74), n)])
    e.valor(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', [(398.1, 0.5), (402.86, 0.6), (402.96, 2.5, 'e'), (403.84, 1.8), (403.92, 8, 'e'), (404.6, 4), (406.8, 3), (406.95, 9, 'e'), (409, 2), (417.2, 2)])
    p = lambda f: e.curva([(398.1, 0), (406.12, 0), (406.86, 1, 'e'), (417.2, 1)], f)
    bo = hilo(e, lambda f: [ca(f)[min(59, max(0, int(round(59 * max(0, p(f) - 0.16 * (1 - i / 11))))))] for i in range(12)], 0.0024, (1, 0.72, 0.34), 26, 'LuzBaja')
    visible(bo, [(F(406.14), F(406.92))])
    bl = luz('POINT', (0, 0, 0), 0, tam=0.02, color=(1, 0.7, 0.36))
    [(setattr(bl, 'location', ca(f)[int(59 * p(f))]), bl.keyframe_insert('location', frame=f)) for f in range(1, n + 1)]
    e._lin(bl)
    e.valor(bl.data, 'energy', [(398.1, 0), (406.12, 0), (406.2, 6, 'e'), (406.86, 1.2), (407.0, 1.6, 'e'), (408.4, 0.9), (408.5, 0.3, 'h'), (409.6, 0), (417.2, 0)])
    sp = luz('SPOT', tuple(DO + Vector((0, -0.1, 0.1))), 0, (-0.02, -0.1, 0.14), 0.03, (1, 0.68, 0.36), angulo=math.radians(9), mezcla=0.8)
    e.valor(sp.data, 'energy', [(398.1, 0), (406.5, 0), (407.0, 900, 's'), (408.4, 820), (408.5, 160, 'h'), (416.0, 160), (416.7, 900, 'e'), (417.2, 950)])
    hz = haz(tuple(DO), (-0.02, -0.1, 0.1), 0.01, 0.13, (1, 0.72, 0.4), 0.05)
    visible(hz, [(F(406.6), F(408.5) - 1)])
    e.valor(e.luz_puerta.data, 'energy', [(398.1, 80), (404.8, 90), (406.1, 200, 'e'), (408.4, 170), (409, 90), (415.9, 110), (416.66, 260, 'e'), (417.2, 260)])
    fr = luz('AREA', (-0.75, -0.65, 0.42), 0, (0.0, -0.08, 0.1), 0.35, (0.62, 0.74, 1))
    fr.visible_camera = False
    e.valor(fr.data, 'energy', [(398.1, 3.6), (404.6, 3.6), (405.2, 1.6), (408.4, 1.6), (408.5, 3.6, 'h'), (417.2, 3.6)])
    polvo(260, (0.0, -0.05, 0.3), (1.0, 0.5, 0.5), 0.0009, (0.004, 0.008, 0.004), (1, 0.86, 0.7), 0, 6)
    e.camara([(398.1, dict(ve=(), l=(0.03, -0.8, 0.19), m=(0.02, -0.06, 0.118), l2=(0.02, -0.7, 0.185), lente=35, f=3.4, foco=(0.06, -0.1, 0.13))), (402.42, dict(ve=(), l=(-0.05, -0.46, 0.13), m=(-0.055, -0.12, 0.075), l2=(-0.06, -0.36, 0.115), m2=(-0.075, -0.11, 0.066), lente=42, f=4, foco=(-0.1, -0.13, 0.06))), (404.68, dict(ve=(), l=(0.02, -1.06, 0.1), m=(0.08, 0.3, 0.26), l2=(-0.01, -0.76, 0.105), m2=(0.05, 0.3, 0.29), lente=29, f=4.5, foco=(-0.02, -0.11, 0.14))), (408.48, dict(ve=(), l=(0.0, -0.66, 0.19), m=(0.0, -0.06, 0.13), l2=(-0.01, -0.58, 0.18), lente=38, f=3.4, foco=(-0.1, -0.09, 0.14))), (412.1, dict(ve=(), l=(0.1, -0.56, 0.23), m=(-0.03, 0.02, 0.125), l2=(0.08, -0.52, 0.22), lente=40, f=4, foco=(-0.05, 0.02, 0.14))), (413.74, dict(ve=(), l=(-0.02, -0.5, 0.17), m=(-0.035, -0.06, 0.115), l2=(-0.03, -0.43, 0.16), lente=38, f=3.8, foco=(-0.08, -0.08, 0.1))), (415.6, dict(ve=(), l=(0.02, -0.98, 0.17), m=(0.1, 0.4, 0.27), l2=(0.04, -0.88, 0.165), m2=(0.12, 0.4, 0.31), lente=28, f=4.5, foco=(0.05, -0.19, 0.15), foco2=(0.45, 3.9, 1.05), cambio=416.56))])

def calibre_(e):
    la = bronce(0.24, (0.55, 0.53, 0.5))
    C = bpy.data.objects.new('CalibreM', None)
    e.s.collection.objects.link(C)
    for q in (caja((0.0016, 0.007, 0.115), (0, 0, 0.0575), la, 0.0004), caja((0.03, 0.006, 0.004), (0.015, 0, 0.002), la, 0.0008), caja((0.026, 0.006, 0.004), (0.013, 0, 0.05), la, 0.0008), caja((0.01, 0.0085, 0.018), (0, 0, 0.056), la, 0.0012)):
        q.parent = C
    return C
