from preparado import *
PX = 0.45
DE = Vector((0.45, 4.165, 1.03))

def peldano(i):
    return Vector((PX, 1.0 + i * 0.28 + 0.135, -0.78 + (i + 1) * 0.15 + 0.034))

def bajo_puerta(e, g, F=None, cola=1.004, radio=0.0011, brillo=1.0, hasta=None):
    NU = lambda f: Vector(g.puno(f)) + Vector((0.0, -0.006, 0.0))
    T = cola if isinstance(cola, list) else [(e.ini, cola)]
    fin = hasta or (lambda f: DE)
    h = hilo(e, lambda f: cuelga(fin(f), NU(f), (fin(f) - NU(f)).length * e.curva(T, f), 30), radio, brillo=brillo)
    nu = nudo(e, (0, 0, 0), 0.0095, (90, 0, 0), 2.2)
    nu.data.materials[0] = nu.data.materials[0].copy()
    for f in range(1, e.n + 1):
        nu.location = NU(f) + Vector((0, -0.013, 0))
        nu.keyframe_insert('location', frame=f)
    e._lin(nu)
    return (h, nu, NU)

def puerta_abre(e, giro, energia, brillo=16, sol=None):
    s = e.s
    f_ = lambda c: c.rotation_euler
    P = next((o for o in s.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('LuzPuerta')))
    ab = next((q[0] for q in giro[::-1] if q[1] == 0))
    sx = P.scale.x
    sy = P.scale.y
    P.visible_shadow = False
    caja((0.94, 1.5, 0.035), (e.xp, e.yt + 0.76, e.zt - 0.0181), pbr('wood_planks', '2k', 0.9, 1, tinte=(1.0, 0.82, 0.66)), 0.004)
    [(setattr(P, 'location', (P.location.x, y_, P.location.z)), setattr(P, 'scale', (sx * k_, sy * (1.5 if k_ > 1 else 1), 1)), P.keyframe_insert('location', frame=f_), P.keyframe_insert('scale', frame=f_)) for f_, y_, k_ in (((1, e.yt + 0.16, 1.0), (e.f(ab), e.yt + 0.16, 1.0), (e.f(ab) + 4, e.yt + 0.62, 1.8)) if e.f(ab) > 1 else ((1, e.yt + 0.62, 1.8),))]
    for f in range(1, e.n + 1):
        e.puerta.rotation_euler = (0, 0, math.radians(e.curva(giro, f)))
        e.puerta.keyframe_insert('rotation_euler', frame=f)
    e._lin(e.puerta)
    A = luz('AREA', (e.xp, e.yt + 0.42, e.zt + 0.95), 0, (e.xp, e.yt - 1.2, e.zt + 0.0), 0.8, (1, 0.7, 0.42), tam_y=1.7)
    A.visible_camera = False
    e.valor(A.data, 'energy', energia)
    S = luz('SPOT', (e.xp + 0.05, e.yt + 2.15, e.zt + 2.0), 0, (e.xp, e.yt - 0.28, e.zt - 0.1), 0.035, (1, 0.72, 0.42), angulo=math.radians(42), mezcla=0.3)
    S.visible_camera = False
    e.valor(S.data, 'energy', [(q[0], q[1] * (sol or 1.6), *q[2:]) for q in energia])
    return (A, S)

