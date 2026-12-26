from despierto import *
AJUSTES = dict(muestras=28)
SONIDOS = [(431.54, 'luz_sube', 0.25), (431.76, 'cuerda_grave', 0.35, 'D3'), (433.66, 'aire_entra', 0.25), (434.6, 'cuero', 0.25), (435.62, 'luz_baja', 0.35), (436.88, 'cuenco', 0.6, 'D3')]

def construir(s, n):
    e = Escena(s, n)
    F = e.f
    K = [(430.0, 0.0)]
    taller(e, relleno=0.5, noche=(0.09, 0.16, 0.36))
    OV = Vector((-0.085, -0.02, 0.0455))
    CB = Vector((-0.3, 0.06, 0))
    ov, cu = ovillo(0.045, 0.0017, 150, (0.6, 0.5, 0.37), 0.0, loc=tuple(OV))
    ov.rotation_euler = (0.35, 2.4, 0.2)
    bo = cuenco(tuple(CB), 0.062, bronce(0.15, (0.72, 0.46, 0.17)))
    ag = agua_que_canta(e, (CB.x, CB.y, 0.046), 0.057, [(430, 0.0), (436.84, 0), (436.92, 2.6, 'e'), (437.8, 0.35)], k=420)
    g = e.guante(loc=(0.17, 0.07, 0.0), semilla=221)
    g.parche()
    g.K['gira'] = [(1, -6.0, 's')]
    g.p(431.56, 'relajada', gira=26, dobla=14, ant=7)
    g.p(432.02, 'relajada', gira=-6, dobla=-8, brillo=1.4, ant=7)
    g.a(432.9, 'relajada', dobla=0, gira=0)
    g.a(433.24, 'relajada', x=0.125, y=-0.02, z=0.0, gira=66, dobla=4, ant=1, dur=0, brillo=1.1)
    g.p(433.7, 'relajada', dobla=10, ant=6)
    g.p(434.86, 'pecho', dobla=46, vuelca=-10, ant=13, dur=10)
    g.p(435.66, 'relajada', dobla=26, vuelca=-4, ant=9, dur=6)
    g.a(436.5, 'relajada', dobla=14, vuelca=0, gira=50)
    g.hornea()
    estela(e, g, ritmo=0.6)
    NU = lambda f: Vector(g.puno(f)) + Vector((0.0, -0.006, 0.0))
    h = hilo(e, lambda f: cuelga(DO, NU(f), (DO - NU(f)).length * 1.004, 30), 0.0011, brillo=0.9)
    nu = nudo(e, (0, 0, 0), 0.0095, (90, 0, 0), 2.2)
    [(setattr(nu, 'location', NU(f) + Vector((0, -0.004, 0))), nu.keyframe_insert('location', frame=f)) for f in range(1, n + 1)]
    e._lin(nu)
    B = [(430, 0.35), (431.5, 0.35), (431.62, 1.0, 'e'), (435.5, 0.95), (437.1, 0.1, 's'), (437.8, 0.05)]
    lm = luz('SPOT', (-0.7, -0.55, 0.8), 0, tuple(OV), 0.03, (0.42, 0.6, 1), angulo=math.radians(20), mezcla=0.75)
    e.valor(lm.data, 'energy', [(q[0], 95 * q[1], *q[2:]) for q in B])
    ln = luz('SPOT', (-0.62, 0.55, 0.6), 0, tuple(OV), 0.03, (0.46, 0.64, 1), angulo=math.radians(16), mezcla=0.8)
    e.valor(ln.data, 'energy', [(q[0], 60 * q[1], *q[2:]) for q in B])
    lc = luz('SPOT', (-0.75, -0.35, 0.55), 0, (CB.x, CB.y, 0.04), 0.03, (0.5, 0.66, 1), angulo=math.radians(18), mezcla=0.7)
    e.valor(lc.data, 'energy', [(430, 3), (436.3, 3), (436.7, 12, 's'), (437.0, 12), (437.75, 2.2), (437.8, 2)])
    lr = luz('AREA', (CB.x - 0.17, CB.y + 0.42, 0.27), 0, (CB.x, CB.y, 0.04), 0.045, (0.74, 0.84, 1))
    lr.data.shape = 'DISK'
    lr.visible_camera = False
    e.valor(lr.data, 'energy', [(430, 0), (436.5, 0), (436.62, 0.16, 'e'), (437.0, 0.18), (437.75, 0.05), (437.8, 0.04)])
    e.valor(e.luz_puerta.data, 'energy', [(430, 70), (431.72, 70), (431.84, 210, 'e'), (433.2, 170), (437.8, 190)])
    for q in e.relleno + [e.luna, e.ventana]:
        v = q.data.energy
        e.valor(q.data, 'energy', [(430, v), (435.6, v), (437.4, v * 0.45), (437.8, v * 0.4)])
    polvo(180, (0.0, -0.05, 0.3), (1.0, 0.5, 0.5), 0.0008, (0.003, 0.006, 0.003), (0.7, 0.82, 1), 0, 6)
    e.camara([(430.0, dict(ve=(), l=(0.02, -0.92, 0.13), m=(0.12, 1.4, 0.275), l2=(0.03, -0.82, 0.125), lente=33, f=5.6, foco=tuple(OV), foco2=(0.3, 3.9, 1.05), cambio=431.76)), (433.18, dict(ve=(), l=(-0.02, -0.58, 0.13), m=(0.015, -0.01, 0.085), l2=(-0.03, -0.5, 0.12), m2=(-0.005, -0.01, 0.078), lente=37, f=4, foco=tuple(OV))), (436.6, dict(ve=(), l=(CB.x + 0.1, CB.y - 0.27, 0.155), m=(CB.x + 0.012, CB.y, 0.036), l2=(CB.x + 0.09, CB.y - 0.25, 0.15), lente=40, f=4, foco=(CB.x, CB.y - 0.03, 0.045)))])
