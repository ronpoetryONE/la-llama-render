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
        nu.location = NU(f) + Vector((0, -0.004, 0))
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
    caja((0.94, 1.3, 0.035), (e.xp, e.yt + 0.86, e.zt - 0.0175), pbr('wood_planks', '2k', 0.9, 1, tinte=(1.0, 0.82, 0.66)), 0.004)
    [(setattr(P, 'location', (P.location.x, y_, P.location.z)), setattr(P, 'scale', (sx * k_, sy * (1.5 if k_ > 1 else 1), 1)), P.keyframe_insert('location', frame=f_), P.keyframe_insert('scale', frame=f_)) for f_, y_, k_ in ((1, e.yt + 0.16, 1.0), (e.f(ab), e.yt + 0.16, 1.0), (e.f(ab) + 4, e.yt + 0.62, 1.8))]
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
