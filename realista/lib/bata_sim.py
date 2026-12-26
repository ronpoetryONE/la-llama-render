from telas_sim import *

def patron_bata(largo=0.98, h=0.0125):
    H = largo
    hom = (0.232, H - 0.035)
    cue = (0.082, H + 0.005)
    d = Vector((math.cos(math.radians(-62)), math.sin(math.radians(-62))))
    pe = Vector((d.y, -d.x))
    ML = 0.6
    W = 0.128
    ax = (0.283, H - 0.235)
    ce = (hom[0] + d.x * ML, hom[1] + d.y * ML)
    ci = (ce[0] + pe.x * W, ce[1] + pe.y * W)
    dob = (0.315, 0)
    lado = muestrea([dob, (0.285, H * 0.3), ax], h)
    man1 = muestrea([ax, (ax[0] + (ci[0] - ax[0]) * 0.12, ax[1] + (ci[1] - ax[1]) * 0.06), ci], h)
    puno = muestrea([ci, ce], h)
    man2 = muestrea([ce, (hom[0] + d.x * 0.12 + 0.006, hom[1] + d.y * 0.12 + 0.006), (hom[0] + 0.02, hom[1] - 0.018), hom], h)
    hb = muestrea([hom, cue], h)
    der = lado + man1[1:] + puno[1:] + man2[1:] + hb[1:]
    ns = len(der)
    costura = [True] * len(der)
    i0 = len(lado) + len(man1) - 2
    i1 = i0 + len(puno) - 1
    for i in range(i0 + 1, i1):
        costura[i] = False
    cu_b = muestrea(curva(cue, (0.05, H - 0.018), (0, H - 0.02)), h)[1:-1]
    izq = [(-x, y) for x, y in der[::-1]]
    baj = muestrea([(-dob[0], 0), (dob[0], 0)], h)[1:-1]
    esp = der + cu_b + [(0, H - 0.02)] + [(-x, y) for x, y in cu_b[::-1]] + izq + baj
    m_e = costura + [False] * (2 * len(cu_b) + 1) + costura[::-1] + [False] * len(baj)
    ab = 0.006
    cu_f = muestrea(curva(cue, (0.06, H - 0.16), (ab, H - 0.36)), h)[1:]
    ce_f = muestrea([(ab, H - 0.36), (ab, 0)], h)[1:]
    bj = muestrea([(ab, 0), dob], h)[1:-1]
    fd = der + cu_f + ce_f + bj
    m_f = costura + [False] * (len(cu_f) + len(ce_f) + len(bj))
    return (esp, m_e, fd, m_f, dict(ns=ns, cb=len(cu_b), cf=len(cu_f), cen=len(ce_f)))

def bata(largo=0.98, h=0.0135, cuadros=170):
    nueva(1)
    H = largo
    V = []
    C = []
    m = 40
    k = 12

    def per(t):
        x = t * 0.205
        return (Vector((x, 0, -0.075 - 0.052 * abs(t) ** 1.5)), 0.013 + 0.012 * abs(t) ** 2)
    for i in range(m + 1):
        c, r = per(2 * i / m - 1)
        for j in range(k):
            a = 2 * math.pi * j / k
            V.append((c.x, c.y + r * 1.15 * math.cos(a), c.z + r * math.sin(a)))
    C = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(m) for j in range(k)] + [tuple(range(k))[::-1], tuple((m * k + j for j in range(k)))]
    choca(malla('Percha', V, C, None, True), 0.004, 45)
    esp, me, fd, mf, inf = patron_bata(largo, h)
    Pe, Te = triangula(esp, h, 3)
    Pf, Tf = triangula(fd, h, 9)
    clave = {}
    V = []
    UV = []
    cap = []
    B0 = np.array([p for p, q in zip(esp, me) if q])

    def pon(x, y, lado, d):
        g = 0.045 * min(1, d / 0.07) ** 0.5
        z = y - H - 0.052 - 0.03 + 0.004
        return (x, lado * g, z)

    def agrega(P, T, mm, lado):
        idx = []
        for i, (x, y) in enumerate(P):
            cos = i < len(mm) and mm[i]
            q = (round(x, 5), round(y, 5))
            if cos and q in clave:
                idx.append(clave[q])
                continue
            j = len(V)
            V.append(pon(x, y, lado, 0 if cos else float(np.hypot(*(B0 - np.array((x, y))).T).min())))
            UV.append((x, y))
            cap.append(0 if lado > 0 else 1)
            if cos:
                clave[q] = j
            idx.append(j)
        return (idx, [tuple((idx[i] for i in t)) for t in T])
    ie, ce = agrega(Pe, Te, me, 1)
    id_, cd = agrega(Pf, Tf, mf, -1)
    ii, ci = agrega([(-x, y) for x, y in Pf], Tf, mf, -1)
    ns, cb = (inf['ns'], inf['cb'])
    cuello = ii[ns - 1:ns + inf['cf']][::-1] + [ie[k] for k in range(ns + 2 * cb, ns - 1, -1)] + id_[ns - 1:ns + inf['cf']]
    o = malla('Bata', V, [t[::-1] for t in ce] + cd + [t[::-1] for t in ci], None, True)
    for v in o.data.vertices:
        v.co += noise.noise_vector(v.co * 9 + Vector((4, 4, 4))) * 0.01
    tela(o, 0.16, 20, 0.9, 8, True, 0, 2, 0.005, 0, 8)
    v = correr(o, cuadros)
    guardar('bata', v, o, UV, dict(capa=np.array(cap, np.int8), cuello=np.array(cuello, np.int32), largo=np.float32(H)))
if __name__ == '__main__':
    bata(cuadros=int(sys.argv[1]) if len(sys.argv) > 1 else 170)