def nudo_interior(e, g, claves, r=0.0085, en=(0.002, -0.006, -0.03), hondo=0.0035):
    o = nudo(e, (0, 0, 0), r, (0, 0, 0), 2.2)
    m = o.data.materials[0] = o.data.materials[0].copy()
    o.rotation_mode = 'QUATERNION'
    e.valor(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', claves)
    i = int(np.argmin(np.linalg.norm(g.S - np.array(en), axis=1)))
    for f in range(1, e.n + 1):
        M = g.mat[f]['base'].to_3x3()
        nz = (M @ Vector((0, 0, 1))).normalized()
        o.location = Vector(g.V[f - 1, i]) + nz * hondo
        o.rotation_quaternion = nz.to_track_quat('Z', 'Y')
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('rotation_quaternion', frame=f)
    e._lin(o)
    return o

def resplandor(e, cen=(PX, 1.45), r=0.95, colores=((1, 0.84, 0.58), (1, 0.56, 0.22), (0.36, 0.095, 0.02))):
    M = next((m for m in bpy.data.materials if m.name.startswith('LuzPuerta')))
    N = M.node_tree
    K = N.links.new
    b = N.nodes['Principled BSDF']
    g = N.nodes.new('ShaderNodeNewGeometry')
    x = N.nodes.new('ShaderNodeSeparateXYZ')
    c = N.nodes.new('ShaderNodeCombineXYZ')
    d = N.nodes.new('ShaderNodeVectorMath')
    d.operation = 'DISTANCE'
    d.inputs[1].default_value = (cen[0], 0, cen[1])
    K(g.outputs['Position'], x.inputs[0])
    K(x.outputs[0], c.inputs[0])
    K(x.outputs[2], c.inputs[2])
    K(c.outputs[0], d.inputs[0])
    m = N.nodes.new('ShaderNodeMath')
    m.operation = 'DIVIDE'
    m.inputs[1].default_value = r
    K(d.outputs['Value'], m.inputs[0])
    q = N.nodes.new('ShaderNodeValToRGB')
    q.color_ramp.interpolation = 'EASE'
    E = q.color_ramp.elements
    E[0].position = 0.0
    E[0].color = (*colores[0], 1)
    E[1].position = 1.0
    E[1].color = (*colores[2], 1)
    w = E.new(0.42)
    w.color = (*colores[1], 1)
    K(m.outputs[0], q.inputs[0])
    K(q.outputs[0], b.inputs['Emission Color'])
    b.inputs['Base Color'].default_value = (0, 0, 0, 1)
    b.inputs['Specular IOR Level'].default_value = 0
    return b.inputs['Emission Strength']

def luz_viva(e, cen=(PX, 1.45), fuerza=0.55):
    M = next((m for m in bpy.data.materials if m.name.startswith('LuzPuerta')))
    N = M.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    col = b.inputs['Emission Color'].links[0].from_socket
    g = R.nodo('ShaderNodeNewGeometry')
    x = R.nodo('ShaderNodeSeparateXYZ')
    R.une(g.outputs['Position'], x.inputs[0])
    dx, dz = (R.m('SUBTRACT', x.outputs[0], cen[0]), R.m('SUBTRACT', x.outputs[2], cen[1]))
    d = R.m('SQRT', R.m('ADD', R.m('MULTIPLY', dx, dx), R.m('MULTIPLY', dz, dz)))
    d1 = R.m('ADD', d, 0.05)
    va = lambda v0, v1: (lambda q: (e.valor(q.outputs[0], 'default_value', [(e.ini, v0), (e.ini + e.n / 24, v1)]), q.outputs[0])[1])(R.nodo('ShaderNodeValue'))
    T, U = (va(0, 0.55), va(0, -0.42))
    c = R.nodo('ShaderNodeCombineXYZ')
    R.une(R.m('DIVIDE', dx, d1), c.inputs[0])
    R.une(R.m('DIVIDE', dz, d1), c.inputs[1])
    R.une(T, c.inputs[2])
    ra = R.rango(R.ruido(c.outputs[0], 3.4, 3), 0.34, 0.68)
    k = R.nodo('ShaderNodeCombineXYZ')
    R.une(x.outputs[0], k.inputs[0])
    R.une(R.m('ADD', R.m('MULTIPLY', x.outputs[2], 1.7), U), k.inputs[1])
    R.une(R.m('MULTIPLY', T, 0.6), k.inputs[2])
    nb = R.rango(R.ruido(k.outputs[0], 2.6, 5), 0.33, 0.7)
    q = R.m('ADD', 1 - fuerza * 0.62, R.m('ADD', R.m('MULTIPLY', R.m('MULTIPLY', ra, R.rango(d, 0.05, 0.35)), fuerza * 0.7), R.m('MULTIPLY', nb, fuerza * 0.62)))
    mu = R.nodo('ShaderNodeVectorMath', operation='SCALE')
    R.une(col, mu.inputs[0])
    R.une(q, mu.inputs['Scale'])
    R.une(mu.outputs[0], b.inputs['Emission Color'])

def amanecer(e, sol=(-1.4, 0.8), fuerza=0.62):
    N = e.noche.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    for i in ('Emission Strength', 'Emission Color'):
        for l in list(b.inputs[i].links):
            N.links.remove(l)
    b.inputs['Emission Strength'].default_value = fuerza
    g = R.nodo('ShaderNodeNewGeometry')
    P = g.outputs['Position']
    x = R.nodo('ShaderNodeSeparateXYZ')
    R.une(P, x.inputs[0])
    X, Z = (x.outputs[0], x.outputs[2])

    def mezcla(f, a, c):
        q = R.nodo('ShaderNodeMix', data_type='RGBA')
        for v, k in ((f, 0), (a, 6), (c, 7)):
            if isinstance(v, tuple):
                q.inputs[k].default_value = (*v, 1)
            else:
                R.une(v, q.inputs[k])
        return q.outputs[2]
    c = mezcla(R.rango(Z, 0.64, 1.0), (1.55, 0.62, 0.17), (0.92, 0.42, 0.27))
    c = mezcla(R.rango(Z, 0.95, 1.55), c, (0.13, 0.21, 0.42))
    mp = R.nodo('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.5, 1, 6.5)
    R.une(P, mp.inputs[0])
    nu = R.ruido(mp.outputs[0], 2.1, 6)
    c = mezcla(R.m('MULTIPLY', R.rango(nu, 0.5, 0.68), R.rango(Z, 0.78, 1.0, 0, 0.9)), c, (1.35, 0.5, 0.24))
    dx, dz = (R.m('SUBTRACT', X, sol[0]), R.m('SUBTRACT', Z, sol[1]))
    d = R.m('SQRT', R.m('ADD', R.m('MULTIPLY', dx, dx), R.m('MULTIPLY', dz, dz)))
    c = mezcla(R.m('MULTIPLY', R.m('POWER', R.rango(d, 0.75, 0.0), 2.2), 0.85), c, (3.4, 1.75, 0.62))
    c = mezcla(R.rango(d, 0.04, 0.028), c, (16, 10, 5))
    ce = R.m('ADD', 0.6, R.m('MULTIPLY', R.ruido(P, 1.7, 3), 0.2))
    c = mezcla(R.rango(R.m('SUBTRACT', Z, ce), 0.01, -0.01), c, (0.6, 0.24, 0.115))
    co = R.m('ADD', 0.27, R.m('ADD', R.m('MULTIPLY', R.ruido(P, 2.6, 2), 0.42), R.m('MULTIPLY', R.ruido(P, 22, 4), 0.16)))
    c = mezcla(R.rango(R.m('SUBTRACT', Z, co), 0.012, -0.012), c, (0.05, 0.021, 0.012))
    R.une(c, b.inputs['Emission Color'])
