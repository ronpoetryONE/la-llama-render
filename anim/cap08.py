from piezas import *; from figuras import *
T = Tiempos(8)
a = T("c08f01", "falta"); b = T("c08f02", "mirando"); b0 = T("c08f02", "Quién"); c, c2, c3 = T("c08f03", "fuera"), T("c08f03", "ajeno"), T("c08f03", "separado")
d, d2 = T("c08f04", "Foerster"), T("c08f04", "segundo"); e, e1 = T("c08f05", "aparece"), T("c08f05", "dentro"); f, f2 = T("c08f06", "participa"), T("c08f06", "huella"); f0 = T("c08f06")
g = T("c08f07", "realmente"); h, h2, h3 = T("c08f08"), T("c08f08", "construcciones"), T("c08f08", "reflejos"); i, i2, i3, i4 = T("c08f09", "Observador"), T("c08f09", "observado"), T("c08f09", "sistema"), T("c08f09", "bucle")
C0, R0, X_, YO, EO = A(2.6, .25), 2.0, -4.3, -2.35, 1.0
K = .27; P0 = A(-.75, .05); FIJO = (C0 - K * P0) / (1 - K)
_g = np.random.default_rng(5); PT = [p for p in _g.uniform(-1, 1, (60, 2)) if np.linalg.norm(p) < .93][:30]
from scipy.spatial import Delaunay
AR = sorted({tuple(sorted((s_[m], s_[(m + 1) % 3]))) for s_ in Delaunay(np.array(PT)).simplices for m in range(3)}, key=lambda q: PT[q[0]][0] + PT[q[1]][0])
def huella(c, R, q, op, t):
    r = []
    for m in range(13):
        ro = R * (.09 + .073 * m); w = np.linspace(-PI * .5 - 1.9, -PI * .5 + 1.9 + .0, 90) + PI * 1.0
        z = ro * (1 + .10 * np.sin(3 * w + m * .5) + .03 * np.sin(5 * w + t)); X = np.stack([c[0] + z * np.cos(w) * .82, c[1] - .28 * R + z * np.sin(w) * 1.12], 1)
        X = X[np.linalg.norm(X - c, axis=1) < R * .94]
        if len(X) > 8: r += traza(X, sale(q, .045 * m, .45), ORO, 2.2, op * .85)
    for m in range(5):
        x = np.linspace(-.8, .8, 40) * R; y = c[1] - (.42 + .11 * m) * R + .10 * R * np.cos(x / R * 2.6) + .02 * np.sin(6 * x + m); X = np.stack([c[0] + x, y], 1); X = X[np.linalg.norm(X - c, axis=1) < R * .94]; r += traza(X, sale(q, .5 + .07 * m, .4), ORO, 2.2, op * .85) if len(X) > 5 else []
    return r
