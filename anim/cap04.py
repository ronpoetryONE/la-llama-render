from piezas import *; from figuras import *
T = Tiempos(4)
a = T("c04f01", "estatua"); b = T("c04f02", "cuatro"); c, c2 = T("c04f03", "materia"), T("c04f03", "mármol")
d, d2, d3, d4 = T("c04f04", "forma"), T("c04f04", "apariencia"), T("c04f04", "dimensiones"), T("c04f04", "color")
e, e1, e2 = T("c04f05", "motor"), T("c04f05", "eficiente"), T("c04f05", "mano"); f, f2, f3 = T("c04f06", "final"), T("c04f06", "qué"), T("c04f06", "plaza")
g, g2, g3, g4 = T("c04f07", "materia"), T("c04f07", "forma"), T("c04f07", "propia"), T("c04f07", "intrínsecas")
h, h2, h3, h4 = T("c04f08", "motor"), T("c04f08", "fin"), T("c04f08", "fuera"), T("c04f08", "extrínsecas")
i = T("c04f09", "cuatro"); j = T("c04f10", "fundamental"); k, k2, k3 = T("c04f11", "última"), T("c04f11", "qué"), T("c04f11", "futuro"); l = T("c04f12", "desaparecer"); l0 = T("c04f12")
X = [-5.25, -1.75, 1.75, 5.25]; LUZ = [-4.5, -1.5, 1.5, 4.5]
C, I, S = estatua()
def materia(x, y, e, q, t, op=1.):
    """vetas y grano del mármol dentro del contorno"""
    Cc = mov(C, x, y, e); r = []
    for n in range(12):
        V = mov(_v(n), x, y, e)
        for v in recorta(V, Cc): r += traza(v, q, ORO if n % 4 == 0 else CREMA, 1.5, op * (.8 if n % 4 == 0 else .5))
    for n, p in enumerate(GR):
        z = mov([p], x, y, e)[0]; r.append(disco(z, .013 * e, CREMA, op * q * (.35 + .35 * math.sin(t * 1.5 + n))))
    return r
@functools.lru_cache(None)
def _v(n): return veta(n + 30)
from shapely.geometry import Polygon as _P, Point as _Q
_c = _P(C).buffer(-.04); GR = [p for p in rnd.random((900, 2)) * A(1.6, 4.2) - A(.8, 0) if _c.contains(_Q(*p))][:130]
def plaza(x, y, e, q, t, op=1.):
    r = []; k = lambda P: mov(P, x, y, e)
    for n, xx in enumerate((-1.75, -1.15, 1.15, 1.75)):
        z = sale(q, .06 * n, .5); H = 2.7 * z
        r += [linea(k([(xx - .11, 0), (xx - .09, H)]), CREMA, 1.7, op * z * .8), linea(k([(xx + .11, 0), (xx + .09, H)]), CREMA, 1.7, op * z * .8), linea(k([(xx - .17, H), (xx + .17, H)]), CREMA, 2, op * z * .8)]
    for s_ in (-1, 1): r += traza(k(np.array([(s_ * 1.95, 2.78), (s_ * .95, 2.78), (s_ * .95, 2.95), (s_ * 1.95, 2.95), (s_ * 1.95, 2.78)])), sale(q, .35, .5), CREMA, 1.7, op * .8)
    for n in range(5):    # gente que se detiene a mirar
        xx = (-1.55, -1.32, -.92, 1.02, 1.42)[n] + .05 * math.sin(t * .8 + n * 2); z = sale(q, .3 + .08 * n, .4); al = .50 + .05 * (n % 3)
        P = curva([(xx - .09, 0), (xx - .11, al * .55), (xx - .05, al * .82), (xx + .05, al * .82), (xx + .11, al * .55), (xx + .09, 0)]); r += [linea(k(P), ORO, 1.7, op * z, rel="#3A2E18", rop=op * z), aro(k([(xx, al * .98)])[0], .068 * e, ORO, 1.7, op * z)]
    return r
def rayos(p, q, t, n=12, r0=.28, r1=.62, op=1.):
    return [linea([p + r0 * A(math.cos(w), math.sin(w)), p + mez(r0, r1 * (1 + .15 * math.sin(t * 3 + m * 2)), q) * A(math.cos(w), math.sin(w))], ORO, 1.6, op * q * .8) for m, w in enumerate(np.linspace(0, TAU, n, endpoint=False) + t * .12)] if q > .01 else []
