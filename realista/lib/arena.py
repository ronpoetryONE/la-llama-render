from nucleo import *
import numpy as np

def perlin(x, y, semilla=0):
    p = np.random.default_rng(semilla).permutation(512)
    g = np.random.default_rng(semilla + 1).random(512) * 2 * np.pi
    gx, gy = (np.cos(g), np.sin(g))
    xi = np.floor(x).astype(int)
    yi = np.floor(y).astype(int)
    xf = x - xi
    yf = y - yi
    h = lambda i, j: p[p[i & 511] + j & 511]
    s = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    d = lambda i, j, a, b: (lambda k: gx[k] * a + gy[k] * b)(h(i, j))
    u, v = (s(xf), s(yf))
    a = d(xi, yi, xf, yf) * (1 - u) + d(xi + 1, yi, xf - 1, yf) * u
    b = d(xi, yi + 1, xf, yf - 1) * (1 - u) + d(xi + 1, yi + 1, xf - 1, yf - 1) * u
    return (a * (1 - v) + b * v) * 1.5

def fbm(x, y, oct=4, semilla=0, gan=0.5):
    return sum((perlin(x * 2 ** k, y * 2 ** k, semilla + k * 7) * gan ** k for k in range(oct)))

def rizos(x, y, largo=0.09, alto=0.006, angulo=0.0, semilla=3):
    c, s = (math.cos(angulo), math.sin(angulo))
    u = x * c + y * s
    w = -x * s + y * c
    f = u / largo + 0.75 * perlin(u * 1.6, w * 1.6, semilla) * 1.3 + 0.35 * perlin(u * 5, w * 3.2, semilla + 5) + 0.9 * perlin(u * 0.5, w * 0.5, semilla + 9)
    t = f - np.floor(f)
    per = np.where(t < 0.68, t / 0.68, (1 - t) / 0.32)
    per = per * per * (3 - 2 * per)
    return alto * per * (0.65 + 0.5 * perlin(u * 2.3, w * 2.3, semilla + 2))

def terreno(fn, x0, x1, y0, y1, nx, ny, m, nombre='Arena', borde=None):
    xs = np.linspace(x0, x1, nx)
    t = np.linspace(0, 1, ny)
    t = t ** borde if borde else t
    ys = y0 + (y1 - y0) * t
    X, Y = np.meshgrid(xs, ys)
    Z = fn(X, Y)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    i = np.arange(nx * ny).reshape(ny, nx)
    q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(nombre)
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(q.size)
    me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32))
    me.polygons.add(len(q))
    me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32))
    me.update()
    me.validate()
    me.shade_smooth()
    me.materials.append(m)
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    return o