def dibuja(t):
    r = []; ap = s(t, a - .3, 1.6); fin = s(t, T.dur - 1.7, 1.5)
    C = mez(mez(A(0, 0), C0, ap), A(0, 0), fin); R = 2.0
    # viaje hacia adentro del dibujo: la escena se contiene a sí misma
    v = s(t, e - .1, 3.4); zf = v if t < e + 3.3 else 0
    z = (1 / K) ** (zf); camara(z, *(FIJO * (1 - 1 / z))) if zf > 0 else None
    alza = entre(t, b0, c - .3, .7); toca = entre(t, f - .25, i2 + .1, .6, 1.0); XO = X_ + 3.35 * s(t, f0 - .3, max(.9, f - f0 + .2)) * (1 - s(t, i2 - .3, 1.2)); cons = entre(t, h2 - .2, i - .2, .4)
    mano = A(.62, 2.15) + alza * A(.18, .55) + toca * A(.36, .72); mano[1] += .05 * math.sin(t * 1.2) + .16 * cons * math.sin(t * 5); mano[0] += .10 * cons * math.cos(t * 5)
    P = persona("observador", tuple(mano), (.30, 1.88), incl=.03 + .05 * toca, cab=.05 * math.sin(t * .7) + .04)
    dent = 1 if t > e - .15 else 0
    def nivel(n, op):
        """dibuja observador y círculo del nivel n (0 = afuera)"""
        q = []; k = K ** n; M = lambda p: FIJO + k * (np.asarray(p, float) - FIJO)
        oo = op * (1 - fin)
        f_ = sale(t, b0 - .1, 1.1) if n == 0 else 1
        if t > b0 - .1 or n: o1 = M((XO, YO)); q += dib_persona(P, o1[0], o1[1], EO * k, op=oo, f=f_, w=2.6 * k ** .35, rop=min(1, f_))
        cc = M(C) if n else C; q.append(aro(cc, R * k, color(CREMA, ORO, 0), 2.6 * k ** .35, op))
        return q
    # silueta que falta
    o = entre(t, a - .1, b0 + .3, .4, .6)
    if o > .01:
        Q = res(mov(np.vstack([P["cuerpo"], P["cuerpo"][:1]]), XO, YO, EO), 130); r += [disco(p, .02, ORO, o * (.35 + .35 * math.sin(t * 3 + m * .3))) for m, p in enumerate(Q)]
    r += nivel(0, 1.)
    if dent:
        for n in range(1, 5):
            o = sale(t, e1 - .15 + .12 * (n - 1), .5) * (1 - s(t, e + 3.4, .7))
            if o > .01: r += nivel(n, o)
    # mirada
    ojo = A(XO, YO) + EO * (P["cabeza"] + A(.22, .05)); o = entre(t, b - .15, f - .5, .4) * (1 - v if t < e + 3.4 else 0)
    if o > .01:
        for sg in (-1, 1): r += traza(np.array([ojo, C + R * A(-.35, sg * .937)]), sale(t, b - .15, .7), ORO, 1.5, .55 * o)
        for m in range(4): z_ = (t * .45 + m / 4) % 1; r.append(disco(mez(C - A(R, 0), ojo, z_), .035, ORO, o * math.sin(PI * z_)))
    # la separación
    o = entre(t, c - .1, d - 1.0, .4, .6)
    if o > .01:
        q = sale(t, c - .1, .7); xs = -1.25; an = .10 * entre(t, c3, d, .3); r.append(linea([(xs, -3.1 * q), (xs, 3.3 * q)], CREMA, 2, o * .8)); r += [linea([(xs + an * 1.8, -3.1 * q), (xs + an * 1.8, 3.3 * q)], CREMA, 2, o * .8)] if an > .005 else []
        if c2 - .05 < t < c2 + 1.1: k = sale(t, c2 - .05, 1.1); r += [linea([(xs + sg * .9 * k, -3.1), (xs + sg * .9 * k, 3.3)], ORO, 2.4, .8 * (1 - k)) for sg in (-1, 1)]
        r += texto("fuera", -2.35, 2.95, .25, entre(t, c, d - .9, .4, .3), CREMA, True)
    # segundo orden: un trazo mayor que también rodea a quien observa
    o = entre(t, d2 - .1, e + .2, .5, .7)
    if o > .01: w = np.linspace(PI, PI + TAU, 160); X = np.stack([-.75 + 6.0 * np.cos(w), .05 + 3.35 * np.sin(w)], 1); r += traza(X, sale(t, d2 - .1, 1.4), ORO, 3, o, punta=True)
    r += texto("Von Foerster", -.55, 2.55, .24, entre(t, d - .3, e - .1, .4), CREMA, rev=u(t, d - .3, .5)); r += texto("segundo orden", -.55, -2.75, .25, entre(t, d2, e - .1, .4), ORO, True, rev=u(t, d2, .6))
    # huella
    cam0 = zf > 0
    o = entre(t, f2 - .1, h - .1, .4, .8)
    if o > .01: r += huella(C, R, u(t, f2 - .1, 1.4), o * (1 - .5 * entre(t, g, h, .5)), t)
    if t > f - .1 and t < f + 1.2 and not cam0:
        k = u(t, f, 1.0); p = C - A(R, 0); r += [aro(p, .1 + 1.1 * k, ORO, 2.4, 1 - k)] + pulso(p, .08, 1 - k)
    # ¿cómo es el mundo sin él?: niebla de puntos detrás del círculo
    o = entre(t, g - .1, h2 - .1, .5, .6)
    if o > .01:
        for m in range(90): w = m * 2.399; ro = .23 * math.sqrt(m) + .05 * math.sin(t * 2 + m); p = C + ro * A(math.cos(w + t * .1), math.sin(w + t * .1)); r.append(disco(p, .028, CREMA, o * (.25 + .5 * (.5 + .5 * math.sin(t * 2.2 + m * 1.7))) * (ro < 1.85)))
    # construcciones
    o = entre(t, h2 - .15, i4 + .2, .4, 1.0)
    if o > .01:
        q = u(t, h2 - .15, 2.2)
        for m, (x, y) in enumerate(AR):
            z_ = sale(q, .75 * m / len(AR), .2)
            if z_ > 0: r += traza(np.array([C + R * .97 * PT[x], C + R * .97 * PT[y]]), z_, ORO, 1.8, .8 * o)
        for m, p in enumerate(PT): r.append(disco(C + R * .97 * p, .045, CREMA, o * sale(q, .75 * (p[0] + 1) / 2, .15)))
        r += texto("construcciones", C[0], C[1] - 2.75, .25, entre(t, h2, i - .3, .4), ORO, True, rev=u(t, h2, .6))
    o = entre(t, h3 - .3, i - .1, .25, .9)   # el espejo que no es
    if o > .01:
        x = 5.45; k = s(t, h3 + .25, 1.0); r += [linea([(x - .6, -1.6), (x - .6, 2.1)], CREMA, 2, .6 * o)]
        for m in range(10): w0 = m * TAU / 10; q = circ(C + A(2.95 - .0 + .0, 0), 1.0, 14, w0, w0 + TAU / 10 * .9) if False else circ((x + .42, .25), .78, 12, w0, w0 + TAU / 10 * .92); r.append(linea(q + k * .3 * A(math.cos(w0 + .3), math.sin(w0 + .3) - .4 * k), GRIS, 2, o * (1 - k)))
    # un solo sistema: bucle
    if t > i - .2:
        o = 1 - fin; q1, q2 = sale(t, i3 - .5, .9), sale(t, i3 + .1, .9); w = np.linspace(PI * .86, PI * .14, 60); X = np.stack([-.95 + 3.7 * np.cos(w), .9 + 2.35 * np.sin(w)], 1); Y_ = np.stack([-.95 - 3.7 * np.cos(w), -.75 - 2.35 * np.sin(w)], 1)
        r += flecha(None, None, ORO, 3.4, o, q1, P=X, t=.24) if t > i3 - .5 else []; r += flecha(None, None, ORO, 3.4, o, q2, P=Y_, t=.24) if t > i3 + .1 else []
        z_ = entre(t, i, i + .7, .2); r += [aro(ojo, .3 + .3 * u(t, i, .6), ORO, 2.4, z_)]; z_ = entre(t, i2, i2 + .7, .2); r += [aro(C, R + .12 + .3 * u(t, i2, .6), ORO, 2.4, z_)]
        z_ = entre(t, i4 - .05, T.dur - 1.2, .25)
        if z_ > .01:
            for m in range(4): k = ((t - i4) * .5 + m / 4) % 1; r += pulso(en(X, k * 2) if k < .5 else en(Y_, k * 2 - 1), .07, z_)
        r += texto("un bucle", -.95, .05, .28, entre(t, i4, T.dur - 1.5, .3), ORO, True, rev=u(t, i4, .4))
    # pulso heredado y heredable
    w = PI / 2 - .9 * t if t < T.dur / 2 else PI / 2 - .9 * (t - T.dur); o = 1 if zf == 0 else 0; o = o if t < e or t > e + 4.2 else s(t, e + 3.4, .6); r += pulso(C + R * A(math.cos(w), math.sin(w)), .085, max(0, o))
    return r
