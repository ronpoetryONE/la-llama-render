from guante import *
import json
from guante import _pc2 as g_pc2

def _prop(nombre, loc, rot=0, esc=1.0, res='1k', rx=0):
    o = modelo(nombre, res, loc, (rx, 0, rot), esc)
    return o

class Escena:

    def __init__(e, s, n, ini=None):
        e.s, e.n = (s, n)
        e.ini = ini
        e.cortes = set()
        e.tomas = []
        if ini is None:
            import inspect
            idn = os.path.basename(inspect.stack()[1].filename)[:-3]
            e.ini = next((p['ini'] for p in PLAN['planos'] if p['id'] == idn))
            rc = os.path.join(RAIZ, 'cortes.json')
            e.tomas = json.load(open(rc)).get(idn, []) if os.path.exists(rc) else []

    def f(e, seg):
        return int(round((seg - e.ini) * 24)) + 1

    def __call__(e, seg):
        return max(1, min(e.n, e.f(seg)))

    def guante(e, **k):
        g = Guante(e.s, e.n, **k)
        g.e = e
        e.__dict__.setdefault('guantes', []).append(g)
        return g

    def curva(e, claves, f):
        a = claves[0]
        for b in claves[1:]:
            fa, fb = (e.f(a[0]), e.f(b[0]))
            if f < fb:
                t = max(0, min(1, (f - fa) / max(1, fb - fa)))
                m = b[2] if len(b) > 2 else 's'
                if m == 'h':
                    return a[1]
                if m == 'b':
                    u = t - 1
                    t = 1 + 2.9 * u ** 3 + 1.9 * u * u
                elif m == 'e':
                    t = t * t
                elif m == 'f':
                    t = 1 - (1 - t) ** 2.4
                elif m != 'l':
                    t = suave(t)
                return mezcla(a[1], b[1], t)
            a = b
        return a[1]

    def mueve(e, o, loc=None, rot=None, esc=None):
        for f in range(1, e.n + 1):
            if loc:
                o.location = e.curva(loc, f)
                o.keyframe_insert('location', frame=f)
            if rot:
                o.rotation_euler = [math.radians(v) for v in e.curva(rot, f)]
                o.keyframe_insert('rotation_euler', frame=f)
            if esc:
                v = e.curva(esc, f)
                o.scale = (v,) * 3 if isinstance(v, (int, float)) else v
                o.keyframe_insert('scale', frame=f)
        e._lin(o)
        return o

    def _lin(e, o):
        constante(o, e.cortes)

    def valor(e, dueno, ruta, claves):
        for f in range(1, e.n + 1):
            setattr(dueno, ruta, e.curva(claves, f))
            dueno.keyframe_insert(ruta, frame=f)
        return dueno

    def sujeta(e, o, g, hueso, t0, t1, off=(0, 0, 0), rot=(0, 0, 0), antes=None, luego=None):
        o.rotation_mode = 'QUATERNION'
        L = Matrix.LocRotScale(Vector(off), Euler([math.radians(v) for v in rot]), None)
        esc = o.scale.copy()
        q = None
        for f in range(1, e.n + 1):
            if e.f(t0) <= f <= e.f(t1):
                M = g.mat[f][hueso] @ L
            elif f < e.f(t0) and antes:
                M = antes(f)
            elif f > e.f(t1) and luego:
                M = luego(f)
            else:
                continue
            l, r, _ = M.decompose()
            if q:
                r.make_compatible(q)
            q = r
            o.location = l
            o.rotation_quaternion = r
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_quaternion', frame=f)
        e._lin(o)
        return o

    def soga(e, fa, fb, largo, k=26, radio=0.00048, brillo=1.1, piso=0.0, suelta=None, g=9.8, nombre='Hilo', roce=0.985, dentro=None):
        L = largo if callable(largo) else lambda f: largo
        a = np.array(fa(1))
        b = np.array(fb(1)) if fb and fb(1) is not None else a + np.array((0.05, 0.0, -0.05))
        P = np.array([a + (b - a) * i / (k - 1) for i in range(k)])
        P[:, 2] -= np.sin(np.linspace(0, math.pi, k)) * max(0, L(1) - np.linalg.norm(b - a)) * 0.5
        V = P.copy()
        sal = []
        for f in range(-30, e.n + 1):
            ff = max(1, f)
            A = np.array(fa(ff))
            B = fb(ff) if fb else None
            se = L(ff) / (k - 1)
            sub = 6
            if ff in e.cortes:
                V = P.copy()
            for _ in range(sub):
                N = P + (P - V) * roce
                N[:, 2] -= g * (1 / 24 / sub) ** 2
                V = P
                P = N
                for _ in range(14):
                    d = P[1:] - P[:-1]
                    l = np.linalg.norm(d, axis=1, keepdims=True) + 1e-09
                    c = d * (1 - se / l) * 0.5 * (l > se * 0.98)
                    P[:-1] += c * 0.98
                    P[1:] -= c * 0.98
                    P[0] = A
                    if B is not None:
                        P[-1] = B
                z = piso + radio if dentro is None else np.array([dentro(q) for q in P]) + radio
                m = P[:, 2] < z
                P[:, 2] = np.where(m, z, P[:, 2])
                V[m] = V[m] * 0.25 + P[m] * 0.75
            if f >= 1:
                sal.append(P.copy())
        e.sogas = getattr(e, 'sogas', {})
        e.sogas[nombre] = sal
        return hilo(e, lambda f: sal[f - 1], radio, brillo=brillo, nombre=nombre)

    def _encuadra(e, L, d, f0):
        gs = d.get('ve', getattr(e, 'guantes', [])[:1])
        if not gs or gs is True:
            return L
        gs = gs if isinstance(gs, (list, tuple)) else [gs]
        mx, my = d.get('margen', (0.93, 0.88))
        corte = d.get('corte', 0.012)
        F = len(L)
        esc = np.ones(F)
        sh = np.zeros((F, 2))
        bas = []
        for k in range(F):
            l, mi, le = L[k]
            z = (mi - l).normalized()
            x = z.cross(Vector((0, 0, 1))).normalized()
            y = x.cross(z)
            bas.append((x, y, z))
            q = []
            for g in gs:
                if not hasattr(g, 'V'):
                    continue
                if not hasattr(g, '_mu'):
                    g._mu = np.where(g.S[:, 1] > corte)[0][::17]
                p = g.V[f0 - 1 + k][g._mu] - np.array(l)
                w = p @ np.array(z)
                if w.min() < 0.03:
                    continue
                q.append(np.stack([p @ np.array(x) / w / 18, p @ np.array(y) / w / (18 * 536 / 1280)], 1))
            if q and d.get('con'):
                p = np.array([c(f0 + k) if callable(c) else c for c in d['con']], float) - np.array(l)
                w = p @ np.array(z)
                p = p[w > 0.03]
                w = w[w > 0.03]
                q.append(np.stack([p @ np.array(x) / w / 18, p @ np.array(y) / w / (18 * 536 / 1280)], 1))
            if not q:
                bas[-1] = None
                continue
            q = np.concatenate(q)
            lo, hi = (q.min(0) * le, q.max(0) * le)
            esc[k] = max(1, (hi[0] - lo[0]) / (2 * mx), (hi[1] - lo[1]) / (2 * my))
            sh[k] = (0, 0)
            bas[-1] = (*bas[-1], lo, hi)
        E = min(d.get('abre', 1.9), float(np.quantile(esc, 0.97)))
        for k in range(F):
            if bas[k] is None:
                sh[k] = sh[k - 1] if k else 0
                continue
            lo, hi = (bas[k][3] / E, bas[k][4] / E)
            le = L[k][2] / E
            for a, m in ((0, mx), (1, my)):
                v = (hi[a] + lo[a]) / 2 if hi[a] - lo[a] > 2 * m else max(0, hi[a] - m) + min(0, lo[a] + m)
                sh[k, a] = v * (18 if a == 0 else 18 * 536 / 1280) / le
        sg = d.get('calma', 7.0)
        w = np.exp(-0.5 * (np.arange(-24, 25) / sg) ** 2)
        w /= w.sum()
        S = np.stack([np.convolve(np.pad(sh[:, a], 24, mode='edge'), w, 'valid') for a in (0, 1)], 1)
        sal = []
        for k, (l, mi, le) in enumerate(L):
            z = mi - l
            di = z.length
            z = z.normalized()
            x = z.cross(Vector((0, 0, 1))).normalized()
            y = x.cross(z)
            sal.append((l, l + (z + x * S[k, 0] + y * S[k, 1]).normalized() * di, le / E))
        if E > 1.02:
            print(f'  camara {f0}: lente abierto x{E:.2f}')
        return sal

    def camara(e, planos, borroso=True):
        c = camara((0, -1, 0), (0, 0, 0), 35, foco=1.0, f=2.8)
        cs = [(e(t) if t > e.ini else 1, d) for t, d in planos]
        assert cs[0][0] == 1, 'la primera camara debe empezar con la escena'
        e.cortes |= {f for f, _ in cs[1:]}
        e.cam = c
        prev = None
        for i, (f0, d) in enumerate(cs):
            f1 = cs[i + 1][0] - 1 if i + 1 < len(cs) else e.n
            L_ = []
            for f in range(f0, f1 + 1):
                t = (f - f0) / max(1, f1 - f0)
                m = d.get('curva', 's')
                u = suave(t) * 0.6 + t * 0.4 if m == 's' else 1 - (1 - t) ** 3 if m == 'f' else t * t * t if m == 'e' else t
                if 'pausa' in d:
                    u = max(0, min(1, (t - d['pausa'][0]) / (d['pausa'][1] - d['pausa'][0])))
                    u = suave(u)
                L_.append((Vector(mezcla(d['l'], d.get('l2', d['l']), u)), Vector(mezcla(d['m'], d.get('m2', d['m']), u)), mezcla(d.get('lente', 40), d.get('lente2', d.get('lente', 40)), u)))
            if d.get('mira'):
                L_ = [(a, Vector(b).lerp(sum((Vector(d['mira'](max(f0, min(f1, f0 + k + j)))) for j in range(-3, 4)), Vector()) / 7, d.get('atento', 1.0)), c) for k, (a, b, c) in enumerate(L_)]
            L_ = e._encuadra(L_, d, f0)
            for f in range(f0, f1 + 1):
                t = (f - f0) / max(1, f1 - f0)
                m = d.get('curva', 's')
                u = suave(t) * 0.6 + t * 0.4 if m == 's' else 1 - (1 - t) ** 3 if m == 'f' else t * t * t if m == 'e' else t
                if 'pausa' in d:
                    u = max(0, min(1, (t - d['pausa'][0]) / (d['pausa'][1] - d['pausa'][0])))
                    u = suave(u)
                l, mi, le_ = L_[f - f0]
                l = l.copy()
                mi = mi.copy()
                a = d.get('tiembla', 0.0015) * max(0.3, (mi - l).length)
                nz = lambda k, v: Vector((noise.noise(Vector((f * v, k, i * 3.7))), noise.noise(Vector((f * v, k + 9, i * 3.7))), noise.noise(Vector((f * v, k + 17, i * 3.7)))))
                l += nz(1, 0.05) * a * 2
                mi += nz(30, 0.06) * a * 3
                for g0, am in d.get('golpes', ()):
                    k = f - e.f(g0)
                    if 0 <= k < 14:
                        mi.z += am * math.exp(-k * 0.35) * math.cos(k * 1.9)
                c.location = l
                q = (mi - l).to_track_quat('-Z', 'Y')
                if d.get('rueda'):
                    q = q @ Quaternion((0, 0, 1), math.radians(d['rueda']))
                if prev is not None:
                    q.make_compatible(prev)
                prev = q.copy()
                c.rotation_quaternion = q
                c.data.lens = le_
                fo = d.get('foco')
                fo2 = d.get('foco2', fo)
                c.data.dof.aperture_fstop = d.get('f', 2.8)
                if fo is None or d.get('mira'):
                    dist = (mi - l).length
                else:
                    a_ = (Vector(fo) - l).length
                    b_ = (Vector(fo2) - l).length
                    v = u if 'cambio' not in d else suave((f - e.f(d['cambio'])) / 7 + 0.0)
                    dist = a_ + (b_ - a_) * v
                c.data.dof.focus_distance = max(0.01, dist)
                for ru in ('location', 'rotation_quaternion'):
                    c.keyframe_insert(ru, frame=f)
                c.data.keyframe_insert('lens', frame=f)
                c.data.dof.keyframe_insert('focus_distance', frame=f)
                c.data.dof.keyframe_insert('aperture_fstop', frame=f)
        constante(c, e.cortes)
        constante(c.data, e.cortes)
        e.s['cortes'] = sorted(e.cortes)
        if e.tomas and e.tomas != sorted(e.cortes):
            print('AVISO cortes.json no coincide', e.tomas, sorted(e.cortes), flush=True)
        if borroso:
            r = e.s.render
            r.use_motion_blur = True
            r.motion_blur_shutter = 0.42
            r.motion_blur_position = 'START'
        return c