def mat_arena(color=(0.52, 0.42, 0.31), grano=1.0, brillo=0.5, rizo=0.0, largo=0.09):
    M = bpy.data.materials.new('Arena')
    M.use_nodes = True
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    K = N.links.new
    g = N.nodes.new('ShaderNodeNewGeometry')

    def ruido(e, d=2, r=0.5):
        t = N.nodes.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = e
        t.inputs['Detail'].default_value = d
        t.inputs['Roughness'].default_value = r
        K(g.outputs['Position'], t.inputs['Vector'])
        return t.outputs[0]
    v = N.nodes.new('ShaderNodeTexVoronoi')
    v.inputs['Scale'].default_value = 520 / grano
    K(g.outputs['Position'], v.inputs['Vector'])
    h = N.nodes.new('ShaderNodeSeparateColor')
    K(v.outputs['Color'], h.inputs[0])
    r = N.nodes.new('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    e[0].color = (*[c * 0.45 for c in color], 1)
    e[1].color = (*[min(1, c * 1.35) for c in color], 1)
    x = e.new(0.5)
    x.color = (*color, 1)
    K(h.outputs[0], r.inputs[0])
    m = N.nodes.new('ShaderNodeMix')
    m.data_type = 'RGBA'
    m.blend_type = 'MULTIPLY'
    m.inputs[0].default_value = 0.55
    mr = N.nodes.new('ShaderNodeMapRange')
    mr.inputs[1].default_value = 0.3
    mr.inputs[2].default_value = 0.7
    mr.inputs[3].default_value = 0.55
    mr.inputs[4].default_value = 1.15
    K(ruido(3.5, 4, 0.6), mr.inputs[0])
    K(r.outputs[0], m.inputs[6])
    K(mr.outputs[0], m.inputs[7])
    K(m.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.85
    b.inputs['Specular IOR Level'].default_value = 0.25
    b.inputs['Sheen Weight'].default_value = 0.12 * brillo
    a = N.nodes.new('ShaderNodeMath')
    a.operation = 'MULTIPLY_ADD'
    a.inputs[1].default_value = -0.0011 * grano
    K(v.outputs['Distance'], a.inputs[0])
    q = N.nodes.new('ShaderNodeMath')
    q.operation = 'MULTIPLY'
    q.inputs[1].default_value = 0.004 * grano
    K(ruido(60, 4, 0.6), q.inputs[0])
    K(q.outputs[0], a.inputs[2])
    s = a.outputs[0]
    if rizo:
        w = N.nodes.new('ShaderNodeTexWave')
        w.wave_profile = 'SAW'
        w.inputs['Scale'].default_value = 1 / (largo * 20) * 6.28 / 2
        w.inputs['Distortion'].default_value = 5
        w.inputs['Detail'].default_value = 2
        w.inputs['Detail Scale'].default_value = 0.35
        K(g.outputs['Position'], w.inputs['Vector'])
        z = N.nodes.new('ShaderNodeMath')
        z.operation = 'MULTIPLY_ADD'
        z.inputs[1].default_value = rizo
        K(w.outputs[1], z.inputs[0])
        K(s, z.inputs[2])
        s = z.outputs[0]
    u = N.nodes.new('ShaderNodeBump')
    u.inputs['Strength'].default_value = 1
    u.inputs['Distance'].default_value = 1
    K(s, u.inputs['Height'])
    K(u.outputs[0], b.inputs['Normal'])
    return M

def mat_grano(color=(0.8, 0.76, 0.7), trans=0.45):
    M = bpy.data.materials.new('Grano')
    M.use_nodes = True
    N = M.node_tree
    N.nodes.remove(N.nodes['Principled BSDF'])
    K = N.links.new
    d = N.nodes.new('ShaderNodeBsdfDiffuse')
    t = N.nodes.new('ShaderNodeBsdfTranslucent')
    m = N.nodes.new('ShaderNodeMixShader')
    d.inputs[0].default_value = t.inputs[0].default_value = (*color, 1)
    m.inputs[0].default_value = trans
    K(d.outputs[0], m.inputs[1])
    K(t.outputs[0], m.inputs[2])
    K(m.outputs[0], N.nodes['Material Output'].inputs['Surface'])
    return M

def al_cuadro(fn):
    ult = [None]

    def h(sc, dg=None):
        f = int(sc.frame_current)
        if ult[0] != f:
            ult[0] = f
            fn(f)
    bpy.app.handlers.frame_change_pre.append(h)
    fn(1)
    ult[0] = 1

class Granos:

    def __init__(s, p0, nace, material, radio=(0.00025, 0.0008), viento=(0.6, 0, 0.02), remolino=0.35, tam_rem=(0.1, 0.7), suelo=None, semilla=1, vida=None, v0=None, caida=1.0):
        r = np.random.default_rng(semilla)
        n = len(p0)
        s.p0 = p0.astype(np.float32)
        s.nace = nace
        s.n = n
        s.U = np.array(viento, np.float32)
        s.suelo = suelo
        s.vida = vida
        s.v0 = v0
        q = r.random(n) ** 3
        s.r = (radio[0] + (radio[1] - radio[0]) * q).astype(np.float32)
        s.tau = (0.1 + 0.45 * q + 0.1 * r.random(n)).astype(np.float32)[:, None]
        s.cae = ((0.015 + 0.16 * q) * caida).astype(np.float32)
        k = r.normal(size=(14, 3))
        k /= np.linalg.norm(k, axis=1)[:, None]
        L = np.geomspace(*tam_rem, 14)
        s.k = (k * (2 * np.pi / L)[:, None]).astype(np.float32)
        a = np.cross(k, r.normal(size=(14, 3)))
        a /= np.linalg.norm(a, axis=1)[:, None]
        s.a = (a * (remolino * (L / L.max()) ** 0.45 * 0.5)[:, None]).astype(np.float32)
        s.w = (r.uniform(0.5, 1.6, 14) * 2).astype(np.float32)
        s.f = (r.random(14) * 6.28).astype(np.float32)
        me = bpy.data.meshes.new('Granos')
        me.vertices.add(n)
        at = me.attributes.new('radio', 'FLOAT', 'POINT')
        at.data.foreach_set('value', s.r)
        me.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT')
        me.attributes.new('vivo', 'BOOLEAN', 'POINT')
        me.materials.append(material)
        s.me = me
        o = bpy.data.objects.new('Granos', me)
        bpy.context.scene.collection.objects.link(o)
        s.o = o
        G = bpy.data.node_groups.new('Granos', 'GeometryNodeTree')
        G.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
        G.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        i = G.nodes.new('NodeGroupInput')
        ou = G.nodes.new('NodeGroupOutput')
        mp = G.nodes.new('GeometryNodeMeshToPoints')
        A = G.nodes.new('GeometryNodeInputNamedAttribute')
        A.data_type = 'FLOAT'
        A.inputs[0].default_value = 'radio'
        V = G.nodes.new('GeometryNodeInputNamedAttribute')
        V.data_type = 'BOOLEAN'
        V.inputs[0].default_value = 'vivo'
        sm = G.nodes.new('GeometryNodeSetMaterial')
        sm.inputs['Material'].default_value = material
        K = G.links.new
        K(i.outputs[0], mp.inputs['Mesh'])
        K(next((x for x in V.outputs if x.enabled)), mp.inputs['Selection'])
        K(next((x for x in A.outputs if x.enabled)), mp.inputs['Radius'])
        K(mp.outputs[0], sm.inputs['Geometry'])
        K(sm.outputs[0], ou.inputs[0])
        m = o.modifiers.new('G', 'NODES')
        m.node_group = G
        s.reinicia()

    def reinicia(s):
        s.p = s.p0.copy()
        s.v = np.zeros_like(s.p) if s.v0 is None else s.v0.astype(np.float32).copy()
        s.c = -60

    def campo(s, p, t):
        f = p @ s.k.T - s.w * t + s.f
        return s.U * (1 + 0.25 * math.sin(t * 1.7) + 0.12 * math.sin(t * 4.1 + 1)) + np.cos(f) @ s.a

    def paso(s):
        s.c += 1
        t = s.c / 24
        viv = np.nonzero(s.nace < s.c)[0]
        if not len(viv):
            return
        p = s.p[viv]
        v = s.v[viv]
        u = s.campo(p, t)
        u[:, 2] -= s.cae[viv]
        v += (u - v) * np.minimum(1, 1 / 24 / s.tau[viv])
        p = p + v / 24
        if s.suelo is not None:
            z = s.suelo(p[:, 0], p[:, 1]) + s.r[viv] * 0.6
            b = p[:, 2] < z
            p[b, 2] = z[b]
            v[b] *= np.array([0.72, 0.72, 0], np.float32)
            v[b, 2] = np.abs(v[b, 0]) * 0.35 * ((viv[b] * 7919 + s.c * 104729) % 11 == 0)
        s.p[viv] = p
        s.v[viv] = v

    def cuadro(s, f):
        if f < s.c:
            s.reinicia()
        while s.c < f:
            s.paso()
        viv = s.nace < f
        if s.vida is not None:
            viv &= f - s.nace < s.vida
        s.me.vertices.foreach_set('co', s.p.ravel())
        s.me.attributes['velocity'].data.foreach_set('vector', s.v.ravel())
        s.me.attributes['vivo'].data.foreach_set('value', viv)
        s.me.update_tag()
        s.me.update()
