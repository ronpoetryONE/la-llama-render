import bpy, os, math, random, numpy as np
from mathutils import Vector, Quaternion, Euler, noise
from nucleo import REC

class E:

    def __init__(s, a, o):
        s.a = a
        s.o = o

    def __add__(s, x):
        return s.a.m('ADD', s, x)
    __radd__ = __add__

    def __sub__(s, x):
        return s.a.m('SUBTRACT', s, x)

    def __rsub__(s, x):
        return s.a.m('SUBTRACT', x, s)

    def __mul__(s, x):
        return s.a.m('MULTIPLY', s, x)
    __rmul__ = __mul__

    def __truediv__(s, x):
        return s.a.m('DIVIDE', s, x)

    def __pow__(s, x):
        return s.a.m('POWER', s, x)

class Arbol:

    def __init__(s, M):
        s.M = M
        M.use_nodes = True
        s.N = M.node_tree
        s.b = s.N.nodes.get('Principled BSDF')
        s.out = s.N.nodes['Material Output']

    def con(s, v, ent):
        if v is None:
            return
        if isinstance(v, E):
            s.N.links.new(v.o, ent)
        elif isinstance(v, (tuple, list)):
            ent.default_value = (*v, 1) if len(ent.default_value) == 4 and len(v) == 3 else tuple(v)
        else:
            try:
                ent.default_value = v
            except TypeError:
                ent.default_value = (v,) * len(ent.default_value)

    def nodo(s, t, ent={}, **at):
        n = s.N.nodes.new(t)
        for k, v in at.items():
            setattr(n, k, v)
        for k, v in ent.items():
            s.con(v, n.inputs[k])
        return n

    def m(s, op, *v, sat=False):
        n = s.N.nodes.new('ShaderNodeMath')
        n.operation = op
        n.use_clamp = sat
        for i, x in enumerate(v):
            s.con(x, n.inputs[i])
        return E(s, n.outputs[0])

    def geo(s, k='Position'):
        return E(s, s.nodo('ShaderNodeNewGeometry').outputs[k])

    def obj(s, k='Object', o=None):
        n = s.nodo('ShaderNodeTexCoord')
        n.object = o
        return E(s, n.outputs[k])

    def xyz(s, v):
        n = s.nodo('ShaderNodeSeparateXYZ', {0: v})
        return [E(s, o) for o in n.outputs]

    def vec(s, x=0, y=0, z=0):
        return E(s, s.nodo('ShaderNodeCombineXYZ', {0: x, 1: y, 2: z}).outputs[0])

    def vm(s, op, *v, sal=0):
        n = s.N.nodes.new('ShaderNodeVectorMath')
        n.operation = op
        for i, x in enumerate(v):
            s.con(x, n.inputs['Scale'] if op == 'SCALE' and i == 1 else n.inputs[i])
        return E(s, n.outputs['Value' if sal else 0])

    def ruido(s, p, esc=5, det=4, rug=0.55, dist=0, color=False, w=None):
        n = s.nodo('ShaderNodeTexNoise')
        if w is not None:
            n.noise_dimensions = '4D'
            s.con(w, n.inputs['W'])
        s.con(p, n.inputs['Vector'])
        s.con(esc, n.inputs['Scale'])
        s.con(det, n.inputs['Detail'])
        s.con(rug, n.inputs['Roughness'])
        s.con(dist, n.inputs['Distortion'])
        return E(s, n.outputs['Color' if color else 0])

    def voro(s, p, esc=5, modo='F1', sal='Distance', azar=1, dim='3D'):
        n = s.nodo('ShaderNodeTexVoronoi')
        n.voronoi_dimensions = dim
        n.feature = modo
        s.con(p, n.inputs['Vector'])
        s.con(esc, n.inputs['Scale'])
        s.con(azar, n.inputs['Randomness'])
        return E(s, n.outputs[sal])

    def rango(s, x, a, b, c=0, d=1, t='SMOOTHSTEP'):
        n = s.nodo('ShaderNodeMapRange')
        n.interpolation_type = t
        for i, v in enumerate((x, a, b, c, d)):
            s.con(v, n.inputs[i])
        return E(s, n.outputs[0])

    def rampa(s, x, pts, modo='LINEAR'):
        n = s.nodo('ShaderNodeValToRGB', {0: x})
        e = n.color_ramp.elements
        n.color_ramp.interpolation = modo
        e[0].position = pts[0][0]
        e[0].color = (*pts[0][1], 1)
        e[1].position = pts[-1][0]
        e[1].color = (*pts[-1][1], 1)
        for p, c in pts[1:-1]:
            x = e.new(p)
            x.color = (*c, 1)
        return E(s, n.outputs[0])

    def mix(s, f, a, b, modo='MIX'):
        n = s.N.nodes.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        n.blend_type = modo
        s.con(f, n.inputs[0])
        s.con(a, n.inputs[6])
        s.con(b, n.inputs[7])
        return E(s, n.outputs[2])

    def img(s, im, v=None, ext='CLIP', inter='Cubic'):
        n = s.nodo('ShaderNodeTexImage')
        n.image = im
        n.extension = ext
        n.interpolation = inter
        if v is not None:
            s.con(v, n.inputs[0])
        return E(s, n.outputs[0])

    def atrib(s, nom, tipo='GEOMETRY', sal='Fac'):
        n = s.nodo('ShaderNodeAttribute')
        n.attribute_name = nom
        n.attribute_type = tipo
        return E(s, n.outputs[sal])

    def valor(s, v=0):
        n = s.nodo('ShaderNodeValue')
        n.outputs[0].default_value = v
        e = E(s, n.outputs[0])
        e.n = n
        return e

    def bump(s, h, dist=0.001, fuerza=1, base=None):
        n = s.nodo('ShaderNodeBump', {'Height': h, 'Distance': dist, 'Strength': fuerza})
        if base:
            s.con(base, n.inputs['Normal'])
        return E(s, n.outputs[0])

    def pon(s, **k):
        for a, v in k.items():
            s.con(v, s.b.inputs[a.replace('_', ' ')])
        return s

    def sale(s, sh, donde='Surface'):
        s.N.links.new(sh.o if isinstance(sh, E) else sh.outputs[0], s.out.inputs[donde])

    def desplaza(s, h, esc, medio=0, modo='DISPLACEMENT'):
        d = s.nodo('ShaderNodeDisplacement', {'Height': h, 'Scale': esc, 'Midlevel': medio})
        s.N.links.new(d.outputs[0], s.out.inputs['Displacement'])
        s.M.displacement_method = modo