def velo(M, color=(0.3, 0.2, 0.1), k=0.0):
    return M

def escalera(e, x0=-0.02, ancho=0.94, y0=1.0, pasos=12, alza=0.15, huella=0.28, luz_puerta=1.0, sombras=(), abre=None):
    s = e.s
    mad = pbr('wood_planks', '2k', 0.9, 1, tinte=(1.0, 0.82, 0.66))
    mu = pbr('clay_plaster', '2k', 0.55, 1, tinte=(0.86, 0.8, 0.76))
    zs = -0.78
    g = []
    for i in range(pasos):
        z = zs + (i + 1) * alza
        y = y0 + i * huella
        g.append(caja((ancho, huella + 0.03, 0.035), (x0 + ancho / 2, y + huella / 2 - 0.015, z - 0.0175), mad, 0.006))
        caja((ancho, 0.02, alza), (x0 + ancho / 2, y + 0.01, z - alza / 2 - 0.02), mad, 0.002)
    zt = zs + pasos * alza
    yt = y0 + (pasos - 1) * huella + 0.03
    for xx in (x0 - 0.03, x0 + ancho + 0.03):
        caja((0.06, yt - y0 + 0.9, 4.6), (xx, (y0 + yt) / 2 + 0.36, zs + 2.3), mu, 0)
    caja((ancho + 0.2, 0.1, 4), (x0 + ancho / 2, yt + 0.55, zs + 5.5), mu, 0)
    ph = 1.95
    lz = mat('LuzPuerta', (1, 0.7, 0.35), 0.5, emision=(1, 0.62, 0.3), fuerza=16 * luz_puerta)
    pl = plano(1, (x0 + ancho / 2, yt + 0.16, zt + ph / 2), lz, 1)
    pl.dimensions if 0 else None
    pl.scale = (ancho * 0.904, ph, 1)
    pl.rotation_euler = (math.pi / 2, 0, 0)
    pl.visible_diffuse = False
    hoja = pbr('wood_table_worn', '2k', 0.8, 1, tinte=(0.42, 0.3, 0.22))
    piv = bpy.data.objects.new('Puerta', None)
    s.collection.objects.link(piv)
    piv.location = (x0 + 0.05, yt + 0.06, zt)
    w = ancho - 0.1
    P = caja((w + 0.004, 0.035, ph - 0.075), (w / 2, 0, 0.062 + (ph - 0.075) / 2), hoja, 0.004)
    P.parent = piv
    for zz in (0.55, 1.42):
        q = caja((w - 0.26, 0.045, 0.62), (w / 2, 0, zz), hoja, 0.012)
        q.parent = piv
    pomo = mat('Laton', (0.75, 0.52, 0.22), 0.25, 1)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.028, location=(w - 0.07, -0.05, 0.95))
    k = bpy.context.object
    k.data.materials.append(pomo)
    k.parent = piv
    bpy.ops.object.shade_smooth()
    for xx in (x0 + 0.02, x0 + ancho - 0.02):
        caja((0.05, 0.09, ph + 0.06), (xx, yt + 0.05, zt + ph / 2), hoja, 0.004)
    caja((ancho, 0.09, 0.07), (x0 + ancho / 2, yt + 0.05, zt + ph + 0.03), hoja, 0.004)
    caja((ancho + 0.2, 0.1, 1.2), (x0 + ancho / 2, yt + 0.06, zt + ph + 0.66), mu, 0)
    L = luz('AREA', (x0 + ancho / 2, yt + 0.03, zt + 0.022), 60 * luz_puerta, (x0 + ancho / 2, yt - 1.2, zt - 0.42), w, (1, 0.64, 0.34), tam_y=0.035)
    L.visible_camera = False
    e.luz_puerta = L
    e.puerta = piv
    e.zt, e.yt = (zt, yt)
    e.xp = x0 + ancho / 2
    hu = luz('AREA', (x0 + ancho / 2, y0 + 1.3, zs + 3.6), 7, (x0 + ancho / 2, y0 + 1.4, 0), 0.7, (0.45, 0.6, 1))
    hu.visible_glossy = False
    hu.visible_camera = False
    neg = mat('Sombra', (0.01, 0.008, 0.006), 1)
    for a, b, sen in sombras:
        for k in (0, 1):
            o = caja((0.1, 0.03, 0.3), (0, yt + 0.11, zt + 0.15), neg, 0.03)
            fa, fb = (e(a), e(b))
            for f in range(fa, fb + 1):
                t = (f - fa) / max(1, fb - fa)
                paso = (math.floor(t * 4 + k * 0.5) + suave((t * 4 + k * 0.5) % 1 * 1.6) - k * 0.5) / 4
                u = paso if sen > 0 else 1 - paso
                o.location.x = x0 - 0.1 + (ancho + 0.25) * u
                o.location.z = zt + 0.15 + 0.05 * max(0, math.sin((t * 4 + k * 0.5) % 1 * math.pi))
                o.keyframe_insert('location', frame=f)
            visible(o, [(fa, fb)])
    if abre:
        for f in range(1, e.n + 1):
            v = abre[0][1]
            for (a, x), (b, y) in zip(abre, abre[1:]):
                if f >= e(a):
                    v = mezcla(x, y, suave((f - e(a)) / max(1, e(b) - e(a))))
            piv.rotation_euler = (0, 0, math.radians(v))
            piv.keyframe_insert('rotation_euler', frame=f)
    return piv