def dibuja(t):
    r = []; Y = -2.6; sep = sale(t, b - .05, 1.3); fin = s(t, l + .1, 1.4)
    jun = s(t, g3 - .1, 1.2)                     # materia y forma vuelven al centro
    E0 = .98; E = mez(E0, .72, sep); E = mez(E, .98, jun); yb = Y + .2 * mez(E, 1, 0)
    hy = mez(Y, 0, s(t, T.dur - 1.9, 1.5)); r.append(hilo(recta(hy)))
    ap = 1 - s(t, l - .1, 1.2)
    act = [entre(t, c, d - .3, .4), entre(t, d, e1 - .3, .4), entre(t, e1, f - .6, .4), entre(t, f, g - .8, .4)]
    lab = 1 - s(t, g - .9, .6)
    for n in range(4):
        x = X[n] * sep * (1 - jun) if n < 2 else X[n] * sep
        en_ = 1 if n < 2 else 1 - jun             # las copias 3 y 4 ceden su lugar a la causa externa
        dim = mez(1, .34, sep) if t < g - .8 else mez(.34, 1, s(t, g - .8, .8))
        o = max(dim, act[n]) * ap * en_
        if n and sep < .01: continue
        if n == 1 and jun > .995: continue
        if o <= .01: continue
        sol = n == 1 and t > d - .1
        r += pedestal(x, Y, E, o)
        cf = color(CREMA, ORO, 0); rr = SOMBRA
        if n == 1 and t > d4 - .1: rr = color(SOMBRA, ["#7A5A22", "#2C5F5B", "#6B4A3A"][int((t - d4) * .8) % 3], entre(t, d4, e1 - .3, .3) * (.6 + .4 * math.sin(t * 4)))
        r += dib_estatua(x, yb, E, op=o, t=t, w=2.4 + (1.6 * act[1] if n == 1 else 0), rel=rr, int_=1 if n != 1 or t < d else mez(1, .25, act[1]))
        if n == 0 and t > c - .05: r += materia(x, yb, E, sale(t, c, 1.4), t, max(act[0], entre(t, g, i - .4, .4) * .9, .35 * (t < g)) * ap)
        if n == 1 and act[1] > .02:   # contorno y medidas
            z = (t * .35) % 1; Q = mov(np.vstack([C, C[:1]]), x, yb, E); r += [linea(parte(Q, z, min(1, z + .18)), ORO, 5, act[1])]
            m = sale(t, d3 - .05, .7) * act[1]
            if m > .01:
                xl = x - .95 * E; h_ = 4.35 * E * sale(t, d3 - .05, .7); r += [linea([(xl, yb), (xl, yb + h_)], ORO, 1.8, m)] + [linea([(xl - .1, yb + q), (xl + .1, yb + q)], ORO, 1.8, m) for q in np.linspace(0, h_, 9)]
                yt = yb + 4.62 * E; w_ = 1.4 * E * m; r += [linea([(x - w_ / 2, yt), (x + w_ / 2, yt)], ORO, 1.8, m), linea([(x - w_ / 2, yt - .1), (x - w_ / 2, yt + .1)], ORO, 1.8, m), linea([(x + w_ / 2, yt - .1), (x + w_ / 2, yt + .1)], ORO, 1.8, m)]
    # causa eficiente: el escultor
    q = sale(t, e1 - .1, .8) * ap
    if q > .01 and t > e1 - .1:
        x3 = mez(X[2] - 1.78, -3.0, s(t, g3 - .5, 1.2)); es = mez(.72, .98, s(t, g3 - .5, 1.2)); gol = max(0, math.sin((t - e2) * 7)) ** 3 * (entre(t, e2 - .05, f - .6, .2) + entre(t, h, i - .4, .2))
        o = (1 - .92 * math.sin(PI * u(t, g3 - .5, 1.2)) ** 2) * q * max(act[2], .34 if t < h - .9 else mez(.34, 1, s(t, h - .9, .6)))
        m1, m2 = A(.70 - .25 * gol, 2.95 + .18 * gol), A(.98, 2.62); r += dib_persona(persona("escultor", m1, m2, incl=.09 + .05 * gol), x3 - .5 * (1 - q), Y, es, op=o)
        ph = A(x3 - .5 * (1 - q), Y); r += cincel(ph + es * (m2 + A(.32, 0)), PI / 2 + .1, o, es) + mazo(ph + es * (m1 + A(.1, .1)), -.9 + .7 * gol, o, es)
        z = entre(t, e2, f - .6, .15) + entre(t, h, h2, .15); 
        if z > .01: r += pulso(ph + es * (m2 + A(.45, 0)), .05 + .04 * gol, z * ap) + [aro(ph + es * (m2 + A(.45, 0)), .18 + .55 * u(t, e2, .7), ORO, 2.2, 1 - u(t, e2, .7))]
    # causa final: la plaza
    q = u(t, f3 - .1, 1.5)
    x4 = mez(X[3], 4.3, s(t, h2 - .9, 1.2)); e4 = mez(.72, .86, s(t, h2 - .9, 1.2)); o = ap * max(act[3], .34 if t < h2 - .9 else mez(.34, 1, s(t, h2 - .9, .6)))
    if t > f - .1:
        r += rayos(mov([S], X[3] * sep, yb, E)[0], sale(t, f, .5) * (1 - jun), t, op=max(act[3], .3) * ap)
        if q > 0: r += plaza(x4, Y, e4, q, t, o)
    if t > h2 - .5: r += pedestal(x4, Y, .52, sale(t, h2 - .5, .6) * ap * .8) + dib_estatua(x4, Y + .104, .52, op=sale(t, h2 - .5, .6) * ap * .8, w=1.6, t=t)
    # nombres de las cuatro causas
    for n, (tx, tt) in enumerate((("materia", c), ("forma", d), ("motor", e), ("fin", f))):
        o = sale(t, tt, .4) * lab * max(.55, act[n]); r += texto(tx, X[n], -3.25, .25, o, ORO if act[n] > .3 else CREMA, rev=u(t, tt, .5))
    r += texto("¿para qué?", X[3] - .1, 2.05, .21, entre(t, f2 - .1, g - .9, .35), ORO, True)
    # intrínsecas y extrínsecas
    o = entre(t, g4, j - .6, .4); r += texto("intrínsecas", 0, -3.25, .25, o, ORO, rev=u(t, g4, .6))
    z = entre(t, g - .1, i - .3, .5)
    if z > .01:
        Q = mov(np.vstack([C, C[:1]]), 0, yb, E); r += [linea(Q, ORO, 7, .22 * z * jun)]
    o = entre(t, h4, j - .6, .4); r += texto("extrínsecas", -4.6, -3.25, .25, o, ORO, rev=u(t, h4, .6)) + texto("extrínsecas", 4.5, -3.25, .25, o, ORO, rev=u(t, h4, .6))
    z = entre(t, h3 - .2, i - .2, .3)
    if z > .01: r += flecha(A(-1.85, .35), A(-1.05, .35), ORO, 3, z, sale(t, h3 - .2, .5)) + flecha(A(2.35, .35), A(1.05, .35), ORO, 3, z, sale(t, h3 - .2, .5))
    # vista cuatro veces: cuatro siluetas que se abren y regresan
    z = entre(t, i - .1, j - .9, .8, 1.0) * ap
    if z > .01:
        for n, dx in enumerate((-1.5, -.5, .5, 1.5)): r += dib_estatua(dx * .8 * z, yb, E, op=.42 * z, rop=0, col=[CREMA, CREMA, ORO, ORO][n], w=1.8, esf=0, t=t)
    # las cuatro luces
    z = sale(t, j - .9, .8)
    if z > .01:
        for n in range(4):
            w = t * .8 + n * TAU / 4; p = A(1.75 * math.cos(w), -.35 + .62 * math.sin(w)); esA = n == 3
            if esA: p = mez(p, mov([S], 0, yb, E)[0], s(t, k - .55, .7))
            par = 1 if not esA else 1 - .75 * entre(t, l - .15, T.dur - .9, .2, .8) * (.5 + .5 * math.sin(t * 23) * math.sin(t * 9))
            p = mez(p, A(LUZ[n], 0), fin); r += pulso(p, .075 * (1 + (.7 * entre(t, k, l - .3, .4) if esA else 0)), z * par * (1 if esA or t < k or fin > .5 else mez(1, .5, entre(t, k, l0, .4))))
    z = entre(t, k2 - .1, l - .4, .6)
    if z > .01:
        p = mov([S], 0, yb, E)[0]; r += rayos(p, z, t, op=z); L = np.stack([np.linspace(p[0] + .3, 7.6, 60), p[1] + .25 * np.sin(np.linspace(0, 1.4, 60))], 1); r += traza(L, sale(t, k2 - .1, 1.6), ORO, 2.6, z)
        y0 = L[-14][1]; r += texto("futuro", 5.1, p[1] + .62, .25, entre(t, k3, l - .4, .4), CREMA, True)
    # pulso del hilo
    if t < j: r += pulso((((t * 1.15 + 7) % 14) - 7, Y), op=1 - s(t, j - 1.2, .8))
    for tt, x_, e_ in ((a, 0, E), (c2, X[0], .72), (d2, X[1], .72), (g2, X[1], .72)):   # destello del contorno al nombrarla
        if tt - .05 < t < tt + 1.0: q = sale(t, tt - .05, .25) * (1 - s(t, tt + .2, .8)); r.append(linea(mov(np.vstack([C, C[:1]]), x_, yb, e_), ORO, 6, .55 * q))
    return r
