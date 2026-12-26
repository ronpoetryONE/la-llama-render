from bodegon import *
from bloquef import _ruido, _rango, _op, _color
import busto as B
AJUSTES = dict(muestras=24, paso=3)
SONIDOS = []

def _casco(P):
    P = sorted(set(map(tuple, np.round(P, 5))))
    if len(P) < 3:
        return P

    def m(L):
        h = []
        for p in L:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return m(P) + m(P[::-1])

def acostar(o, x, y, inclina=42, gira=0, z=0, extra=0):
    e = Vector(o['afuera'])
    yaw = math.atan2(e.x, -e.y)
    R = np.array(Matrix.Rotation(-math.radians(inclina), 3, 'X') @ Matrix.Rotation(math.radians(gira), 3, 'Y') @ Matrix.Rotation(-yaw, 3, 'Z'))
    dg = bpy.context.evaluated_depsgraph_get()
    m = o.evaluated_get(dg).to_mesh()
    V = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get('co', V)
    V = V.reshape(-1, 3)
    cm = V.mean(0)
    V = V - cm
    for it in range(900):
        W = V @ R.T
        b = W[:, 2].min()
        T = W[W[:, 2] < b + 0.0011][:, :2]
        H = np.array(_casco(T))
        k = len(H)
        mejor = None
        dentro = k > 2
        for i in range(k):
            p, q = (H[i], H[(i + 1) % k])
            d = q - p
            L = d @ d
            u = 0 if L < 1e-12 else np.clip(-(p @ d) / L, 0, 1)
            c = p + u * d
            D = np.hypot(*c)
            if d[0] * -p[1] - d[1] * -p[0] < 0:
                dentro = False
            if mejor is None or D < mejor[0]:
                mejor = (D, c)
        if dentro or mejor[0] < 0.0008:
            break
        d = -mejor[1] / mejor[0]
        eje = Vector((-d[1], d[0], 0))
        R = np.array(Matrix.Rotation(math.radians(0.35), 3, eje)) @ R
    R = np.array(Matrix.Rotation(math.radians(extra), 3, 'Z')) @ R
    b = (V @ R.T)[:, 2].min()
    M = Matrix(R.tolist())
    o.parent = None
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = M.to_quaternion()
    o.location = Vector((x, y, z - b - 0.0006)) - M @ Vector(cm)

def montar(o, x, y, alto, inclina, gira, extra, madera, laton):
    e = Vector(o['afuera'])
    yaw = math.atan2(e.x, -e.y)
    M = Matrix.Rotation(math.radians(extra), 3, 'Z') @ Matrix.Rotation(-math.radians(inclina), 3, 'X') @ Matrix.Rotation(math.radians(gira), 3, 'Y') @ Matrix.Rotation(-yaw, 3, 'Z')
    o.parent = None
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = M.to_quaternion()
    o.location = (x, y, alto)
    e = M @ e
    q = Vector((x, y, alto)) - Vector((e.x, e.y, 0)).normalized() * 0.02
    b = caja((0.075, 0.075, 0.026), (q.x, q.y, 0.0131), madera, 0.0025)
    b.rotation_euler = (0, 0, math.radians(extra * 1.5 + 4))
    r = torno('Varilla', [(0, alto - 0.026), (0.0024, alto - 0.026), (0.0024, 0.004), (0.006, 0.0035), (0.0066, 0.0005), (0.0066, 0)], laton, 24)
    r.location = (q.x, q.y, 0.026)

def mate(M, mas=0.13):
    N = M.node_tree
    b = N.nodes['Principled BSDF']
    b.inputs['Coat Weight'].default_value = 0
    r = b.inputs['Roughness']
    if r.links:
        N.links.new(_op(N, 'ADD', _op(N, 'MULTIPLY', r.links[0].from_socket, 0.9), mas), r)

def torso(x, y, giro):
    v = B._semillas
    B._semillas = lambda n, q: [Vector((0, 0, 0.12)), Vector((0, 0, 0.36))]
    P, G = B.fragmentos(2, 4, 0.022)
    B._semillas = v
    a, b = sorted(G, key=lambda o: o['casa'][2])
    bpy.data.objects.remove(b)
    a.parent = None
    bpy.data.objects.remove(P)
    c = Vector(a['casa'])
    a.rotation_euler = (0, 0, giro)
    a.location = Vector((x, y, 0)) + Matrix.Rotation(giro, 3, 'Z') @ c
    return a

