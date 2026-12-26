from nucleo import *
import numpy as np
G = 48

def _campo(semilla):
    r = np.random.default_rng(semilla)
    k = np.fft.fftfreq(G) * G
    kx, ky, kz = np.meshgrid(k, k, k, indexing='ij')
    kk = np.sqrt(kx ** 2 + ky ** 2 + kz ** 2)
    f = np.exp(-((kk - 3.2) / 2.2) ** 2) * (kk > 0) / (1 + kk * 0.25)
    A = [np.fft.fftn(r.standard_normal((G,) * 3)) * f for _ in range(3)]
    i2 = 1j
    u = np.fft.ifftn(i2 * (ky * A[2] - kz * A[1])).real
    v = np.fft.ifftn(i2 * (kz * A[0] - kx * A[2])).real
    w = np.fft.ifftn(i2 * (kx * A[1] - ky * A[0])).real
    F = np.stack([u, v, w], -1)
    return (F / F.std()).astype(np.float32)

def _lee(F, p):
    q = np.mod(p, G)
    i = q.astype(np.int32)
    f = (q - i).astype(np.float32)
    i %= G
    j = (i + 1) % G
    g = 1 - f
    F_ = F.reshape(-1, 3)
    s = lambda a, b, c: F_[(a * G + b) * G + c]
    X, Y, Z = i.T
    X1, Y1, Z1 = j.T
    fx, fy, fz = f.T[..., None]
    gx, gy, gz = g.T[..., None]
    return gx * (gy * (gz * s(X, Y, Z) + fz * s(X, Y, Z1)) + fy * (gz * s(X, Y1, Z) + fz * s(X, Y1, Z1))) + fx * (gy * (gz * s(X1, Y, Z) + fz * s(X1, Y, Z1)) + fy * (gz * s(X1, Y1, Z) + fz * s(X1, Y1, Z1)))

def _gauss(im, s):
    if s <= 0.2:
        return im
    r = int(3 * s) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    k /= k.sum()
    for ax in (0, 1):
        im = np.apply_along_axis(lambda m: np.convolve(m, k, 'same'), ax, im) if False else _conv(im, k, ax)
    return im

def _conv(im, k, ax):
    r = len(k) // 2
    P = np.pad(im, [(r, r) if a == ax else (0, 0) for a in (0, 1)])
    o = np.zeros_like(im)
    for i, w in enumerate(k):
        o += w * (P[i:i + im.shape[0]] if ax == 0 else P[:, i:i + im.shape[1]])
    return o

def hilos(cuadro, fuentes, ancho, alto, W=360, vida=108, puntos=170, sube=0.155, turb=0.085, escala=0.05, semilla=1, trenza=0, abre=1.0, _F={}):
    F = _F.setdefault(semilla, _campo(semilla))
    H = int(W * alto / ancho)
    S = 4
    dt = 1 / 24
    h = dt / S
    P = np.zeros((0, 3), np.float32)
    E = np.zeros(0, np.float32)
    Q = np.zeros(0, np.int32)
    K = np.zeros(0, np.float32)
    r = np.random.default_rng(semilla + 50)
    base = [r.random(puntos) * 2 * np.pi for _ in fuentes]
    peso = [0.35 + r.random(puntos) ** 2 for _ in fuentes]
    for t in range(cuadro - vida, cuadro + 1):
        for sb in range(S):
            T = (t + sb / S) * dt
            for q, (x, y, ra) in enumerate(fuentes):
                a = base[q]
                rr = ra * (0.3 + 0.32 * np.sin(a * 2 + T * 1.1 + q * 2) + 0.3 * np.sin(a * 3 - T * 0.7 + q))
                cx = x + ra * 0.25 * math.sin(T * 0.9 + q * 2)
                az = np.random.default_rng((semilla, t * S + sb + 100000, q)).random(len(a)) * sube * h
                pp = np.stack([cx + rr * np.cos(a + T * 0.35), y + rr * np.sin(a + T * 0.35), az], -1).astype(np.float32)
                P = np.concatenate([P, pp])
                E = np.concatenate([E, np.full(len(a), T, np.float32)])
                Q = np.concatenate([Q, np.full(len(a), q, np.int32)])
                K = np.concatenate([K, peso[q] * (0.55 + 0.45 * math.sin(T * 1.7 + q * 1.9) * math.sin(T * 0.63 + q))])
        z = P[:, 2]
        s = np.clip(z / alto, 0, 1.2)
        v = _lee(F, P / escala * 15 + np.array([3 + T * 1.1, 7 + T * 0.7, 11 - T * 2.2], np.float32))
        v2 = _lee(F, P / (escala * 2.6) * 15 + np.array([13 + T * 0.5, 21, 5 - T * 0.8], np.float32))
        am = turb * np.clip(z / 0.05, 0.05, 1) * (0.55 + 0.75 * s)
        d = (v * 0.55 * np.clip(z / 0.09, 0.15, 1)[:, None] + v2 * 0.75) * am[:, None] * abre
        d[:, 2] = d[:, 2] * 0.35 + sube * (0.75 + 0.5 * np.clip(z / 0.1, 0, 1))
        if trenza and len(fuentes) == 2:

            def eje(q):
                sv = np.clip((q - 0.04) / 0.3, 0, 1)
                sv = sv * sv * (3 - 2 * sv)
                f = 6.4 * q - 0.25 - T * 0.02 + Q * np.pi
                xc = sum((f_[0] for f_ in fuentes)) / 2
                x0 = np.where(Q == 0, fuentes[0][0], fuentes[1][0])
                return (x0 * (1 - sv) + (xc + trenza * np.cos(f)) * sv, trenza * np.sin(f) * sv)
            (xa, ya), (xb, yb) = (eje(s), eje(s + 0.02))
            vz = d[:, 2] / (alto * 0.02)
            d[:, 0] += (xb - xa) * vz
            d[:, 1] += (yb - ya) * vz
        P = P + d.astype(np.float32) * h
    ed = (T - E) / dt
    pe = K * np.clip(ed / 6, 0, 1) * np.clip((1 - ed / vida) * 1.6, 0, 1) * np.clip((alto * 0.97 - P[:, 2]) / (alto * 0.35), 0, 1)
    o = np.zeros((H, W), np.float32)
    px = (P[:, 0] / ancho + 0.5) * W
    py = P[:, 2] / alto * H
    ef = np.clip(ed / vida, 0, 1) * 4
    for b in range(4):
        wb = np.clip(1 - abs(ef - b), 0, 1) if b < 3 else np.clip(ef - 2, 0, 1)
        m = (wb > 0) & (px >= 1) & (px < W - 2) & (py >= 0) & (py < H - 2)
        x, y, p = (px[m], py[m], (pe * wb)[m])
        i, j = (x.astype(int), y.astype(int))
        fx, fy = (x - i, y - j)
        im = np.zeros(H * W, np.float32)
        for di, dj, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            im += np.bincount((j + dj) * W + i + di, w * p, H * W).astype(np.float32)
        o += _gauss(im.reshape(H, W), (1.1, 1.7, 2.8, 4.6)[b] * W / 360)
    o += 0.35 * _gauss(o, 7 * W / 360)
    bx = np.clip(np.minimum(np.arange(W), W - 1 - np.arange(W)) / (W * 0.08), 0, 1)
    return o * bx[None] / (puntos * S) * (W / 360) ** 1 * 60