def muro(x0, x1, z0, z1, y, m, huecos=(), g=0.12):
    xs = sorted({x0, x1, *[v for h in huecos for v in h[:2]]})
    zs = sorted({z0, z1, *[v for h in huecos for v in h[2:]]})
    sal = []
    for a, b in zip(xs, xs[1:]):
        c = None
        for u, v in zip(zs, zs[1:]):
            if any((h[0] <= (a + b) / 2 <= h[1] and h[2] <= (u + v) / 2 <= h[3] for h in huecos)):
                c = None
                continue
            sal.append(caja((b - a, g, v - u), ((a + b) / 2, y + g / 2, (u + v) / 2), m, 0))
    return sal
XE, AE = (-0.02, 0.94)

def taller(e, luna=1.0, relleno=1.0, luz_puerta=1.0, sombras=(), abre=None, muebles=True, noche=(0.055, 0.115, 0.33)):
    s = e.s
    e.mesa = caja((2.3, 1.15, 0.05), (0, 0, -0.025), pbr('wood_table_worn', '2k', 1.05, 1.25, tinte=(1.25, 1.02, 0.84)), 0.006)
    mu = pbr('clay_plaster', '2k', 0.55, 1.1, tinte=(0.7, 0.76, 0.86))
    vh = (-1.62, -0.88, 0.32, 1.42)
    muro(-2.6, XE, -0.78, 3.4, 1.0, mu, [vh])
    muro(XE + AE, 2.6, -0.78, 3.4, 1.0, mu)
    muro(XE, XE + AE, 2.9, 3.4, 1.0, mu)
    for x in (-2.6, 2.6):
        caja((0.1, 5, 4.2), (x, -1.4, 1.3), mu, 0)
    caja((7, 6, 0.05), (0, -1.2, -0.805), pbr('wood_planks', '2k', 0.6, 1, tinte=(0.7, 0.52, 0.4)), 0)
    mad = pbr('wood_table_worn', '2k', 1.05, 1, tinte=(0.8, 0.62, 0.5))
    te = caja((7, 6, 0.05), (0, -1.2, 3.38), mad, 0)
    te.visible_shadow = False
    te.visible_diffuse = False
    for x in (-1.05, 1.05):
        caja((0.07, 0.07, 0.74), (x, 0.48, -0.42), mad, 0.005)
    ci = mat('Noche', (0, 0, 0), 1, emision=noche, fuerza=1)
    N = ci.node_tree
    R = Red(N)
    b_ = N.nodes['Principled BSDF']
    b_.inputs['Specular IOR Level'].default_value = 0
    g = R.nodo('ShaderNodeNewGeometry')
    x = R.nodo('ShaderNodeSeparateXYZ')
    P_ = g.outputs['Position']
    R.une(P_, x.inputs[0])
    es = R.nodo('ShaderNodeTexVoronoi')
    es.inputs['Scale'].default_value = 26
    R.une(P_, es.inputs['Vector'])
    est = R.m('MULTIPLY', R.rango(es.outputs['Distance'], 0.0, 0.07, 1, 0), R.rango(R.ruido(P_, 9, 2), 0.45, 0.7))
    cop = R.m('ADD', 0.5, R.m('ADD', R.m('MULTIPLY', R.ruido(P_, 2.6, 2), 0.42), R.m('MULTIPLY', R.ruido(P_, 22, 4), 0.16)))
    ar = R.rango(R.m('SUBTRACT', x.outputs[2], cop), -0.012, 0.012)
    cl_ = R.m('MULTIPLY', R.rango(x.outputs[2], 0.5, 1.9, 0.34, 0.13), R.rango(R.ruido(P_, 1.4, 4), 0.3, 0.75, 0.7, 1.35))
    R.une(R.m('MULTIPLY', R.m('ADD', R.m('MULTIPLY', ar, R.m('ADD', cl_, R.m('MULTIPLY', est, 3.0))), 0.012), luna), b_.inputs['Emission Strength'])
    e.noche = ci
    c = plano(2.2, ((vh[0] + vh[1]) / 2, 1.9, 1.0), ci)
    c.rotation_euler = (math.pi / 2, 0, 0)
    c.visible_diffuse = False
    c.visible_shadow = False
    cx = (vh[0] + vh[1]) / 2
    cz = (vh[2] + vh[3]) / 2
    w = vh[1] - vh[0]
    h = vh[3] - vh[2]
    for k in (-1, 0, 1):
        caja((0.026 if k else 0.034, 0.03, h), (cx + k * w / 4, 1.05, cz), mad, 0.003)
    for k in (-1, 1):
        caja((w, 0.028, 0.024), (cx, 1.05, cz + k * h / 6), mad, 0.003)
    for zz in (vh[2], vh[3]):
        caja((w + 0.12, 0.17, 0.045), (cx, 1.0, zz), mad, 0.004)
    for xx in (vh[0], vh[1]):
        caja((0.045, 0.15, h), (xx, 1.0, cz), mad, 0.004)
    e.luna = luz('SPOT', (-2.55, 3.0, 2.02), 1700 * luna, (0.0, 0.02, 0.1), 0.03, (0.42, 0.61, 1), angulo=math.radians(30), mezcla=0.3)
    L = luz('AREA', (cx, 1.12, cz), 13 * luna, (cx + 0.5, -1, 0.0), w, (0.42, 0.6, 1), tam_y=h)
    L.visible_camera = False
    e.ventana = L
    f = luz('AREA', (-0.9, -1.9, 1.5), 20 * relleno, (0, 0.1, 0.1), 1.5, (0.6, 0.72, 1))
    f.visible_glossy = False
    q = luz('AREA', (1.5, -0.9, 1.3), 7 * relleno, (0, 0.5, 0.2), 0.9, (1, 0.74, 0.5))
    q.visible_glossy = False
    b = luz('AREA', (-0.5, 0.2, 2.6), 16 * relleno, (-0.4, 1.0, 0.4), 0.9, (0.62, 0.74, 1))
    b.visible_glossy = False
    e.relleno = [f, q, b]
    cielo(None, 0.05 * relleno, color=(0.45, 0.56, 0.95))
    s.view_settings.exposure = 0.55
    escalera(e, XE, AE, 1.0, luz_puerta=luz_puerta, sombras=sombras, abre=abre)
    if muebles:
        repisa(e)
    return e

