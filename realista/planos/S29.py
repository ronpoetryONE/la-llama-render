from sabios import *
from flexo import *
from taller_vivo import objetos
from carta import carta
AJUSTES = dict(muestras=28)
SONIDOS = [(344.78, 'foco', 0.5), (347.9, 'filamento', 0.35), (349.16, 'nota_puerta', 0.4, 'D4'), (350.84, 'metal_cede', 0.55), (351.72, 'metal_golpe', 0.7), (353.18, 'foco_apaga', 0.6), (357.44, 'aire_baja', 0.3), (358.42, 'aire_baja', 0.35)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.4)
    F = e.f
    LX = Vector((-0.36, -0.36, 0))
    q = Flexo(e, tuple(LX), 0, 1.0, 13, 1.25)
    A0 = (20, -22, 62, 100)
    q.posa([(343.2, 30, -20, 52, 112), (344.6, 30, -20, 52, 112), (344.82, 8, -26, 70, 92, 'e'), (348.9, 8, -26, 70, 92), (348.98, 40, -6, 46, 70), (350.7, 40, -6, 46, 70), (350.86, 20, 4, 60, 84, 'b'), (351.05, -30, 14, 84, 96), (351.3, -80, 30, 96, 60), (351.7, -90, 40, 112, 26, 'b'), (351.82, -90, 37, 106, 30), (351.94, -90, 39, 110, 27), (360.1, -90, 39, 110, 27)])
    q.brilla([(343.2, 0.55), (344.72, 0.55), (344.84, 1.7, 'e'), (346.0, 1.25), (350.8, 1.25), (351.7, 1.25), (351.76, 1.6), (351.86, 3.4), (353.0, 3.2), (353.14, 3.2), (353.18, 0.5), (353.22, 2.4), (353.27, 0.0, 'e'), (360.1, 0)], 0.05)
    polvo(420, (-0.36, -0.85, -0.3), (0.5, 0.6, 0.8), 0.0011, (0.004, 0.008, -0.006), (1, 0.8, 0.52))
    polvo(200, (-0.1, -0.2, 0.18), (0.5, 0.3, 0.3), 0.0008, (0.004, 0.008, 0.004), (1, 0.8, 0.52), 0, 7)
    B_ = blanco(e, loc=(-0.02, -0.16, 0.0), semilla=161)
    B_.K['gira'] = [(1, -30.0, 's')]
    B_.p(343.5, 'pinza', dobla=22, gira=-40, ant=3)
    B_.p(344.2, 'pinza', dobla=14, ant=5)
    B_.p(344.8, 'susto', dobla=-14, z=0.02, gira=-70, ant=2)
    B_.p(345.4, 'abierta', dobla=2, z=0.0, gira=-50, ant=5)
    B_.a(345.62, 'senala', x=-0.02, ant=1, dur=0)
    B_.a(348.9, 'senala', dobla=8)
    B_.a(348.98, 'relajada', x=0.12, y=-0.05, z=0.0, gira=20, dobla=6, ant=1, dur=0)
    B_.p(349.2, 'relajada', dobla=-6, z=0.015, ant=4)
    B_.p(350.0, 'relajada', dobla=16, gira=-20, z=0.0, ant=6)
    B_.a(350.72, 'relajada', x=-0.02, y=-0.14, z=0.0, gira=-60, dobla=10, ant=1, dur=0)
    B_.p(350.92, 'susto', dobla=-16, ant=2)
    B_.a(351.3, 'abierta', dobla=14, x=-0.08, y=-0.24, vuelca=-10)
    B_.p(351.74, 'susto', dobla=-8, x=-0.06, vuelca=0, z=0.02, ant=1)
    B_.p(352.4, 'relajada', dobla=34, gira=-30, z=0.0, ant=6)
    B_.a(352.94, 'relajada', x=0.06, y=-0.2, gira=-60, dobla=16, ant=1, dur=0)
    B_.p(353.24, 'susto', dobla=-14, z=0.03, ant=1)
    B_.p(353.9, 'abierta', dobla=8, gira=-90, x=0.03, z=0.0, ant=5)
    B_.p(354.54, 'abierta', x=0.1, gira=-20, dobla=18, ant=6)
    B_.p(355.2, 'relajada', x=0.16, gira=40, dobla=8, ant=6)
    B_.p(355.8, 'triste', dobla=26, gira=10, ant=6)
    B_.a(356.4, 'relajada', dobla=12, x=0.18)
    B_.p(356.8, 'abierta', dobla=-8, x=0.24, gira=-30, ant=4)
    B_.p(357.44, 'abierta', dobla=20, x=0.1, gira=40, rueda=-14, ant=5)
    B_.p(358.06, 'toma', dobla=30, x=0.02, gira=70, rueda=10, ant=5)
    B_.p(358.42, 'abierta', dobla=-6, x=0.06, gira=0, rueda=0, ant=3)
    B_.a(359.2, 'triste', dobla=44)
    B_.hornea()
    ob = objetos(e, dict(violin=(0.3, 0.12, -24), reloj=(0.05, 0.14, 60), busto=(0.56, 0.22, -10)))
    ca = carta((0.1, -0.33, 0.0), 0.3, 0.6, 0.004)
    visible(ca, [(1, F(352.9) - 1)])
    AP = lambda v, b: [(343.2, v), (353.16, v), (353.27, v * b, 'e'), (356.4, v * b), (358.31, v * b), (358.75, v * b * 0.45), (359.3, 0.0), (360.1, 0)]
    for o in list(s.objects):
        if o.type == 'LIGHT' and o.data.type in ('AREA', 'SPOT') and (not o.data.animation_data) and (o.parent is None) and (o not in B_.estrella) and (o.name != e.luz_puerta.name):
            v = o.data.energy
            e.valor(o.data, 'energy', AP(v, 0.1 if o.name != e.luna.name else 0.16))
    for L in B_.estrella:
        v = L.data.energy
        e.valor(L.data, 'energy', AP(v, 0.22))
    e.valor(e.luz_puerta.data, 'energy', [(343.2, 60), (349.1, 70), (349.2, 260, 'e'), (350.6, 170), (351.0, 90), (353.2, 90), (353.4, 30), (358.3, 16), (359.34, 0), (360.1, 0)])
    lp = next((m for m in bpy.data.materials if m.name.startswith('LuzPuerta'))).node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    v = lp.default_value
    e.valor(lp, 'default_value', [(343.2, v), (353.2, v), (353.4, v * 0.35), (357.0, v * 0.2), (358.5, v * 0.13), (359.34, 0), (360.1, 0)])
    no = next((m for m in bpy.data.materials if m.name.startswith('Noche'))).node_tree
    ta = plano(3.2, (-1.25, 1.3, 0.87), mat('Tapado', (0, 0, 0), 1), 1)
    ta.rotation_euler = (math.pi / 2, 0, 0)
    visible(ta, [(F(359.0), n)])
    r1 = luz('AREA', (-0.5, 0.95, 0.55), 0, (0.25, 0.1, 0.08), 0.5, (0.42, 0.6, 1))
    r2 = luz('AREA', (1.1, 0.75, 0.5), 0, (0.4, 0.15, 0.1), 0.4, (0.5, 0.62, 1))
    for L, v in ((r1, 12.0), (r2, 8.0)):
        L.visible_camera = False
        e.valor(L.data, 'energy', [(343.2, 0), (356.4, 0), (356.5, v), (358.31, v), (358.75, v * 0.55), (359.3, 0), (360.1, 0)])
    for k, (x, y, co, cl) in enumerate(((0.56, 0.22, (0.55, 0.7, 1), ((356.62, 0), (356.8, 26, 'e'), (357.1, 9), (357.95, 6), (358.31, 14, 'e'), (359.1, 0))), (0.05, 0.14, (1, 0.66, 0.34), ((356.98, 0), (357.16, 24, 'e'), (357.44, 8), (358.1, 16), (358.56, 5), (359.2, 0))), (0.3, 0.12, (1, 0.52, 0.22), ((357.26, 0), (357.44, 30, 'e'), (357.8, 9), (358.4, 20, 'e'), (358.68, 6), (359.3, 0))), (-0.22, 0.35, (0.42, 0.55, 1), ((357.5, 0), (357.75, 18, 'e'), (358.2, 5), (358.56, 14, 'e'), (359.3, 0))))):
        z = luz('AREA', (x - 0.12 + 0.08 * k, y + 0.32, 0.52), 0, (x, y, 0.07), 0.12, co)
        z.visible_camera = False
        e.valor(z.data, 'energy', [(343.2, 0), *[(q[0], q[1] * 0.55, *q[2:]) for q in cl], (360.1, 0)])
    hd = lambda t: q.cab.matrix_world.translation
    e.camara([(343.2, dict(ve=(), l=(0.2, -1.0, 0.25), m=(-0.11, -0.12, 0.16), l2=(0.14, -0.92, 0.24), lente=33, f=4, foco=(-0.02, -0.16, 0.13))), (345.58, dict(ve=(), l=(0, 0, 0), m=(1, 0, 0), lente=50, f=6, foco=(0, 0, 0))), (348.94, dict(ve=(), l=(-0.52, -1.02, 0.2), m=(-0.05, 0.4, 0.33), l2=(-0.48, -0.96, 0.2), lente=30, f=3.2, foco=(-0.3, -0.33, 0.36), foco2=(0.45, 3.9, 1.1), cambio=349.12)), (350.68, dict(ve=(), l=(0.62, -1.62, 0.16), m=(-0.12, -0.42, 0.05), l2=(0.5, -1.66, 0.2), m2=(-0.18, -0.72, -0.42), lente=29, f=4.5, foco=(-0.3, -0.4, 0.1), golpes=[(351.72, 0.01)], pausa=(0.25, 0.62))), (352.9, dict(ve=(), l=(0.22, -1.02, 0.2), m=(0.09, 0.0, 0.15), l2=(0.17, -0.88, 0.19), lente=32, f=4, foco=(0.08, -0.2, 0.12))), (356.42, dict(ve=(), l=(0.5, -0.96, 0.21), m=(0.36, 0.1, 0.115), l2=(0.0, -0.74, 0.17), m2=(0.2, 0.1, 0.11), lente=32, f=0.9, foco=(0.26, -0.52, 0.16), curva='s'))])
    C = e.cam
    a, b = (F(345.58), F(348.94) - 1)
    s.frame_set((a + b) // 2)
    bpy.context.view_layer.update()
    M = q.cab.matrix_world.copy()
    ce = M @ Vector((0, 0, 0.05))
    eje = (M.to_3x3() @ Vector((0, 0, 1))).normalized()
    lat = eje.cross(Vector((0, 0, 1))).normalized() * (-1 if eje.cross(Vector((0, 0, 1))).y > 0 else 1)
    prev = None
    for f in range(a, b + 1):
        u = (f - a) / (b - a)
        w = suave(u)
        d = mezcla(0.62, 0.15, 1 - (1 - u) ** 2.2)
        l = ce + (eje * 0.8 + lat * 0.62 + Vector((0, 0, -0.05))).normalized() * d
        C.location = l
        r = (ce - l).to_track_quat('-Z', 'Y')
        prev and r.make_compatible(prev)
        prev = r.copy()
        C.rotation_quaternion = r
        C.data.lens = 50
        C.data.dof.focus_distance = d
        C.data.dof.aperture_fstop = 5
        for k in ('location', 'rotation_quaternion'):
            C.keyframe_insert(k, frame=f)
        C.data.keyframe_insert('lens', frame=f)
        C.data.dof.keyframe_insert('focus_distance', frame=f)
        C.data.dof.keyframe_insert('aperture_fstop', frame=f)