def tarjeta(loc, ancho, alto, fuentes, cam=None, color=(1, 0.8, 0.55), fuerza=1.0, densidad=1.0, **kw):
    W = kw.pop('W', 360)
    H = int(W * alto / ancho)
    im = bpy.data.images.new('Vapor', W, H, float_buffer=True, is_data=True)
    M = bpy.data.materials.new('Vapor')
    M.use_nodes = True
    N = M.node_tree
    N.nodes.remove(N.nodes['Principled BSDF'])
    o = N.nodes['Material Output']
    t = N.nodes.new('ShaderNodeTexImage')
    t.image = im
    t.extension = 'CLIP'
    tc = N.nodes.new('ShaderNodeTexCoord')
    N.links.new(tc.outputs['UV'], t.inputs[0])
    e = N.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*color, 1)
    k = N.nodes.new('ShaderNodeMath')
    k.operation = 'MULTIPLY'
    k.inputs[1].default_value = fuerza
    N.links.new(t.outputs[0], k.inputs[0])
    N.links.new(k.outputs[0], e.inputs[1])
    tr = N.nodes.new('ShaderNodeBsdfTransparent')
    ad = N.nodes.new('ShaderNodeAddShader')
    N.links.new(tr.outputs[0], ad.inputs[0])
    N.links.new(e.outputs[0], ad.inputs[1])
    N.links.new(ad.outputs[0], o.inputs['Surface'])
    ob = malla('Vapor', [(-ancho / 2, 0, 0), (ancho / 2, 0, 0), (ancho / 2, 0, alto), (-ancho / 2, 0, alto)], [(0, 1, 2, 3)], M)
    l = ob.data.uv_layers.new(name='UV')
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        l.data[i].uv = q
    ob.location = loc
    ob.visible_shadow = False
    ob.visible_diffuse = False
    hecho = {}

    def pinta(sc, dg=None):
        f = sc.frame_current
        if hecho.get('f') == f:
            return
        hecho['f'] = f
        d = 1 - np.exp(-hilos(f, fuentes, ancho, alto, W, **kw) * densidad)
        px = np.ones((H, W, 4), np.float32)
        px[..., :3] = d[..., None]
        im.pixels.foreach_set(px.ravel())
        im.update()
        im.update_tag()
    bpy.app.handlers.frame_change_pre.append(pinta)
    if cam:
        for f in range(1, bpy.context.scene.frame_end + 1, 4):
            bpy.context.scene.frame_current = f
            p = cam.matrix_world.translation
        c = ob.constraints.new('LOCKED_TRACK')
        c.target = cam
        c.track_axis = 'TRACK_NEGATIVE_Y'
        c.lock_axis = 'LOCK_Z'
    return (ob, k.inputs[1])
if __name__ == '__main__':
    import sys, time
    from PIL import Image
    t = time.time()
    L = []
    for f in (100, 104, 108):
        d = 1 - np.exp(-hilos(f, [(-0.086, 0, 0.023), (0.086, 0.0, 0.023)], 0.34, 0.27, W=620, trenza=0.03, semilla=3))
        L.append(d[::-1])
    print(time.time() - t)
    Image.fromarray((np.concatenate(L, 1) ** 0.7 * 255).clip(0, 255).astype(np.uint8)).save(sys.argv[1])
