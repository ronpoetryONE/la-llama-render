from reloj import *
from P38 import montar, mate
import busto as B
AJUSTES = dict(muestras=26)
SONIDOS = [(251.3, 'foco', 0.45), (256.7, 'cuerda_pulsada', 0.4, 'A4'), (257.8, 'marmol', 0.5), (258.74, 'marmol', 0.5), (259.58, 'marmol', 0.6), (261.54, 'reloj_abre', 0.55), (262.0, 'reloj_tic', 0.35), (263.58, 'ruedas_caen', 0.55), (264.96, 'zumbido_baja', 0.5), (266.24, 'zumbido_baja', 0.55), (268.36, 'reloj_traba', 0.7), (269.1, 'ruedas_caen', 0.75), (269.24, 'cuerda_tensa', 0.6, 'D4')]
DO = Vector((0.45, 4.02, 1.045))
XA, XO, XM, XC = (-0.27, -0.07, 0.14, 0.345)

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.5)
    F = e.f
    g = e.guante(loc=(-0.1, -0.16, 0.02), semilla=101)
    g.parche()
    g.K['gira'] = [(1, 150.0, 's')]
    g.p(249.36, 'uno', gira=178, dobla=-2, z=0.05, ant=2)
    g.a(249.9, 'uno', rueda=-8)
    g.p(250.52, 'abierta', rueda=8, gira=190, ant=4)
    g.p(251.06, 'pinza', gira=240, dobla=16, rueda=-6, ant=5)
    g.p(251.32, 'abierta', gira=300, dobla=-14, z=0.09, rueda=14, brillo=1.6, ant=3, dur=2)
    g.a(251.62, 'relajada', x=-0.44, y=-0.04, z=0.02, gira=270, dobla=6, rueda=0, ant=1, dur=0)
    g.p(252.44, 'relajada', gira=200, dobla=10, ant=4)
    g.p(253.06, 'pecho', gira=184, dobla=12, ant=5)
    g.p(253.74, 'relajada', gira=276, x=-0.4, dobla=30, vuelca=-8, ant=6)
    g.p(254.12, dobla=22, rueda=6, ant=3)
    g.p(254.64, 'abierta', dobla=-4, rueda=-8, z=0.04, ant=3)
    TO = lambda t, x, y, z, **k: g.p(t, 'senala', x=x, y=y, z=z, ant=5, dur=1, **k)
    g.a(255.36, 'relajada', x=XA - 0.17, y=-0.06, z=0.01, gira=268, vuelca=0, dobla=8, rueda=0, ant=1, dur=0)
    g.p(255.66, 'uno', dobla=0, ant=4)
    g.a(256.34, 'senala', x=XA - 0.185, y=0.02, z=0.0, gira=272, vuelca=-56, dobla=8, ant=8, dur=0)
    g.p(256.72, 'senala', x=XA - 0.128, z=-0.005, ant=4, dur=1)
    g.p(256.98, 'abierta', x=XA - 0.21, vuelca=-10, dobla=-4, ant=3)
    g.a(257.46, 'senala', x=XO - 0.24, y=-0.06, z=-0.01, gira=274, vuelca=-52, dobla=8, ant=1, dur=0)
    TO(257.82, XO - 0.15, -0.035, -0.018)
    g.a(258.3, 'relajada', x=XO - 0.2, vuelca=-20)
    g.a(258.46, 'senala', x=XM - 0.24, y=-0.06, z=-0.04, gira=278, vuelca=-60, dobla=10, ant=1, dur=0)
    TO(258.76, XM - 0.14, -0.05, -0.052)
    g.a(259.2, 'relajada', x=XM - 0.2, vuelca=-20)
    g.a(259.38, 'puno', x=XC - 0.24, y=-0.06, z=0.06, gira=278, vuelca=-46, dobla=0, ant=1, dur=0)
    g.p(259.6, 'puno', x=XC - 0.14, ant=4, dur=0)
    g.p(259.76, 'puno', x=XC - 0.17, ant=2, dur=0)
    g.a(260.05, 'abierta', gira=186, vuelca=0, dobla=-6, x=XC - 0.21, z=0.03, ant=5)
    R0 = Vector((-0.02, -0.2, 0))
    g.a(260.5, 'relajada', x=0.05, y=-0.02, z=0.02, gira=184, dobla=26, rueda=0, ant=1, dur=0)
    g.p(260.7, 'relajada', dobla=10, ant=3)
    g.a(261.3, 'senala', dobla=58, vuelca=10, z=0.075, ant=8, dur=0)
    g.p(261.52, 'senala', dobla=66, z=0.055, ant=3, dur=0)
    g.p(261.72, 'susto', dobla=14, vuelca=0, z=0.06, ant=3, brillo=1.4)
    g.a(262.2, 'relajada', dobla=36, rueda=8)
    g.p(262.98, 'relajada', rueda=-8, dobla=40, ant=4)
    g.p(263.3, 'susto', dobla=20, ant=3)
    g.p(263.62, 'susto', dobla=-14, z=0.06, y=0.04, ant=3, brillo=1.5)
    g.a(264.1, 'abierta', rueda=10)
    X0 = -0.03
    g.a(267.58, 'relajada', x=X0, y=0.0, z=0.02, gira=150, dobla=4, rueda=0, ant=1, dur=0, brillo=1)
    g.p(267.9, 'relajada', gira=128, dobla=-6, ant=4)
    g.p(268.4, 'susto', gira=120, dobla=-14, ant=2)
    g.a(268.8, 'susto', dobla=-18, x=X0 + 0.01)
    g.p(269.12, 'puno', dobla=26, z=0.0, ant=3, dur=1)
    g.p(269.36, 'susto', x=0.43, y=0.26, z=0.16, ladea=-24, gira=90, dobla=-22, rueda=-20, brillo=2.0, ant=3, dur=1, modo='f')
    g.p(269.62, 'susto', z=0.03, ladea=0, rueda=0, dobla=6, gira=130, ant=4)
    g.p(269.92, 'relajada', dobla=16, gira=120)
    g.hornea()
    estela(e, g, ritmo=1.0, extra=[(269.3, 40, 1)])
    antes0 = set(bpy.data.objects)
    A = bpy.data.objects.new('Hebra', None)
    s.collection.objects.link(A)
    A.location = (XA, 0.0, 0.0)
    h_ = 0.225
    P1, P2 = ([], [])
    pe = []
    c1, c2 = (mat('Peldano1', (0.62, 0.1, 0.05), 0.4), mat('Peldano2', (0.05, 0.18, 0.3), 0.4))
    for i in range(121):
        z = 0.045 + h_ * i / 120
        a = i / 120 * math.tau * 3.2
        P1.append((0.015 * math.cos(a), 0.015 * math.sin(a), z))
        P2.append((0.015 * math.cos(a + 2.5), 0.015 * math.sin(a + 2.5), z))
    for i in range(3, 120, 4):
        a_, b_ = (Vector(P1[i]), Vector(P2[i]))
        m_ = (a_ + b_) / 2
        for u, v, mm in ((a_, m_, c1), (m_, b_, c2)):
            o = torno([(0, 0), (0.0009, 0), (0.0009, (v - u).length), (0, (v - u).length)], mm, 8, 'Pel')
            o.location = u
            o.rotation_mode = 'QUATERNION'
            o.rotation_quaternion = (v - u).to_track_quat('Z', 'Y')
            o.parent = A
    for P in (P1, P2):
        hilo(e, P, 0.0017, brillo=0.5).parent = A
    br = bronce(0.24, (0.78, 0.54, 0.22))
    mad = pbr('wood_table_worn', '2k', 4, 1.0, tinte=(0.42, 0.3, 0.22), rug=0.9)
    PE = []
    antes = set(bpy.data.objects)
    caja((0.075, 0.075, 0.026), (XA, 0, 0.0131), mad, 0.0025)
    for r_ in (torno([(0, 0.026), (0.0012, 0.026), (0.0012, 0.292), (0, 0.292)], br, 12, 'Eje'), torno([(0, 0.026), (0.012, 0.026), (0.012, 0.03), (0.003, 0.034), (0, 0.034)], br, 24, 'Pie')):
        r_.location = (XA, 0, 0)
    e.mueve(A, rot=[(249.2, (0, 0, 0)), (256.7, (0, 0, 200)), (256.74, (0, 0, 215)), (257.6, (0, 0, 640), 'f'), (270.1, (0, 0, 2000))])
    Q, G = B.fragmentos(24, 4, 0.013)
    bpy.data.objects.remove(Q)
    mate(B.marmol())
    G[22].modifiers['Cascara'].thickness = 0.004
    G[15].modifiers['Cascara'].thickness = 0.008
    G[4].modifiers['Cascara'].thickness = 0.008
    PZ = []
    for k, x, al, inc, gi, ex in ((22, XO, 0.105, 10, 4, -24), (15, XM, 0.115, 8, -6, -14), (4, XC, 0.11, 6, 4, -22)):
        antes = set(bpy.data.objects)
        montar(G[k], x, 0.0, al, inc, gi, ex, mad, br)
        pv = bpy.data.objects.new('Peana', None)
        s.collection.objects.link(pv)
        pv.location = (x, 0, 0.026)
        bpy.context.view_layer.update()
        mw = G[k].matrix_world.copy()
        G[k].parent = pv
        G[k].matrix_parent_inverse = Matrix.Translation((-x, 0, -0.026))
        PZ.append(pv)
    for k in range(len(G)):
        if k not in (22, 15, 4):
            bpy.data.objects.remove(G[k])
    PE += [o for o in bpy.data.objects if o not in antes0 and o.type == 'MESH' and (o.parent is None)]
    for pv, t0, am in zip(PZ, (257.82, 258.76, 259.6), (7, 8, 10)):
        for f in range(1, n + 1):
            t = (f - F(t0)) / 24
            pv.rotation_euler = (0, math.radians(am * math.exp(-t * 3.6) * math.sin(t * 20)) if t > 0 else 0, 0)
            pv.keyframe_insert('rotation_euler', frame=f)
        e._lin(pv)
    fila = [A] + PZ + [o for o in s.objects if o.type == 'MESH' and o.location.y == 0 and False]
    ma = [(249.2, 0), (261.5, 20), (264.2, 95), (267.6, 190), (268.34, 232), (268.42, 226), (268.5, 229), (270.1, 229)]
    col, fijo, ML = mecanismo(e, ma)
    rb, bi = bolsillo(e, col, tuple(R0), 68, 0.044)
    Z0 = Vector((0, 60, 0))
    mundo_grande(e, col, fijo, tuple(Z0), [(249.2, 0.0), (264.3, 0.1), (264.9, 0.24), (265.22, 1.02, 'b'), (266.18, 1.2), (266.52, 2.02, 'b'), (267.7, 2.3)])
    e.mueve(bi, rot=[(249.2, (0, 0, 0)), (261.5, (0, 0, 0)), (261.7, (-118, 0, 0), 'e'), (261.86, (-106, 0, 0)), (262.0, (-112, 0, 0))])
    e.mueve(rb, loc=[(249.2, (-0.02, -0.2, -0.5)), (260.44, (-0.02, -0.2, -0.5)), (260.46, (-0.02, -0.2, 0.27 * 0.044)), (267.5, (-0.02, -0.2, 0.27 * 0.044)), (267.52, (-0.02, -0.2, -0.5))])
    lr = luz('POINT', tuple(R0 + Vector((0, 0.0, 0.045))), 0, tam=0.02, color=(1, 0.66, 0.3))
    lr.visible_camera = False
    e.valor(lr.data, 'energy', [(249.2, 0), (261.52, 0), (261.66, 0.5, 'e'), (263.5, 0.35), (263.62, 0.9, 'e'), (264.3, 0.6), (267.5, 0)])
    rn = random.Random(7)
    NB = [m for k in ('PlanetaRueda', 'Sol', 'PlanetaRueda', 'Pinon') for m in ML[k][:3]]

    def rueda(k, esc):
        o = bpy.data.objects.new('Rueda', NB[k % len(NB)])
        s.collection.objects.link(o)
        o.scale = (esc,) * 3
        return o
    for i in range(34):
        t0 = 262.96 + (i * 0.085 if i < 7 else 0.6 + (i - 7) * 0.022)
        o = rueda(i, rn.uniform(0.03, 0.062))
        o.rotation_euler = (rn.random() * 6, rn.random() * 6, 0)
        cae(e, o, F(t0), tuple(R0 + Vector((rn.uniform(-0.02, 0.02), rn.uniform(-0.02, 0.02), 0.03))), (rn.uniform(-0.75, 0.75), rn.uniform(-0.55, 0.35), rn.uniform(1.5, 2.6)), giro=(rn.uniform(-14, 14), rn.uniform(-14, 14), rn.uniform(-9, 9)), radio=0.004, rebote=0.4)
        visible(o, [(F(t0), F(267.5))])
    TO_ = []
    TX = -0.33
    for i in range(44):
        cap = i // 4
        ang = i * 2.4
        r_ = rn.uniform(0.1, 0.23) if i % 3 else rn.uniform(0.2, 0.3)
        o = rueda(i if i % 5 else 0, r_)
        p = Vector((TX + 0.055 * math.cos(ang) + rn.uniform(-0.05, 0.05), 0.09 + 0.05 * math.sin(ang), 0.055 + cap * 0.05))
        ro = (math.pi / 2 + rn.uniform(-0.25, 0.25), rn.uniform(-0.2, 0.2), rn.uniform(-0.35, 0.35))
        sg = 1 if i % 2 else -1
        f1 = F(269.02) + max(0, 10 - cap) // 3 + rn.randint(0, 2)
        o.rotation_mode = 'XYZ'
        for f in range(F(267.4), f1 + 1):
            gi = sg * math.radians(e.curva(ma, f) * (0.3 / r_))
            o.rotation_euler = (ro[0], ro[1] + gi, ro[2])
            q = p.copy()
            t = (f - F(268.36)) / 24
            q.x += 0.012 * suave(min(1, max(0, t / 0.12))) + 0.05 * (max(0, t) / 0.7) ** 2 * (cap / 11)
            q.z += 0.003 * math.exp(-max(0, t) * 9) * math.sin(t * 60) if t > 0 else 0
            o.location = q
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_euler', frame=f)
        v = (rn.uniform(0.45, 0.95) * (0.35 + cap * 0.075) * 1.5, rn.uniform(-0.55, 0.12), rn.uniform(-0.1, 0.25))
        cae(e, o, f1, tuple(o.location), v, giro=(rn.uniform(-7, 7), rn.uniform(2, 9), rn.uniform(-5, 5)), radio=0.01, rebote=0.3, roce=0.8)
        e._lin(o)
        visible(o, [(F(267.5), n)])
    pun = lambda f: Vector(g.puno(f)) + Vector((0.0, -0.008, -0.004))
    TS = [(249.2, 1.05), (269.1, 1.05), (269.18, 1.0002, 'e'), (269.42, 1.0002), (269.8, 1.03), (270.1, 1.04)]
    h = hilo(e, lambda f: [tuple(p) for p in cuelga(DO, pun(f), (DO - pun(f)).length * e.curva(TS, f), 24)], 0.0011, brillo=1.5)
    visible(h, [(1, F(251.6) - 1), (F(267.56), n)])

    def foco(x, t0, t1, v=1.0):
        L = luz('SPOT', (x - 0.18, -0.34, 0.52), 0, (x, 0.0, 0.12), 0.02, (1, 0.8, 0.55), angulo=math.radians(26), mezcla=0.5)
        e.valor(L.data, 'energy', [(249.2, 0.0), (251.26, 0.0), (251.34, 3.4 * v, 'e'), (255.2, 2.6 * v), (t0 - 0.06, 1.2 * v), (t0 + 0.02, 7.5 * v, 'e'), (t1, 5.0 * v), (260.2, 3.0 * v), (260.5, 1.2 * v), (270.1, 1.2 * v)])
        return L
    for x, t0, t1 in ((XA, 256.7, 257.4), (XO, 257.8, 258.4), (XM, 258.74, 259.3), (XC, 259.58, 260.2)):
        foco(x, t0, t1)
    lt = luz('AREA', (-0.75, -0.35, 0.55), 0, (TX, 0.05, 0.25), 0.2, (1, 0.76, 0.46))
    lt.visible_camera = False
    e.valor(lt.data, 'energy', [(249.2, 0), (267.5, 0), (267.56, 7.0), (270.1, 7.0)])
    e.valor(e.luz_puerta.data, 'energy', [(249.2, 70), (269.1, 70), (269.2, 190, 'e'), (270.1, 110)])
    fa, fl, Lf = lampara((0.56, 0.36, 0), 0.62, 7, rot=0.6, semilla=4)
    Lf.data.shadow_soft_size = 0.02
    fila_v = [o for o in s.objects if o.type in ('MESH', 'CURVE') and (o.parent in PZ or o.parent == A or o in PE or (abs(o.location.y) < 0.021 and o.name.split('.')[0] in ('Varilla', 'Eje', 'Pie')))]
    [visible(o, [(1, F(260.46) - 1)]) for o in fila_v]
    V = lambda x, y, z: tuple(Z0 + Vector((x, y, z)))
    e.camara([(249.2, dict(ve=(), l=(0.03, -1.02, 0.23), m=(0.02, 0.0, 0.135), l2=(0.02, -0.94, 0.22), lente=33, f=3.6, foco=(-0.1, -0.16, 0.15), foco2=(0.05, 0.0, 0.13), cambio=251.25)), (251.6, dict(ve=(), l=(-0.4, -0.72, 0.22), m=(-0.24, 0.0, 0.135), l2=(-0.3, -0.66, 0.2), lente=34, f=3.4, foco=(-0.42, -0.06, 0.15))), (255.34, dict(ve=(), l=(XA + 0.06, -0.47, 0.19), m=(XA - 0.045, 0.0, 0.15), l2=(XA + 0.04, -0.42, 0.18), lente=38, f=3.4, foco=(XA, -0.02, 0.15))), (257.44, dict(ve=(), l=(XO + 0.05, -0.44, 0.16), m=(XO - 0.045, 0.0, 0.12), l2=(XO + 0.035, -0.4, 0.155), lente=40, f=3.4, foco=(XO - 0.02, -0.04, 0.12))), (258.44, dict(ve=(), l=(XM + 0.05, -0.44, 0.12), m=(XM - 0.045, 0.0, 0.12), l2=(XM + 0.035, -0.4, 0.12), lente=40, f=3.4, foco=(XM - 0.02, -0.04, 0.12))), (259.36, dict(ve=(), l=(XC + 0.02, -0.52, 0.2), m=(XC - 0.075, 0.0, 0.135), l2=(XC + 0.0, -0.48, 0.19), lente=38, f=3.4, foco=(XC - 0.04, -0.04, 0.13))), (260.46, dict(ve=(), l=(0.05, -0.8, 0.27), m=(-0.005, -0.1, 0.1), l2=(0.03, -0.68, 0.25), m2=(-0.005, -0.1, 0.105), lente=31, f=3.8, foco=tuple(R0 + Vector((0, 0, 0.03))), golpes=[(263.58, 0.003)])), (264.28, dict(ve=(), l=V(-0.35, -1.35, 1.82), m=V(0, 0, 0), l2=V(0.35, -1.55, 1.6), lente=48, f=0.9, foco=V(0, 0, 0))), (267.54, dict(ve=(), l=(0.06, -1.06, 0.17), m=(0.02, 0.0, 0.18), l2=(0.08, -0.94, 0.16), lente=30, f=4, foco=(-0.05, 0.0, 0.15), golpes=[(268.36, 0.006), (269.3, 0.008)]))])
