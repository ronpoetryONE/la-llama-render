from nucleo import *
import numpy as np

def _nv(p, **k):
    p = Vector(p)
    return Vector((noise.noise(p), noise.noise(p + Vector((31.416, -47.853, 12.793))), noise.noise(p + Vector((-77.13, 19.77, 63.31)))))
noise.noise_vector = _nv

def contorno(campo, x0, x1, y0, y1, paso):
    xs = np.arange(x0, x1 + paso, paso)
    ys = np.arange(y0, y1 + paso, paso)
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    F = campo(X, Y)
    F = np.where(np.abs(F) < 1e-12, 1e-12, F)
    I = F < 0
    mix = I[:-1, :-1].astype(int) + I[1:, :-1] + I[1:, 1:] + I[:-1, 1:]

    def p(i, j, h):
        a = F[i, j]
        b = F[i + 1, j] if h else F[i, j + 1]
        t = a / (a - b)
        return (xs[i] + t * paso, ys[j]) if h else (xs[i], ys[j] + t * paso)
    seg = {}
    for i, j in np.argwhere((mix > 0) & (mix < 4)):
        c = [I[i, j], I[i + 1, j], I[i + 1, j + 1], I[i, j + 1]]
        e = [(i, j, 1), (i + 1, j, 0), (i, j + 1, 1), (i, j, 0)]
        ent = []
        sal = []
        for k in range(4):
            a, b = (c[k], c[(k + 1) % 4])
            if a and (not b):
                sal.append(e[k])
            elif b and (not a):
                ent.append(e[k])
        for a, b in zip(sal, ent if len(ent) == 1 else ent[::-1]):
            seg[a] = b
    lazos = []
    while seg:
        a = next(iter(seg))
        L = []
        q = a
        while q in seg:
            L.append(p(*q))
            q = seg.pop(q)
        if len(L) > 8:
            lazos.append(L)
    return lazos

def circ(r, n=96, cx=0, cy=0):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]

def chapa(nombre, lazos, grueso, bisel, m, z=0, seg=2):
    cv = bpy.data.curves.new(nombre, 'CURVE')
    cv.dimensions = '2D'
    cv.fill_mode = 'BOTH'
    cv.extrude = max(0, grueso / 2 - bisel)
    cv.bevel_depth = bisel
    cv.bevel_resolution = seg
    cv.offset = -bisel
    for L in lazos:
        sp = cv.splines.new('POLY')
        sp.points.add(len(L) - 1)
        sp.use_cyclic_u = True
        for q, (x, y) in zip(sp.points, L):
            q.co = (x, y, 0, 1)
    o = bpy.data.objects.new(nombre, cv)
    bpy.context.scene.collection.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    for v in me.vertices:
        v.co.z += z + grueso / 2
    me.materials.clear()
    me.materials.append(m)
    me.name = nombre
    for p in me.polygons:
        p.use_smooth = abs(p.normal.z) < 0.999
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    return o

def torno(nombre, perfil, m, n=64, suave_=True):
    V = []
    C = []
    k = len(perfil)
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, z in perfil:
            V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(n):
        for j in range(k - 1):
            a = i * k + j
            b = (i + 1) % n * k + j
            C.append((a, b, b + 1, a + 1))
    o = malla(nombre, V, C, m, suave_)
    if suave_:
        o.data.set_sharp_from_angle(angle=math.radians(32))
    return o

def dientes(z, m, interno=False, presion=20, holgura=0.06):
    al = math.radians(presion)
    rp = z * m / 2
    rb = rp * math.cos(al)
    inv = lambda a: math.tan(a) - a
    if interno:
        ra = rp + 1.2 * m
        rf = rp - 0.95 * m
        ga = holgura * 0.5
    else:
        ra = rp + 0.95 * m
        rf = rp - 1.2 * m
        ga = -holgura * 0.5
    medio = math.pi / (2 * z) + ga * m / rp

    def fl(r):
        if r < rb:
            return medio + inv(al)
        return medio + inv(al) - inv(math.acos(rb / r))
    out = []
    r0 = max(rf, rb)
    rs = [r0 + (ra - r0) * k / 6 for k in range(7)]
    for i in range(z):
        c = 2 * math.pi * i / z
        L = []
        w = fl(ra)
        bajo = rf < rb - 1e-09
        q0 = 0.1 * math.pi / z if bajo else 0
        if bajo:
            L += [(rf, c - fl(rb) - q0), (rf + (rb - rf) * 0.35, c - fl(rb) - q0 * 0.15)]
        L += [(r, c - fl(r)) for r in rs]
        L += [(ra, c - w * q) for q in (0.5, 0, -0.5)]
        L += [(r, c + fl(r)) for r in reversed(rs)]
        if bajo:
            L += [(rf + (rb - rf) * 0.35, c + fl(rb) + q0 * 0.15), (rf, c + fl(rb) + q0)]
        a0 = c + fl(rs[0]) + q0
        a1 = 2 * math.pi * (i + 1) / z - fl(rs[0]) - q0
        L += [(rf, a0 + (a1 - a0) * q) for q in (0.25, 0.5, 0.75)]
        out += L
    return [(r * math.cos(a), r * math.sin(a)) for r, a in out]

def calados(r0, r1, n, ancho, radio, giro=0, curva=0):

    def f(X, Y):
        R = np.hypot(X, Y)
        d = np.maximum(r0 - R, R - r1)
        q = radio
        A = np.arctan2(Y, X) - giro - curva * (R - r0) / (r1 - r0)
        A = (A + math.pi / n) % (2 * math.pi / n) - math.pi / n
        dr = ancho / 2 - np.abs(R * np.sin(A))
        a = np.maximum(d + q, 0)
        b = np.maximum(dr + q, 0)
        return np.minimum(np.maximum(d + q, dr + q), 0) + np.hypot(a, b) - q
    return contorno(f, -r1 * 1.05, r1 * 1.05, -r1 * 1.05, r1 * 1.05, r1 / 110)