def fluido(cam, K_, s_=13):
    n = bpy.context.scene.frame_end
    fs = [k[0] for k in K_]
    X = np.array([list(k[1]) + list(k[2]) + [k[3]] for k in K_], float)
    xs = np.arange(-60, n + 61)

    def ex(q):
        i = max(0, min(len(fs) - 2, int(np.searchsorted(fs, q)) - 1))
        u = (q - fs[i]) / (fs[i + 1] - fs[i])
        return X[i] + (X[i + 1] - X[i]) * u
    Y = np.array([ex(q) for q in xs])
    w = np.exp(-0.5 * (np.arange(-40, 41) / s_) ** 2)
    w /= w.sum()
    Z = np.array([(Y[f + 60 - 40:f + 60 + 41] * w[:, None]).sum(0) for f in range(1, n + 1)])
    an = None
    for f in range(1, n + 1):
        l, m = (Vector(Z[f - 1][:3]), Vector(Z[f - 1][3:6]))
        q = (m - l).to_track_quat('-Z', 'Y')
        if an is not None:
            q.make_compatible(an)
        an = q.copy()
        cam.location = l
        cam.rotation_quaternion = q
        cam.data.lens = Z[f - 1][6]
        cam.data.dof.focus_distance = (m - l).length - 0.01
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)
        cam.data.keyframe_insert('lens', frame=f)
        cam.data.dof.keyframe_insert('focus_distance', frame=f)
HAZ = [(1, (-0.6, 0.07, 0.17)), (56, (-0.6, 0.07, 0.17)), (106, (-0.375, -0.01, 0.07)), (134, (-0.34, -0.01, 0.07)), (170, (-0.205, 0.005, 0.11)), (184, (-0.195, 0.005, 0.11)), (205, (-0.04, 0.0, 0.095)), (228, (0.15, 0.0, 0.092)), (248, (0.35, 0.0, 0.092)), (255, (0.355, 0.0, 0.092))]