def repisa(e):
    mad = pbr('wood_table_worn', '2k', 1.05, 1, tinte=(0.8, 0.62, 0.5))
    rnd = random.Random(4)
    for z in (0.4, 0.74, 1.08):
        if z > 0.5:
            caja((0.68, 0.17, 0.022), (-0.42, 0.915, z), mad, 0.003)
        caja((1.25, 0.17, 0.022), (1.72, 0.915, z), mad, 0.003)
    cols = [(0.55, 0.1, 0.07), (0.75, 0.52, 0.18), (0.1, 0.2, 0.32), (0.7, 0.64, 0.52), (0.16, 0.28, 0.2), (0.48, 0.22, 0.1), (0.62, 0.36, 0.3)]
    for z in (0.411, 0.751, 1.091):
        x = -0.72 if z > 0.5 else 9
        while x < -0.13:
            k = rnd.random()
            if k < 0.62:
                h = rnd.choice((0.05, 0.062, 0.075))
                carrete((x + 0.02, 0.9 + rnd.uniform(-0.02, 0.03), z), h, rnd.choice(cols))
                x += 0.052
            elif k < 0.8:
                frasco((x + 0.028, 0.915, z), rnd.uniform(0.028, 0.036), rnd.uniform(0.08, 0.13))
                x += 0.082
            else:
                x += 0.05
        x = 1.14
        while x < 2.2:
            if rnd.random() < 0.55:
                carrete((x + 0.02, 0.9, z), rnd.choice((0.05, 0.075)), rnd.choice(cols))
                x += 0.06
            else:
                frasco((x + 0.028, 0.915, z), 0.034, 0.12)
                x += 0.09
