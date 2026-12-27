"""Siluetas originales y articuladas: se arman por unión de volúmenes y se suavizan, por eso pueden moverse."""
from motor import *
from shapely.geometry import Polygon, MultiPolygon, Point
from shapely.ops import unary_union
def cap(p, q, r1, r2=None):
    r2 = r1 if r2 is None else r2; return unary_union([Point(*p).buffer(r1, 12), Point(*q).buffer(r2, 12)]).convex_hull
def pol(*P, suave=True): return Polygon(curva(P, True, 8) if suave else P).buffer(0)
def une(L, r=.05):
    g = unary_union([x.buffer(0) for x in L]).buffer(r, 8).buffer(-2 * r, 8).buffer(r, 8)
    if isinstance(g, MultiPolygon): g = max(g.geoms, key=lambda x: x.area)
    return alisa(np.array(g.exterior.coords)[:-1])
def alisa(P, paso=.022, sig=1.6):
    """contorno cerrado, muestreado parejo y suavizado: sin esquinas de polígono"""
    from scipy.ndimage import gaussian_filter1d
    q = np.vstack([P, P[:1]]); n = max(40, int(largo(q)[-1] / paso)); return gaussian_filter1d(res(q, n + 1)[:-1], sig, axis=0, mode="wrap")
def codo(a, b, l1, l2, signo=1):
    """articulación intermedia de un miembro de largos l1, l2 entre a y b"""
    a, b = A(*a), A(*b); d = b - a; D = min(np.linalg.norm(d), (l1 + l2) * .999) + 1e-9; e = d / np.linalg.norm(d)
    x = (l1 ** 2 - l2 ** 2 + D * D) / (2 * D); h = math.sqrt(max(0, l1 ** 2 - x * x)); return a + e * x + A(-e[1], e[0]) * h * signo, a + e * D

# ---------- estatua: figura con manto que sostiene una esfera en alto (alto total 4) ----------
@functools.lru_cache(None)
def estatua():
    m = [pol((-.40, 3.02), (-.16, 3.14), (.16, 3.14), (.42, 3.04), (.40, 2.72), (.29, 2.36), (.33, 2.02), (.43, 1.72), (-.38, 1.72), (-.31, 2.05), (-.27, 2.38), (-.38, 2.72)),
         cap((0, 3.1), (.02, 3.36), .115, .10), pol((-.17, 3.62), (-.13, 3.78), (.03, 3.86), (.18, 3.78), (.215, 3.60), (.185, 3.44), (.09, 3.32), (.0, 3.33), (-.12, 3.44)),
         Point(-.20, 3.70).buffer(.115),
         # brazo en alto
         cap((.36, 2.97), (.74, 3.30), .115, .09), cap((.74, 3.30), (.66, 3.86), .085, .06), cap((.66, 3.86), (.69, 3.98), .065, .055),
         # brazo recogido
         cap((-.37, 2.94), (-.55, 2.42), .115, .09), cap((-.55, 2.42), (-.16, 2.14), .085, .065),
         # manto
         pol((-.37, 1.95), (.40, 1.98), (.50, 1.35), (.52, .7), (.60, .08), (.52, .0), (-.50, .0), (-.58, .08), (-.46, .7), (-.42, 1.35)),
         pol((-.60, 2.42), (-.42, 2.30), (-.36, 1.7), (-.52, 1.02), (-.70, .86), (-.76, 1.3), (-.66, 1.9))]
    C = une(m, .035)
    I = [curva(p) for p in (
        [(-.34, 2.98), (-.05, 2.62), (.30, 2.18), (.40, 1.9)], [(-.20, 3.08), (.08, 2.80), (.34, 2.46)],
        [(-.30, 2.02), (0, 1.90), (.38, 1.98)], [(.36, 1.95), (.10, 1.40), (.02, .7), (.05, .05)], [(.40, 1.80), (.27, 1.2), (.26, .6), (.32, .06)],
        [(-.10, 1.90), (-.16, 1.3), (-.18, .7), (-.24, .05)], [(-.54, 2.28), (-.52, 1.8), (-.62, 1.3), (-.62, .95)],
        [(-.17, 3.60), (-.06, 3.70), (.08, 3.735), (.20, 3.66)], [(-.13, 3.74), (.02, 3.79), (.17, 3.75)], [(-.27, 3.62), (-.17, 3.66), (-.13, 3.76)])]
    return C, I, A(.71, 4.18)
