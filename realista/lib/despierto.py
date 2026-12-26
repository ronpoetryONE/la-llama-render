from preparado import *
DO = Vector((0.45, 4.02, 1.045))

def cuarto(e, luz_=1.0, alba=None, mesa=True, sitios=None, silla=(0.085, -0.1, 0), donde=(0.255, -0.06, 0), nudos=True, copa=True, claves=None, **k):
    s = e.s
    taller(e, relleno=k.pop('relleno', 0.55), noche=(0.2, 0.27, 0.46) if alba is not None else (0.055, 0.115, 0.33), **k)
    r = {}
    K = claves or [(e.ini, luz_)]
    r['anilla'], r['lampara'] = lampara_grande(e, (0.13, 0.02, 1.06), 0.52, None, K, 38)
    c = luz('AREA', (-0.9, -1.5, 1.3), 0, (0.1, 0, 0.1), 1.0, (1, 0.8, 0.58))
    c.visible_glossy = False
    c.visible_camera = False
    e.valor(c.data, 'energy', [(q[0], 13 * q[1], *q[2:]) for q in K])
    r['calida'] = c
    if mesa:
        r['silla'], r['nd'] = mesa_puesta(e, donde, silla, 0)
    if copa:
        r['cuenco'] = cuenco((-0.3, -0.05, 0), 0.07, bronce(0.15, (0.72, 0.46, 0.17)))
    r.update(objetos(e, sitios if sitios is not None else dict(violin=(-0.12, 0.2, -62), busto=(-0.52, 0.26, 24), reloj=(0.4, 0.2, 40))))
    if alba is not None:
        A = alba if isinstance(alba, list) else [(e.ini, alba)]
        em = e.noche.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        li = em.links[0].from_socket
        N = e.noche.node_tree
        R = Red(N)
        m = N.nodes.new('ShaderNodeMath')
        m.operation = 'MULTIPLY'
        N.links.new(li, m.inputs[0])
        N.links.new(m.outputs[0], em)
        e.valor(m.inputs[1], 'default_value', [(q[0], 1 + 7 * q[1], *q[2:]) for q in A])
        a0 = m.inputs[1]
        su = N.nodes.new('ShaderNodeMath')
        su.operation = 'ADD'
        N.links.new(m.outputs[0], su.inputs[0])
        N.links.new(su.outputs[0], em)
        e.valor(su.inputs[1], 'default_value', [(q[0], 0.35 * q[1], *q[2:]) for q in A])
        e.ventana.data.color = (0.6, 0.72, 1)
        e.valor(e.ventana.data, 'energy', [(q[0], 13 + 34 * q[1], *q[2:]) for q in A])
        e.valor(e.luna.data, 'energy', [(q[0], 1700 * (1 - 0.75 * min(1, q[1])), *q[2:]) for q in A])
    return r

def nudos_en_todo(e, r, claves, luz_=0.07):
    for loc, ra, ro in (((-0.296, -0.1215, 0.046), 0.006, (80, 0, 0)), ((-0.071, 0.188, 0.049), 0.0075, (12, 0, 30)), (tuple(Vector(r['nd']['silla']) + Vector((-0.0032, 0, 0))) if 'nd' in r else None, 0.005, (90, 0, -90)), ((-0.52, 0.155, 0.055), 0.008, (90, 0, 0)), ((0.4, 0.2, 0.026), 0.0075, (30, 0, 0))):
        if loc:
            nudo_vivo(e, loc, ra, ro, claves, luz_)

def dibujo_nudo(cen=(0.05, 0.0), R=(0.34, 0.29), ini=1.9, fin=1.9 + math.tau * 0.985, n=150, z=0.0012):
    P = lambda t: Vector((cen[0] + 0.42 * R[0] * (math.sin(t) + 2 * math.sin(2 * t)), cen[1] + 0.42 * R[1] * (math.cos(t) - 2 * math.cos(2 * t)), z + 0.0011 * (1 - math.sin(3 * t))))
    q = lambda u: P(ini + (fin - ini) * u)
    return (q, [q(i / (n - 1)) for i in range(n)])