_CAR = {}

def torno(perfil, m, seg=40, nombre='Torno', liso=True):
    n = len(perfil)
    vs = [(r * math.cos(i * math.tau / seg), r * math.sin(i * math.tau / seg), z) for r, z in perfil for i in range(seg)]
    fs = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(n - 1) for i in range(seg)]
    return malla(nombre, vs, fs, m, liso)

def _mat_hilo(col):
    M = mat('HiloCarrete', col, 0.62)
    N = M.node_tree
    R = Red(N)
    b = N.nodes['Principled BSDF']
    t = R.nodo('ShaderNodeTexCoord')
    x = R.nodo('ShaderNodeSeparateXYZ')
    R.une(t.outputs['Object'], x.inputs[0])
    a = R.m('ARCTAN2', x.outputs[1], x.outputs[0])
    w = R.m('ADD', R.m('MULTIPLY', x.outputs[2], 4600), R.m('MULTIPLY', a, 3))
    h = R.m('ADD', R.m('SINE', w), R.m('MULTIPLY', R.ruido(t.outputs['Object'], 420, 2), 1.4))
    bu = R.nodo('ShaderNodeBump')
    bu.inputs['Distance'].default_value = 0.0004
    bu.inputs['Strength'].default_value = 0.8
    R.une(h, bu.inputs['Height'])
    R.une(bu.outputs[0], b.inputs['Normal'])
    mx = R.nodo('ShaderNodeMix', data_type='RGBA')
    R.une(R.m('MULTIPLY', R.rango(R.m('SINE', w), -1, 0.35), R.rango(R.ruido(t.outputs['Object'], 70, 3), 0.25, 0.7, 0.62, 1)), mx.inputs[0])
    mx.inputs[6].default_value = (*[c * 0.16 for c in col], 1)
    mx.inputs[7].default_value = (*[c * 0.82 for c in col], 1)
    R.une(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.72
    b.inputs['Sheen Weight'].default_value = 0.1
    return M

def carrete(loc=(0, 0, 0), alto=0.062, color=(0.75, 0.52, 0.18), rot=(0, 0, 0), lleno=1.0, simple=False):
    k = (round(alto, 4), tuple(color), lleno)
    if k not in _CAR or _CAR[k][0] not in bpy.data.meshes:
        H = alto
        r = H * 0.36
        q = r * 0.42
        mad = pbr('wood_table_worn', '1k', 4, 0.6, tinte=(1.9, 1.45, 1.0))
        t = 0.1 * H
        a = torno([(0, 0), (q * 0.45, 0), (r * 0.96, 0), (r, 0.02 * H), (r, t * 0.8), (r * 0.93, t), (q, t * 1.6), (q, H - t * 1.6), (r * 0.93, H - t), (r, H - t * 0.8), (r, H - 0.02 * H), (r * 0.96, H), (q * 0.5, H), (q * 0.42, H - 0.004), (0, H - 0.004)], mad, 44, 'Carrete')
        R = q + (r * 0.9 - q) * lleno
        b = torno([(q, t * 1.25), (R * 0.96, t * 1.35), (R, t * 2), (R * 1.015, H * 0.35), (R * 1.02, H * 0.5), (R * 1.01, H * 0.68), (R, H - t * 2), (R * 0.96, H - t * 1.35), (q, H - t * 1.25)], _mat_hilo(color), 44, 'HiloC')
        a.data.use_fake_user = b.data.use_fake_user = True
        _CAR[k] = (a.data.name, b.data.name)
        bpy.data.objects.remove(a)
        bpy.data.objects.remove(b)
    o = bpy.data.objects.new('Carrete', bpy.data.meshes[_CAR[k][0]])
    h = bpy.data.objects.new('HiloC', bpy.data.meshes[_CAR[k][1]])
    c = bpy.context.scene.collection
    c.objects.link(o)
    c.objects.link(h)
    h.parent = o
    o.location = loc
    o.rotation_euler = rot
    return o

def frasco(loc, r=0.03, h=0.11, color=(0.55, 0.42, 0.25)):
    v = mat('Vidrio', (0.8, 0.92, 0.9), 0.04, trans=1, ior=1.45)
    o = torno([(0, 0), (r * 0.9, 0), (r, 0.006), (r, h * 0.72), (r * 0.62, h * 0.84), (r * 0.6, h), (r * 0.54, h), (r * 0.55, h * 0.85), (r * 0.93, h * 0.71), (r * 0.93, 0.008), (0, 0.006)], v, 36, 'Frasco')
    o.location = loc
    q = torno([(0, 0.009), (r * 0.9, 0.01), (r * 0.9, h * 0.5), (0, h * 0.52)], mat('Botones', color, 0.4), 28, 'Dentro')
    q.location = loc
    t = torno([(0, h * 0.93), (r * 0.5, h * 0.93), (r * 0.56, h + 0.014), (0, h + 0.016)], mat('Corcho', (0.5, 0.33, 0.18), 0.9), 24, 'Tapon')
    t.location = loc
    return o

def vela(e, loc, alto=0.1, energia=5.5, radio=0.017, semilla=3, baja=None, viento=None, encendida=None):
    s = e.s
    cera = mat('Cera', (0.82, 0.66, 0.44), 0.42, sss=0.6, radio=(1, 0.6, 0.35), sesc=0.01)
    piv = bpy.data.objects.new('Vela', None)
    s.collection.objects.link(piv)
    piv.location = loc
    import random as _r
    rr = _r.Random(semilla)
    N = 40
    vs = []
    fs = []
    an = [0, 0.55, 0.8, 0.93, 1.0]
    for j, h in enumerate(an):
        for i in range(N):
            a = i * math.tau / N
            r = radio * (1 + 0.05 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, h * 3 + semilla))) + 0.1 * max(0, noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, semilla)))) * (1 - h * 0.3))
            vs.append((r * math.cos(a), r * math.sin(a), h + (0.02 * noise.noise(Vector((math.cos(a), math.sin(a), 7))) if j == 4 else 0)))
    for j in range(4):
        for i in range(N):
            fs.append((j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i))
    b = len(vs)
    for i in range(N):
        a = i * math.tau / N
        vs.append((radio * 0.55 * math.cos(a), radio * 0.55 * math.sin(a), 0.955))
    for i in range(N):
        fs.append((4 * N + i, 4 * N + (i + 1) % N, b + (i + 1) % N, b + i))
    fs.append(tuple((b + i for i in range(N))))
    c = malla('Cera', vs, fs, cera, True)
    c.parent = piv
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0011, depth=0.012, location=(0, 0, 0.004))
    m = bpy.context.object
    m.data.materials.append(mat('Pabilo', (0.02, 0.015, 0.012), 0.9))
    ar = bpy.data.objects.new('Punta', None)
    s.collection.objects.link(ar)
    ar.parent = piv
    m.parent = ar
    fl, L = llama((0, 0, 0.005), 0.034, energia, semilla, encendida, viento, 1.25)
    fl.parent = ar
    k = baja or [(1, alto)]
    for f in range(1, e.n + 1):
        v = k[0][1]
        for (a, x), (b_, y) in zip(k, k[1:]):
            if f >= a:
                v = mezcla(x, y, 1 - (1 - min(1, (f - a) / max(1, b_ - a))) ** 2)
        c.scale = (1, 1, v)
        ar.location = (0, 0, v * 0.955)
        c.keyframe_insert('scale', frame=f)
        ar.keyframe_insert('location', frame=f)
        if len(k) == 1:
            break
    pl = mat('Platillo', (0.55, 0.36, 0.14), 0.32, 1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.042, depth=0.006, location=(0, 0, 0.003))
    o = bpy.context.object
    o.data.materials.append(pl)
    o.parent = piv
    bv = o.modifiers.new('b', 'BEVEL')
    bv.width = 0.002
    bv.segments = 3
    e.vela = piv
    e.vela_luz = L
    return piv