def dib_estatua(x, y, e=1., col=CREMA, op=1., w=2.4, rel=SOMBRA, rop=1., int_=1., esf=1., f=1., t=0):
    C, I, E = estatua(); k = lambda P: mov(P, x, y, e); r = []
    r.append(linea(k(C), col, 0, 0, rel=rel, rop=rop * op, cerrada=True))
    r += traza(k(np.vstack([C, C[:1]])), f, col, w, op)
    for c in I: r += traza(k(c), f, col, w * .55, op * .6 * int_)
    if esf > 0: r += [disco(k([E])[0], .17 * e, ORO, .22 * esf * op), aro(k([E])[0], .17 * e, ORO, w * .8, op * esf)]
    return r

# ---------- persona de perfil, articulada (alto 4, mira a la derecha) ----------
def cabeza(tipo, o, g=0.):
    """volúmenes de la cabeza de perfil con centro en o"""
    k = lambda P: mov(P, g=g) + o; P = lambda L: Polygon(curva(k(np.array(L)), True, 7)).buffer(0)
    r = [P([(-.215, .0), (-.225, .12), (-.15, .245), (-.01, .295), (.115, .265), (.185, .185), (.205, .10), (.193, .062), (.235, .02), (.292, -.042), (.272, -.066), (.218, -.072),
            (.238, -.104), (.214, -.124), (.230, -.150), (.204, -.178), (.218, -.225), (.170, -.268), (.08, -.245), (.0, -.19), (-.10, -.16), (-.18, -.10)])]
    if tipo == "aristoteles":   # barba plena y pelo corto rizado
        r.append(P([(-.13, .0), (-.02, -.10), (.12, -.085), (.20, -.092), (.262, -.11), (.248, -.165), (.272, -.24), (.235, -.36), (.15, -.445), (.05, -.40), (-.05, -.29), (-.13, -.15)]))
        for a in np.linspace(.62, 3.95, 11): r.append(Point(*k((-.02 + .222 * math.cos(a), .055 + .232 * math.sin(a)))).buffer(.05))
    if tipo == "maturana":      # frente alta, pelo atrás, barba corta
        r.append(P([(.02, -.10), (.12, -.13), (.20, -.09), (.250, -.105), (.236, -.16), (.246, -.235), (.20, -.315), (.10, -.315), (.0, -.225)]))
        r.append(P([(-.08, .262), (-.20, .225), (-.285, .10), (-.295, -.04), (-.25, -.165), (-.15, -.185), (-.12, .0)]))
    if tipo == "observador":    # pelo corto
        r.append(P([(-.10, -.10), (-.235, -.06), (-.265, .10), (-.20, .27), (-.02, .335), (.15, .30), (.205, .20), (.10, .21), (-.02, .14)]))
    if tipo == "escultor":      # pelo recogido
        r += [Point(*k((-.255, .135))).buffer(.088), P([(-.20, .20), (-.02, .325), (.14, .285), (.175, .20), (.02, .15), (-.10, -.06), (-.23, .0)])]
    return r
def funde(C, cz):
    g = unary_union([Polygon(C).buffer(0)] + cz).buffer(.012, 6).buffer(-.024, 6).buffer(.012, 6)
    if isinstance(g, MultiPolygon): g = max(g.geoms, key=lambda x: x.area)
    return alisa(np.array(g.exterior.coords)[:-1], .012, 1.3)