def sdf_capsula(X, Y, a, b, r0, r1):
    ax, ay = a
    bx, by = b
    h = np.clip(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
    return np.hypot(X - ax - h * (bx - ax), Y - ay - h * (by - ay)) - (r0 + (r1 - r0) * h)

def sdf_une(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)

def _ruido(N, vec, esc, det=4, rug=0.55):
    t = N.nodes.new('ShaderNodeTexNoise')
    t.inputs['Scale'].default_value = esc
    t.inputs['Detail'].default_value = det
    t.inputs['Roughness'].default_value = rug
    N.links.new(vec, t.inputs['Vector'])
    return t.outputs[0]

def _rango(N, s, a, b, c, d):
    r = N.nodes.new('ShaderNodeMapRange')
    r.inputs[1].default_value = a
    r.inputs[2].default_value = b
    r.inputs[3].default_value = c
    r.inputs[4].default_value = d
    N.links.new(s, r.inputs[0])
    return r.outputs[0]

def _op(N, op, a, b=0, c=None):
    m = N.nodes.new('ShaderNodeMath')
    m.operation = op
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            N.links.new(v, m.inputs[i])
    return m.outputs[0]

def _color(N, a, b, f, modo='MIX'):
    m = N.nodes.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    m.blend_type = modo
    for i, v in ((0, f), (6, a), (7, b)):
        if isinstance(v, tuple):
            m.inputs[i].default_value = (*v, 1)
        elif isinstance(v, (int, float)):
            m.inputs[i].default_value = v
        else:
            N.links.new(v, m.inputs[i])
    return m.outputs[2]

def metal(nombre, color, rug=0.22, sucio=(0.1, 0.05, 0.02), mancha=0.5, acabado=None, esc=1.0, fuerza=0.3):
    M = mat(nombre, color, rug, 1)
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    tc = N.nodes.new('ShaderNodeTexCoord').outputs['Object']
    K = N.links.new
    g = _ruido(N, tc, 5 * esc, 6, 0.62)
    fino = _ruido(N, tc, 60 * esc, 3, 0.6)
    c1 = _color(N, tuple(color), tuple((c * 0.45 + s * 0.55 for c, s in zip(color, sucio))), _op(N, 'MULTIPLY', _rango(N, g, 0.48, 0.72, 0, 1), mancha))
    K(c1, b.inputs['Base Color'])
    r = _op(N, 'ADD', _rango(N, g, 0.35, 0.7, rug * 0.75, rug * 1.5), _op(N, 'MULTIPLY', _op(N, 'SUBTRACT', fino, 0.5), 0.16))
    h = _op(N, 'MULTIPLY', fino, 0.12)
    sx = N.nodes.new('ShaderNodeSeparateXYZ')
    K(tc, sx.inputs[0])
    if acabado == 'circular':
        rad = _op(N, 'SQRT', _op(N, 'ADD', _op(N, 'MULTIPLY', sx.outputs[0], sx.outputs[0]), _op(N, 'MULTIPLY', sx.outputs[1], sx.outputs[1])))
        t = N.nodes.new('ShaderNodeTexNoise')
        t.noise_dimensions = '1D'
        t.inputs['Scale'].default_value = 170 * esc
        t.inputs['Detail'].default_value = 3
        K(rad, t.inputs['W'])
        h = _op(N, 'ADD', h, t.outputs[0])
    if acabado == 'ginebra':
        u = _op(N, 'FRACT', _op(N, 'MULTIPLY', _op(N, 'ADD', _op(N, 'MULTIPLY', sx.outputs[0], 0.85), _op(N, 'MULTIPLY', sx.outputs[1], 0.53)), 13 * esc))
        par = _op(N, 'MULTIPLY', u, _op(N, 'SUBTRACT', 1, u))
        h = _op(N, 'ADD', h, _op(N, 'MULTIPLY', par, 3.2))
    if acabado == 'perla':

        def red(ox, oy):
            u = _op(N, 'SUBTRACT', _op(N, 'FRACT', _op(N, 'MULTIPLY_ADD', sx.outputs[0], 17 * esc, ox)), 0.5)
            v = _op(N, 'MULTIPLY', _op(N, 'SUBTRACT', _op(N, 'FRACT', _op(N, 'MULTIPLY_ADD', sx.outputs[1], 17 * esc / 1.732, oy)), 0.5), 1.732)
            return _op(N, 'SQRT', _op(N, 'ADD', _op(N, 'MULTIPLY', u, u), _op(N, 'MULTIPLY', v, v)))
        d = _op(N, 'MINIMUM', red(0.03, 0.01), red(0.53, 0.51))
        an = _op(N, 'SINE', _op(N, 'MULTIPLY', d, 130))
        h = _op(N, 'ADD', h, _op(N, 'ADD', _op(N, 'MULTIPLY', an, 0.1), _op(N, 'MULTIPLY', _op(N, 'MULTIPLY', d, d), -3.0)))
    K(r, b.inputs['Roughness'])
    bu = N.nodes.new('ShaderNodeBump')
    bu.inputs['Strength'].default_value = fuerza
    bu.inputs['Distance'].default_value = 0.004 / esc
    K(h, bu.inputs['Height'])
    K(bu.outputs[0], b.inputs['Normal'])
    return M
