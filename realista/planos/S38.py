from amiga import *
from umbral import *
from despierto import nudos_en_todo
from efectos_a import haz
from vapor import vapor
from cafe import taza
AJUSTES = dict(muestras=30)
SONIDOS = [(453.72, 'luz_sube', 0.35), (454.66, 'cuero_grande', 0.55), (455.6, 'cuero_grande', 0.35), (456.32, 'cuero', 0.25), (456.6, 'cuero', 0.2), (457.02, 'toque', 0.3), (457.26, 'nota_final', 0.95, 'D5'), (457.7, 'cuero_grande', 0.45)]

def construir(s, n):
    e = Escena(s, n)
    taller(e, relleno=0.5, noche=(0.42, 0.4, 0.5))
    F = e.f
    p = peldano(10)
    z0 = p.z
    y0 = p.y - 0.075
    EB = 2.45
    S_ = 1.15
    XB = PX
    g = e.guante(loc=(PX, y0, z0), semilla=251, mesa=None)
    g.parche()
    G = Guante(s, n, nombre='Grande', loc=(XB, 4.95, 1.3), esc=EB, rug=0.52, luz_e=0.1, vejez=1.0, semilla=252, mesa=None, puntadas=0.35, sobra=0.05)
    G.e = e
    e.guantes.append(G)
    g.a(453.06, 'abierta', dobla=-6, brillo=2.6, ant=1, dur=0)
    g.a(453.72, 'abierta', dobla=-10, z=z0 + 0.012, brillo=2.8)
    g.a(454.4, 'relajada', dobla=-4, z=z0, brillo=1.8)
    g.p(454.72, 'susto', dobla=-18, y=y0 - 0.03, ant=3)
    g.a(455.5, 'relajada', dobla=-10, y=y0 - 0.02)
    g.p(456.34, 'pecho', dobla=14, y=y0 - 0.035, ant=6)
    g.p(456.62, 'relajada', dobla=-6, rueda=6, y=y0 - 0.01, ant=4)
    TH = 42
    dr = Vector((math.sin(math.radians(TH)), -math.cos(math.radians(TH)), 0))
    BX, BY = (PX - 0.085, 4.2)
    xb, yb = (PX - 0.082, 4.175)
    zb = S_ + 0.034
    g.p(456.86, 'relajada', y=y0 - 0.03, z=z0 - 0.012, dobla=20, rueda=0, ant=4, dur=0)
    g.a(457.04, 'relajada', y=(y0 + yb) / 2, x=(PX + xb) / 2, z=zb + 0.055, dobla=-10, ant=4, dur=0)
    g.p(457.28, 'relajada', x=xb, y=yb, z=zb, dobla=24, ant=4, dur=0, modo='e', brillo=2.4)
    g.p(457.52, 'relajada', dobla=8, ant=3)
    g.a(458.5, 'relajada', ladea=0, rueda=20, dobla=16, dedos=22, brillo=2.0, ant=16, dur=8)
    g.a(460, 'relajada', rueda=24, dobla=20, dedos=26, brillo=1.8)
    LZ = S_ - 0.1 * EB - 0.03
    G.K['gira'] = [(1, float(TH), 's')]
    G.K['vuelca'] = [(1, 86.0, 's')]
    G.K['dedos'] = [(1, 30.0, 's')]
    G.K['x'] = [(1, BX - dr.x * 0.75, 's')]
    G.K['y'] = [(1, BY - dr.y * 0.75, 's')]
    G.K['z'] = [(1, LZ + 0.42, 's')]
    G.K['pulgar'] = [(1, 20.0, 's')]
    G.a(453.9, 'relajada', vuelca=74, dedos=34, ant=2, dur=0)
    G.p(454.7, 'relajada', x=BX - dr.x * 0.05, y=BY - dr.y * 0.05, z=LZ + 0.06, vuelca=92, dobla=-6, dedos=30, ant=15, dur=6, modo='f')
    G.p(455.3, 'relajada', x=BX, y=BY, z=LZ, vuelca=86, dedos=0, pulgar=4, abre=6, medio=0, anular=2, menique=4, dobla=0, ant=8, dur=6)
    G.a(456.9, dedos=4, dobla=0)
    G.p(457.34, z=LZ - 0.012, ant=2, dur=2)
    G.a(457.7, z=LZ, dedos=12)
    G.a(458.75, dedos=44, medio=3, anular=5, menique=8, abre=1, pulgar=34, cuenco=0.7, dobla=12, ant=22, dur=12)
    G.a(460.6, dedos=50, pulgar=38, dobla=14)
    a_ = amiga(e, loc=(-0.215, -0.13, 0.0), semilla=253)
    a_.K['gira'] = [(1, -24.0, 's')]
    a_.a(463.2, 'relajada', dobla=-6, gira=-12)
    a_.p(464.4, 'abierta', dobla=-10, rueda=-9, ant=9, dur=5)
    a_.a(465.2, rueda=8)
    a_.a(466.2, 'relajada', rueda=0, dobla=-4)
    for q in (g, G, a_):
        q.hornea()
    for L in a_.luces + a_.estrella:
        v = L.data.energy
        e.valor(L.data, 'energy', [(452.9, v), (468, v)])
    for o in (a_.o, *[q[0] for q in a_.pegados]):
        visible(o, [(F(459.3), n)])
    for c, ro, se in (((-0.075, -0.01, 0), 150, 1), ((0.0, -0.2, 0), 30, 2)):
        q = taza(c, ro, se, False)
        q.scale = (0.86,) * 3
        vapor((c[0], c[1], 0.046), 0.17, 0.055, n, (0, -1.7, 0.5), 0.26, (1, 0.88, 0.72), se)
    for L in G.estrella:
        L.data.energy *= 0.45
    estela(e, g, ritmo=1.1, piso=-2, extra=[(457.3, 70, 1.2)])
    h, nu, NU = bajo_puerta(e, g, cola=1.02, hasta=lambda f: Vector((PX + 0.2, 4.72, 1.25)))
    visible(h, [(1, F(457.0))])
    e.valor(nu.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', [(452.9, 2), (457.2, 2), (457.32, 10, 'e'), (459, 4), (468, 4)])
    from cosas import subida
    hilo(e, subida(e, (0.12, -0.16, 0.002)), 0.0012, brillo=1.1)
    lp = next((m for m in bpy.data.materials if m.name.startswith('LuzPuerta'))).node_tree.nodes['Principled BSDF'].inputs
    _A, _S = puerta_abre(e, [(452.0, 0), (452.2, 104), (468, 104)], [(452.9, 10), (453.72, 13), (454.6, 10), (457.2, 10), (458.4, 15), (468, 15)], sol=26)
    _S.visible_glossy = False
    e.valor(lp['Emission Strength'], 'default_value', [(452.9, 1.5), (454.4, 1.0), (457.2, 1.0), (458.6, 1.35), (468, 1.5)])
    e.valor(e.luz_puerta.data, 'energy', [(452.9, 10), (468, 10)])
    resplandor(e, (PX - 0.08, 1.42), 0.8)
    luz_viva(e, (PX - 0.08, 1.42))
    next((o for o in e.s.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('LuzPuerta'))).visible_glossy = False
    _A.visible_glossy = False
    a = luz('AREA', (0.08, 3.25, 1.75), 2.2, (0.45, 4.0, 1.1), 0.35, (0.52, 0.68, 1))
    b = luz('AREA', (0.84, 3.35, 1.55), 1.6, (0.45, 4.0, 1.1), 0.22, (1, 0.74, 0.46))
    a.visible_camera = b.visible_camera = False
    s_, nd = mesa_puesta(e, (0.29, -0.1, 0), (0.115, -0.13, 0), 0)
    cuenco((-0.36, -0.02, 0), 0.066, bronce(0.15, (0.72, 0.46, 0.17)))
    objetos(e, dict(violin=(-0.1, 0.24, -62), busto=(-0.58, 0.26, 24), reloj=(0.52, 0.18, 40)))
    nudos_en_todo(e, dict(nd=nd), [(452.9, 0), (461.0, 0), (463.0, 0.9, 's'), (468, 1)], 0.05)
    e.luna.data.energy = 0
    e.ventana.data.color = (1, 0.72, 0.48)
    e.ventana.data.energy = 70
    so = luz('SPOT', (-2.9, 3.2, 1.75), 4200, (0.05, -0.05, 0.05), 0.03, (1, 0.7, 0.42), angulo=math.radians(30), mezcla=0.3)
    amanecer(e)
    hz = haz((-1.28, 1.1, 0.98), (0.1, -0.55, -0.05), 0.34, 0.62, (1, 0.62, 0.3), 0.036, exp=1.5)
    hz.visible_shadow = False
    visible(hz, [(F(459.3), n)])
    c = luz('AREA', (-0.9, -1.6, 1.4), 14, (0.1, 0, 0.1), 1.1, (1, 0.8, 0.62))
    c.visible_glossy = False
    c.visible_camera = False
    polvo(320, (0.3, 2.0, 0.85), (1.0, 3.0, 1.0), 0.001, (0.004, 0.01, 0.005), (1, 0.8, 0.55), 0, 6)
    e.camara([(452.9, dict(ve=(), l=(PX, 2.72, 1.36), m=(PX, 3.95, 1.1), l2=(PX, 2.86, 1.32), lente=30, f=5.6, foco=(PX, y0, 1.0))), (454.4, dict(ve=(), l=(0.34, 3.02, 1.13), m=(0.38, 4.1, 1.145), l2=(0.36, 3.12, 1.14), lente=30, f=5.6, foco=(PX, y0, 1.02), foco2=(PX, 4.1, 1.15), cambio=454.7)), (456.76, dict(ve=(), l=(0.36, 3.32, 1.24), m=(0.375, 4.12, 1.235), l2=(0.37, 3.18, 1.25), lente=33, f=5.6, foco=(PX, 4.12, 1.16))), (459.3, dict(ve=(), l=(0.4, 3.0, 1.36), m=(0.45, 4.2, 1.18), l2=(-0.12, -1.72, 0.52), m2=(0.08, 1.0, 0.27), lente=30, lente2=27, f=6.3, foco=(PX, 4.15, 1.16), foco2=(0.1, -0.05, 0.08), cambio=462.6, curva='s'))])
