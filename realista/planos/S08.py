from cosas import *
AJUSTES = dict(muestras=24)
SONIDOS = [(64.4, 'golpe_sordo', 0.55), (66.56, 'copa', 0.45, 'A4'), (67.06, 'copa', 0.3, 'F#4'), (69.05, 'laton_pone', 0.5, 'D4'), (69.3, 'laton_pone', 0.5, 'E4'), (69.76, 'laton_pone', 0.45, 'F#4'), (70.24, 'laton_pone', 0.5, 'A4'), (70.8, 'laton_pone', 0.45, 'B4'), (71.22, 'laton_pone', 0.55, 'D5'), (72.48, 'acorde_sol', 0.6), (72.96, 'corte', 0.4), (74.18, 'cuero', 0.35), (74.98, 'laton_cae', 0.6), (75.3, 'laton_cae', 0.6), (75.66, 'laton_cae', 0.6), (76.1, 'laton_cae', 0.5), (76.68, 'copa_gira', 0.55)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.55)
    F = e.f
    tx, ty = (0.1, 0.02)

    def pieza(m, nm, k, gir=False):
        return centrada(suelta(modelo(m, '2k'), nm), k, gir)
    b = centrada(cuenco((0, 0, 0), 0.066), 1, True)
    c1 = pieza('brass_goblets', 'brass_goblet_01', 0.52)
    pt = pieza('brass_pot_01', 'brass_pot_01', 0.36)
    c2 = pieza('brass_goblets', 'brass_goblet_02', 0.52, True)
    cd = pieza('brass_candleholders', 'brass_candleholder_01', 0.42)
    c3 = pieza('brass_goblets', 'brass_goblet_03', 0.46)
    T = [b, c1, pt, c2, cd, c3]
    t_ = (69.05, 69.3, 69.76, 70.24, 70.8, 71.22)
    z = 0
    Z = []
    for o in T:
        Z.append(z + o['h'] / 2)
        z += o['h'] - 0.0006
    ini = [(0.52, 0.14), (tx - 0.02, -0.03), (0.44, -0.12), (-0.62, 0.16), (-0.5, -0.14), (0.62, 0.02)]
    for i, o in enumerate(T):
        x, y = ini[i]
        h = o['h'] / 2
        q = [(64.2, (x, y, h)), (t_[i] - 0.3, (x, y, h))]
        q += [(t_[i] - 0.1, (mezcla(x, tx, 0.75), mezcla(y, ty, 0.8), Z[i] + 0.06), 'f'), (t_[i], (tx, ty, Z[i]), 'e')]
        e.mueve(o, loc=q)
        for f in range(F(73.9), F(75.0) + 40):
            t = (f - F(74.18)) / 24
            k = (0.004 + 0.01 * max(0, t)) * math.sin(max(0, t) * 7.5) if t > 0 else 0
            ab = Z[i] / 0.6
            pa = max(0, (f - F(74.8)) / 24)
            if f <= n:
                o.location = (tx + k * ab * 3 + 0.1 * pa * pa * ab * 6, ty, Z[i])
                o.rotation_euler = (0, (k * 2.2 + pa * pa * 1.5) * ab, 0)
                o.keyframe_insert('location', frame=f)
                o.keyframe_insert('rotation_euler', frame=f)
    so = [F(76.6), F(76.1), F(75.66), F(75.3), F(75.12), F(74.98)]
    so[0] = n + 5
    derrumbe(e, T[1:], so[1:], 1, obst=[T[0]])
    for i, o in enumerate(T[1:]):
        pass
    cr = pieza('brass_goblets', 'brass_goblet_02', 0.52)
    cr.data = cr.data.copy()
    R = 0.036
    r1 = 0.02
    H = cr['h']
    ap = math.asin((R - r1) / H)
    Lc = R / math.sin(ap)
    C0 = Vector((-0.33, -0.2, 0))
    cr.rotation_mode = 'QUATERNION'
    for f in range(1, n + 1):
        t = max(0, (f - F(76.45)) / 24)
        fi = 2.9 * (1 - math.exp(-t * 2.1)) + 0.42 * math.sin(t * 13) * math.exp(-t * 2.0) * min(1, t * 3)
        d = Vector((math.cos(fi), math.sin(fi), 0))
        eje = (d * math.cos(ap) + Vector((0, 0, math.sin(ap)))).normalized()
        q = Vector((0, 0, 1)).rotation_difference(eje)
        q = Quaternion(eje, -fi * Lc / R * 0.98) @ q
        cr.rotation_quaternion = q
        cr.location = C0 + eje * (Lc * math.cos(ap) - H * 0.45)
        cr.keyframe_insert('location', frame=f)
        cr.keyframe_insert('rotation_quaternion', frame=f)
    e._lin(cr)
    visible(cr, [(F(76.56), n)])
    [visible(o, [(1, F(76.55))]) for o in T if o not in (b,)]
    g = e.guante(loc=(-0.1, 0.04, 0.3), semilla=9, mesa=0)
    g.parche()
    g.K['vuelca'] = [(1, 40.0, 's')]
    g.K['vacio'] = [(1, 0.25, 's')]
    g.K['gira'] = [(1, 175.0, 's')]
    g.p(64.4, 'abierta', vuelca=82, z=-0.085, x=-0.14, y=0.06, vacio=0.8, brillo=0.5, vida=0.2, ant=4, dur=0, modo='e')
    g.a(65.0, vacio=0.7)
    g.p(65.72, 'triste', vuelca=10, vacio=0, z=0.02, dobla=36, vida=1, brillo=0.8, ant=8, dur=4)
    g.a(66.25, 'relajada', gira=-60, x=-0.07, y=-0.03, z=0.03, dobla=6, vuelca=0)
    g.p(66.56, 'toma', gira=-78, x=-0.012, y=-0.028, z=-0.018, dobla=4, rueda=-6, dedos=30, brillo=1.5, ant=6)
    g.a(66.95, rueda=8)
    g.p(67.12, 'susto', gira=-100, x=-0.09, z=0.03, vuelca=10, brillo=1, ant=1)
    g.a(67.8, 'triste', gira=-120, dobla=22, vuelca=0)
    g.a(68.46, dobla=34)
    lad = [(0.4, 0.1), (0.02, -0.1), (0.36, -0.1), (-0.4, 0.1), (-0.34, -0.1), (0.44, 0.02)]
    for i, t in enumerate(t_):
        x, y = lad[i]
        lz = max(-0.02, Z[i] - 0.085)
        g.a(t - 0.24, 'toma', x=x, y=y - 0.03, z=max(-0.02, 0.02), gira=200 if x > 0 else 160, rueda=14 if x > 0 else -14, dobla=30, ant=4, dur=0)
        g.p(t, 'abierta', x=tx + (0.085 if x > 0 else -0.085), y=ty - 0.03, z=lz, rueda=-26 if x > 0 else 26, dobla=16, ant=3, dur=1)
    g.a(71.75, 'relajada', x=-0.13, y=-0.03, z=0.1, gira=230, rueda=0, dobla=0)
    g.p(72.5, 'abierta', x=-0.17, z=0.06, vuelca=18, gira=250, rueda=0, brillo=1.8, ant=6)
    g.p(73.0, 'susto', vuelca=4, brillo=0.7, ant=1)
    g.a(73.7, 'triste', dobla=20, x=-0.15)
    g.p(74.2, 'toma', gira=-86, x=0.012, y=-0.01, z=0.12, vuelca=0, dobla=4, dedos=36, rueda=0, ant=6)
    g.a(74.75, rueda=9, x=0.03)
    g.p(75.02, 'susto', x=-0.05, rueda=-10, z=0.16, ant=1)
    g.p(75.32, 'toma', x=0.02, z=0.06, rueda=16, ant=3)
    g.p(75.68, 'susto', x=-0.1, z=0.1, rueda=-8, ant=2)
    g.p(76.12, 'abierta', x=-0.14, z=0.05, dobla=24)
    g.a(76.55, 'relajada', x=-0.62, y=-0.06, z=0.02, gira=214, rueda=0, dobla=20, ant=6, dur=0)
    g.a(77.0, 'triste', dobla=34)
    g.a(77.75, dobla=44, brillo=0.6)
    g.hornea()
    estela(e, g)
    polvareda(e, e.f(64.4), (-0.14, 0.0, 0.0), n=110, fuerza=0.4, semilla=12, dura=80)
    kl = [(64.2, 1), (66.98, 1), (67.14, 0.12), (68.6, 0.12), (69.0, 0.55), (72.4, 0.55), (72.52, 1.5), (72.9, 1.5), (72.98, 0.1, 'h'), (74.0, 0.1), (74.6, 0.6), (77.8, 0.8)]
    for q in (e.luna, e.ventana):
        v = q.data.energy
        e.valor(q.data, 'energy', [(k[0], k[1] * v, *k[2:]) for k in kl])
    su = luz('SPOT', (-0.65, -0.75, 0.55), 0, (tx, ty, 0.3), 0.02, (1, 0.72, 0.34), angulo=math.radians(42), mezcla=0.6)
    e.valor(su.data, 'energy', [(64.2, 0), (66.3, 0), (66.5, 48), (66.98, 48), (67.12, 0), (69, 0), (69.3, 26), (72.36, 34), (72.52, 430), (72.92, 430), (72.98, 0, 'h')])
    au = luz('AREA', (tx + 0.1, 0.55, 0.42), 0, (tx, 0, 0.32), 0.35, (1, 0.66, 0.28))
    au.visible_camera = False
    e.valor(au.data, 'energy', [(64.2, 0), (72.36, 0), (72.52, 70), (72.92, 70), (72.98, 0, 'h')])
    e.camara([(64.2, dict(con=[(-0.14, -0.12, -0.01)], l=(-0.05, -0.66, 0.22), m=(-0.13, 0.03, 0.09), l2=(-0.06, -0.56, 0.2), lente=30, f=3.2, foco=(-0.13, 0.0, 0.08))), (66.22, dict(con=[(tx - 0.02, -0.03, 0), (tx - 0.02, -0.03, 0.15)], l=(0.1, -0.52, 0.13), m=(0.03, 0.0, 0.1), l2=(0.08, -0.46, 0.13), lente=36, f=3.2, foco=(0.06, -0.04, 0.1))), (68.98, dict(con=[(tx, ty, 0), (tx, ty, 0.5)], abre=1.6, l=(0.02, -0.92, 0.16), m=(tx, 0.0, 0.22), l2=(0.05, -0.84, 0.24), m2=(tx, 0.0, 0.3), lente=30, f=4.5, foco=(tx, 0, 0.2), calma=14)), (72.18, dict(con=[(tx, ty, 0.72), (tx, ty, 0.05)], abre=1.7, l=(-0.02, -0.62, 0.05), m=(tx - 0.05, 0.0, 0.34), l2=(-0.05, -0.56, 0.05), lente=24, f=5.0, foco=(tx, 0, 0.3))), (74.0, dict(con=[(tx, ty, 0.62), (0.35, 0, 0)], abre=1.6, l=(0.22, -0.86, 0.16), m=(tx, 0.0, 0.24), l2=(0.2, -0.76, 0.14), m2=(0.08, 0.0, 0.17), lente=30, f=4.5, foco=(tx, -0.02, 0.2), golpes=[(75.3, 0.004), (75.7, 0.004), (76.1, 0.003)])), (76.56, dict(con=[(-0.42, -0.25, 0), (-0.2, -0.12, 0.08)], abre=1.5, l=(-0.28, -0.62, 0.1), m=(-0.4, -0.1, 0.08), l2=(-0.3, -0.52, 0.09), lente=33, f=3.4, foco=(-0.3, -0.2, 0.03)))])
