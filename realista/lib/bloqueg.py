from nucleo import *

def nodos(M):
    N = M.node_tree
    K = N.links.new

    def mt(op, x, y=None, z=None, sat=False):
        m = N.nodes.new('ShaderNodeMath')
        m.operation = op
        m.use_clamp = sat
        for j, v in enumerate((x, y, z)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                m.inputs[j].default_value = v
            else:
                K(v, m.inputs[j])
        return m.outputs[0]

    def mz(a, c, f, modo='MIX'):
        m = N.nodes.new('ShaderNodeMix')
        m.data_type = 'RGBA'
        m.blend_type = modo
        for i, v in ((0, f), (6, a), (7, c)):
            if isinstance(v, (int, float)):
                m.inputs[i].default_value = v
            elif isinstance(v, tuple):
                m.inputs[i].default_value = (*v, 1)
            else:
                K(v, m.inputs[i])
        return m.outputs[2]

    def ruido(vec, e, det=3, rug=0.5, estira=None):
        if estira:
            q = N.nodes.new('ShaderNodeMapping')
            q.inputs['Scale'].default_value = estira
            K(vec, q.inputs[0])
            vec = q.outputs[0]
        t = N.nodes.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = e
        t.inputs['Detail'].default_value = det
        t.inputs['Roughness'].default_value = rug
        K(vec, t.inputs['Vector'])
        return t.outputs[0]
    return (N, K, mt, mz, ruido)

def metal(nombre='Laton', color=(0.78, 0.5, 0.2), patina=(0.16, 0.085, 0.035), rug=0.2, edad=0.5, escala=60, cepillo=None, relieve=4e-05):
    M = bpy.data.materials.new(nombre)
    M.use_nodes = True
    N, K, mt, mz, ruido = nodos(M)
    b = N.nodes['Principled BSDF']
    tc = N.nodes.new('ShaderNodeTexCoord').outputs['Object']
    m1 = ruido(tc, escala, 5, 0.62)
    m2 = ruido(tc, escala * 5, 3)
    m3 = ruido(tc, escala * 14, 2, estira=cepillo or (1, 1, 1))
    p = mt('MULTIPLY', mt('SUBTRACT', mt('ADD', m1, mt('MULTIPLY', mt('SUBTRACT', m2, 0.5), 0.35)), 0.62 - 0.3 * edad), 4, sat=True)
    K(mz(color, patina, mt('MULTIPLY', p, 0.35 + 0.55 * edad)), b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 1
    K(mt('ADD', mt('ADD', rug, mt('MULTIPLY', p, 0.26)), mt('MULTIPLY', mt('SUBTRACT', m3, 0.5), 0.22), sat=True), b.inputs['Roughness'])
    bu = N.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.6
    bu.inputs['Distance'].default_value = relieve
    K(mt('ADD', m3, mt('MULTIPLY', p, -0.5)), bu.inputs['Height'])
    K(bu.outputs[0], b.inputs['Normal'])
    return M

def torno(perfil, m=None, seg=128, nombre='Torno', arco=2 * math.pi, padre=None):
    V = []
    C = []
    k = len(perfil)
    cierra = abs(arco - 2 * math.pi) < 1e-06
    ns = seg if cierra else seg + 1
    for i in range(ns):
        a = arco * i / seg
        V += [(r * math.cos(a), r * math.sin(a), z) for r, z in perfil]
    for i in range(seg):
        j = (i + 1) % ns
        for q in range(k - 1):
            C.append((i * k + q, j * k + q, j * k + q + 1, i * k + q + 1))
    o = malla(nombre, V, C, m, True)
    w = o.modifiers.new('W', 'WELD')
    w.merge_threshold = 1e-06
    try:
        o.data.set_sharp_from_angle(angle=math.radians(40))
    except Exception:
        pass
    if padre:
        o.parent = padre
    return o

def redondea(perfil, r=0.0004, pasos=3):
    s = [perfil[0]]
    for i in range(1, len(perfil) - 1):
        A, B, C = (Vector((*perfil[j], 0)) for j in (i - 1, i, i + 1))
        u = A - B
        v = C - B
        if u.length < 1e-09 or v.length < 1e-09:
            continue
        d = min(r, u.length * 0.45, v.length * 0.45)
        p = B + u.normalized() * d
        q = B + v.normalized() * d
        for k in range(pasos + 1):
            t = k / pasos
            x = p * (1 - t) ** 2 + B * 2 * t * (1 - t) + q * t * t
            s.append((x.x, x.y))
    s.append(perfil[-1])
    return s

def lente(radio, R1, R2, borde=0.0008, m=None, anillos=40, seg=128):
    f = lambda r, R: math.sqrt(R * R - r * r) - math.sqrt(R * R - radio * radio)
    pf = [(radio * i / anillos, -borde / 2 - f(radio * i / anillos, R2)) for i in range(anillos + 1)] + [(radio * i / anillos, borde / 2 + f(radio * i / anillos, R1)) for i in range(anillos, -1, -1)]
    o = torno([(max(1e-07, r), z) for r, z in pf], m, seg, 'Lente')
    return o

def vacio(loc=(0, 0, 0), rot=(0, 0, 0), padre=None):
    o = bpy.data.objects.new('Vacio', None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    if padre:
        o.parent = padre
    return o

def curva(puntos, grosor, m, padre=None, cerrada=False, res=4):
    cv = bpy.data.curves.new('Curva', 'CURVE')
    cv.dimensions = '3D'
    cv.bevel_depth = grosor
    cv.bevel_resolution = res
    cv.use_fill_caps = True
    sp = cv.splines.new('POLY')
    sp.points.add(len(puntos) - 1)
    sp.use_cyclic_u = cerrada
    for p, q in zip(sp.points, puntos):
        p.co = (*q, 1)
    cv.materials.append(m)
    o = bpy.data.objects.new('Curva', cv)
    bpy.context.scene.collection.objects.link(o)
    if padre:
        o.parent = padre
    return o

def tarjeta(loc, mira, ancho, alto, fuerza, color=(1, 1, 1), borde=0.45, semilla=0, mancha=0.35, camara=False):
    M = bpy.data.materials.new('Tarjeta')
    M.use_nodes = True
    N, K, mt, mz, ruido = nodos(M)
    N.nodes.remove(N.nodes['Principled BSDF'])
    tc = N.nodes.new('ShaderNodeTexCoord').outputs['Object']
    sx = N.nodes.new('ShaderNodeSeparateXYZ')
    K(tc, sx.inputs[0])
    of = N.nodes.new('ShaderNodeMapping')
    of.inputs['Location'].default_value = (semilla * 3.7, semilla * 1.9, 0)
    K(tc, of.inputs[0])
    z = ruido(of.outputs[0], 1.6, 2)
    x = mt('MULTIPLY', sx.outputs[0], 2)
    y = mt('MULTIPLY', sx.outputs[1], 2)
    r = mt('POWER', mt('ADD', mt('POWER', mt('ABSOLUTE', x), 2.6), mt('POWER', mt('ABSOLUTE', y), 2.6)), 1 / 2.6)
    r = mt('ADD', r, mt('MULTIPLY', mt('SUBTRACT', z, 0.5), mancha * 2))
    q = N.nodes.new('ShaderNodeMapRange')
    q.interpolation_type = 'SMOOTHERSTEP'
    q.inputs[1].default_value = 1 - borde * 1.5
    q.inputs[2].default_value = 0.98
    q.inputs[3].default_value = 1
    q.inputs[4].default_value = 0
    K(r, q.inputs[0])
    e = N.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*color, 1)
    K(mt('MULTIPLY', q.outputs[0], fuerza), e.inputs[1])
    t = N.nodes.new('ShaderNodeBsdfTransparent')
    m = N.nodes.new('ShaderNodeMixShader')
    g = N.nodes.new('ShaderNodeNewGeometry')
    K(g.outputs['Backfacing'], m.inputs[0])
    K(e.outputs[0], m.inputs[1])
    K(t.outputs[0], m.inputs[2])
    K(m.outputs[0], N.nodes['Material Output'].inputs[0])
    o = plano(1, (0, 0, 0), M)
    o.scale = (ancho, alto, 1)
    o.location = loc
    o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('Z', 'Y').to_euler()
    o.visible_camera = camara
    o.visible_shadow = False
    return o
