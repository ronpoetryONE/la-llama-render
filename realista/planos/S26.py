from sabios import *
from cosas import *
from efectos_a import lupa
import micro
AJUSTES = dict(muestras=26)
SONIDOS = [(300.62, 'foco', 0.4), (301.38, 'tela_roza', 0.35), (302.14, 'metro_metal', 0.45), (304.56, 'dedo_no', 0.3), (305.28, 'pasos_arriba', 0.55), (308.12, 'aire_baja', 0.35), (309.78, 'tela_roza', 0.3), (310.52, 'aire_salto', 0.5), (312.72, 'aire_salto', 0.6), (315.92, 'viento_lejos', 0.55)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.5, sombras=[(305.3, 307.0, 1)])
    F = e.f
    g = e.guante(loc=(0.0, -0.02, 0.02), semilla=131)
    g.parche()
    g.K['gira'] = [(1, -20.0, 's')]
    J = jardinero(e, loc=(0.27, 0.1, 0.0), semilla=132)
    Bq = blanco(e, loc=(-0.27, 0.08, 0.0), semilla=133)
    H = fina(e, loc=(0.44, 0.26, 0.0), semilla=134)
    g.p(299.5, 'relajada', dobla=16, gira=-10, ant=4)
    g.p(300.3, 'relajada', dobla=4, gira=60, ant=6)
    g.p(300.7, 'relajada', gira=20, dobla=6, ant=4)
    g.a(301.3, 'plana', gira=-30, dobla=-4)
    g.p(301.9, rueda=4, ant=4)
    g.a(302.08, 'abierta', gira=0, dobla=-4, rueda=0, ant=1, dur=0)
    g.p(302.9, 'abierta', dobla=-8, ant=4)
    g.p(303.76, 'relajada', gira=-30, dobla=8, ant=5)
    g.p(304.24, 'relajada', gira=40, dobla=0, ant=5)
    g.p(304.6, 'relajada', gira=-60, dobla=6, ant=3)
    g.p(305.04, 'triste', gira=0, dobla=20, ant=4)
    g.a(306.4, 'triste', dobla=26)
    g.p(307.0, 'relajada', dobla=10, gira=-14, ant=6)
    g.a(307.36, 'relajada', x=0.06, y=-0.02, z=0.02, gira=150, dobla=8, ant=1, dur=0)
    g.p(307.76, 'relajada', dobla=-10, ant=5)
    g.p(308.16, 'relajada', dobla=6, gira=170, ant=4)
    g.a(309.2, 'relajada', dobla=16)
    g.a(309.42, 'relajada', x=0.0, y=-0.03, z=0.02, gira=40, dobla=0, rueda=0, ant=1, dur=0)
    g.p(309.8, 'relajada', gira=0, dobla=-4, z=0.02, ant=4)
    g.p(310.4, 'plana', dobla=-2, ant=5, dur=0)
    g.a(310.52, 'plana', x=0.0, y=0.0, z=0.0, gira=0, dobla=-2, ant=1, dur=0, vida=0.3)
    g.a(312.7, 'plana', dobla=2)
    J.K['gira'] = [(1, 70.0, 's')]
    J.p(300.62, 'relajada', dobla=14, gira=78, ant=4)
    J.a(301.28, 'senala', x=0.27, y=-0.02, z=0.03, gira=84, vuelca=-34, dobla=10, ant=6, dur=0)
    J.p(301.42, 'senala', x=0.215, ant=3, dur=0)
    J.a(301.72, 'senala', z=0.055, x=0.21)
    J.a(302.02, 'senala', z=0.02, x=0.215, dobla=16)
    J.p(302.4, 'relajada', x=0.27, y=0.08, vuelca=0, z=0.0, dobla=10, ant=5)
    J.p(303.3, 'pecho', gira=60, dobla=16, ant=5)
    J.p(304.1, 'relajada', gira=90, dobla=22, ant=5)
    J.p(304.66, 'relajada', dobla=10, ant=3)
    J.p(305.04, 'abierta', rueda=16, gira=30, dobla=0, ant=2)
    J.p(305.3, 'abierta', rueda=-16, ant=3)
    J.p(305.6, 'relajada', rueda=0, dobla=14, gira=50, ant=4)
    J.a(307, 'relajada', dobla=18)
    Bq.K['gira'] = [(1, -70.0, 's')]
    Bq.p(300.64, 'pinza', dobla=10, gira=-80, ant=4)
    Bq.a(301.9, 'pinza', dobla=16)
    Bq.a(302.08, 'pinza', x=-0.235, y=-0.05, z=0.03, gira=-84, vuelca=-30, dobla=8, ant=1, dur=0)
    Bq.p(302.18, 'pinza', x=-0.19, ant=2, dur=0)
    Bq.p(302.6, 'pinza', z=0.062, ant=3)
    Bq.p(302.98, 'pinza', z=0.035, dobla=12, ant=3)
    Bq.p(303.4, 'uno', x=-0.26, y=0.02, vuelca=0, z=0.02, dobla=4, gira=-40, ant=5)
    Bq.p(303.78, 'uno', dobla=20, ant=4)
    Bq.p(304.56, 'uno', gira=-10, rueda=14, dobla=0, z=0.05, ant=3, dur=1)
    Bq.p(304.74, 'uno', rueda=-14, ant=2, dur=0)
    Bq.p(304.92, 'uno', rueda=12, ant=2, dur=0)
    Bq.p(305.12, 'uno', rueda=0, ant=3)
    Bq.p(305.8, 'relajada', dobla=18, z=0.0, ant=6)
    Bq.a(307, 'relajada', dobla=22, gira=-30)
    H.K['gira'] = [(1, 60.0, 's')]
    H.p(300.66, 'pecho', dobla=10, gira=50, ant=4)
    H.p(302.8, 'pecho', dobla=20, ant=5)
    H.p(303.78, 'relajada', dobla=26, gira=66, ant=4)
    H.p(305.06, 'susto', rueda=-14, dobla=0, gira=20, ant=2)
    H.p(305.32, 'relajada', rueda=12, ant=3)
    H.p(305.64, 'relajada', rueda=0, dobla=12, ant=4)
    H.a(307, 'relajada', dobla=16)
    for q in (g, J, Bq, H):
        q.hornea()
    for q in (J, Bq, H):
        for o in [q.o] + [p[0] for p in q.pegados]:
            visible(o, [(F(300.5), F(307.26) - 1)])
        for L in q.luces + q.estrella:
            L.hide_render = False
    estela(e, g, ritmo=0.8)
    la = laton() if 'laton' in globals() else bronce(0.22, (0.8, 0.58, 0.24))
    C = bpy.data.objects.new('Calibre', None)
    s.collection.objects.link(C)
    for q in (caja((0.0016, 0.007, 0.115), (0, 0, 0.0575), la, 0.0004), caja((0.03, 0.006, 0.004), (0.015, 0, 0.002), la, 0.0008), caja((0.026, 0.006, 0.004), (0.013, 0, 0.05), la, 0.0008), caja((0.01, 0.0085, 0.018), (0, 0, 0.056), la, 0.0012)):
        q.parent = C
    for i in range(24):
        q = caja((0.0004, 0.0005, 0.0004), (0, 0, 0), mat('Marca', (0.02, 0.015, 0.01), 0.6), 0)
        q.scale = (3.2 if i % 5 == 0 else 2, 1, 1)
        q.parent = C
        q.location = (0, -0.0037, 0.004 + i * 0.0045)
    for f in range(1, n + 1):
        y = Vector(Bq.yema(f))
        u = suave(min(1, max(0, (f - F(303.06)) / 7)))
        C.location = (y + Vector((0.006, -0.012, -0.085))).lerp(Vector((-0.2, -0.13, 0.004)), u)
        C.rotation_euler = (u * math.pi / 2, math.radians(4 * math.sin(f * 0.09)) * (1 - u), math.radians(-8) * (1 - u) + u * 1.1)
        C.keyframe_insert('location', frame=f)
        C.keyframe_insert('rotation_euler', frame=f)
    e._lin(C)
    [visible(q, [(F(300.5), F(307.26) - 1)]) for q in C.children]
    Lp = lupa(radio=0.046, curva=0.17)
    hij = lambda o: [o] + [h for c in o.children for h in hij(c)]
    for q in [q for q in Lp.children if q.name.startswith('Torus')]:
        bpy.data.objects.remove(q)
    e.mueve(Lp, rot=[(299.2, (0, 140, -70)), (309.6, (0, 140, -70)), (309.8, (0, 158, 6), 'b'), (309.92, (0, 154, 0)), (310.5, (0, 152, 0))], loc=[(299.2, (0.16, -0.2, 0.12)), (309.6, (0.16, -0.2, 0.12)), (309.82, (0.012, -0.165, 0.165), 'b'), (310.5, (-0.002, -0.185, 0.165), 'e')])
    [visible(o, [(F(309.4), F(310.52) - 1)]) for o in hij(Lp) if o.type in ('MESH', 'CURVE')]
    for h_ in Lp.children:
        for m_ in h_.data.materials:
            if m_.name.startswith('Cristal'):
                m_.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.12
    for x, y, r, c in ((-0.12, -0.22, 14, (0.72, 0.64, 0.48)), (0.16, -0.19, -22, (0.66, 0.6, 0.47)), (0.33, -0.06, 8, (0.7, 0.62, 0.46))):
        q = caja((0.13, 0.09, 0.0006), (x, y, 0.0004), mat('Papel', c, 0.85), 0)
        q.rotation_euler.z = math.radians(r)
        visible(q, [(F(300.5), F(310.52) - 1)])
    k1 = luz('SPOT', (-0.18, -0.42, 0.85), 0, (0.04, 0.04, 0.06), 0.05, (1, 0.83, 0.58), angulo=math.radians(62), mezcla=0.6)
    k1.visible_camera = False
    e.valor(k1.data, 'energy', [(299.2, 1), (300.52, 1), (300.6, 15, 'e'), (305.2, 14), (305.34, 4, 'e'), (307.2, 4), (308.0, 7), (308.3, 3), (309.4, 7), (317.4, 7)])
    e.valor(e.luz_puerta.data, 'energy', [(299.2, 90), (305.24, 80), (305.32, 260, 'e'), (307.1, 220), (307.3, 100), (317.4, 60)])
    c2 = Vector((0, 60, 0))
    c3 = Vector((0, 110, 0))
    micro.piel(tuple(c2))
    micro.fibras(tuple(c3))
    q1 = luz('AREA', tuple(c2 + Vector((-1.5, 1.6, 0.65))), 75, tuple(c2), 0.7, (1, 0.62, 0.3))
    q2 = luz('AREA', tuple(c2 + Vector((1.6, 0.7, 0.9))), 16, tuple(c2), 0.8, (0.42, 0.62, 1))
    q3 = luz('AREA', tuple(c3 + Vector((-3.6, 8.5, 2.0))), 1700, tuple(c3 + Vector((0, 2, 0))), 1.6, (1, 0.6, 0.28))
    q4 = luz('AREA', tuple(c3 + Vector((3, -1.0, 3.5))), 60, tuple(c3 + Vector((0, 2, 0))), 2.0, (0.42, 0.6, 1))
    [setattr(q, 'visible_camera', False) for q in (q1, q2, q3, q4)]
    e.valor(q1.data, 'energy', [(299.2, 75), (312.7, 30), (313.72, 95, 'e'), (314.4, 60), (315.5, 105, 'e')])
    e.mueve(q1, loc=[(312.7, tuple(c2 + Vector((-1.7, 0.5, 0.5)))), (315.9, tuple(c2 + Vector((-0.5, 1.7, 0.7))))])
    for sem, cen, tam, kk, r in ((3, c3 + Vector((0, 3, 0.9)), (5, 7, 1.6), 700, 0.006), (4, c2 + Vector((0, 0, 0.25)), (1.6, 1.6, 0.3), 160, 0.0022)):
        polvo(kk, tuple(cen), tam, r, (0.02, 0.03, 0.01), (1, 0.8, 0.55), 0, sem)
    yo = lambda f: c3 + Vector((0.1 + 0.05 * math.sin(f * 0.05), 1.55 + 0.25 * (f - F(315.9)) / 36, 0.42 + 0.02 * math.sin(f * 0.11)))
    al, la_ = alma(e, yo, 12, 6, fuerza=lambda f: 1.0 if f >= F(315.9) else 0.0, brillo=14)
    fa, fl, Lf = lampara((0.62, 0.4, 0), 0.62, 7, rot=0.6, semilla=4)
    Lf.data.shadow_soft_size = 0.02
    V = lambda c, x, y, z: tuple(c + Vector((x, y, z)))
    e.camara([(299.2, dict(ve=(), l=(-0.05, -0.66, 0.17), m=(0.0, 0.0, 0.14), l2=(-0.03, -0.62, 0.17), lente=36, f=3.6, foco=(0.0, -0.02, 0.14))), (300.52, dict(ve=(), l=(-0.03, -1.16, 0.27), m=(0.07, 0.05, 0.125), l2=(-0.02, -1.02, 0.25), lente=30, f=4, foco=(0.0, 0.0, 0.13))), (301.28, dict(ve=(), l=(0.13, -0.5, 0.21), m=(0.075, 0.0, 0.15), l2=(0.11, -0.44, 0.2), lente=36, f=3.6, foco=(0.04, -0.03, 0.15))), (302.08, dict(ve=(), l=(-0.12, -0.48, 0.2), m=(-0.075, 0.0, 0.155), l2=(-0.09, -0.42, 0.19), lente=36, f=3.6, foco=(-0.05, -0.05, 0.15))), (302.8, dict(ve=(), l=(0.0, -1.06, 0.22), m=(0.1, 0.05, 0.165), l2=(0.01, -0.98, 0.215), lente=29, f=4, foco=(0.0, 0.0, 0.13), foco2=(0.42, 3.8, 1.05), cambio=305.28)), (307.26, dict(ve=(), l=(0.1, -1.02, 0.46), m=(0.16, 1.4, 0.02), l2=(0.07, -0.92, -0.1), m2=(0.11, 0.6, 0.35), lente=28, f=5.6, foco=(0.06, 0.0, 0.13), pausa=(0.1, 0.46))), (309.36, dict(ve=(), l=(0.05, -0.66, 0.19), m=(0.02, -0.03, 0.15), l2=(0.0, -0.44, 0.17), m2=(0.0, -0.03, 0.163), lente=38, f=5, foco=(0.0, -0.06, 0.16))), (310.52, dict(ve=(), l=(0.035, -0.15, 0.13), m=(0.004, -0.012, 0.135), l2=(0.012, -0.07, 0.15), m2=(0.003, -0.012, 0.151), lente=50, f=6, foco=(0.004, -0.018, 0.142), curva='f')), (312.7, dict(ve=(), l=V(c2, 0.42, -1.28, 0.52), m=V(c2, 0.1, -0.1, 0.02), l2=V(c2, -0.1, -0.3, 0.155), m2=V(c2, -0.16, 0.42, 0.03), lente=34, f=1.1, foco=V(c2, 0.05, -0.45, 0.06), foco2=V(c2, -0.14, 0.05, 0.05), cambio=313.7, curva='s')), (315.88, dict(ve=(), l=V(c3, -0.35, -1.7, 0.95), m=V(c3, 0.05, 3.2, 0.32), l2=V(c3, 0.12, -0.8, 0.62), lente=30, f=0.7, foco=V(c3, 0.1, 1.5, 0.35), curva='f'))])