def construir(s, n):
    P, F = B.fragmentos(24, 4, 0.013)
    bpy.data.objects.remove(P)
    mate(B.marmol())
    mesa = pbr('wood_table_worn', '2k', 1.3, 1.4, tinte=(0.42, 0.4, 0.38), rug=1.1)
    N = mesa.node_tree
    bs = N.nodes['Principled BSDF']
    tc = N.nodes.new('ShaderNodeTexCoord').outputs['Object']
    r = _ruido(N, tc, 9, 6, 0.68)
    r2 = _ruido(N, tc, 240, 3, 0.75)
    pol = _op(N, 'MULTIPLY', _rango(N, r, 0.44, 0.66, 0, 1), _rango(N, r2, 0.36, 0.62, 0.25, 1))
    N.links.new(_color(N, bs.inputs['Base Color'].links[0].from_socket, (0.62, 0.6, 0.56), _op(N, 'MULTIPLY', pol, 0.55)), bs.inputs['Base Color'])
    plano(3.2, (0, 0.25, 0), mesa, 1, 1.5)
    torso(-0.6, 0.09, 0.3)
    F[22].modifiers['Cascara'].thickness = 0.004
    F[15].modifiers['Cascara'].thickness = 0.008
    F[4].modifiers['Cascara'].thickness = 0.008
    mad = pbr('wood_table_worn', '2k', 4, 1.0, tinte=(0.3, 0.25, 0.21), rug=0.9)
    lat = metal('Varilla', (0.72, 0.5, 0.22), 0.28, esc=20)
    for k, x, y, al, inc, gi, ex in ((3, -0.2, 0.01, 0.105, 4, 0, 12), (22, -0.045, 0.0, 0.105, 10, 4, -24), (15, 0.15, 0.005, 0.115, 8, -6, -14), (4, 0.35, 0.01, 0.11, 6, 4, -22)):
        montar(F[k], x, y, al, inc, gi, ex, mad, lat)
    acostar(F[19], -0.385, -0.005, 40, 12, 0, -6)
    for k, x, y, inc, gi, ex in ((1, -0.12, 0.27, 40, 80, -20), (0, 0.07, 0.32, 30, -15, 10), (14, 0.255, 0.24, 45, 20, -25), (6, 0.45, 0.23, 40, 0, 15), (21, 0.245, 0.135, 55, 20, -15), (20, -0.3, 0.22, 30, 0, 20), (12, -0.295, -0.105, 55, -30, 10)):
        acostar(F[k], x, y, inc, gi, 0, ex)
    F[7].rotation_mode = 'XYZ'
    acostar(F[7], -0.1, 0.6, 0, 0, 0, 25)
    acostar(F[9], 0.3, 0.56, 0, 0, 0, -30)
    for k in (2, 5, 8, 10, 11, 13, 16, 17, 18):
        bpy.data.objects.remove(F[k])
    ma = B.roca((0.6, 0.585, 0.56))
    migas(ma, (-0.36, -0.03, 0), 170, 4, 0.26)
    migas(ma, (0.1, 0.02, 0), 130, 9, 0.26)
    modelo('wooden_hammer_01', '2k', (-0.86, -0.02, 0.03), (0, 0, 1.9))
    L = luz('SPOT', (0, 0.62, 0.78), 58, (0, 0, 0), 0.03, (1, 0.78, 0.52), angulo=math.radians(20), mezcla=0.6)

    def en(f):
        k = 0
        while k < len(HAZ) - 2 and f > HAZ[k + 1][0]:
            k += 1
        a, b = (HAZ[k], HAZ[k + 1])
        return Vector(mezcla(a[1], b[1], suave((f - a[0]) / (b[0] - a[0]))))
    xs = [en(f) for f in range(1, n + 1)]
    xs = [sum(xs[max(0, i - 5):i + 6], Vector()) / len(xs[max(0, i - 5):i + 6]) for i in range(n)]
    for f in range(1, n + 1):
        x = xs[f - 1]
        w = suave((x.x + 0.56) / 0.16)
        a = x + Vector((mezcla(-0.8, -0.655, w), mezcla(-0.24, 0.095, w), mezcla(0.62, 0.43, w)))
        a = a.lerp(x + Vector((-0.24, -0.5, 0.62)), math.exp(-((x.x + 0.36) / 0.085) ** 2))
        L.location = a
        L.rotation_euler = (x - a).to_track_quat('-Z', 'Y').to_euler()
        L.keyframe_insert('location', frame=f)
        L.keyframe_insert('rotation_euler', frame=f)
        L.data.spot_size = math.radians(mezcla(25, 20, w))
        L.data.keyframe_insert('spot_size', frame=f)
        L.data.energy = mezcla(105, 58, w) * (0.45 + 0.55 * suave((f + 8) / 34))
        L.data.keyframe_insert('energy', frame=f)
    luz('AREA', (0.5, 1.25, 0.75), 6.5, (-0.15, 0.0, 0.08), 1.3, (0.34, 0.72, 0.6), tam_y=0.5)
    luz('AREA', (-0.3, -1.5, 0.9), 1.5, (-0.1, 0.0, 0.05), 0.9, (0.6, 0.85, 0.8))
    niebla((3.2, 2.2, 1.4), (0, 0.2, 0.7), 0.07, 0.35, (1, 0.97, 0.9))
    polvo(300, (-0.2, 0.12, 0.24), (1.6, 0.8, 0.48), 0.0005, (0.02, -0.01, 0.008), (1, 0.92, 0.8))
    c = camara((-0.3, -1.5, 0.36), (-0.4, 0.0, 0.12), 72, foco=(-0.45, 0.02, 0.12), f=2.8)
    fluido(c, [(1, (-0.31, -1.62, 0.4), (-0.4, 0.02, 0.118), 66), (60, (-0.33, -1.46, 0.36), (-0.41, 0.02, 0.112), 67), (122, (-0.31, -1.2, 0.3), (-0.355, 0.0, 0.088), 69), (176, (-0.17, -0.82, 0.225), (-0.15, 0.0, 0.09), 71), (206, (-0.09, -0.72, 0.205), (-0.012, 0.0, 0.09), 72), (230, (0.06, -0.67, 0.19), (0.15, 0.0, 0.093), 72), (n, (0.2, -0.63, 0.175), (0.31, 0.0, 0.096), 72)])