def material(n='m', **k):
    M = bpy.data.materials.new(n)
    a = Arbol(M)
    a.pon(**k)
    return (M, a)

def imagen(nombre, A, color=False, flotante=False):
    h, w = A.shape[:2]
    im = bpy.data.images.new(nombre, w, h, alpha=False, float_buffer=flotante or not color)
    im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    B = np.ones((h, w, 4), np.float32)
    B[..., :3] = A if A.ndim == 3 else A[..., None]
    im.pixels.foreach_set(B.ravel())
    im.pack() if not flotante and color else im.update()
    return im

def cada_cuadro(fn):

    def h(s, *a):
        fn(s.frame_current)
    bpy.app.handlers.frame_change_pre.append(h)
    fn(1)

def instancias(nombre, bases, P, tipo, esc, rot, azar=None):
    sc = bpy.context.scene
    c = bpy.data.collections.new(nombre)
    for i, o in enumerate(bases):
        for q in list(o.users_collection):
            q.objects.unlink(o)
        o.name = f'{nombre}_{i:03d}'
        c.objects.link(o)
        o.location = (0, 0, 0)
        o.rotation_euler = (0, 0, 0)
        o.scale = (1, 1, 1)
    n = len(P)
    me = bpy.data.meshes.new(nombre)
    me.vertices.add(n)
    me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())

    def at(k, t, d, campo):
        a = me.attributes.new(k, t, 'POINT')
        a.data.foreach_set(campo, np.asarray(d).ravel())
    at('rot', 'FLOAT_VECTOR', np.asarray(rot, np.float32), 'vector')
    at('esc', 'FLOAT', np.asarray(esc, np.float32), 'value')
    at('tipo', 'INT', np.asarray(tipo, np.int32), 'value')
    at('azar', 'FLOAT', np.asarray(azar if azar is not None else np.random.default_rng(1).random(n), np.float32), 'value')
    o = bpy.data.objects.new(nombre, me)
    sc.collection.objects.link(o)
    g = bpy.data.node_groups.new(nombre, 'GeometryNodeTree')
    g.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = g.nodes
    L = g.links.new
    gi = N.new('NodeGroupInput')
    go = N.new('NodeGroupOutput')
    ci = N.new('GeometryNodeCollectionInfo')
    ci.inputs[0].default_value = c
    ci.inputs[1].default_value = True
    ci.inputs[2].default_value = True
    ip = N.new('GeometryNodeInstanceOnPoints')
    mp = N.new('GeometryNodeMeshToPoints')
    L(gi.outputs[0], mp.inputs[0])
    L(mp.outputs[0], ip.inputs['Points'])
    L(ci.outputs[0], ip.inputs['Instance'])
    ip.inputs['Pick Instance'].default_value = True

    def na(k, t):
        a = N.new('GeometryNodeInputNamedAttribute')
        a.data_type = t
        a.inputs[0].default_value = k
        return next((x for x in a.outputs if x.enabled))
    L(na('tipo', 'INT'), ip.inputs['Instance Index'])
    er = N.new('FunctionNodeEulerToRotation')
    L(na('rot', 'FLOAT_VECTOR'), er.inputs[0])
    L(er.outputs[0], ip.inputs['Rotation'])
    L(na('esc', 'FLOAT'), ip.inputs['Scale'])
    L(ip.outputs[0], go.inputs[0])
    md = o.modifiers.new('GN', 'NODES')
    md.node_group = g

    def pon(P=None, rot=None, esc=None):
        if P is not None:
            me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel())
        if rot is not None:
            me.attributes['rot'].data.foreach_set('vector', np.asarray(rot, np.float32).ravel())
        if esc is not None:
            me.attributes['esc'].data.foreach_set('value', np.asarray(esc, np.float32).ravel())
        me.update()
        o.update_tag()
    return (o, pon)

def normaliza(o, tam=1.0, caras=None):
    from mathutils import Matrix
    bpy.context.view_layer.update()
    o.data = o.data.copy()
    o.data.transform(o.matrix_world)
    o.parent = None
    o.matrix_world = Matrix.Identity(4)
    v = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3)
    a, b = (v.min(0), v.max(0))
    v = (v - (a + b) / 2) * tam / (b - a).max()
    o.data.vertices.foreach_set('co', v.ravel())
    o.data.update()
    o.modifiers.clear()
    if caras and len(o.data.polygons) > caras:
        d = o.modifiers.new('D', 'DECIMATE')
        d.ratio = caras / len(o.data.polygons)
    return o

def liso(t):
    t = np.clip(t, 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)
