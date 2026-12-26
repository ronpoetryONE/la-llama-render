from violin_entero import *
from reloj import mecanismo, bolsillo
import busto as B
from P38 import mate
AJUSTES = dict(muestras=26)
SONIDOS = [(282.8, 'luz_sube', 0.35), (284.84, 'zumbido_baja', 0.5), (285.7, 'madera_encaja', 0.55), (286.02, 'madera_encaja', 0.45), (286.2, 'madera_encaja', 0.5), (286.84, 'madera_encaja', 0.65), (287.1, 'cuerdas_tensan', 0.5), (287.92, 'sinfonia_entra', 0.85), (291.44, 'ruedas_vuelven', 0.6), (291.86, 'marmol', 0.5), (292.45, 'marmol', 0.6), (292.8, 'reloj_abre', 0.4), (297.32, 'cuerda_pulsada', 0.45, 'D5')]
DO = Vector((0.45, 4.02, 1.045))

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.55)
    F = e.f
    k = 0.75
    VX = Vector((0.1, 0.05, 0.055))
    T1 = 290.56
    P, O, CL, CU = violin(e, tuple(VX), (90, 0, 0), k)
    W = lambda v: VX + Vector((v[0], -v[2], v[1])) * k
    CA = dict(tapa=((-0.36, 0.1, 0.02), (-90, 0, 16)), fondo=((0.13, 0.16, 0.012), (-90, 0, -14)), aros=((0.1, 0.0, 0.0135), (-90, 0, 22)), mango=((0.36, -0.1, 0.018), (-82, 64, 38)), cordal=((-0.1, -0.12, 0.006), (-90, 0, -60)))
    LL = dict(fondo=285.7, aros=286.02, mango=286.22, cordal=286.56, tapa=286.86)
    for nm, (x, r) in CA.items():
        q, c = O[nm]
        c0 = W(c)
        d = Vector(x) - c0
        q.rotation_mode = 'XYZ'
        t = LL[nm]
        K = [(282.0, tuple(d)), (285.62, tuple(d)), (t - 0.2 if t > 285.9 else 285.64, tuple(d * 0.72 + Vector((0, -0.09, 0.1))), 'b'), (t, (0, 0, 0), 'e'), (t + 0.05, (0, -0.006, 0.004)), (t + 0.12, (0, 0, 0))]
        R = [(282.0, r), (285.62, r), (t - 0.2 if t > 285.9 else 285.64, tuple((v * 0.6 for v in r)), 'b'), (t, (0, 0, 0), 'e')]
        for f in range(1, n + 1):
            d_ = e.curva(K, f)
            q.location = c + Vector((d_[0], d_[2], -d_[1])) / k
            q.rotation_euler = [math.radians(v) for v in e.curva(R, f)]
            q.keyframe_insert('location', frame=f)
            q.keyframe_insert('rotation_euler', frame=f)
        e._lin(q)
    dx = lambda t: 0.2 if t >= T1 else 0.0
    for f in range(1, n + 1):
        t = (f - 1) / 24 + e.ini
        a = suave(min(1, max(0, (t - 286.9) / 0.5)))
        P.location = VX + Vector((dx(t), 0.06 if t >= T1 else 0, a * (0.008 * math.sin(t * 2.2) + 0.006)))
        P.rotation_euler = (math.pi / 2, a * 0.03 * math.sin(t * 2.6), a * 0.06 * math.sin(t * 1.3))
        P.keyframe_insert('location', frame=f)
        P.keyframe_insert('rotation_euler', frame=f)
    e._lin(P)
    mc = [mat('Entorchada%d' % i, c, 0.2, 1) for i, c in enumerate(((0.62, 0.6, 0.56), (0.66, 0.62, 0.55), (0.72, 0.66, 0.52), (0.78, 0.77, 0.74)))]
    NP = 40
    mgo = O['mango'][0]

    def q_c(i, f):
        a, b, c, d = CU[i]
        t = (f - 1) / 24 + e.ini
        t0 = 287.04 + i * 0.09
        m = 1 - suave(min(1, max(0, (t - t0) / 0.1)))
        L = []
        for j in range(NP):
            u = j / (NP - 1)
            v = (u - 0.13) / 0.77
            p = a.lerp(b, u / 0.13) if u < 0.13 else b.lerp(c, v) if u < 0.9 else c.lerp(d, (u - 0.9) / 0.1)
            am = 0.004 * math.exp(-(t - t0 - 0.1) * 7) if t > t0 + 0.1 else 0
            am += 0.0014 if t >= 287.92 else 0
            if 0.13 < u < 0.9:
                p = p + Vector((am * math.sin(math.pi * v) * math.sin(t * 151 + i), 0, 0))
            if m > 0:
                w = 1 - u
                an = w * math.tau * 4.2 + i
                r = 0.013 + 0.004 * i
                q = d + Vector((r * math.sin(an) * min(1, w * 6) + (i - 1.5) * 0.03 * w, -0.02 * w - 0.11 * w, 0.028 * min(1, w * 4) + r * math.cos(an) * min(1, w * 6)))
                p = p.lerp(q, m)
            L.append(p)
        return L
    for i in range(4):
        cu = bpy.data.curves.new('Cuerda', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = (0.00055, 0.0005, 0.00045, 0.00032)[i]
        cu.bevel_resolution = 2
        cu.materials.append(mc[i])
        sp = cu.splines.new('POLY')
        sp.points.add(NP - 1)
        o = bpy.data.objects.new('Cuerda', cu)
        s.collection.objects.link(o)
        o.parent = mgo
        o.location = -O['mango'][1]
        for f in [1] + list(range(F(287.0), F(296.0), 1)):
            for q, p in zip(sp.points, q_c(i, f)):
                q.co = (*p, 1)
                q.keyframe_insert('co', frame=f)
    A = arco(e, k)
    yb = W((0, 0.195, 0.0505))
    ya = yb.y - 0.002
    ML = [(282.0, (-0.1, -0.1, 0.188, 6)), (282.18, (-0.1, -0.1, 0.186, 6)), (282.4, (-0.12, -0.16, 0.012, 0), 'e'), (285.6, (-0.12, -0.16, 0.0105, 0)), (287.42, (-0.12, -0.16, 0.0105, 0)), (287.68, (yb.x + 0.1, -0.2, 0.42, -24), 'f'), (287.9, (yb.x + 0.2, ya, yb.z, 0), 'e')]
    for f in range(1, n + 1):
        t = (f - 1) / 24 + e.ini
        if t < 287.9:
            x, y, z, r = e.curva(ML, f)
        else:
            w = (t - 287.92) / 0.8 * math.tau * (1 if t < 290.5 else 0.62)
            x, y, z, r = (yb.x + 0.19 * math.cos(w) + dx(t), ya + (0.06 if t >= T1 else 0), yb.z + 0.003 * math.sin(w * 2), 4 * math.sin(w))
        A.location = (x, y, z)
        A.rotation_euler = (0, math.radians(r) if z > 0.02 else 0, math.radians(-30) if z < 0.02 else 0)
        A.keyframe_insert('location', frame=f)
        A.keyframe_insert('rotation_euler', frame=f)
    e._lin(A)
    RL = Vector((-0.13, -0.15, 0))
    BU = Vector((-0.4, 0.06, 0))
    eb = 0.6
    ma = [(282.0, 0), (292.0, 0), (292.3, 6), (299.4, 150)]
    col, fijo, MLL = mecanismo(e, ma)
    rb, bi = bolsillo(e, col, tuple(RL), 68, 0.046)
    e.mueve(bi, rot=[(282.0, (-112, 0, 0)), (292.7, (-112, 0, 0)), (292.84, (4, 0, 0), 'e'), (292.92, (0, 0, 0))])
    hijos = lambda o: [o] + [h for c in o.children for h in hijos(c)]
    rn = random.Random(5)
    NB = [m for q in ('PlanetaRueda', 'Sol', 'PlanetaRueda', 'Pinon') for m in MLL[q][:3]]
    mundo = [o for o in hijos(rb) if o.instance_collection]
    e.valor
    for m_ in mundo:
        for f_, v in ((1, 0.001), (F(291.46), 0.001), (F(291.88), 1.0)):
            m_.scale = (v,) * 3
            m_.keyframe_insert('scale', frame=f_)
    sueltas = []
    for i in range(46):
        o = bpy.data.objects.new('Rueda', NB[i % len(NB)])
        s.collection.objects.link(o)
        sc = rn.uniform(0.05, 0.13)
        a = rn.random() * math.tau
        r = 0.02 + 0.13 * rn.random() ** 0.7
        p = Vector((-0.24 + r * 1.5 * math.cos(a), -0.02 + r * 0.8 * math.sin(a), 0.006 + 0.045 * max(0, 1 - r / 0.13) * rn.random()))
        ro = (rn.uniform(-0.5, 0.5), rn.uniform(-0.5, 0.5), rn.random() * 6)
        t0 = F(291.38) + int(i * 0.2)
        D = 9
        o.location = p
        o.rotation_euler = ro
        o.scale = (sc,) * 3
        [o.keyframe_insert(q, frame=t0) for q in ('location', 'rotation_euler', 'scale')]
        g0 = RL + Vector((0, 0, 0.02))
        for j in range(1, D + 1):
            u = j / D
            w = u * u * (3 - 2 * u)
            an = u * 5.5 + a
            R_ = (1 - w) * (p - g0).length + 0.05 * math.sin(math.pi * u)
            q = g0 + Vector((math.cos(an), math.sin(an) * 0.8, 0)) * R_
            q.z = mezcla(p.z, g0.z, w) + 0.16 * math.sin(math.pi * u)
            q = p.lerp(q, min(1, u * 2.5))
            o.location = q
            o.rotation_euler = (ro[0] * (1 - w), ro[1] * (1 - w), ro[2] + u * 14)
            o.scale = (sc * (1 - 0.8 * w ** 3),) * 3
            [o.keyframe_insert(q_, frame=t0 + j) for q_ in ('location', 'rotation_euler', 'scale')]
        e._lin(o)
        visible(o, [(F(T1), t0 + D)])
        sueltas.append(o)
    Q, G = B.fragmentos(24, 4, 0.013)
    mate(B.marmol())
    Q.location = BU
    Q.scale = (eb,) * 3
    Q.rotation_euler.z = math.radians(24)
    Mi = Q.matrix_basis.copy().inverted()
    bajo = min((Vector(o['casa']).z for o in G))
    orden = sorted(range(len(G)), key=lambda i: G[i]['casa'][2])
    for j, i in enumerate(orden):
        o = G[i]
        casa = Vector(o['casa'])
        a = rn.random() * math.tau
        r = 0.05 + 0.12 * rn.random()
        lo = Mi @ (BU + Vector((r * math.cos(a) * 1.1, -0.05 + r * 0.75 * math.sin(a), 0.03 + 0.05 * rn.random() * (1 - r / 0.17))))
        o.rotation_mode = 'QUATERNION'
        q0 = Quaternion((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1))).normalized()
        t0 = F(291.62) + int(j * 0.55)
        D = 8
        q0 = q0 if q0.w > 0 else -q0
        o.location = lo
        o.rotation_quaternion = q0
        o.keyframe_insert('location', frame=t0)
        o.keyframe_insert('rotation_quaternion', frame=t0)
        for u_ in range(1, D + 1):
            u = u_ / D
            w = u * u * (3 - 2 * u)
            o.location = lo.lerp(casa, w) + Vector((0.1 * math.sin(a), -0.16, 0.05)) * math.sin(math.pi * u) * (1 - u * 0.3)
            o.rotation_quaternion = q0.slerp(Quaternion(), w)
            o.keyframe_insert('location', frame=t0 + u_)
            o.keyframe_insert('rotation_quaternion', frame=t0 + u_)
        e._lin(o)
    grupo = [o for o in hijos(Q) + hijos(rb) if o.type in ('MESH', 'CURVE')]
    [visible(o, [(F(T1), F(296.0) - 1)]) for o in grupo + mundo]
    g = e.guante(loc=(-0.12, -0.05, 0.0), semilla=121)
    g.parche()
    g.K['gira'] = [(1, -60.0, 's')]
    g.a(282.14, 'triste', dobla=36, ant=1, dur=0)
    g.p(282.4, 'relajada', dobla=10, ant=3)
    g.p(282.74, 'abierta', dobla=-16, z=0.02, gira=-30, ant=5, dur=2)
    g.a(282.8, 'relajada', x=-0.02, y=-0.34, z=0.02, gira=8, dobla=-6, ant=1, dur=0)
    g.p(283.2, 'abierta', dobla=-14, ant=4)
    g.p(283.78, 'relajada', dobla=-22, z=0.035, ant=6)
    g.p(284.86, 'susto', dobla=-14, z=0.03, brillo=1.4, ant=3)
    g.p(285.3, 'abierta', gira=30, dobla=6, ant=5)
    g.a(285.66, 'susto', x=-0.24, y=-0.06, z=0.03, gira=-60, dobla=-6, ant=1, dur=0, brillo=1.2)
    g.p(285.74, 'abierta', dobla=-18, ant=1)
    g.p(286.06, rueda=10, dobla=-8, ant=2)
    g.p(286.26, rueda=-10, dobla=-14, ant=2)
    g.p(286.88, 'susto', rueda=0, x=-0.27, dobla=-20, ant=2)
    g.p(287.4, 'relajada', dobla=10, ant=4)
    g.p(287.94, 'abierta', z=0.07, dobla=-16, brillo=2.0, ant=3, dur=2)
    for i, t in enumerate((288.46, 288.98, 289.46, 289.96)):
        g.p(t, 'abierta' if i % 2 else 'relajada', rueda=(-16, 16)[i % 2], ladea=(10, -10)[i % 2], dobla=(4, -10)[i % 2], z=(0.05, 0.09)[i % 2], gira=-60 + (20, -24)[i % 2], ant=6)
    g.a(290.6, 'relajada', x=0.07, y=-0.05, z=0.02, gira=66, rueda=0, ladea=0, dobla=26, ant=1, dur=0, brillo=1.3)
    g.p(291.46, 'susto', dobla=-8, x=0.09, ant=2)
    g.p(291.9, 'susto', dobla=-18, z=0.05, ant=2)
    g.p(292.5, 'abierta', dobla=-6, ant=3)
    g.p(292.86, 'relajada', dobla=16, z=0.02, ant=2)
    g.p(293.44, 'relajada', dobla=30, ant=5)
    g.p(293.86, 'relajada', dobla=10, ant=5)
    g.a(294.12, 'triste', x=-0.02, y=-0.08, z=0.0, gira=0, dobla=32, rueda=6, ant=1, dur=0, brillo=0.8)
    g.p(294.38, 'relajada', dobla=8, rueda=0, z=0.02, ant=5)
    g.p(294.8, 'relajada', dobla=-4, z=0.035, brillo=1.2, ant=5)
    g.p(295.52, 'abierta', dobla=-12, z=0.05, brillo=3.4, ant=3, dur=2)
    g.a(295.9, brillo=2.8)
    g.a(296.02, 'relajada', x=0.05, y=-0.1, z=0.03, gira=70, dobla=4, ant=1, dur=0, brillo=2.0)
    g.p(296.18, 'abierta', gira=10, dobla=-14, ant=3)
    g.p(297.02, 'relajada', x=0.09, y=-0.02, dobla=-4, ant=6)
    g.p(297.34, 'relajada', dobla=-4, ant=1, dur=0)
    g.a(297.4, 'uno', x=0.0, y=-0.1, z=0.02, gira=-52, dobla=10, rueda=0, ant=1, dur=0, brillo=1.3)
    g.p(298.2, 'uno', dobla=6, brillo=1.8, ant=6)
    g.a(299.3, 'uno', dobla=14, brillo=1.5)
    g.hornea()
    estela(e, g, ritmo=1.0, extra=[(287.94, 40, 1), (295.52, 50, 1)])
    pun = lambda f: Vector(g.puno(f)) + Vector((0.0, -0.004, -0.002))
    FL = [(282.0, 1.05), (282.74, 1.05), (282.76, 1.0025), (285.62, 1.0025), (285.8, 1.04), (295.98, 1.04), (296.0, 1.004), (299.4, 1.004)]
    h = hilo(e, lambda f: [tuple(p) for p in cuelga(DO, pun(f), (DO - pun(f)).length * e.curva(FL, f), 30)], 0.0011, brillo=1.5)
    h2 = hilo(e, lambda f: [tuple(p) for p in cuelga(DO, pun(f), (DO - pun(f)).length * e.curva(FL, f), 30)], 0.0032, brillo=5)
    visible(h2, [(F(282.76), F(285.64) - 1)])
    visible(h, [(1, F(282.76) - 1), (F(285.64), n)])
    ym = g.yema if hasattr(g, 'yema') else None

    def cam(f):
        t = (f - 1) / 24 + e.ini
        if t < 290:
            u = suave(min(1, max(0, (t - 284.8) / 0.92))) ** 1.4
            P_ = cuelga(DO, pun(f), (DO - pun(f)).length * e.curva(FL, f), 40)
            i = u * 39
            a = int(min(38, i))
            p = Vector(P_[a]).lerp(Vector(P_[a + 1]), i - a)
            return p if t < 285.7 else p.lerp(W((0, 0.3, 0.02)), suave(min(1, (t - 285.7) / 0.35)))
        u = min(1, max(0, (t - 296.3) / 1.05))
        y = Vector(g.yema(f)) + Vector((-0.004, -0.009, 0.012))
        return DO.lerp(y, suave(u) ** 1.2) + Vector((0, 0, -0.1 * math.sin(math.pi * suave(u))))
    fz = lambda f: e.curva([(282.0, 0), (284.78, 0), (284.86, 8.0, 'e'), (285.62, 5.0), (285.72, 1.0), (286.0, 1.0), (287.3, 0.0), (296.1, 0.0), (296.34, 1.0), (299.4, 1.0)], f)
    al, LA_ = alma(e, cam, 2.6, 0.55, fuerza=fz, cola=0.9, brillo=10)
    po = polvo(360, (0.05, -0.03, 0.24), (0.5, 0.22, 0.36), 0.001, (0.005, 0.012, 0.006), (1, 0.82, 0.55))
    l1 = luz('AREA', (-0.55, -0.6, 0.8), 0, (0.1, 0.0, 0.24), 0.26, (1, 0.78, 0.5))
    l2 = luz('AREA', (0.75, 0.35, 0.7), 0, (0.1, 0.05, 0.26), 0.24, (1, 0.62, 0.32))
    l3 = luz('AREA', (-0.5, 0.5, 0.8), 0, (0.1, 0.05, 0.26), 0.3, (0.45, 0.62, 1))
    BR = [(282.0, 0.2), (285.68, 0.2), (285.74, 0.7, 'e'), (286.84, 0.8), (286.9, 1.05, 'e'), (287.88, 0.75), (287.96, 1.7, 'e'), (290.5, 1.35), (290.6, 1.05), (291.4, 0.9), (291.9, 1.3), (292.86, 1.5, 'e'), (294.0, 1.2), (294.1, 0.55), (295.5, 0.55), (295.58, 1.1, 'e'), (296.0, 0.5), (297.3, 0.45), (299.4, 0.35)]
    for L, v in ((l1, 8.0), (l2, 9.0), (l3, 5.0)):
        L.visible_camera = False
        e.valor(L.data, 'energy', [(q[0], q[1] * v, *q[2:]) for q in BR])
    e.valor(e.luz_puerta.data, 'energy', [(282.0, 70), (282.74, 70), (282.95, 190, 'e'), (284.78, 150), (284.88, 330, 'e'), (286, 120), (296.0, 120), (296.14, 260, 'e'), (299.4, 180)])
    fa, fl, Lf = lampara((0.56, 0.38, 0), 0.62, 7, rot=0.6, semilla=4)
    Lf.data.shadow_soft_size = 0.02
    e.camara([(282.0, dict(ve=(), l=(0.02, -0.86, 0.24), m=(-0.03, 0.0, 0.15), l2=(0.02, -0.82, 0.23), lente=31, f=4, foco=(-0.1, -0.05, 0.12))), (282.76, dict(ve=(), l=(0.05, -1.75, 0.18), m=(0.08, 0.5, 0.17), l2=(0.2, -2.25, 0.74), m2=(0.27, 1.5, 0.72), lente=30, lente2=31, f=7, foco=(0.2, 0.6, 0.4), curva='f')), (285.64, dict(ve=(), l=(-0.02, -1.1, 0.22), m=(-0.01, 0.0, 0.235), l2=(-0.02, -0.98, 0.22), lente=30, f=4, foco=(0.0, 0.0, 0.2), golpes=[(285.72, 0.003), (286.86, 0.004)])), (287.86, dict(ve=(), l=(0.34, -0.98, 0.1), m=(0.0, 0.0, 0.255), l2=(0.06, -1.06, 0.17), lente=28, f=4, foco=(0.05, 0.0, 0.25), golpes=[(287.94, 0.004)])), (T1, dict(ve=(), l=(-0.12, -0.92, 0.2), m=(-0.12, 0.0, 0.155), l2=(-0.14, -0.8, 0.21), lente=29, f=4, foco=(-0.2, -0.02, 0.1), golpes=[(292.84, 0.003)])), (294.08, dict(ve=(), l=(0.04, -0.6, 0.1), m=(-0.005, -0.07, 0.155), l2=(0.0, -0.55, 0.13), lente=35, f=3.4, foco=(-0.02, -0.09, 0.15))), (296.0, dict(ve=(), l=(-0.16, -0.86, 0.12), m=(0.16, 1.2, 0.42), l2=(-0.14, -0.8, 0.12), lente=28, f=6, foco=(0.1, 0.3, 0.2))), (297.36, dict(ve=(), l=(-0.1, -0.46, 0.19), m=(-0.025, -0.09, 0.215), l2=(-0.075, -0.4, 0.21), lente=36, f=3.6, foco=(-0.03, -0.09, 0.235)))])
