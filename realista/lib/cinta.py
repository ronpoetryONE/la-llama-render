from cosas import *
from guante import Guante

class Cinta:

    def __init__(c, e, P, ancho=0.07, hecho=0.1, semilla=3):
        c.e = e
        Q = [Vector(p) for p in suaviza(P, 260)]
        L = [0]
        for a, b in zip(Q, Q[1:]):
            L.append(L[-1] + (b - a).length)
        c.L = np.array(L)
        c.Q = np.array(Q)
        c.w = ancho
        ns = 400
        V = []
        F = []
        nw = 12
        for i in range(ns + 1):
            for j in range(nw + 1):
                w = (j / nw - 0.5) * ancho
                p, n = c.en(c.L[-1] * i / ns, w)
                V.append(tuple(p - n * 0.0004))
        F = [(i * (nw + 1) + j, (i + 1) * (nw + 1) + j, (i + 1) * (nw + 1) + j + 1, i * (nw + 1) + j + 1) for i in range(ns) for j in range(nw)]
        m = mat('Lino', (0.016, 0.03, 0.075), 0.8)
        N = m.node_tree
        R = Red(N)
        b = N.nodes['Principled BSDF']
        t = R.nodo('ShaderNodeTexCoord').outputs['UV']
        x = R.nodo('ShaderNodeSeparateXYZ')
        R.une(t, x.inputs[0])
        h = R.m('ADD', R.m('SINE', R.m('MULTIPLY', x.outputs[0], c.L[-1] * 7000)), R.m('SINE', R.m('MULTIPLY', x.outputs[1], ancho * 7000)))
        bu = R.nodo('ShaderNodeBump')
        bu.inputs['Distance'].default_value = 0.0003
        bu.inputs['Strength'].default_value = 0.5
        R.une(h, bu.inputs['Height'])
        R.une(bu.outputs[0], b.inputs['Normal'])
        b.inputs['Sheen Weight'].default_value = 0.12
        o = malla('Cinta', V, F, m, True)
        uv = o.data.uv_layers.new(name='UVMap')
        [setattr(uv.data[l.index], 'uv', (l.vertex_index // (nw + 1) / ns, l.vertex_index % (nw + 1) / nw)) for l in o.data.loops]
        so = o.modifiers.new('G', 'SOLIDIFY')
        so.thickness = 0.0005
        c.o = o
        k = math.tau / 0.105
        tallo = lambda s_: 0.013 * math.sin(k * s_)
        S = np.arange(hecho, c.L[-1] - 0.002, 0.0012)
        vs, fs = ([], [])

        def cose(sw, r=0.0005, paso=0.004, largo=0.0033):
            q = [c.en(a, b_) for a, b_ in sw]
            v, f = Guante.cose(None, q, paso=paso, largo=largo, r=r, alto=0.0002)
            fs.extend((tuple((i + len(vs) for i in z)) for z in f))
            vs.extend(v)
        cose([(a, tallo(a)) for a in S], 0.00062)
        [cose([(a, l * (ancho / 2 - 0.004)) for a in np.arange(0, c.L[-1] - 0.002, 0.002)], 0.00036, 0.0036, 0.0024) for l in (-1, 1)]
        i = 0
        s_ = math.ceil((hecho - 0.026) / 0.0525) * 0.0525 + 0.026
        while s_ < c.L[-1] - 0.03:
            l = -1 if math.sin(k * s_) > 0 else 1
            w0 = tallo(s_)
            cose([(s_ + 0.004 * u + 0.0088 * u * math.cos(u * 6.6) * (1 - 0.25 * u), w0 + l * (0.004 + 0.0125 * u - 0.0082 * u * math.sin(u * 6.6))) for u in np.linspace(0.0, 1, 26)], 0.0005, 0.003, 0.0025)
            for d in (-0.012, 0.0, 0.012):
                cose([(s_ + 0.02 + d, w0 * 0.4 - l * (0.021 + 0.002 * math.cos(d * 200))), (s_ + 0.0215 + d, w0 * 0.4 - l * 0.0225)], 0.0009, 0.004, 0.0022)
            for hj in (-1, 1):
                cose([(s_ + 0.03 + 0.01 * u, tallo(s_ + 0.03) + hj * (0.0075 * math.sin(math.pi * u) + 0.002 * u)) for u in np.linspace(0, 1, 9)], 0.00055, 0.0028, 0.0024)
            s_ += 0.0525
        c.oro = mat('HiloOroB', (0.8, 0.5, 0.14), 0.38, 0.35, emision=(1, 0.5, 0.14), fuerza=0.16)
        malla('Bordado', vs, fs, c.oro, True)
        c.tallo = tallo
        c.hecho = hecho

    def en(c, s_, w=0.0):
        p = Vector([float(np.interp(s_, c.L, c.Q[:, i])) for i in range(3)])
        q = Vector([float(np.interp(s_ + 0.004, c.L, c.Q[:, i])) for i in range(3)])
        q0 = Vector([float(np.interp(s_ - 0.004, c.L, c.Q[:, i])) for i in range(3)])
        t = (q - q0).normalized()
        l = Vector((-t.y, t.x, 0)).normalized()
        n = t.cross(l).normalized()
        n = -n if n.z < 0 else n
        return (p + l * w, n)

    def aguja(c, t0, t1, cada=0.42, paso=0.004, salto=0.052):
        e = c.e
        ag = aguja(0.062, 0.00105, mat('AceroCal', (0.95, 0.86, 0.72), 0.22, 1, emision=(1, 0.62, 0.28), fuerza=0.25))
        ag.rotation_mode = 'QUATERNION'
        K = []
        f = 1
        T = []
        nk = int((t1 - t0) / cada) + 1
        pu = [c.en(c.hecho - i * paso, c.tallo(c.hecho - i * paso)) for i in range(nk + 2)]
        for i in range(nk):
            v, fa = Guante.cose(None, [(pu[i][0] + (pu[i + 1][0] - pu[i][0]) * u, pu[i][1]) for u in (0, 0.5, 1)], paso=0.004, largo=0.0033, r=0.00062)
            o = malla('Punto', v, fa, c.oro, True)
            visible(o, [(e.f(t0 + (i + 0.62) * cada), e.n)])
        for f in range(1, e.n + 1):
            t = min(max(0, (f - 1) / 24 + e.ini - t0), t1 - t0)
            i = int(t / cada)
            u = t / cada - i
            p = pu[min(i, nk)][0].lerp(pu[min(i + 1, nk + 1)][0], suave(min(1, max(0, (u - 0.35) / 0.4))))
            n_ = pu[min(i, nk)][1]
            al = abs(math.cos(math.pi * u))
            z = -0.03 + salto * al ** 0.8 + 0.012
            d = (n_ + Vector((0.35 * al, 0.12, 0))).normalized()
            q = p + n_ * z * 0.62 + Vector((0.012 * al, 0, 0))
            ag.location = q
            ag.rotation_quaternion = d.to_track_quat('Z', 'Y')
            ag.keyframe_insert('location', frame=f)
            ag.keyframe_insert('rotation_quaternion', frame=f)
            K.append((q, q + d * 0.06, p))
        e._lin(ag)
        return (ag, K)