def persona(tipo, mano1=(.95, 2.6), mano2=(.35, 1.9), incl=0., cab=0., paso=.12, codo1=-1, codo2=-1):
    """devuelve contorno del cuerpo, contorno del brazo cercano, líneas internas y ojo/anteojos"""
    h = A(math.sin(incl) * 1.25, 0); hom = A(.0, 3.02) + h; cad = A(0, 1.85); cb = A(.10, 3.58) + h * 1.25
    m = [cap(cad, hom - A(.02, .16), .26, .27), cap(hom + A(.0, -.02), cb + A(-.07, -.20), .125, .105)] 
    cz = cabeza(tipo, cb, cab)
    lin = []
    if tipo == "aristoteles":   # himatión hasta los tobillos
        m += [pol((-.30, 2.95) + h, (-.12, 3.13) + h, (.16, 3.08) + h, (.30, 2.75) + h, (.33, 2.0), (.37, 1.2), (.42, .25), (.36, .10), (-.36, .10), (-.45, .3), (-.42, 1.2), (-.36, 2.1)),
              cap((.16, .12), (.42, .06), .07, .045), cap((-.2, .12), (.06, .06), .07, .045)]
        lin += [[(-.26, 2.98) + h, (.05, 2.55) + h * .7, (.30, 2.15)], [(-.32, 2.65) + h, (-.02, 2.2), (.32, 1.75)], [(-.36, 2.2), (-.1, 1.7), (.30, 1.3)], [(.10, 1.5), (.13, .9), (.10, .2)], [(-.20, 1.75), (-.24, 1.0), (-.20, .2)], [(.26, 1.2), (.28, .7), (.27, .2)]]
    elif tipo == "escultor":    # túnica corta y piernas
        m += [pol((-.29, 2.95) + h, (.0, 3.1) + h, (.27, 2.9) + h, (.30, 2.2), (.40, 1.22), (-.40, 1.22), (-.31, 2.2))]
        for q, d in ((-paso - .1, 0), (paso + .12, .03)):
            m += [cap((q * .5, 1.4), (q * .9 + .05, .78), .15, .105), cap((q * .9 + .05, .78), (q, .14), .10, .06), cap((q, .08), (q + .24, .05), .065, .04)]
        lin += [[(-.29, 2.02), (.0, 1.95), (.29, 2.02)], [(-.12, 1.93), (-.16, 1.6), (-.18, 1.26)], [(.10, 1.93), (.13, 1.6), (.17, 1.26)], [(-.2, 2.95) + h, (.03, 2.6) + h * .6, (.22, 2.3)]]
    else:                       # Maturana: saco y pantalón
        m += [pol((-.31, 2.95) + h, (-.08, 3.10) + h, (.16, 3.06) + h, (.30, 2.75) + h, (.31, 2.2), (.33, 1.52), (-.33, 1.52), (-.34, 2.2))]
        for q in (-paso, paso + .05): m += [cap((q * .4, 1.6), (q * .9, .85), .165, .125), cap((q * .9, .85), (q, .14), .12, .085), cap((q - .02, .07), (q + .25, .05), .07, .045)]
        lin += [[(.13, 3.0) + h, (.22, 2.6) + h * .6, (.18, 2.05), (.22, 1.56)], [(.13, 3.0) + h, (.05, 2.8) + h * .7, (.20, 2.5) + h * .4]]
    ho = hom + A(.02, -.10)
    c1, p1 = codo(ho, mano1, .62, .62, codo1); c2, p2 = codo(ho, mano2, .62, .62, codo2)
    m2 = [cap(ho, c2, .115, .088), cap(c2, p2, .082, .056), cap(p2, p2 + (p2 - c2) * .16, .062, .04)]
    br = une([cap(ho, c1, .125, .092), cap(c1, p1, .088, .058), cap(p1, p1 + (p1 - c1) * .20, .062, .034), cap(p1, p1 + mov((p1 - c1) * .13, g=.75), .035, .022)], .015)
    d = np.linalg.norm(br - ho, axis=1) > .175; j = int(np.argmax(d & ~np.roll(d, 1))); ba = np.roll(br, -j, 0)[:int(d.sum())]   # el hombro queda abierto
    oj = [mov(circ((.12, .045), .062, 24), g=cab) + cb, mov(A([.06, .055], [-.12, .07]), g=cab) + cb] if tipo == "maturana" else []
    return dict(cuerpo=funde(une(m + m2, .045), cz), brazo=br, borde=ba, lin=[curva(np.array([A(*p) for p in l])) for l in lin], ojo=oj, mano=p1, mano2=p2, cabeza=cb)
