from piezas import *; from figuras import *
T = Tiempos(11)
a = T("c11f01", "dos"); a2 = T("c11f01", "objetividad"); b, b2, b3 = T("c11f02", "paréntesis"), T("c11f02", "excluido"), T("c11f02", "universo"); c, c2 = T("c11f03", "paréntesis"), T("c11f03", "entrar")
d, d2, d3 = T("c11f04", "abre"), T("c11f04", "multiverso"), T("c11f04", "observadores"); e, e2 = T("c11f05", "Ninguna"), T("c11f05", "independiente"); e3 = T.fin("c11f05"); f, f2, f3 = T("c11f06", "lente"), T("c11f06", "lineal"), T("c11f06", "circular")
PAL = [CREMA, ORO, VIVO, '#F0CF8E', '#8FD3CB', '#C9BFA9', ORO]
def universo(c0, R, t, op, tipo=0, q=1.):
    r = [aro(c0, R, PAL[tipo % 7], 2.6, op)]; k = PAL[tipo % 7]; w = t * .5 + tipo
    if tipo == 0:
        for m in (.3, .55, .8): r += traza(circ(c0, R * m), q, k, 1.4, .55 * op); p = c0 + R * m * A(math.cos(w / m), math.sin(w / m)); r.append(disco(p, .05 * R / 1.5 + .02, k, op * q))
        r += pulso(c0, .07 * R, op * q)
    elif tipo == 1:
        for m in range(7): xx = np.linspace(-1, 1, 30); y = (m - 3) / 3.6; X = np.stack([xx, y + .10 * np.sin(4 * xx + w * 2 + m)], 1); X = X[np.hypot(*X.T) < .95]; r += traza(c0 + R * X, q, k, 1.5, .7 * op) if len(X) > 3 else []
    elif tipo == 2:
        for m in range(26): v = m * 2.399 + w * .3; ro = .18 * math.sqrt(m); r.append(disco(c0 + R * ro * A(math.cos(v), math.sin(v)), R * .035, k, op * q)) if ro < .95 else None
    elif tipo == 3: z = np.linspace(0, 5 * TAU, 160); r += traza(c0 + R * .93 * (z / z[-1])[:, None] * np.stack([np.cos(z + w), np.sin(z + w)], 1), q, k, 1.6, .85 * op)
    elif tipo == 4:
        for m in range(6): v = w * .4 + m * PI / 3; P = circ((0, 0), .48, 40) + .46 * A(math.cos(v), math.sin(v)); r += traza(c0 + R * P, q, k, 1.4, .7 * op)
    elif tipo == 5:
        for m in range(-3, 4):
            L = math.sqrt(max(0, .92 - (m / 3.6) ** 2))
            for g_ in (.3, 1.87): X = mov([(-L, m / 3.6), (L, m / 3.6)], g=g_ + .1 * math.sin(w)); r += traza(c0 + R * X, q, k, 1.3, .6 * op)
    else:
        for m in range(9): v = m * TAU / 9 + w * .3; r += traza(np.array([c0 + R * .2 * A(math.cos(v), math.sin(v)), c0 + R * .9 * A(math.cos(v + .5), math.sin(v + .5))]), q, k, 1.6, .8 * op)
    return r
POS = [A(-5.1, 1.75), A(-1.8, 2.15), A(1.8, 2.1), A(5.1, 1.75), A(-3.5, -1.85), A(0., -2.05), A(3.5, -1.85)]; RAD = [1.2, 1.2, 1.2, 1.2, 1.35, 1.35, 1.35]
def par(x, y, h, lado, q, op, w=5):
    v = np.linspace(-.86, .86, 60); P = np.stack([x + lado * (h * .60 * np.cos(v) - h * .60), y + h * np.sin(v) / math.sin(.86)], 1); m = 30; r = []
    if q > 0: r = [linea(parte(P, .5 - .5 * q, .5 + .5 * q), ORO, w, op)]
    return r
