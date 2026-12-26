from cosas import *
AJUSTES = dict(muestras=22)
SONIDOS = [(20.98, 'cuero', 0.35), (22.06, 'metal_toma', 0.5), (23.05, 'cristal', 0.3), (24.3, 'pizz', 0.5, 'A4'), (25.44, 'pizz', 0.45, 'D4'), (25.84, 'pizz', 0.45, 'F#4'), (26.28, 'pizz', 0.55, 'A4'), (28.28, 'tiron_madera', 0.5), (28.5, 'manzana_cae', 0.7), (29.74, 'golpe_sordo', 0.6), (30.34, 'cruje_piel', 0.6), (31.4, 'toque', 0.4), (31.55, 'rueda_fruta', 0.4), (32.46, 'manzana_parte', 0.9)]
Z0 = -0.78

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.7)
    rnd = random.Random(2)
    pts = [(rnd.gauss(0.05, 0.42), rnd.gauss(-0.02, 0.2), 0) for _ in range(300)]
    ax, ay = (0.02, 0.02)
    H = 0.075
    regados(moldes_boton(), [p for p in pts if abs(p[0]) < 1.05 and abs(p[1]) < 0.5 and ((p[0] - ax) ** 2 + (p[1] - ay) ** 2 > 0.0045)])
    cc = [(0.55, 0.1, 0.07), (0.75, 0.52, 0.18), (0.1, 0.2, 0.32), (0.7, 0.64, 0.52), (0.16, 0.28, 0.2)]
    for i, (x, y, r, z) in enumerate(((-0.4, 0.16, 20, 0), (-0.31, 0.2, 70, 0), (0.3, 0.21, 100, 0), (0.42, 0.1, 15, 0), (-0.52, -0.05, 140, 0), (0.55, 0.24, 60, 0), (0.23, 0.3, 0, 1))):
        c = carrete((x, y, 0 if z else 0.023), 0.062, cc[i % 5], rot=(0, 0 if z else 90, r))
    ca = carrete((ax, ay, 0), H, (0.55, 0.1, 0.07))
    ca.rotation_mode = 'XYZ'
    mz = manzana(e, golpe=[(1, 0), (e(29.7), 0), (e(29.86), 0.75), (e(30.4), 1), (n + 1, 1)], arruga=[(1, 0), (e(30.28), 0), (e(30.55), 0.75), (e(31.2), 1), (n + 1, 1)])
    bx = (ax + 0.02, ay - 0.35)
    e.mueve(ca, loc=[(20.7, (ax, ay, 0)), (28.24, (ax, ay, 0)), (28.36, (ax - 0.16, ay - 0.02, 0.004), 'e'), (28.6, (ax - 0.24, ay - 0.03, 0.05), 'f')], rot=[(20.7, (0, 0, 0)), (28.24, (0, 0, 0)), (28.6, (0, -50, 40), 'f')])
    visible(ca, [(1, e(29.4))])
    e.mueve(mz, loc=[(20.7, (ax, ay, H)), (28.3, (ax, ay, H)), (28.43, (ax + 0.004, ay, 0), 'e'), (28.54, (ax + 0.01, ay - 0.003, 0.017), 'f'), (28.65, (ax + 0.014, ay - 0.004, 0), 'e'), (28.7, (ax + 0.016, ay - 0.005, 0.004), 'f'), (28.76, (ax + 0.018, ay - 0.006, 0), 'e'), (31.38, (ax + 0.018, ay - 0.006, 0)), (32.02, (ax + 0.05, -0.595, 0.0), 'l'), (32.16, (ax + 0.06, -0.68, -0.1), 'e')], rot=[(20.7, (0, 0, 0)), (28.3, (0, 0, 0)), (28.43, (0, 5, 2)), (28.65, (6, -9, 8)), (28.95, (-3, 8, 12)), (29.2, (0, 0, 12)), (29.52, (0, 0, 12)), (30.1, (0, 0, 14)), (31.38, (0, 0, 18))])
    mz.rotation_mode = 'QUATERNION'
    R = 0.043
    q0 = Euler((0, 0, math.radians(18))).to_quaternion()
    P0 = Vector((ax + 0.018, ay - 0.006, 0))
    Q = Quaternion((1, 0, 0), 0)
    prev = P0.copy()
    for f in range(1, n + 1):
        if f < e.f(31.38):
            E_ = Euler([math.radians(v) for v in e.curva([(20.7, (0, 0, 0)), (28.3, (0, 0, 0)), (28.43, (0, 5, 2)), (28.65, (6, -9, 8)), (28.95, (-3, 8, 12)), (29.2, (0, 0, 12)), (29.52, (0, 0, 12)), (30.1, (0, 0, 14)), (31.38, (0, 0, 18))], f)]).to_quaternion()
            mz.rotation_quaternion = E_
        else:
            u = (f - e.f(31.38)) / 24
            d = min(1.2, 0.72 * u + 0.25 * u * u)
            c = P0 + Vector((0.1 * d, -d, R))
            if c.y < -0.575:
                t = u - 0.7
                c.z = R - 4.9 * max(0, t) ** 2
            Q = Quaternion((1, 0.08, 0), d / R) @ q0
            mz.rotation_quaternion = Q
            mz.location = c + Q @ Vector((0, 0, -R))
            mz.keyframe_insert('location', frame=f)
        mz.keyframe_insert('rotation_quaternion', frame=f)
    e._lin(mz)
    visible(mz, [(1, e(32.44))])
    pf = Vector((0.1, -0.86, Z0))
    m1, m2 = manzana(e, golpe=[(1, 1), (2, 1)], arruga=None, partida=True)
    for sg, h in ((1, m1), (-1, m2)):
        h.rotation_mode = 'QUATERNION'
        for f in range(1, n + 1):
            t = (f - e.f(32.46)) / 24
            if t < 0:
                q = Quaternion((1, 0, 0), 2.2 * (t * 3) - 0.3)
                c = pf + Vector((0, 0, 0.043 + 4.4 * -t + 0))
            else:
                u = 1 - math.exp(-t * 5.2)
                ab = sg * u * 1.42
                z = 0.043 * (1 - u * 0.38) + 0.055 * max(0, math.sin(min(math.pi, t * 10))) * math.exp(-t * 2)
                q = Quaternion((0, 0, 1), sg * 0.55 * u + 0.15) @ Quaternion((0, 1, 0), -ab - sg * 0.1 * math.exp(-t * 3) * math.sin(t * 22)) @ Quaternion((1, 0, 0), -0.3 * (1 - u))
                c = pf + Vector((sg * (0.004 + 0.058 * u), -0.02 * u * (1 if sg > 0 else -0.6), z))
            h.location = c + q @ Vector((0, 0, -0.043))
            h.rotation_quaternion = q
            h.keyframe_insert('location', frame=f)
            h.keyframe_insert('rotation_quaternion', frame=f)
        e._lin(h)
        visible(h, [(e(32.24), n)])
    polvareda(e, e.f(32.46), tuple(pf), n=70, fuerza=0.4, semilla=3)
    gotas = []
    g = e.guante(loc=(-0.26, 0.02, 0.03), semilla=6)
    g.p(20.72, 'triste', gira=186, dobla=26, ant=1)
    g.p(20.98, 'uno', dobla=-4, z=0.09, gira=176, rueda=-6)
    g.a(21.45, rueda=5, z=0.08)
    g.p(22.06, 'puno', gira=20, x=-0.3, y=-0.09, z=-0.045, vuelca=-62, dobla=0, rueda=0, dedos=62, brillo=1.2, ant=9)
    g.a(22.62, gira=4, x=-0.34, z=0.02, vuelca=-72, rueda=-10, dur=2)
    g.a(23.04, x=-0.3, rueda=6, dur=2)
    g.a(23.52, x=-0.36, rueda=-8, gira=-6)
    g.p(24.3, x=-0.15, y=-0.095, rueda=0, z=0.01, gira=0, vuelca=-74, ant=10)
    g.a(25.0, x=-0.156, rueda=-4)
    g.p(25.44, 'uno', vuelca=0, brillo=1.0, x=-0.17, y=-0.03, z=0.07, gira=184, rueda=-5, dobla=0)
    g.p(25.84, 'dos', rueda=4, z=0.08)
    g.p(26.28, 'tres', rueda=-4, z=0.095, dobla=-5)
    g.a(27.1, rueda=5, z=0.085)
    g.a(27.7, 'relajada', gira=200, dobla=12)
    g.a(28.12, 'pinza', gira=250, x=-0.085, y=0.01, z=-0.035, dobla=62, rueda=0, ant=8, dur=0)
    g.p(28.32, x=-0.26, z=0.0, y=-0.02, ant=2, dur=2)
    g.p(28.62, 'relajada', x=-0.3, z=0.05, gira=214, dobla=14, ant=3)
    g.a(29.3, 'pecho', gira=220, x=-0.25, z=0.05)
    g.p(29.76, 'susto', x=-0.27, gira=216, vuelca=8, dobla=-6)
    g.p(30.36, 'relajada', dobla=24, vuelca=0, x=-0.23)
    g.a(30.9, dobla=30)
    g.a(31.22, 'puno', gira=120, x=-0.02, y=0.17, z=0.0, dobla=46, indice=-20, ant=7, dur=0)
    g.p(31.4, indice=-84, ant=2, dur=1)
    g.a(31.9, 'abierta', dobla=20, y=0.12)
    g.a(32.2, 'susto', y=-0.3, x=0.02, z=0.05, gira=190, dobla=40, dur=0)
    g.p(32.5, 'susto', x=0.06, y=-0.6, z=-0.02, gira=190, dobla=96, vuelca=-6, ant=3)
    g.a(33.1, 'relajada', dobla=104, z=-0.05)
    g.a(33.6, 'triste', dobla=112)
    g.hornea()
    estela(e, g)
    lu = suelta(modelo('magnifying_glass_01', '2k'))
    lu.scale = (0.78,) * 3
    e.mueve(lu, loc=[(20.7, (-0.3, -0.14, 0.012))], rot=[(20.7, (90, 0, -80))])
    e.sujeta(lu, g, 'palma', 22.06, 25.36, off=(0.004, 0.128, -0.021), rot=(0, 90, 0))
    visible(lu, [(1, e(25.36))])
    e.valor(g.luces[0], 'hide_render', [(20.7, False)]) if 0 else None
    lp = luz('AREA', (0.35, -1.35, -0.25), 2.2, (0.1, -0.86, Z0), 0.25, (1, 0.74, 0.46))
    lp.visible_camera = False
    e.valor(lp.data, 'energy', [(20.7, 0), (32.1, 0), (32.2, 3.2, 'h')])
    c3 = dict(l=(0.115, -0.3, 0.105), m=(ax - 0.005, ay, 0.055), l2=(0.09, -0.275, 0.1), lente=36, f=3.6, foco=(ax, ay - 0.03, 0.05))
    e.camara([(20.7, dict(l=(-0.05, -0.66, 0.13), m=(-0.14, 0.02, 0.095), l2=(-0.09, -0.58, 0.13), lente=30, f=3.2, foco=(-0.24, 0.0, 0.12))), (22.7, dict(con=[(ax + 0.03, ay - 0.05, 0.13), (ax, ay, 0.04)], abre=1.5, l=(-0.04, -0.58, 0.16), m=(-0.13, 0.0, 0.11), l2=(0.0, -0.52, 0.15), m2=(-0.03, 0.0, 0.105), lente=33, f=3.2, foco=(-0.2, -0.05, 0.12), foco2=(ax, ay - 0.03, 0.11), cambio=24.25)), (25.4, dict(l=(-0.1, -0.5, 0.14), m=(-0.12, 0.0, 0.135), l2=(-0.095, -0.46, 0.14), lente=34, f=3.2, foco=(-0.17, -0.03, 0.17))), (27.9, dict(con=[(ax, ay, 0.0), (ax, ay, H + 0.09)], abre=1.5, l=(0.13, -0.34, 0.075), m=(ax - 0.045, ay, 0.06), l2=(0.12, -0.32, 0.075), lente=30, f=3.6, foco=(ax, ay - 0.03, 0.05), golpes=[(28.44, 0.004)])), (29.4, dict(ve=(), l=(0.075, -0.205, 0.07), m=(ax + 0.012, ay, 0.04), l2=(0.055, -0.18, 0.062), lente=42, f=5.0, foco=(ax + 0.018, ay - 0.045, 0.045))), (31.1, dict(ve=(), l=(0.33, -0.7, 0.055), m=(ax + 0.02, -0.1, 0.045), l2=(0.3, -0.76, 0.04), m2=(ax + 0.05, -0.35, 0.02), lente=30, f=3.2, foco=(ax, ay, 0.05), foco2=(0.06, -0.5, 0.03))), (32.2, dict(ve=(), l=(0.16, -1.24, Z0 + 0.13), m=(0.1, -0.88, Z0 + 0.03), l2=(0.125, -1.17, Z0 + 0.175), m2=(0.1, -0.9, Z0 + 0.012), lente=36, f=4.0, foco=(0.1, -0.88, Z0 + 0.04), golpes=[(32.46, 0.008)]))])
