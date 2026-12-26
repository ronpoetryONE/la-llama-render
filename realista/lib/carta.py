from nucleo import *
from nucleo import _img
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'carta_img')
ANCHO, ALTO = (0.148, 0.21)

def punto(u, v, abre=1.0, esquina=0.006):
    x = (u - 0.5) * ANCHO
    y = (v - 0.5) * ALTO
    k = lambda y0, h, r: h * math.exp(-((math.sqrt((y - y0) ** 2 + r * r) - r) / 0.02))
    z = 0.0042 * abre * k(ALTO * (1 / 6), 1, 0.0012) + 0.0018 * abre * (1 - k(-ALTO * (1 / 6), 1, 0.0012)) * 0.6
    z += 0.0011 * abre * (noise.noise(Vector((u * 2.1, v * 2.7, 3))) + 0.5) + 0.00025 * noise.noise(Vector((u * 9, v * 13, 8)))
    a = max(0, (u - 0.72) / 0.28) * max(0, (v - 0.7) / 0.3)
    b = max(0, (0.22 - u) / 0.22) * max(0, (0.2 - v) / 0.2)
    z += esquina * a ** 1.6 + esquina * 0.55 * b ** 1.5
    return Vector((x, y, max(z, 0) + 0.0004))

def mat_papel(tono=(0.8, 0.72, 0.58), trasluz=0.12, tinta=(0.012, 0.016, 0.04)):
    M = bpy.data.materials.new('PapelCarta')
    M.use_nodes = True
    N = M.node_tree
    K = N.links.new
    b = N.nodes['Principled BSDF']
    out = N.nodes['Material Output']
    uv = N.nodes.new('ShaderNodeTexCoord')

    def tex(f, vec=None, datos=True, rep='CLIP'):
        t = N.nodes.new('ShaderNodeTexImage')
        t.image = _img(os.path.join(IMG, f), datos)
        t.extension = rep
        t.interpolation = 'Cubic'
        K(vec or uv.outputs['UV'], t.inputs[0])
        return t

    def mt(op, x, y, z=None, sat=False):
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

    def ruido(e, det=3, vec=None):
        t = N.nodes.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = e
        t.inputs['Detail'].default_value = det
        K(vec or uv.outputs['Object'], t.inputs['Vector'])
        return t.outputs[0]
    mp = N.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (ANCHO / 0.02, ALTO / 0.02, 1)
    mp.inputs['Rotation'].default_value = (0, 0, 0.4)
    K(uv.outputs['UV'], mp.inputs[0])
    fib = tex('fibra.jpg', mp.outputs[0], rep='REPEAT').outputs[0]
    tin = tex('tinta.png').outputs[0]
    dor = tex('dorso.png').outputs[0]
    edad = ruido(14, 4)
    c = mz(tono, tuple((x * y for x, y in zip(tono, (0.8, 0.7, 0.52)))), mt('MULTIPLY', mt('SUBTRACT', edad, 0.42), 1.6, sat=True))
    c = mz(c, (0.42, 0.33, 0.22), mt('MULTIPLY', mt('POWER', fib, 2.2), 0.26))
    sx = N.nodes.new('ShaderNodeSeparateXYZ')
    K(uv.outputs['UV'], sx.inputs[0])
    ex = mt('MINIMUM', sx.outputs[0], mt('SUBTRACT', 1, sx.outputs[0]))
    ey = mt('MULTIPLY', mt('MINIMUM', sx.outputs[1], mt('SUBTRACT', 1, sx.outputs[1])), 1.42)
    bo = mt('SUBTRACT', 1, mt('DIVIDE', mt('MINIMUM', ex, ey), 0.05), sat=True)
    c = mz(c, (0.4, 0.27, 0.14), mt('MULTIPLY', mt('POWER', bo, 2), mt('MULTIPLY', edad, 0.75)))
    for y0 in (1 / 3, 2 / 3):
        d = mt('ABSOLUTE', mt('SUBTRACT', sx.outputs[1], y0), 0)
        c = mz(c, (0.34, 0.24, 0.14), mt('MULTIPLY', mt('SUBTRACT', 1, mt('DIVIDE', d, 0.0035), sat=True), mt('MULTIPLY', ruido(60, 2), 0.42)))
    c = mz(c, (0.3, 0.26, 0.26), mt('MULTIPLY', dor, 0.085))
    dens = mt('MULTIPLY', tin, mt('ADD', 0.82, mt('MULTIPLY', fib, 0.3)), sat=True)
    ct = mz((0.085, 0.05, 0.04), tinta, mt('MULTIPLY', dens, 1.7, sat=True))
    c = mz(c, ct, mt('MULTIPLY', mt('POWER', dens, 0.5), 1.08, sat=True))
    K(c, b.inputs['Base Color'])
    K(mt('SUBTRACT', 0.86, mt('MULTIPLY', mt('POWER', dens, 2), 0.4)), b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = 0.35
    bu = N.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = 0.42
    bu.inputs['Distance'].default_value = 0.0001
    K(mt('ADD', mt('ADD', fib, mt('MULTIPLY', ruido(900, 3), 0.5)), mt('MULTIPLY', tin, -0.55)), bu.inputs['Height'])
    K(bu.outputs[0], b.inputs['Normal'])
    if trasluz:
        t = N.nodes.new('ShaderNodeBsdfTranslucent')
        K(mz(c, (1, 0.8, 0.5), 1.0, 'MULTIPLY'), t.inputs[0])
        K(bu.outputs[0], t.inputs['Normal'])
        m = N.nodes.new('ShaderNodeMixShader')
        m.inputs[0].default_value = trasluz
        K(b.outputs[0], m.inputs[1])
        K(t.outputs[0], m.inputs[2])
        K(m.outputs[0], out.inputs[0])
    return M

def carta(loc=(0, 0, 0), rot=0, abre=1.0, esquina=0.006, trasluz=0.12, tono=(0.8, 0.72, 0.58), nx=74, ny=150):
    V = []
    C = []
    U = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = (i / nx, j / ny)
            p = punto(u, v, abre, esquina)
            if i in (0, nx):
                p.x += noise.noise(Vector((v * 40, i, 1))) * 0.00035
            if j in (0, ny):
                p.y += noise.noise(Vector((u * 30, j, 2))) * 0.00035
            V.append(p)
            U.append((u, v))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            C.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = malla('Carta', V, C, mat_papel(tono, trasluz), True)
    l = o.data.uv_layers.new(name='UV')
    for q in o.data.loops:
        l.data[q.index].uv = U[q.vertex_index]
    o.location = loc
    o.rotation_euler = (0, 0, rot) if isinstance(rot, (int, float)) else rot
    return o
