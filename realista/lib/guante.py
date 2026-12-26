from nucleo import *
from espejo import Red
import numpy as np, bmesh, hashlib, inspect
from mathutils import Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
_M = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'telas', 'guante.npz'))
DED = [tuple((float(v) for v in d)) for d in _M['D']]
NOM = ('indice', 'medio', 'anular', 'menique')
ORO = (1, 0.5, 0.16)
PUL = [(0.028, 0.09, -0.003), (0.041, 0.108, -0.005), (0.0565, 0.135, -0.005), (0.0655, 0.157, -0.005)]

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)
CANALES = ('x', 'y', 'z', 'gira', 'vuelca', 'ladea', 'dobla', 'tuerce', 'dedos', 'abre', 'pulgar', 'saluda', 'aplasta', 'vacio', 'hincha', 'indice', 'medio', 'anular', 'menique', 'yema', 'rueda', 'vida', 'brillo', 'cuenco')
ALTO = 0.105

def _pc2(ruta, V):
    import struct
    with open(ruta, 'wb') as f:
        f.write(struct.pack('<12siiffi', b'POINTCACHE2\x00', 1, V.shape[1], 1.0, 1.0, V.shape[0]))
        f.write(V.astype('<f4').tobytes())

def cuero(tinte=(0.0085, 0.0076, 0.0074), rug=0.33, vejez=None, aceite=None):
    M = mat('Cuero', tinte, rug)
    N = M.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    at = R.nodo('ShaderNodeAttribute', attribute_name='reposo')
    oc = R.nodo('ShaderNodeTexCoord')
    le = R.nodo('ShaderNodeVectorMath', operation='LENGTH')
    R.une(at.outputs['Vector'], le.inputs[0])
    mv = R.nodo('ShaderNodeMix', data_type='VECTOR')
    R.une(R.m('LESS_THAN', le.outputs['Value'], 1e-07), mv.inputs[0])
    R.une(at.outputs['Vector'], mv.inputs[4])
    R.une(oc.outputs['Object'], mv.inputs[5])
    V = mv.outputs[1]
    sx = R.nodo('ShaderNodeSeparateXYZ')
    R.une(V, sx.inputs[0])
    y = sx.outputs[1]
    vo = R.nodo('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE')
    vo.inputs['Scale'].default_value = 1150
    de = R.nodo('ShaderNodeVectorMath', operation='ADD')
    nz = R.nodo('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 300
    R.une(V, nz.inputs['Vector'])
    sc = R.nodo('ShaderNodeVectorMath', operation='SCALE')
    sc.inputs['Scale'].default_value = 0.0012
    R.une(nz.outputs['Color'], sc.inputs[0])
    R.une(V, de.inputs[0])
    R.une(sc.outputs[0], de.inputs[1])
    R.une(de.outputs[0], vo.inputs['Vector'])
    gra = R.rango(vo.outputs['Distance'], 0, 0.1)
    fino = R.ruido(V, 260, 5)
    v2 = R.nodo('ShaderNodeTexVoronoi', feature='SMOOTH_F1')
    v2.inputs['Scale'].default_value = 620
    v2.inputs['Smoothness'].default_value = 0.35
    R.une(de.outputs[0], v2.inputs['Vector'])
    gui = R.m('SUBTRACT', 1, R.rango(v2.outputs['Distance'], 0.05, 0.75))
    ea = R.nodo('ShaderNodeVectorMath', operation='MULTIPLY')
    ea.inputs[1].default_value = (1, 2.4, 1)
    R.une(de.outputs[0], ea.inputs[0])
    pli = R.m('MULTIPLY', R.rango(R.m('ABSOLUTE', R.m('SUBTRACT', R.ruido(ea.outputs[0], 105, 4), 0.5)), 0, 0.045), R.rango(R.ruido(V, 30, 2), 0.38, 0.62, 0.25, 1))
    h = R.m('ADD', R.m('ADD', R.m('MULTIPLY', gra, 0.55), R.m('MULTIPLY', fino, 0.5)), R.m('ADD', R.m('MULTIPLY', gui, 0.8), R.m('MULTIPLY', pli, 0.9)))
    gr = None
    if vejez is not None:
        ve = vejez(R)
        fr = R.rango(ve, 0, 1, -0.03, 0.3, False)
        pasa = R.rango(R.m('SUBTRACT', fr, R.m('ADD', y, R.m('MULTIPLY', R.m('SUBTRACT', R.ruido(V, 28, 2), 0.5), 0.05))), 0, 0.018)
        gs = []
        for es, an in ((150, 0.03), (420, 0.05)):
            q = R.nodo('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE')
            q.inputs['Scale'].default_value = es
            R.une(de.outputs[0], q.inputs['Vector'])
            gs.append(R.rango(q.outputs['Distance'], 0, an, 1, 0))
        gr = R.m('MULTIPLY', R.m('MULTIPLY', R.m('MAXIMUM', gs[0], R.m('MULTIPLY', gs[1], 0.5)), R.rango(R.ruido(V, 38, 3), 0.46, 0.64, 0.0, 1)), pasa)
        h = R.m('SUBTRACT', h, R.m('MULTIPLY', gr, 3))
        es_ = R.nodo('ShaderNodeVectorMath', operation='MULTIPLY')
        es_.inputs[1].default_value = (1, 2.6, 1)
        R.une(de.outputs[0], es_.inputs[0])
        ar = R.m('ABSOLUTE', R.m('SUBTRACT', R.ruido(es_.outputs[0], 62, 5), 0.5))
        h = R.m('ADD', h, R.m('MULTIPLY', R.m('MULTIPLY', R.rango(ar, 0, 0.07), 3.2), pasa))
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0004
    bu.inputs['Strength'].default_value = 0.46
    R.une(h, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    ge = R.nodo('ShaderNodeNewGeometry')
    gas = R.rango(ge.outputs['Pointiness'], 0.52, 0.62)
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(R.m('MULTIPLY', gas, R.rango(R.ruido(V, 40, 4), 0.35, 0.7, 0.15, 0.9)), mx.inputs[0])
    mx.inputs[6].default_value = (*tinte, 1)
    mx.inputs[7].default_value = (tinte[0] * 4.2, tinte[1] * 3.6, tinte[2] * 3.2, 1)
    base = mx.outputs[2]
    if gr is not None:
        q = R.nodo('ShaderNodeMix', data_type='RGBA')
        R.une(pasa, q.inputs[0])
        R.une(base, q.inputs[6])
        q.inputs[7].default_value = (0.0175, 0.015, 0.0132, 1)
        q2 = R.nodo('ShaderNodeMix', data_type='RGBA')
        R.une(R.m('MULTIPLY', gr, 0.9), q2.inputs[0])
        R.une(q.outputs[2], q2.inputs[6])
        q2.inputs[7].default_value = (0.125, 0.1, 0.078, 1)
        base = q2.outputs[2]
    R.une(base, b.inputs['Base Color'])
    ru = R.m('ADD', R.m('ADD', rug - 0.04, R.m('MULTIPLY', R.ruido(V, 55, 4), 0.22)), R.m('MULTIPLY', R.m('SUBTRACT', 1, gui), 0.12))
    if vejez is not None:
        ru = R.m('ADD', ru, R.m('MULTIPLY', pasa, 0.13))
    if aceite is not None:
        ru = R.m('SUBTRACT', ru, R.m('MULTIPLY', aceite(R), 0.16), sat=True)
    R.une(ru, b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = 0.3
    b.inputs['Sheen Weight'].default_value = 0.02
    return M

def retorcido(M, paso=0.00105, objeto=False):
    N = M.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    at = R.nodo('ShaderNodeTexCoord') if objeto else R.nodo('ShaderNodeAttribute', attribute_name='reposo')
    x = R.nodo('ShaderNodeSeparateXYZ')
    R.une(at.outputs['Object' if objeto else 'Vector'], x.inputs[0])
    t = R.m('ADD', R.m('ADD', x.outputs[0], R.m('MULTIPLY', x.outputs[1], 1.0)), R.m('MULTIPLY', x.outputs[2], 0.8))
    w = R.m('ADD', 0.5, R.m('MULTIPLY', R.m('SINE', R.m('MULTIPLY', t, math.tau / paso)), 0.5))
    w = R.m('POWER', w, 0.7)
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = paso / 3
    bu.inputs['Strength'].default_value = 0.9
    R.une(w, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    i = b.inputs['Emission Strength']
    if i.links:
        o = i.links[0].from_socket
        R.une(R.m('MULTIPLY', o, R.m('ADD', 0.22, R.m('MULTIPLY', w, 0.95))), i)
    b.inputs['Metallic'].default_value = 0.55
    b.inputs['Roughness'].default_value = 0.34
    return M

def forrar(M, vb, color=(0.04, 0.0055, 0.0025), luz_=(1, 0.27, 0.03), limite=0.052):
    N = M.node_tree
    R = Red(N)
    fu = N.nodes['Principled BSDF']
    sal = N.nodes['Material Output']
    b = N.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = 0.38
    b.inputs['Sheen Weight'].default_value = 0.25
    at = R.nodo('ShaderNodeAttribute', attribute_name='reposo')
    sx = R.nodo('ShaderNodeSeparateXYZ')
    R.une(at.outputs['Vector'], sx.inputs[0])
    es = R.nodo('ShaderNodeVectorMath', operation='MULTIPLY')
    es.inputs[1].default_value = (1, 0.1, 1)
    R.une(at.outputs['Vector'], es.inputs[0])
    pl = R.rango(R.ruido(es.outputs[0], 150, 3), 0.36, 0.64)
    ho = R.rango(sx.outputs[1], -0.036, 0.056)
    ho3 = R.m('POWER', ho, 2.4)
    mc = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(pl, mc.inputs[0])
    mc.inputs[6].default_value = (*[c * 0.35 for c in color], 1)
    mc.inputs[7].default_value = (*color, 1)
    R.une(mc.outputs[2], b.inputs['Base Color'])
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0012
    bu.inputs['Strength'].default_value = 0.7
    R.une(pl, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Emission Color'].default_value = (*luz_, 1)
    R.une(R.m('MULTIPLY', R.m('MULTIPLY', R.m('ADD', R.m('MULTIPLY', ho3, 1.5), 0.006), R.m('ADD', R.m('MULTIPLY', pl, 0.6), 0.55)), vb(R)), b.inputs['Emission Strength'])
    ge = R.nodo('ShaderNodeNewGeometry')
    mx = N.nodes.new('ShaderNodeMixShader')
    R.une(R.m('MULTIPLY', ge.outputs['Backfacing'], R.m('LESS_THAN', sx.outputs[1], limite)), mx.inputs[0])
    R.une(fu.outputs[0], mx.inputs[1])
    R.une(b.outputs[0], mx.inputs[2])
    R.une(mx.outputs[0], sal.inputs['Surface'])
    return M

class Guante:
    piso = os.environ.get('SIN_PISO') != '1'
    'Canales en grados salvo x,y,z (m) y vacio, hincha, vida, brillo, cuenco (0..1). gira 0: la palma mira a +y; 180: mira a la camara de -y.\n    vuelca +: cae hacia atras. dobla +: se inclina hacia la palma. dedos +: se cierran. abre +: separa. vacio 1: el cuero queda suelto y cae de verdad.'

    def __init__(g, s, n, nombre='Guante', loc=(0, 0, 0), esc=1.0, tinte=(0.0085, 0.0076, 0.0074), rug=0.33, luz_e=0.2, cortes=(), vejez=None, aceite=None, semilla=1, color_luz=(1, 0.52, 0.18), mesa=None, firme=1.0, flexion=0.35, sobra=0.045, interior=0.6, memoria=0.2, aire=7, forro=None, puntadas=1.35):
        g.s, g.n, g.nombre, g.semilla, g.esc = (s, n, nombre, semilla, esc)
        g.tinte, g.rug = (tinte, rug)
        g._vj = vejez
        g.vo = []
        g.K = {c: [(1, 0.0, 's')] for c in CANALES}
        g.K['x'][0] = (1, loc[0], 's')
        g.K['y'][0] = (1, loc[1], 's')
        g.K['z'][0] = (1, loc[2], 's')
        g.K['dedos'][0] = (1, 14.0, 's')
        g.K['vida'][0] = (1, 1.0, 's')
        g.K['brillo'][0] = (1, 1.0, 's')
        g.K['cuenco'][0] = (1, 0.5, 's')
        g.cortes = set(cortes)
        g.par = []
        g.fis = dict(firme=firme, flexion=flexion, sobra=sobra, mesa=mesa, interior=interior, memoria=memoria, aire=aire)
        g.S = _M['S'].astype('f8')
        g.C = [tuple((int(i) for i in c if i >= 0)) for c in _M['C']]
        g.vb = []
        g.pegados = []
        g._ini = {c: g.K[c][0] for c in CANALES}
        v = lambda cl: None if cl is None else lambda R: R.valor(cl) if isinstance(cl, list) else R.valor(None, cl)

        def vbr(R):
            q = R.nodo('ShaderNodeValue')
            q.outputs[0].default_value = 1
            g.vb.append(q)
            return q.outputs[0]
        g.vbr = vbr
        me = bpy.data.meshes.new(nombre)
        me.from_pydata(g.S.tolist(), [], g.C)
        me.update()
        g._reposo(me, g.S)
        me.shade_smooth()
        me.materials.append(forrar(cuero(tinte, rug, v(vejez), v(aceite)), vbr, *(forro or ())))
        o = bpy.data.objects.new(nombre, me)
        s.collection.objects.link(o)
        g.o = o
        g.raiz = bpy.data.objects.new(nombre + '_raiz', None)
        g.tum = bpy.data.objects.new(nombre + '_tum', None)
        g.mundo = bpy.data.objects.new(nombre + '_mundo', None)
        for q in (g.raiz, g.tum, g.mundo):
            s.collection.objects.link(q)
        g.tum.parent = g.raiz
        g.raiz.parent = g.mundo
        g.raiz.scale = (esc,) * 3
        g._huesos()
        g._pesos()
        g.luces = []
        for hu, loc_, k, tam in (('base', (0, -0.012, 0), 1.0, 0.013), ('palma', (0, -0.05, 0), 0.3, 0.008)):
            L = luz('POINT', (0, 0, 0), luz_e * k, tam=tam, color=color_luz)
            L.visible_camera = False
            L.visible_glossy = False
            L['k'] = k
            L['h'] = hu
            L['p'] = (0, 0.066, 0) if hu == 'base' else (0, 0.075, 0)
            g.luces.append(L)
        g.luz_e = luz_e
        g.brillo_hilo = puntadas
        g.estrella = []
        for off, en, tam, col in (((-0.5, -0.1, 0.26), 0.3, 0.085, (1, 0.93, 0.84)), ((0.44, 0.16, 0.28), 0.3, 0.085, (0.6, 0.75, 1)), ((0.16, -0.44, -0.02), 0.16, 0.24, (1, 0.74, 0.48))):
            L = luz('AREA', (0, 0, 0), en, (0, 0, 0), tam, col)
            L.visible_camera = False
            L['off'] = off
            L.visible_glossy = off[1] > -0.3
            L.data.spread = math.radians(70)
            g.estrella.append(L)
        if puntadas:
            g._puntadas()
            g._bordado()

    def _reposo(g, me, P):
        at = me.attributes.new('reposo', 'FLOAT_VECTOR', 'POINT')
        at.data.foreach_set('vector', np.asarray(P, 'f4').ravel())

    def _huesos(g):
        ad = bpy.data.armatures.new(g.nombre + '_h')
        A = bpy.data.objects.new(g.nombre + '_h', ad)
        g.s.collection.objects.link(A)
        g.arm = A
        A.parent = g.tum
        A.rotation_euler = (math.pi / 2, 0, 0)
        A.location = (0, 0, -ALTO)
        vl = bpy.context.view_layer
        vl.update()
        for x in list(vl.objects):
            if x:
                x.select_set(False)
        vl.objects.active = A
        A.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        E = ad.edit_bones
        g.padre = {}

        def h(n, a, b, p=None):
            e = E.new(n)
            e.head = a
            e.tail = b
            e.align_roll(Vector((0, 0, 1)))
            e.parent = E[p] if p else None
            g.padre[n] = p
        h('base', (0, 0, 0), (0, 0.052, 0))
        h('palma', (0, 0.052, 0), (0, 0.1, 0), 'base')
        for nm, (x, y, L, r, ab) in zip(NOM, DED):
            h('m_' + nm, (x * 0.62, 0.074, 0), (x, y, 0), 'palma')
            q = [(x + ab * t * L, y + t * L, 0) for t in (0.0, 0.45, 0.74, 1.0)]
            for i in range(3):
                h(f'{nm}{i}', q[i], q[i + 1], 'm_' + nm if i == 0 else f'{nm}{i - 1}')
        for i in range(3):
            h(f'pulgar{i}', PUL[i], PUL[i + 1], 'palma' if i == 0 else f'pulgar{i - 1}')
        bpy.ops.object.mode_set(mode='OBJECT')
        for b in A.pose.bones:
            b.rotation_mode = 'QUATERNION'
        g.reposo = {b.name: b.matrix_local.copy() for b in ad.bones}

    def _pesos(g):
        S = g.S
        x, y = (S[:, 0], S[:, 1])
        W = {}
        seg = np.array([p[:2] for p in PUL])
        T = np.concatenate([np.linspace(seg[i], seg[i + 1], 12) for i in range(3)])
        dt = np.linalg.norm(S[:, None, :2] - T[None], axis=2).min(1)
        l = [np.linalg.norm(seg[i + 1] - seg[i]) for i in range(3)]
        e_ = (seg[3] - seg[0]) / np.linalg.norm(seg[3] - seg[0])
        sp = (S[:, :2] - seg[0]) @ e_
        pg = ss(-0.004, 0.018, sp) * (1 - ss(0.0125, 0.019, dt)) * (x > 0.018)

        def rep(k):
            c = np.array([np.exp(-((x - (a + ab * (y - b))) / k) ** 2) for a, b, L, r, ab in DED]) + 1e-09
            return c / c.sum(0)
        c1, c2 = (rep(0.0055), rep(0.01))
        R = 1 - pg
        b = ss(0.034, 0.072, y)
        q = ss(0.078, 0.118, y)
        W['base'] = R * (1 - b)
        W['palma'] = R * b * (1 - q)
        for k, (a, b0, L, r, ab) in enumerate(DED):
            f0, f1, f2 = (ss(b0 - 0.01, b0 + 0.012, y), ss(b0 + 0.45 * L - 0.007, b0 + 0.45 * L + 0.007, y), ss(b0 + 0.74 * L - 0.006, b0 + 0.74 * L + 0.006, y))
            w = c1[k] * R
            n = NOM[k]
            W['m_' + n] = c2[k] * R * b * q * (1 - (c1 * np.array([ss(d[1] - 0.01, d[1] + 0.012, y) for d in DED])).sum(0))
            W[n + '0'] = w * f0 * (1 - f1)
            W[n + '1'] = w * f0 * f1 * (1 - f2)
            W[n + '2'] = w * f0 * f1 * f2
        t1, t2 = (ss(l[0] - 0.008, l[0] + 0.008, sp), ss(l[0] + l[1] - 0.007, l[0] + l[1] + 0.007, sp))
        W['pulgar0'] = pg * (1 - t1)
        W['pulgar1'] = pg * t1 * (1 - t2)
        W['pulgar2'] = pg * t1 * t2
        g.W = W
        tip = np.zeros(len(S))
        for k, (a, b0, L, r_, ab) in enumerate(DED):
            tip = np.maximum(tip, ss(b0 + 0.8 * L, b0 + 0.96 * L, y) * c1[k])
        tip = np.maximum(tip, pg * ss(0.052, 0.068, sp))
        g.meta = np.clip(np.interp(y, [-0.045, -0.02, 0.005, 0.03, 0.055, 0.09, 0.14, 0.17], np.array([0.7, 0.8, 1.0, 1.15, 1.35, 1.8, 2.2, 2.5]) * g.fis.get('memoria', 0.17)) + tip * 0.3, 0, 0.95)

    def _da_pesos(g, o, W):
        for nm, w in W.items():
            vg = o.vertex_groups.new(name=nm)
            q = np.round(w, 2)
            for v in np.unique(q[q > 0.004]):
                vg.add(np.where(q == v)[0].tolist(), float(v), 'REPLACE')

    def _prep(g):
        if not hasattr(g, '_bvh'):
            g._tri = [(c[0], c[i], c[i + 1]) for c in g.C for i in range(1, len(c) - 1)]
            g._bvh = BVHTree.FromPolygons([tuple(v) for v in g.S], g._tri)

    def pega(g, vs, fs, m, nombre='Cosido', liso=True):
        g._prep()
        P = np.array(vs)
        I = np.empty((len(P), 3), int)
        B = np.empty((len(P), 3))
        H = np.empty(len(P))
        for i, p in enumerate(P):
            q, nr, k, _ = g._bvh.find_nearest(Vector(p))
            t = g._tri[k]
            a, b, c = (g.S[t[0]], g.S[t[1]], g.S[t[2]])
            v0, v1, v2 = (b - a, c - a, np.array(q) - a)
            d00, d01, d11, d20, d21 = (v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1)
            de = d00 * d11 - d01 * d01 or 1e-12
            v_ = (d11 * d20 - d01 * d21) / de
            w_ = (d00 * d21 - d01 * d20) / de
            I[i] = t
            B[i] = (1 - v_ - w_, v_, w_)
            H[i] = (Vector(p) - q).dot(nr)
        o = malla(nombre, P.tolist(), fs, m, liso)
        g._reposo(o.data, P)
        g.pegados.append((o, I, B, H))
        return o

    def _viaja(g, V, I, B, H):
        a, b, c = (V[I[:, 0]], V[I[:, 1]], V[I[:, 2]])
        n = np.cross(b - a, c - a)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        return a * B[:, :1] + b * B[:, 1:2] + c * B[:, 2:] + n * (H * g.esc)[:, None]

    def _sobre(g, p, lado):
        g._prep()
        q = g._bvh.ray_cast(Vector((p[0], p[1], 0.2 * lado)), Vector((0, 0, -lado)))
        return (q[0], q[1])

    def cose(g, camino, paso=0.0038, largo=0.0026, r=0.00022, m=None, alto=0.0002):
        vs, fs = ([], [])
        P = [Vector(p) for p, _ in camino]
        N = [Vector(n) for _, n in camino]
        L = [0]
        for a, b in zip(P, P[1:]):
            L.append(L[-1] + (b - a).length)

        def en(s_):
            s_ = max(0, min(L[-1], s_))
            k = min(len(P) - 2, max(0, int(np.searchsorted(L, s_)) - 1))
            t = (s_ - L[k]) / max(1e-09, L[k + 1] - L[k])
            return (P[k].lerp(P[k + 1], t), N[k].lerp(N[k + 1], t).normalized())
        k = max(1, round(L[-1] / paso))
        for i in range(k):
            s0 = (i + 0.5) * L[-1] / k - largo / 2
            n0 = len(vs)
            A, U = (14, (0, 0.03, 0.08, 0.16, 0.26, 0.38, 0.5, 0.62, 0.74, 0.84, 0.92, 0.97, 1)) if largo > 0.005 else (5, (0, 0.12, 0.5, 0.88, 1))
            for u in U:
                p, n = en(s0 + u * largo)
                q, _ = en(s0 + u * largo + 0.0004)
                d = (q - p).normalized() if (q - p).length > 1e-07 else Vector((0, 1, 0))
                l = d.cross(n).normalized()
                rr = r * ((0.35 if u in (0, 1) else 1) if A == 5 else max(0.12, (1 - abs(2 * u - 1) ** 5) ** 0.5))
                al = alto + r * 0.9 * math.sin(math.pi * u)
                vs += [tuple(p + n * (al + rr * math.sin(w)) + l * rr * 1.15 * math.cos(w)) for w in [j * math.tau / A for j in range(A)]]
            fs += [(n0 + a * A + j, n0 + a * A + (j + 1) % A, n0 + (a + 1) * A + (j + 1) % A, n0 + (a + 1) * A + j) for a in range(len(U) - 1) for j in range(A)]
        return (vs, fs)

    def _bordado(g, brillo=1.0):
        T = []
        tallo = lambda t: (0.005 * math.sin(t * 7.4 + 0.2) * (1 - 0.5 * t), mezcla(-0.026, 0.078, t))
        T.append(([tallo(t) for t in np.linspace(0, 1, 80)], 0.0, 0.7, 0.0005))

        def voluta(t0, lado, largo, cierre, g_=0.00036):
            x, y = tallo(t0)
            x1, y1 = tallo(t0 + 0.01)
            a = math.atan2(y1 - y, x1 - x)
            P = [(x, y)]
            N = 90
            for i in range(N):
                u = i / (N - 1)
                a += -lado * (0.055 * math.exp(-u * 7) + cierre * u ** 1.5 * 15.5 / N)
                d = largo / N * (1 - 0.35 * u)
                P.append((P[-1][0] + d * math.cos(a), P[-1][1] + d * math.sin(a)))
            T.append((P, t0 * 0.7, t0 * 0.7 + 0.25, g_))
            return P

        def hoja(p, a, h, a0):
            c, q = (math.cos(a), math.sin(a))
            H = []
            for i in range(31):
                w = i / 30 * math.tau
                u = (1 - math.cos(w)) / 2
                v = 0.27 * math.sin(w) * math.sin(math.pi * min(1, 0.12 + u * 0.88)) ** 0.7
                H.append((p[0] + h * (u * c - v * q), p[1] + h * (u * q + v * c)))
            T.append((H, a0, a0 + 0.08, 0.0003))
            T.append(([(p[0] + h * 0.8 * t * c, p[1] + h * 0.8 * t * q) for t in np.linspace(0, 1, 9)], a0, a0 + 0.06, 0.00022))
        for t0, l, L, c in ((0.06, 1, 0.052, 1.0), (0.2, -1, 0.05, 1.0), (0.36, 1, 0.046, 1.0), (0.52, -1, 0.046, 1.0), (0.68, 1, 0.04, 1.0), (0.8, -1, 0.036, 1.0)):
            P = voluta(t0, l, L, c)
            k = 26
            b_ = math.atan2(P[k + 1][1] - P[k][1], P[k + 1][0] - P[k][0])
            hoja(P[k], b_ + l * 0.75, 0.0085, t0 * 0.7 + 0.08)
        for t0, l in ((0.13, 1), (0.28, -1), (0.44, 1), (0.6, -1), (0.75, 1)):
            p_ = tallo(t0)
            q_ = tallo(t0 + 0.01)
            hoja(p_, math.atan2(q_[1] - p_[1], q_[0] - p_[0]) + l * 0.62, 0.0095, t0 * 0.7)
        p_ = tallo(1)
        [hoja(p_, math.pi / 2 + d, h, 0.7) for d, h in ((0, 0.011), (0.62, 0.0085), (-0.62, 0.0085))]
        vs, fs, ar = ([], [], [])
        for P, a0, a1, gr_ in T:
            c = [g._sobre(p, 1) for p in P]
            c = [q for q in c if q[0]]
            v, f = g.cose(c, paso=0.0021, largo=0.00235, r=gr_, alto=8e-05)
            fs += [tuple((i + len(vs) for i in q)) for q in f]
            vs += v
            ar += [mezcla(a0, a1, i // 25 / max(1, len(v) // 25 - 1)) for i in range(len(v))]
        m = mat('Bordado', (0.78, 0.46, 0.15), 0.32, 0.35, emision=(1, 0.4, 0.09), fuerza=1)
        R = Red(m.node_tree)
        at = R.nodo('ShaderNodeAttribute', attribute_name='arco')
        on = R.nodo('ShaderNodeValue')
        g.vo.append(on)
        d = R.m('SUBTRACT', at.outputs['Fac'], on.outputs[0])
        pul = R.m('EXPONENT', R.m('MULTIPLY', R.m('MULTIPLY', d, d), -70))
        R.une(R.m('MULTIPLY', g.vbr(R), R.m('MULTIPLY', R.m('ADD', 0.42, R.m('MULTIPLY', pul, 5.0)), brillo)), m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'])
        retorcido(m)
        o = g.pega(vs, fs, m, 'Bordado')
        q = o.data.attributes.new('arco', 'FLOAT', 'POINT')
        q.data.foreach_set('value', np.array(ar, 'f4'))

    def _puntadas(g):
        cam = []
        for x0, x1, y0, y1 in ((0.0165, 0.0205, 0.088, 0.138), (0.0005, 0.0, 0.084, 0.143), (-0.015, -0.02, 0.088, 0.134)):
            cam.append([g._sobre((mezcla(x0, x1, t), mezcla(y0, y1, t)), 1) for t in np.linspace(0, 1, 24)])
        yb = float(g.S[:, 1].min())
        bm = bmesh.new()
        vs = [bm.verts.new(v) for v in g.S]
        [bm.faces.new([vs[i] for i in c]) for c in g.C]
        bm.normal_update()
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, -0.0015), plane_no=(0, 0, 1))
        ed = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        ady = {}
        for e in ed:
            for a, b in (e.verts, reversed(e.verts)):
                ady.setdefault(a, []).append(b)
        vis = set()
        for ini in sorted(ady, key=lambda v: len(ady[v])):
            if ini in vis:
                continue
            c = [ini]
            vis.add(ini)
            while True:
                q = [v for v in ady[c[-1]] if v not in vis]
                if not q:
                    break
                c.append(q[0])
                vis.add(q[0])
            if len(c) > 20:
                cam.append([(v.co.copy(), v.normal.copy()) for v in c if v.co.y > yb + 0.01])
        bor = [v for v in bm.verts if v.is_boundary]
        cen = Vector((0, yb, 0))
        bm.free()
        e_ = {}
        for c in g.C:
            for a, b in zip(c, c[1:] + c[:1]):
                k = (min(a, b), max(a, b))
                e_[k] = e_.get(k, 0) + 1
        ad = {}
        for (a, b), n_ in e_.items():
            if n_ == 1:
                ad.setdefault(a, []).append(b)
                ad.setdefault(b, []).append(a)
        lz = [next(iter(ad))]
        lz.append(ad[lz[0]][0])
        while True:
            q = [v for v in ad[lz[-1]] if v != lz[-2]][0]
            if q == lz[0]:
                break
            lz.append(q)
        B = g.S[lz]
        B = sum((np.roll(B, k, 0) for k in range(-3, 4))) / 7
        q = []
        for p in np.r_[B, B[:1]]:
            h, nr, _, _ = g._bvh.find_nearest(Vector((p[0] * 0.985, p[1] + 0.0048, p[2] * 0.985)))
            q.append((h, nr))
        cam.append(q)
        V_ = []
        F_ = []
        A = 7
        T = np.roll(B, -1, 0) - np.roll(B, 1, 0)
        for i, (p, t) in enumerate(zip(B, T)):
            t = Vector(t).normalized()
            u = Vector((0, 1, 0))
            u = (u - t * u.dot(t)).normalized()
            w = t.cross(u)
            V_ += [tuple(Vector(p) + (u * math.cos(k) + w * math.sin(k)) * 0.00105) for k in [z * math.tau / A for z in range(A)]]
        F_ = [(i * A + k, i * A + (k + 1) % A, (i + 1) % len(B) * A + (k + 1) % A, (i + 1) % len(B) * A + k) for i in range(len(B)) for k in range(A)]
        g.pega(V_, F_, cuero(g.tinte, g.rug), 'Dobladillo')
        for nom, cs, fz in (('Puntadas', cam[:3] + cam[-1:], 1.7), ('Canto', cam[3:-1], 0.42)):
            m = mat('HiloLuz', (0.8, 0.5, 0.2), 0.4, emision=(1, 0.42, 0.1), fuerza=1)
            R = Red(m.node_tree)
            R.une(R.m('MULTIPLY', g.vbr(R), fz * g.brillo_hilo), m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'])
            retorcido(m)
            vs, fs = ([], [])
            for c in cs:
                a, b = g.cose([q for q in c if q[0]], m=m)
                fs += [tuple((i + len(vs) for i in f)) for f in b]
                vs += a
            g.pega(vs, fs, m, nom)

    def parche(g, c=(0.001, 0.104), w=0.021, h=0.018, giro=0.3, lado=-1, color=(0.16, 0.045, 0.02), brillo=0.9):
        N = 14
        ca, sa = (math.cos(giro), math.sin(giro))
        vs = []

        def pt(u, v, al):
            q, nr = g._sobre((c[0] + u * w * ca - v * h * sa, c[1] + u * w * sa + v * h * ca), lado)
            return (q + nr * al, nr)
        for j in range(N + 1):
            for i in range(N + 1):
                u, v = (i / N - 0.5, j / N - 0.5)
                e = max(abs(u), abs(v))
                k = 1 - 0.1 * max(0, abs(u) + abs(v) - 0.8)
                vs.append(tuple(pt(u * k, v * k, 0.0011 if e < 0.46 else 0.0001)[0]))
        fs = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)]
        if lado < 0:
            fs = [tuple(reversed(f)) for f in fs]
        g.pega(vs, fs, cuero(color, 0.55), 'Parche')
        m = mat('HiloParche', (0.85, 0.58, 0.25), 0.45, emision=(1, 0.55, 0.2), fuerza=brillo)
        vs, fs = ([], [])
        for (a, b), (x, y) in zip((((-0.5, -0.42), (0.5, -0.42)), ((0.42, -0.5), (0.42, 0.5)), ((0.5, 0.42), (-0.5, 0.42)), ((-0.42, 0.5), (-0.42, -0.5))), ((0, 1), (1, 0), (0, 1), (1, 0))):
            for k in range(7):
                t = (k + 0.5) / 7 + 0.02 * math.sin(k * 5 + a[0] * 9 if 0 else k * 5)
                u, v = mezcla(a, b, t)
                L = [pt(u + x * d * (1 if u >= 0 or not x else 1), v + y * d, 0.0013) for d in (-0.075, -0.03, 0.02, 0.085)]
                q, f_ = g.cose([(p_, n_) for p_, n_ in L], paso=0.0034, largo=0.0033, r=0.0003)
                fs += [tuple((i + len(vs) for i in z)) for z in f_]
                vs += q
        g.pega(vs, fs, m, 'PuntadasParche')

    def clave(g, c, f, v, m='s'):
        g.K[c].append((f, float(v), m))
        return g

    def claves(g, **kw):
        for c, l in kw.items():
            for q in l:
                g.clave(c, *q)
        return g

    def valor(g, c, f):
        K = g.K[c]
        a = K[0]
        for b in K[1:]:
            if f < b[0]:
                t = (f - a[0]) / max(1e-06, b[0] - a[0])
                m = b[2]
                if m == 'h':
                    return a[1]
                if m == 'b':
                    u = t - 1
                    e = 1 + 2.7 * u ** 3 + 1.7 * u * u
                elif m == 'e':
                    e = t * t
                elif m == 'f':
                    e = 1 - (1 - t) ** 2.4
                elif m == 'l':
                    e = t
                else:
                    e = suave(t)
                return a[1] + (b[1] - a[1]) * e
            a = b
        return a[1]

    def estado(g, f):
        return {c: g.valor(c, f) for c in CANALES}

    def _vela(g, k=0.09, color=(1, 0.84, 0.68)):
        L = getattr(getattr(g, 'e', None), 'vela_luz', None)
        if L is None:
            return
        c = L.light_linking.receiver_collection
        if c is None:
            c = L.light_linking.receiver_collection = bpy.data.collections.new('VelaTodoMenosGuante')
            d = bpy.data.collections.new('VelaGuante')
            L2 = L.copy()
            L2.data = L.data.copy()
            g.s.collection.objects.link(L2)
            L2.light_linking.receiver_collection = d
            L2.data.color = color
            L2.data.use_nodes = True
            next((n for n in L2.data.node_tree.nodes if n.type == 'EMISSION')).inputs['Strength'].default_value = k
            g.e._vela_g = d
        for o in [g.o] + [q[0] for q in g.pegados]:
            c.objects.link(o)
            g.e._vela_g.objects.link(o)
        for q in c.collection_objects:
            q.light_linking.link_state = 'EXCLUDE'

    def _boca_z(g):
        y = float(g.S[:, 1].min())
        b = g.S[g.S[:, 1] < y + 0.004]
        H = np.c_[b, np.ones(len(b))]
        Z = np.empty(g.n)
        C = np.empty((g.n, 3))
        for f in range(1, g.n + 1):
            P = (H @ np.array(g.mat[f]['base']).T)[:, :3]
            Z[f - 1] = P[:, 2].min()
            C[f - 1] = P.mean(0)
        return (Z, C)

    def _flota(g, alto=0.007, ventana=9):
        Z, C = g._boca_z()
        va = np.array([h['vacio'] for h in g.hist])
        mesa = (np.abs(C[:, 0]) < 1.1) & (np.abs(C[:, 1]) < 0.62) & (Z > -0.08)
        su = np.zeros(g.n)
        [su.__setitem__(slice(max(0, g.e.f(t) - 1), None), z_) for t, z_ in getattr(g, 'suelo', ())]
        q = np.where(mesa, np.maximum(0, alto + su - Z), 0) * np.clip(1 - va * 3, 0, 1)
        L = np.zeros(g.n)
        co = [1] + sorted((c for c in g.cortes if 1 < c <= g.n)) + [g.n + 1]
        for a, b in zip(co, co[1:]):
            x = np.pad(q[a - 1:b - 1], ventana * 2, mode='edge')
            m = np.array([x[max(0, i - ventana):i + ventana + 1].max() for i in range(len(x))])
            k = np.hanning(2 * ventana + 1)
            L[a - 1:b - 1] = np.convolve(m, k / k.sum(), 'same')[ventana * 2:len(x) - ventana * 2]
        return L

    def hornea(g, vida=1.0, simula=True):
        g._alza = None
        if getattr(g, 'piso', False):
            g._hornea(vida, False)
            g._alza = g._flota()
        return g._hornea(vida, simula)

    def _asienta(g, ventana=3):
        P = dict(x=0.05, y=0.05, z=0.05, gira=45, vuelca=35, rueda=35, dobla=45, dedos=60)
        E = [[g.valor(c, f) / P[c] for c in P] for f in range(1, g.n + 1)]
        D = [0, 0] + [sum((abs(a - b) for a, b in zip(E[f - 1], E[f - 2]))) for f in range(2, g.n + 1)] + [0, 0]
        ya = {}
        T = {1} | set(g.e.tomas)
        g.saltos = {}
        for c in sorted(T):
            for j in range(c + 1, min(g.n, c + ventana) + 1):
                if j in T:
                    break
                if D[j] > (0, 0.8, 2.5, 5.0)[j - c] and D[j] > 2 * max(D[j - 1] * (j - 1 > c), D[j + 1]):
                    ya.update({f: j for f in range(c, j)})
                    g.saltos[c] = j
                    break
        if not ya or not hasattr(g, 'V'):
            return
        for f, j in ya.items():
            g.mat[f] = g.mat[j]
            g.hist[f - 1] = g.hist[j - 1]
        for o in [g.arm, g.raiz, g.tum] + g.luces + g.estrella + [L.data for L in g.luces]:
            ad = o.animation_data
            if not ad or not ad.action:
                continue
            for fc in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
                v = {f: fc.evaluate(j) for f, j in ya.items()}
                for kp in fc.keyframe_points:
                    f = int(round(kp.co.x))
                    if f in v:
                        kp.co.y = v[f]
                fc.update()
        V = g.V.copy()
        for f, j in ya.items():
            V[f - 1] = g.V[j - 1]
        g.V = V
        g.boca = V[:, g.S[:, 1] < -0.024].mean(1)
        for o in [g.o] + [q[0] for q in g.pegados]:
            m = o.modifiers['Cache']
            nv = len(o.data.vertices)
            U = np.fromfile(m.filepath, '<f4', offset=32).reshape(g.n, nv, 3).copy()
            for f, j in ya.items():
                U[f - 1] = U[j - 1]
            r = m.filepath[:-4] + '_ya.pc2'
            _pc2(r, U)
            m.filepath = r
        g.ruta_sim = g.o.modifiers['Cache'].filepath

    def _hornea(g, vida=1.0, simula=True):
        for c in g.K:
            g.K[c].sort(key=lambda q: q[0])
        for c in g.K:
            k = g.K[c]
            ya = [q for q in k if 1 < q[0] <= 10]
            if ya and c not in 'xyz' and (g._ini.get(c) in k):
                g.K[c] = [(1, ya[-1][1], 's')] + [q for q in k if q[0] > 10]
        if hasattr(g, 'e'):
            g.cortes |= g.e.cortes
        gr = math.pi / 180
        pb = g.arm.pose.bones
        NM = 6
        vel = np.zeros(NM)
        pos = np.zeros(NM)
        prev = None
        pv = None
        g.hist = []
        g.mat = {}
        fase = g.semilla * 1.7
        W = np.array([0.42, 0.36, 0.33, 0.38, 0.5, 0.24])
        ori = None
        for f in range(1, g.n + 1):
            e = g.estado(f)
            vi = vida * max(0, e['vida']) * (1 - e['vacio'])
            r = lambda k, v: noise.noise(Vector((f * v, g.semilla * 7.1 + k * 3.3, k))) * vi
            if g._alza is not None:
                e['z'] += float(g._alza[f - 1])
            e['z'] += 0.0075 * math.sin(f * 0.115 + fase) * vi + 0.005 * r(4, 0.035)
            e['x'] += 0.01 * r(5, 0.025)
            e['y'] += 0.008 * r(6, 0.022)
            if prev is not None:
                pass
            e['dobla'] += 4 * r(1, 0.05) + 3 * math.sin(f * 0.115 + fase + 0.9) * vi
            e['ladea'] += 3.4 * r(2, 0.045)
            e['tuerce'] += 5 * r(3, 0.04)
            e['rueda'] += 4 * r(7, 0.032)
            c_, s_ = (math.cos(e['gira'] * gr), math.sin(e['gira'] * gr))
            est = (e['dobla'] - e['vuelca']) * gr * 0.12 + (e['y'] * c_ - e['x'] * s_)
            lat = e['x'] * c_ + e['y'] * s_ + (e['ladea'] + e['rueda']) * gr * 0.1
            q3 = np.array([est, e['z'], lat])
            if f in g.cortes or prev is None:
                prev = q3
                pv = np.zeros(3)
                vel[:] = 0
                pos[:] = 0
            v = q3 - prev
            if abs(g.K['y'][0][1]) > 1.5 or abs(g.K['x'][0][1]) > 1.5:
                if hasattr(g, '_xy') and (not np.allclose(v, 0)):
                    dx, dy = (e['x'] - g._xy[0], e['y'] - g._xy[1])
                    ang = ((e['dobla'] - e['vuelca']) * gr * 0.12, (e['ladea'] + e['rueda']) * gr * 0.1)
                    v = np.array([ang[0] - g._xy[2] + dy * c_ - dx * s_, v[1], ang[1] - g._xy[3] + dx * c_ + dy * s_])
                g._xy = (e['x'], e['y'], (e['dobla'] - e['vuelca']) * gr * 0.12, (e['ladea'] + e['rueda']) * gr * 0.1)
            ac = v - pv
            prev = q3
            pv = v
            F = np.empty(NM)
            F[:5] = -ac[0] * 2300 - ac[1] * 900
            F[5] = -v[2] * 1500
            F *= g.soltura(f) if hasattr(g, 'soltura') else 1.0
            for _ in range(4):
                vel += (-W * W * pos - 2 * 0.3 * W * vel + F * W * 0.55) / 4
                pos += vel / 4
            np.clip(pos, -38, 38, out=pos)
            g.raiz.location = (e['x'], e['y'], e['z'])
            g.raiz.rotation_euler = (0, 0, e['gira'] * gr)
            q = max(-0.4, min(0.5, e['aplasta']))
            g.tum.location = (0, 0, ALTO)
            g.tum.scale = (1 + q * 0.42, 1 + q * 0.42, 1 - q)
            g.tum.rotation_euler = (e['vuelca'] * gr, (e['rueda'] + pos[5]) * gr, 0)
            R = lambda n, x, z=0, y=0: setattr(pb[n], 'rotation_quaternion', Quaternion((0, 0, 1), z * gr) @ Quaternion((1, 0, 0), x * gr) @ Quaternion((0, 1, 0), y * gr))
            R('base', e['dobla'] * 0.3, e['ladea'] * 0.4, 0)
            R('palma', -e['dobla'], -e['ladea'], e['tuerce'])
            cu = e['cuenco']
            for k, nm in enumerate(NOM):
                R('m_' + nm, -(2, 0, 7, 15)[k] * cu - max(0, e['dedos'] + e[nm]) * 0.03 * (k > 1))
            for k, nm in enumerate(NOM):
                on = 4.2 * math.sin(f * 0.095 + fase - k * 0.8) * vi
                c = e['dedos'] + e[nm] + pos[k] * 0.9 + 6 * r(10 + k, 0.06) + on
                s2 = (1.6, 0.4, -0.7, -1.9)[k] * e['abre'] / 1.5 + 2.2 * r(30 + k, 0.045)
                y = e['yema']
                R(nm + '0', -c * 0.74, -s2)
                R(nm + '1', -max(-4, c * 1.0 + y))
                R(nm + '2', -max(-3, c * 0.6 + y * 0.7))
            c = e['pulgar'] + pos[4] * 0.6 + 5 * r(20, 0.055)
            R('pulgar0', -12 * cu - c * 0.48, -e['saluda'] * 0.55 + c * 0.22, -10 * cu - c * 0.22)
            R('pulgar1', -c * 0.2, -e['saluda'] * 0.25 + c * 0.36)
            R('pulgar2', -c * 0.12, c * 0.46)
            for b in pb:
                b.keyframe_insert('rotation_quaternion', frame=f)
            for o, rs in ((g.raiz, ('location', 'rotation_euler')), (g.tum, ('location', 'rotation_euler', 'scale'))):
                for ru in rs:
                    o.keyframe_insert(ru, frame=f)
            br = max(0, e['brillo']) * (1 + 0.13 * math.sin(f * 0.115 + fase) * vi + 0.12 * r(40, 0.14))
            e['br'] = br
            for n_ in g.vb:
                n_.outputs[0].default_value = br
                n_.outputs[0].keyframe_insert('default_value', frame=f)
            for n_ in g.vo:
                n_.outputs[0].default_value = (f + g.semilla * 11) % 58 / 58 * 1.7 - 0.3
                n_.outputs[0].keyframe_insert('default_value', frame=f)
            g._fk(e, f)
            for L in g.luces:
                L.data.energy = g.luz_e * L['k'] * br
                L.data.keyframe_insert('energy', frame=f)
                L.location = g.punto(f, L['h'], L['p'])
                L.keyframe_insert('location', frame=f)
            ce = Vector((e['x'], e['y'], e['z'] + ALTO * 0.9))
            cs = ce if f in g.cortes or f == 1 else cs.lerp(ce, 0.35)
            for L in g.estrella:
                L.location = cs + Vector(L['off'])
                L.rotation_euler = (-Vector(L['off'])).to_track_quat('-Z', 'Y').to_euler()
                L.keyframe_insert('location', frame=f)
            g.hist.append(e)
        for ow in [g.arm, g.raiz, g.tum] + g.luces + g.estrella:
            constante(ow, g.cortes)
        if simula is False and g._alza is None and getattr(g, 'piso', False):
            return g
        if simula:
            g._simula()
        if simula and getattr(g, 'e', None) and g.e.tomas:
            g._asienta()
        g._vela()
        return g

    def _simula(g):
        s = g.s
        cl = hashlib.sha1(repr((g.n, sorted(g.fis.items(), key=str), g.esc, [[round(v, 5) for v in h.values()] for h in g.hist], len(g.S), inspect.getsource(Guante._simula), inspect.getsource(Guante._pesos))).encode()).hexdigest()[:16]
        dr = os.path.join(RAIZ, 'salida', 'sim')
        os.makedirs(dr, exist_ok=True)
        g.s['_k'] = g.s.get('_k', 0) + 1
        pre = f"{os.environ.get('PLANO', 'X')}_{g.s['_k']}"
        import glob as _g
        ya = _g.glob(f'{dr}/{pre}_*.pc2') if os.environ.get('GITHUB_ACTIONS') else []
        cl = sorted(ya, key=len)[0].split('/')[-1][:-4] if ya else f'{pre}_{cl}'
        ruta = f'{dr}/{cl}.pc2'
        g.ruta_sim = ruta
        n = len(g.S)
        solo = int(os.environ.get('GUANTE_K', '0'))
        if solo and solo != g.s['_k'] and (not os.path.exists(ruta)):
            V = np.empty((g.n, n, 3), 'f4')
            N = list(g.W)
            W = np.stack([g.W[k] for k in N], 1)
            W /= W.sum(1, keepdims=True) + 1e-09
            H = np.c_[g.S, np.ones(n)]
            for f in range(1, g.n + 1):
                T_ = (W @ np.array([np.array(g.mat[f][k])[:3].ravel() for k in N])).reshape(-1, 3, 4)
                V[f - 1] = np.einsum('vab,vb->va', T_, H)
            ruta = f'{dr}/provisional_cosido_{solo}_{pre}.pc2'
            _pc2(ruta, V)
            cl = f'provisional_{solo}_{pre}'
        elif not os.path.exists(ruta):
            import time
            t0 = time.time()
            me = bpy.data.meshes.new('Sim')
            me.from_pydata(g.S.tolist(), [], g.C)
            me.update()
            q = bpy.data.objects.new('Sim', me)
            s.collection.objects.link(q)
            g._da_pesos(q, dict(g.W, meta=g.meta, holgura=np.clip(1 - ss(0.125, 0.155, g.S[:, 1]) * 0.72 - sum((g.W[f'pulgar{k}'] for k in range(3))) * 0.5, 0.02, 1)))
            g.mundo.scale = (10,) * 3
            q.parent = g.arm
            gv = tuple(s.gravity)
            s.gravity = (0, 0, -98.1)
            a = q.modifiers.new('A', 'ARMATURE')
            a.object = g.arm
            a.use_deform_preserve_volume = True
            m = q.modifiers.new('Tela', 'CLOTH')
            t = m.settings
            t.quality = 7
            t.mass = 0.3
            t.tension_stiffness = t.shear_stiffness = t.compression_stiffness = 45
            t.bending_model = 'ANGULAR'
            t.bending_stiffness = g.fis['flexion']
            t.tension_damping = t.compression_damping = t.shear_damping = 4
            t.bending_damping = 0.5
            t.air_damping = 1.2
            t.vertex_group_mass = 'meta'
            t.pin_stiffness = g.fis['firme']
            t.vertex_group_shrink = 'holgura'
            t.shrink_min = 0
            t.shrink_max = -g.fis['sobra']
            t.effector_weights.gravity = 0.35
            c = m.collision_settings
            c.use_collision = False
            c.distance_min = 0.012
            if any((h['vacio'] > 0 for h in g.hist)) or g.fis['mesa'] is not None:
                c.use_collision = True
                c.distance_min = 0.012
                c.collision_quality = 3
                mm = plano(30, (0, 0, (g.fis['mesa'] or 0) * 10))
                mm.modifiers.new('C', 'COLLISION')
                [(setattr(mm, 'location', (0, 0, z_)), mm.keyframe_insert('location', frame=f_)) for f_, z_ in g.fis.get('baja', ())]
                mm.collision.thickness_outer = 0.01
                mm.collision.cloth_friction = 20
            else:
                mm = None
            aire0 = g.fis.get('interior', 1.0)
            t.use_pressure = True
            for f, h in enumerate(g.hist, 1):
                t.effector_weights.gravity = 0.35 + 0.75 * min(1, h['vacio'])
                t.effector_weights.keyframe_insert('gravity', frame=f)
                t.pin_stiffness = g.fis['firme'] * (1 - 0.78 * min(1, h['vacio'])) ** 2
                t.keyframe_insert('pin_stiffness', frame=f)
                t.uniform_pressure_force = aire0 * (1 - 2.2 * min(1, h['vacio'])) + h['hincha'] * 6
                t.keyframe_insert('uniform_pressure_force', frame=f)
            bpy.ops.object.effector_add(type='TURBULENCE', location=(0, 0, 0))
            tu = bpy.context.object
            tu.field.strength = g.fis.get('aire', 7)
            tu.field.size = 2.2
            tu.field.flow = 0.0
            tu.field.noise = 0.6
            pre = 24
            s.frame_start = 1 - pre
            m.point_cache.frame_start = 1 - pre
            m.point_cache.frame_end = g.n
            V = np.empty((g.n, n, 3), 'f4')
            for f in range(1 - pre, g.n + 1):
                s.frame_set(f)
                if f % 40 == 0:
                    print('  cuero', f, 'de', g.n, round(time.time() - t0), 's', flush=True)
                if f >= 1:
                    ev = q.evaluated_get(bpy.context.evaluated_depsgraph_get())
                    u = ev.to_mesh()
                    w = np.empty(n * 3, 'f4')
                    u.vertices.foreach_get('co', w)
                    M = np.array(ev.matrix_world)
                    V[f - 1] = (w.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]) / 10
                    ev.to_mesh_clear()
            s.frame_start = 1
            s.gravity = gv
            g.mundo.scale = (1,) * 3
            for z in (q, tu, mm):
                if z:
                    bpy.data.objects.remove(z)
            _pc2(ruta + '.t', V)
            os.replace(ruta + '.t', ruta)
            print(f'cuero simulado: {g.n} cuadros en {time.time() - t0:.0f} s', flush=True)
            if solo:
                os._exit(0)
        else:
            V = np.fromfile(ruta, '<f4', offset=32).reshape(g.n, n, 3)
        for L, (ya, yb) in zip(g.luces, ((-0.03, -0.012), (0.022, 0.04))):
            k = (g.S[:, 1] > ya) & (g.S[:, 1] < yb)
            ce = V[:, k].mean(1)
            for f in range(1, g.n + 1):
                L.location = ce[f - 1].tolist()
                L.keyframe_insert('location', frame=f)
            constante(L, g.cortes)
        g.boca = V[:, g.S[:, 1] < -0.024].mean(1)
        g.V = V
        g._cache(g.o, ruta, n)
        g.o.modifiers.new('sb', 'SUBSURF').render_levels = 1
        g.o.modifiers['sb'].levels = 0
        for i, (o, I, B, H) in enumerate(g.pegados):
            r2 = f'{dr}/{cl}_cosido{i}_{len(H)}.pc2'
            U = np.stack([g._viaja(V[k], I, B, H) for k in range(g.n)])
            _pc2(r2, U)
            g._cache(o, r2, len(H))

    def corta(g, dedo, f0, ancla=lambda f: None, largo=lambda f: 0.07, pega=lambda f: 0.0, empuje=(0.1, -0.25, 0.35)):
        w = g.W[dedo + '0'] + g.W[dedo + '1'] + g.W[dedo + '2']
        esta = w > 0.5
        ma = forrar(cuero(g.tinte, g.rug, (lambda R: R.valor(g._vj)) if g._vj else None), g.vbr, limite=9.0)
        idx = np.where(esta)[0]
        pos = -np.ones(len(g.S), int)
        pos[idx] = range(len(idx))
        caras = [c for c in g.C if all((esta[i] for i in c))]
        resto = [c for c in g.C if not all((esta[i] for i in c))]
        me = bpy.data.meshes.new('SinDedo')
        me.from_pydata(g.S.tolist(), [], resto)
        me.update()
        g._reposo(me, g.S)
        me.shade_smooth()
        me.materials.append(ma)
        o2 = bpy.data.objects.new('SinDedo', me)
        g.s.collection.objects.link(o2)
        g._cache(o2, g.ruta_sim, len(g.S))
        o2.modifiers.new('sb', 'SUBSURF').render_levels = 1
        V0 = g.V[f0 - 1][idx]
        bi = np.where(w[idx] < 0.75)[0]
        B0 = V0[bi].mean(0)
        d = malla('Dedo', (V0 - B0).tolist(), [tuple((int(pos[i]) for i in c)) for c in caras], ma, True)
        g._reposo(d.data, g.S[idx])
        d.modifiers.new('sb', 'SUBSURF').render_levels = 1
        visible(g.o, [(1, f0 - 1)])
        visible(o2, [(f0, g.n)])
        visible(d, [(f0, g.n)])
        tri = np.array(g._tri)
        for o, I, Bc, H in g.pegados:
            k = np.where(esta[I].all(1))[0]
            if len(k) == 0:
                continue
            nv = len(I)
            ruta = o.modifiers['Cache'].filepath
            U = np.fromfile(ruta, '<f4', offset=32).reshape(g.n, nv, 3)
            U[f0 - 1:, k] = np.array([0, 0, -50.0])
            _pc2(ruta, U)
        ejes = V0[np.argmax(g.S[idx, 1])] - B0
        ejes /= np.linalg.norm(ejes)
        so = lambda f: Vector(g.V[max(1, min(g.n, f)) - 1][idx[bi]].mean(0))
        M0 = g.mat[f0]['m_' + dedo].inverted()
        p = np.array(so(f0))
        v = np.array(empuje)
        dirv = Vector(ejes)
        G = []
        d.rotation_mode = 'QUATERNION'
        sub = 8
        for f in range(1, g.n + 1):
            if f < f0:
                G.append(so(f))
                continue
            A = np.array(so(f))
            L = max(0.001, largo(f))
            u = pega(f)
            for _ in range(sub):
                v[2] -= 9.8 / 24 / sub
                v *= 0.993
                p = p + v / 24 / sub
                r = p - A
                R_ = np.linalg.norm(r)
                if R_ > L:
                    n_ = r / R_
                    p = A + n_ * L
                    v -= n_ * max(0, v @ n_)
            r = Vector(p - A)
            cae = r.normalized() if r.length > 0.004 else Vector((0, 0, -1))
            dirv = dirv.lerp(cae, 0.16).normalized()
            q = Vector(ejes).rotation_difference(dirv)
            M = g.mat[f]['m_' + dedo] @ M0
            qm = M.to_quaternion()
            pm = M @ Vector(B0)
            Q = q.slerp(qm, u)
            P = Vector(p).lerp(pm, u)
            if u > 0.98:
                p = np.array(pm)
                v = np.zeros(3)
                dirv = (qm @ Vector(ejes)).normalized()
            d.location = P
            d.rotation_quaternion = Q
            d.keyframe_insert('location', frame=f)
            d.keyframe_insert('rotation_quaternion', frame=f)
            G.append(P.copy())
        constante(d, g.cortes)
        g.dedo = d
        return (d, so, lambda f: G[max(1, min(g.n, f)) - 1])

    def solo(g, *tramos, mas=()):
        t = [(max(1, g.e.f(a)), min(g.n, g.e.f(b) - 1)) for a, b in tramos]
        for q in [g.o] + [z[0] for z in g.pegados] + g.luces + g.estrella + list(mas):
            visible(q, t)

    def _cache(g, o, ruta, n):
        m = o.modifiers.new('Cache', 'MESH_CACHE')
        m.cache_format = 'PC2'
        m.filepath = ruta
        m.frame_start = 1
        m.interpolation = 'LINEAR'
        m.forward_axis = 'POS_Y'
        m.up_axis = 'POS_Z'
        m.deform_mode = 'OVERWRITE'

    def _fk(g, e, f):
        A = Matrix.LocRotScale(g.raiz.location, g.raiz.rotation_euler, g.raiz.scale) @ Matrix.LocRotScale(g.tum.location, g.tum.rotation_euler, g.tum.scale) @ Matrix.LocRotScale(g.arm.location, g.arm.rotation_euler, g.arm.scale)
        P = {}
        for b, pa in g.padre.items():
            R0 = g.reposo[b]
            Q = g.arm.pose.bones[b].rotation_quaternion.to_matrix().to_4x4()
            P[b] = (R0 if pa is None else P[pa] @ (g.reposo[pa].inverted() @ R0)) @ Q
        g.mat[f] = {b: A @ m @ g.reposo[b].inverted() for b, m in P.items()}

    def punto(g, f, hueso, p):
        return g.mat[max(1, min(g.n, f))][hueso] @ Vector(p)

    def yema(g, f, dedo='indice'):
        if dedo == 'pulgar':
            return g.punto(f, 'pulgar2', PUL[3])
        x, y, L, r, ab = DED[NOM.index(dedo)]
        return g.punto(f, dedo + '2', (x + ab * L, y + L, 0))

    def piel(g, f, p, alto=0):
        i = int(np.argmin(np.linalg.norm(g.S - np.array(p), axis=1)))
        return Vector(g.V[max(1, min(g.n, f)) - 1, i])

    def puno(g, f):
        return g.piel(f, (0.03, 0.004, 0))

    def p(g, t, pose=None, ant=6, dur=2, modo='b', **k):
        f = g.e.f(t)
        d = dict(POSES[pose]) if pose else {}
        d.update(k)
        f0 = f - ant
        f1 = f + dur
        for c, v in d.items():
            K = g.K[c]
            if K[-1][0] >= f0:
                f0c = min(K[-1][0] + 1, f1 - 1)
            else:
                f0c = f0
            if K[-1][0] < f0c:
                K.append((f0c, g.valor(c, f0c), 'l'))
            K.append((max(f1, K[-1][0] + 1), float(v), modo))
        return g

    def a(g, t, pose=None, **k):
        k.setdefault('modo', 's')
        k.setdefault('ant', 12)
        k.setdefault('dur', 8)
        return g.p(t, pose, **k)

    def apunta(g, t, hacia, pose='senala', desde=None, **k):
        f = g.e.f(t)
        o = Vector(desde) if desde else Vector((g.valor('x', f), g.valor('y', f), g.valor('z', f) + 0.12))
        d = Vector(hacia) - o
        an = math.degrees(math.acos(max(-1, min(1, d.z / d.length))))
        gi = -math.degrees(math.atan2(d.x, d.y))
        g0 = g.valor('gira', f)
        while gi - g0 > 180:
            gi -= 360
        while gi - g0 < -180:
            gi += 360
        return g.p(t, pose, gira=gi, dobla=an * 0.55, vuelca=-an * 0.45, **k)
_F = dict(indice=0, medio=0, anular=0, menique=0, yema=0, saluda=0)
POSES = dict(relajada=dict(_F, dedos=14, medio=4, anular=10, menique=15, abre=3, pulgar=12), abierta=dict(_F, dedos=-5, abre=11, pulgar=-6), puno=dict(_F, dedos=86, pulgar=64, abre=0), senala=dict(_F, dedos=80, indice=-80, pulgar=52, abre=0), uno=dict(_F, dedos=84, indice=-86, pulgar=60, abre=0), dos=dict(_F, dedos=84, indice=-86, medio=-86, pulgar=66, abre=7), tres=dict(_F, dedos=-4, menique=96, pulgar=88, abre=8), pinza=dict(_F, dedos=34, indice=8, medio=14, anular=26, menique=30, pulgar=44, abre=1), toma=dict(_F, dedos=44, pulgar=34, abre=5), susto=dict(_F, dedos=-9, abre=15, pulgar=-14, yema=-4), triste=dict(_F, dedos=30, medio=6, anular=10, menique=12, pulgar=26, abre=1), pecho=dict(_F, dedos=22, medio=4, anular=8, menique=10, pulgar=92, abre=3), llama=dict(_F, dedos=62, pulgar=8, abre=2), plana=dict(_F, dedos=4, abre=2, pulgar=4))

def constante(o, cortes):
    ad = o.animation_data
    b = ad.action.layers[0].strips[0].channelbag(ad.action_slot)
    for fc in b.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if int(kp.co.x) + 1 in cortes else 'LINEAR'

def visible(o, tramos):
    for q in [o] + list(o.children_recursive):
        n = bpy.context.scene.frame_end
        fs = {1} | {a for a, b in tramos} | {b + 1 for a, b in tramos}
        for f in sorted(fs):
            q.hide_render = not any((a <= f <= b for a, b in tramos))
            q.keyframe_insert('hide_render', frame=f)