def dibuja(t):
    r = []; w0 = PI / 2 - .9 * t; fin = s(t, T.dur - 1.6, 1.4); ab = s(t, d - .15, 1.6); jun = s(t, f - 1.4, 1.2)
    ap = s(t, a - .2, 1.0) * (1 - s(t, b - 1.4, 1.1))
    R1 = 2.0
    # dos maneras: el círculo se desdobla y vuelve a ser uno
    if t < b - .1:
        dx = 2.6 * ap
        for sg in ((-1, 1) if ap > .001 else (1,)): r.append(aro((sg * dx, 0), mez(R1, 1.7, ap), color(CREMA, ORO if sg > 0 else CREMA, ap), 2.4, .9)); r += pulso(A(sg * dx, 0) + mez(R1, 1.7, ap) * A(math.cos(w0), math.sin(w0) ), .085)
        z = ap
        if z > .01: r += par(2.6 - 2.05, 0, 1.75, -1, sale(t, a2 - .1, .6), z, 4)[0:0] + par(-.05 + .45, 0, 1.6, -1, sale(t, a2 - .1, .6), z, 4) + par(4.85, 0, 1.6, 1, sale(t, a2 - .1, .6), z, 4)
    # un solo universo, sin observador
    o = s(t, b - .4, .8) * (1 - ab)
    if o > .01 and t < d + 1.8: r += universo(A(0, .0), R1, t, o, 0, sale(t, b - .3, 1.3))
    r += pulso(R1 * A(math.cos(w0), math.sin(w0)), .085, s(t, b - .1, .3) * (1 - s(t, d - .4, .3))) if t > b - .1 else []
    dentro = s(t, c2 - .7, 1.3); P = persona("observador", (.62, 2.35 + .06 * math.sin(t)), (.25, 1.8), incl=.03, cab=.05 * math.sin(t * .8), paso=.12 + .10 * math.sin(t * 6) * math.sin(PI * u(t, c2 - .7, 1.3)))
    ex = sale(t, b2 - .1, 1.0); x = mez(-4.6 - .9 * ex, -2.85, dentro); o = entre(t, b - .6, d - .2, .7, .6) * mez(1, .30, ex * (1 - dentro))
    if o > .01: r += dib_persona(P, x, -1.75, .86, op=o)
    z = entre(t, b2 - .1, c - .4, .4)
    if z > .01: xx = -3.15; r.append(linea([(xx, -2.4), (xx, mez(-2.4, 2.6, ex))], CREMA, 2, .6 * z))
    r += texto("un solo universo", 0, -2.95, .25, entre(t, b3, c - .5, .4), CREMA, True, rev=u(t, b3, .6))
    # los paréntesis
    q = sale(t, c - .1, .8)
    if t > c - .1:
        z = 1 - jun; X = mez(3.75, 7.0, ab); h = mez(2.5, 3.4, ab); r += par(-X, 0, h, -1, q, z) + par(X, 0, h, 1, q, z)
    # multiverso
    if t > d - .15:
        for m in range(7):
            k = s(t, d - .15 + .05 * m, 1.4); p = mez(A(0, 0), POS[m] * A(.90, 1), k) + .06 * A(math.sin(t * .8 + m * 2), math.cos(t * .7 + m)); Rr = mez(.4, RAD[m], k); z = min(1, k * 2)
            ce = 1.
            if m == 5: ce = 1 - .97 * (s(t, e2 - .3, .8) - s(t, e3 + .25, .8)); 
            k2 = jun; p = mez(p, A(3.6, 0), k2); Rr = mez(Rr, 1.7, k2); z *= (1 - s(t, f - .6, .6))
            if z * ce < .01: continue
            r += universo(p, Rr, t, z * ce, m, sale(t, d + .1 + .06 * m, 1.2))
            oo = sale(t, d3 - .15 + .05 * m, .5) * z * (1 - (s(t, e - .1, .6) - s(t, e3 + .1, .6)) * (m == 5))
            if oo > .01: r.append(disco(p + A(.02, -.05) * Rr, Rr * .50, FONDO, .78 * oo)); r += dib_persona(_Q, p[0] - .02, p[1] - Rr * .52, Rr * .26, op=oo, w=2, espejo=m in (3, 6), col=CREMA)
        z = entre(t, e - .1, f - 1.0, .4)
        if z > .01: r += [linea(circ(POS[5] * A(.9, 1), 1.42, 14, v, v + .10), ORO, 2, .8 * z * (s(t, e2 - .3, .8) - s(t, e3 + .25, .8))) for v in np.linspace(0, TAU, 24, endpoint=False)]
    r += texto("multiverso", 0, .02, .28, entre(t, d2, e - .3, .4), ORO, rev=u(t, d2, .5))
    # cambio de lente
    z = sale(t, f - .15, .7) * (1 - s(t, T.dur - 1.5, .6))
    if z > .01:
        v = np.linspace(-.62, .62, 50); h = 2.35; A1 = np.stack([.0 + (np.cos(v) - math.cos(.62)) * 3.0, h * np.sin(v) / math.sin(.62)], 1); LN = np.vstack([A1, (A1 * A(-1, 1))[::-1]]); r += [linea(LN * A(1, sale(t, f - .15, .7)), CREMA, 2.8, z, rel="#1A2A3A", rop=.75 * z, cerrada=True), linea(mov(A1 * A(.5, .8), -.0), CREMA, 1.2, .5 * z)]
        q = sale(t, f2 - .1, 1.0); r += flecha(A(-6.7, 0), A(-.75, 0), ORO, 4, z, q, t=.28) if t > f2 - .1 else []
        kp = s(t, f - .2, max(.6, f2 - f + .1)); an = PI * kp; r += pulso(A(3.6, 0) + A(-5.15 * (1 - math.cos(an)), 2.6 * math.sin(an)), .09, z * (1 - sale(t, f2, .6))) if t < f2 + .6 else []
        r += texto("lineal", -4.2, .5, .26, z * sale(t, f2, .4), ORO, True) + texto("circular", 3.6, -2.35, .26, z * sale(t, f3, .4), ORO, True)
    q = sale(t, f3 - .1, 1.0)
    if t > f3 - .1:
        c0 = mez(A(3.6, 0), A(0, 0), fin); Rr = mez(1.7, 2.0, fin); co = color(ORO, CREMA, fin)
        if t < T.dur - 1.6: r += traza(np.vstack([np.stack([np.linspace(.7, 1.9, 20), np.zeros(20)], 1), circ(c0, Rr, 140, PI, -PI)]), q, ORO, 4, 1, punta=True)
        else: r.append(aro(c0, Rr, co, mez(4, 2.4, fin), mez(1, .9, fin))); r.append(linea([(.7, 0), (1.9, 0)], ORO, 4, 1 - s(t, T.dur - 1.6, .4)))
        w = PI / 2 - .9 * (t - T.dur); r += pulso(c0 + Rr * A(math.cos(w), math.sin(w)), .085, s(t, f3 + .9, .4))
    return r
_Q = persona("observador", (.40, 2.1), (.15, 1.8))