def dib_persona(P, x, y, e=1., espejo=False, col=CREMA, op=1., w=2.4, rel=SOMBRA, f=1., rop=1.):
    k = lambda q: mov(q, x, y, e, ex=-e if espejo else e); c = lambda q: np.vstack([q, q[:1]])
    r = [linea(k(P["cuerpo"]), col, 0, 0, rel=rel, rop=op * rop, cerrada=True)] + traza(k(c(P["cuerpo"])), f, col, w, op)
    for l in P["lin"]: r += traza(k(l), f, col, w * .5, op * .5)
    r += [linea(k(P["brazo"]), col, 0, 0, rel=rel, rop=op * rop, cerrada=True)] + traza(k(P["borde"]), f, col, w * .9, op)
    for l in P["ojo"]: r += traza(k(l), f, col, w * .7, op * .9)
    return r
def punto_de(q, x, y, e=1., espejo=False): return mov([q], x, y, e, ex=-e if espejo else e)[0]

# ---------- pez ----------
def pez(p, ang, t, L=3.2, curv=0., amp=1., n=40):
    """contorno, aletas, espina y ojo de un pez que nada; ang = rumbo de la cabeza, curv = curvatura del cuerpo"""
    z = np.linspace(0, 1, n); g = ang + curv * (z - .3) + amp * .38 * (z ** 1.4) * np.sin(TAU * .85 * z - t * 5.2)
    d = L / (n - 1); X = np.zeros((n, 2)); X[1:, 0] = -np.cumsum(np.cos(g[1:])) * d; X[1:, 1] = -np.cumsum(np.sin(g[1:])) * d; X += A(*p) - X[int(n * .35)]
    T_ = np.gradient(X, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; N = np.stack([-T_[:, 1], T_[:, 0]], 1)
    w = L * .155 * (np.sin(PI * np.clip(z / .98, 0, 1) ** .62) ** .8 * (1 - .35 * z) + .014)
    up, dn = X + N * w[:, None], X - N * w[:, None]; fin = X[-1]; b = T_[-1]; q = N[-1]; cola = .30 * L; ab = .17 * L
    C = np.vstack([up[:-2], [fin + b * cola * .5 + q * ab * .75, fin + b * cola + q * ab * 1.15], [fin + b * cola * .62], [fin + b * cola - q * ab * 1.15, fin + b * cola * .5 - q * ab * .75], dn[:-2][::-1]])
    C = curva(C[::1], True, 4); k = int(n * .30); m = int(n * .62)
    al = [curva([dn[k - 6], dn[k - 6] - N[k] * .22 * L * (.6) + T_[k] * .06 * L, dn[k] - N[k] * .20 * L + T_[k] * .16 * L, dn[k + 5]]), curva([up[k], up[k + 4] + N[k] * .13 * L + T_[k] * .02 * L, up[m - 4] + N[m] * .08 * L, up[m]])]
    ag = curva([up[int(n * .20)], X[int(n * .23)] + T_[8] * .02 * L, dn[int(n * .20)]])
    esc = [curva([X[i] + N[i] * w[i] * s_ * .75, X[i] + T_[i] * .035 * L + N[i] * w[i] * s_ * .38, X[i] + N[i] * w[i] * s_ * .05]) for i in range(int(n * .30), int(n * .82), 4) for s_ in (1, -1)]
    return dict(C=C, aletas=al, agalla=ag, escamas=esc, ojo=X[int(n * .10)] + N[4] * w[4] * .35 * (1 if math.cos(ang) >= 0 else -1), eje=X, centro=X[int(n * .36)])
def dib_pez(P, col=VIVO, op=1., f=1., w=2.6, rel="#16302F", rop=1.):
    r = [linea(q, col, w * .75, op * f, rel=rel, rop=rop * op * f) for q in P["aletas"]] + [linea(P["C"], col, 0, 0, rel=rel, rop=op * rop, cerrada=True)] + traza(np.vstack([P["C"], P["C"][:1]]), f, col, w, op)
    r += traza(P["agalla"], f, col, w * .6, op * .8); r += [linea(q, col, w * .5, op * .5 * f) for q in P["escamas"]]; return r + [disco(P["ojo"], .045, CREMA, op * f)]