def hilo(e, puntos, radio=0.0006, color=(1, 0.62, 0.18), brillo=0.6, nombre='Hilo'):
    M = mat('HiloOro', color, 0.35, 0.0, emision=(1, 0.5, 0.15), fuerza=brillo)
    cu = bpy.data.curves.new(nombre, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radio
    cu.bevel_resolution = 2
    cu.materials.append(M)
    o = bpy.data.objects.new(nombre, cu)
    e.s.collection.objects.link(o)
    p0 = puntos(1) if callable(puntos) else puntos
    sp = cu.splines.new('POLY')
    sp.points.add(len(p0) - 1)
    for q, p in zip(sp.points, p0):
        q.co = (*p, 1)
    if callable(puntos):
        for f in range(1, e.n + 1):
            for q, p in zip(sp.points, puntos(f)):
                q.co = (*p, 1)
                q.keyframe_insert('co', frame=f)
    return o

def nudo(e, loc=(0, 0, 0), r=0.0045, rot=(0, 0, 0), brillo=1.2, padre=None):
    N = 480
    T = np.linspace(0, math.tau, N, endpoint=False)
    P = np.stack((r * 0.42 * (np.sin(T) + 2 * np.sin(2 * T)), r * 0.42 * (np.cos(T) - 2 * np.cos(2 * T)), -r * 0.24 * np.sin(3 * T)), 1)
    d = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    a = np.cross(d, (0, 0, 1.0))
    a /= np.linalg.norm(a, axis=1)[:, None]
    b = np.cross(d, a)
    o = hilo(e, [(0, 0, 0), (0, 0, 0)], r * 0.062, (0.88, 0.48, 0.11), brillo * 0.55, nombre='Nudo')
    cu = o.data
    cu.splines.clear()
    for k in range(3):
        f = T * 40 + k * math.tau / 3
        Q = P + (a * np.cos(f)[:, None] + b * np.sin(f)[:, None]) * r * 0.056
        sp = cu.splines.new('POLY')
        sp.points.add(N - 1)
        sp.points.foreach_set('co', np.c_[Q, np.ones(N)].astype('f4').ravel())
        sp.use_cyclic_u = True
    m = cu.materials[0] = cu.materials[0].copy()
    Z = m.node_tree
    q = Z.nodes['Principled BSDF']
    q.inputs['Metallic'].default_value = 0.6
    q.inputs['Roughness'].default_value = 0.32
    l = Z.nodes.new('ShaderNodeLayerWeight')
    l.inputs[0].default_value = 0.45
    c = Z.nodes.new('ShaderNodeValToRGB')
    c.color_ramp.elements[0].color = (0.26, 0.105, 0.017, 1)
    c.color_ramp.elements[1].position = 0.75
    c.color_ramp.elements[1].color = (0.035, 0.0065, 0.0006, 1)
    Z.links.new(l.outputs['Facing'], c.inputs[0])
    Z.links.new(c.outputs[0], q.inputs['Emission Color'])
    o.location = loc
    o.rotation_euler = rot
    if padre:
        o.parent = padre
    return o

def cuelga(a, b, largo, k=14):
    a, b = (Vector(a), Vector(b))
    d = (b - a).length
    f = math.sqrt(max(0, largo ** 2 - d ** 2) * 3 / 8) if largo > d else 0
    return [a.lerp(b, i / (k - 1)) - Vector((0, 0, 4 * f * (i / (k - 1)) * (1 - i / (k - 1)))) for i in range(k)]

def cae(e, o, f0, p0, v0, piso=0.0, rebote=0.35, giro=(6, 4, 3), radio=0.004, roce=0.7, dt=1 / 24):
    p, v = (Vector(p0), Vector(v0))
    w = Vector(giro)
    r = Vector(o.rotation_euler)
    o.location = p
    o.keyframe_insert('location', frame=max(1, f0))
    o.keyframe_insert('rotation_euler', frame=max(1, f0))
    for f in range(f0 + 1, e.n + 1):
        for _ in range(4):
            v.z -= 9.81 * dt / 4
            p += v * dt / 4
            r += w * dt / 4
            if p.z < piso + radio and v.z < 0:
                p.z = piso + radio
                v.z = -v.z * rebote
                v.x *= roce
                v.y *= roce
                w *= 0.55
                if abs(v.z) < 0.12:
                    v.z = 0
        o.location = p
        o.rotation_euler = r
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('rotation_euler', frame=f)
        if v.length < 0.004 and p.z <= piso + radio + 0.0005:
            break

def polvareda(e, f0, centro, n=130, fuerza=0.35, semilla=5, color=(0.75, 0.62, 0.48), radio=0.0009, dura=46):
    rnd = random.Random(semilla)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
    b = bpy.context.object
    me = b.data
    me.materials.append(mat('Polvo', color, 0.9))
    bpy.data.objects.remove(b)
    for i in range(n):
        o = bpy.data.objects.new('p', me)
        e.s.collection.objects.link(o)
        o.visible_shadow = False
        a = rnd.random() * math.tau
        ve = fuerza * (0.3 + rnd.random())
        v = Vector((math.cos(a) * ve, math.sin(a) * ve * 0.8, rnd.random() * fuerza * 0.75))
        p = Vector(centro) + Vector((math.cos(a) * 0.02, math.sin(a) * 0.02, 0.002))
        r = radio * (0.35 + rnd.random() ** 3 * 1.6)
        o.scale = (0,) * 3
        o.keyframe_insert('scale', frame=max(1, f0 - 1))
        for f in range(f0, min(e.n, f0 + dura) + 1):
            t = (f - f0) / dura
            v *= 0.86
            v.z -= 0.0022
            p = p + v / 24 + noise.noise_vector(Vector((p.x * 9, p.y * 9, f * 0.03 + i))) * 0.0006
            p.z = max(p.z, 0.0006)
            o.location = p
            o.scale = (r * (1 - t ** 3),) * 3
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('scale', frame=f)

def nube(e, P, R, m, nombre='Nube', sub=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1)
    b = bpy.context.object
    v = np.array([tuple(x.co) for x in b.data.vertices])
    c = np.array([tuple(q.vertices) for q in b.data.polygons])
    bpy.data.objects.remove(b)
    F, M = R.shape
    k = len(v)
    V = (P[:, :, None, :] + v[None, None] * R[:, :, None, None]).reshape(F, M * k, 3)
    o = malla(nombre, V[0].tolist(), (c[None] + np.arange(M)[:, None, None] * k).reshape(-1, 3).tolist(), m, True)
    dr = os.path.join(RAIZ, 'salida', 'sim')
    os.makedirs(dr, exist_ok=True)
    e.s['_n'] = e.s.get('_n', 0) + 1
    r = f"{dr}/{os.environ.get('PLANO', 'X')}_cosido_nube{e.s['_n']}_{os.getpid()}.pc2"
    import atexit
    atexit.register(lambda: os.path.exists(r) and os.remove(r))
    g_pc2(r, V)
    a = o.modifiers.new('Cache', 'MESH_CACHE')
    a.cache_format = 'PC2'
    a.filepath = r
    a.frame_start = 1
    a.interpolation = 'LINEAR'
    a.forward_axis = 'POS_Y'
    a.up_axis = 'POS_Z'
    o.visible_shadow = False
    o.visible_diffuse = False
    return o

def estela(e, g, ritmo=2.6, vida=(20, 46), radio=0.00036, semilla=8, brillo=14, piso=0.001, extra=()):
    rnd = np.random.default_rng(semilla)
    pa = []
    ant = None
    pend = 0
    for f in range(-20, e.n + 1):
        ff = max(1, f)
        M = g.mat[ff]['base']
        o = np.array(g.boca[ff - 1])
        v = (o - ant) * 24 if ant is not None and ff not in e.cortes else np.zeros(3)
        ant = o
        br = g.hist[ff - 1]['br'] * (1 - g.hist[ff - 1]['vacio'])
        pend += ritmo * br * (0.35 + min(2.4, np.linalg.norm(v) * 2.2))
        ex = 0
        for t, c, fz in extra:
            if e.f(t) == f:
                ex += c
        k = int(pend)
        pend -= k
        for j in range(k + ex):
            q = rnd.normal(0, 1, 3)
            p = o + rnd.normal(0, 0.013, 3)
            d = np.array(M.to_3x3() @ Vector((0, -1, 0)))
            pa.append([f, rnd.integers(*vida), p, v * rnd.uniform(0.1, 0.55) + d * rnd.uniform(0.02, 0.16) + q * (0.03 if j < k else 0.22), radio * (0.35 + rnd.random() ** 4 * 2.4), rnd.random() * 99])
    N = len(pa)
    P = np.zeros((e.n, N, 3), 'f4')
    R = np.zeros((e.n, N), 'f4')
    for i, (f0, L, p, v, r, se) in enumerate(pa):
        p = p.copy()
        v = v.copy()
        for f in range(f0, min(e.n, f0 + L) + 1):
            t = (f - f0) / L
            w = noise.noise_vector(Vector((p[0] * 7, p[1] * 7, p[2] * 7 + f * 0.012)))
            v = v * 0.9 + np.array(w) * 0.03 + np.array((0, 0, 0.0035))
            p = p + v / 24
            p[2] = max(p[2], piso)
            if f >= 1:
                P[f - 1, i] = p
                R[f - 1, i] = r * min(1, t * 8) * (1 - t) ** 0.8 * (0.75 + 0.45 * math.sin(f * 0.9 + se))
    k = np.array([q[4] for q in pa]) > radio * 1.1
    m = mat('PolvoLuz', (1, 0.6, 0.25), 0.5, emision=(1, 0.5, 0.16), fuerza=brillo)
    return nube(e, P, R, m, 'Estela')

def gota(e, t, en, desde=0.34, r=0.0045, color=(0.75, 0.42, 0.1)):
    m = mat('Aceite', color, 0.03, trans=0.9, ior=1.46)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=32, ring_count=20)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    o.data.materials.append(m)
    ff = e.f(t)
    T = int(round(math.sqrt(2 * desde / 9.81) * 24))
    o.scale = (0,) * 3
    o.keyframe_insert('scale', frame=1)
    for f in range(max(1, ff - T - 5), min(e.n, ff + 1) + 1):
        k = f - (ff - T)
        z = desde - 0.5 * 9.81 * (max(0, k) / 24) ** 2
        o.location = Vector(en) + Vector((0, 0, max(z, 0)))
        g = min(1, (k + 5) / 5)
        o.scale = (g * 0.95, g * 0.95, g * (1.0 + min(0.5, max(0, k) * 0.05))) if f <= ff else (0, 0, 0)
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('scale', frame=f)
    constante(o, {ff + 1} | e.cortes)
    return o
