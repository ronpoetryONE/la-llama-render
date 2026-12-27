from piezas import *; from figuras import *; PI_=PI
T = Tiempos(10)
a, a2, a3 = T("c10f01", "conocer"), T("c10f01", "copia"), T("c10f01", "cabeza"); b0, b, b2, b3 = T("c10f02", "No"), T("c10f02", "nervioso"), T("c10f02", "construye"), T("c10f02", "significados")
c, c2 = T("c10f03", "percibe"), T("c10f03", "preparado"); d, d2, d3 = T("c10f04", "externo"), T("c10f04", "interno"), T("c10f04", "juntos")
e, e2, e3, e4 = T("c10f05", "Alimentarse"), T("c10f05", "presa"), T("c10f05", "depredador"), T("c10f05", "conocimiento"); e25 = T("c10f05", "huir")
f, f2, f3 = T("c10f06", "vivos"), T("c10f06", "cognitivos"), T("c10f06", "vida"); g, g1, g2, g3, g4 = T("c10f07", "Varela"), T("c10f07", "conocer"), T("c10f07", "vivir"), T("c10f07", "vivir", 2), T("c10f07", "conocer", 2)
CAB = une(cabeza("observador", A(0, 0)) + [cap((-.10, -.15), (-.13, -.62), .125, .13), pol((-.42, -.80), (-.24, -.50), (.0, -.42), (.12, -.62), (.16, -.80))], .008)
CX, CY, CE = -3.0, .62, 5.2
Kc = lambda P: mov(P, CX, CY, CE)
_g = np.random.default_rng(9); _pc = Polygon(Kc(CAB)).buffer(-.22)
NEU = np.array([p for p in _g.uniform((-4.5, -.5), (-1.6, 2.4), (400, 2)) if _pc.contains(Point(*p))])
_s = []
for p in NEU:
    if all(np.linalg.norm(p - q) > .30 for q in _s): _s.append(p)
NEU = np.array(_s[:52]); ARI = [(i, j) for i in range(len(NEU)) for j in range(i) if np.linalg.norm(NEU[i] - NEU[j]) < .58]
# el árbol que construye el sistema nervioso: otra figura, hecha de nodos
ARB = [(P, n) for P, n, k in arbol() if n < 4]
def arbol_nodos(x, y, e_, f_, t, op):
    r = []
    for P, n in ARB:
        z = min(1, max(0, f_ * 5 - n)); Q = mov(P[[0, -1]], x, y, e_)
        if z > 0: r += [linea(parte(Q, 0, z, 6), ORO, 2.2, op), disco(en(Q, z), .05 + .012 * math.sin(t * 3 + P[-1][0] * 5), "#FFE2A0", op)]
    return r
def ocho(n=240, a_=3.0, h_=1.45): z = np.linspace(0, TAU, n); return np.stack([a_ * np.sin(z), h_ * np.sin(2 * z)], 1)
def dibuja(t):
    r = []; ini = max(.1, a - 1.6); x = s(t, ini, max(.6, a - .1 - ini)); fin = s(t, T.dur - 1.7, 1.5); w0 = PI / 2 - .9 * t; oc = 1 - s(t, e - 1.5, .8)
    # el círculo se vuelve cabeza
    base = circ((0, 0), 2.0, 260, PI / 2, PI / 2 + TAU)[:-1]; H = Kc(CAB); H = np.roll(H, -int(np.argmax(H[:, 1])), 0); H = res(np.vstack([H, H[:1]]), 260)[:-1]
    if np.cross(H[20] - H[0], H[40] - H[0]) if False else False: H = H[::-1]
    area = .5 * np.sum(H[:, 0] * np.roll(H[:, 1], -1) - np.roll(H[:, 0], -1) * H[:, 1]); H = H if area > 0 else H[::-1]
    if oc > .01:
        Q = mez(base, H, x); r.append(linea(Q, CREMA, mez(2.4, 3, x), oc, rel=SOMBRA, rop=.8 * x * oc, cerrada=True))
        if x < 1: r += pulso(en(np.vstack([Q, Q[:1]]), (.9 * t / TAU) * -1 % 1), .085, 1 - s(t, a - .5, .4))
    # el árbol del mundo
    dob = s(t, d - .35, .3) * (1 - 0); reb = sale(t, d - .05, 1.7)
    fe = sale(t, a - .3, 1.5) * (1 if t < d - .1 else mez(.25, 1, reb))
    if t > a - .3 and oc > .01: r.append(linea([(1.45, -2.15), (6.75, -2.15)], CREMA, 2.2, .8 * oc * sale(t, a - .3, .6))); r += dib_arbol(4.1, -2.15, fe, t, .92, oc)
    # la copia que viaja a la cabeza y se deshace
    if a2 - .1 < t < b0 + 1.2:
        k = s(t, a2 - .1, max(1.0, a3 - a2 + .1)); q = u(t, b0 - .05, 1.0); p = mez(A(4.1, -2.15), A(-3.1, .0), k) + A(0, 1.0 * math.sin(PI * k)); ee = mez(.92, .35, k)
        if q <= 0: r += dib_arbol(p[0], p[1], 1, t, ee, .9 * sale(t, a2 - .1, .3), CREMA, hoja=GRIS)
        else:
            for m, (P, n, _k) in enumerate(arbol()):
                if n < 5: v = A(math.cos(m * 2.4), math.sin(m * 2.4)); Q = mov(P, *p, ee) + v * q * 1.1 - A(0, .5 * q * q); r.append(linea(mov(Q - Q[0], g=q * 2 * math.sin(m)) + Q[0], GRIS, 1.6, (1 - q) * .9))
    # red nerviosa
    o = sale(t, b - .1, 1.0) * oc
    if o > .01:
        q = u(t, b - .1, 1.3); apagar = mez(1, .38, s(t, b2, .8))
        for m, (i, j) in enumerate(ARI): act = max(0, math.sin(t * 3.1 + m * 1.7)) ** 8; r.append(linea([NEU[i], NEU[j]], color(VIVO, ORO, act), 1.4 + act, o * apagar * (.45 + .5 * act) * sale(q, .5 * (m % 10) / 10, .5)))
        r += [disco(p, .045, VIVO, o * apagar) for p in NEU]
        ff = sale(t, b2 - .1, 1.6) if t < d2 - .1 else mez(.25, 1, sale(t, d2 - .05, 1.5))
        if t > b2 - .1: r += arbol_nodos(-3.1, -.25, .54, ff, t, oc)
    r += texto("significados", CX, 2.85, .27, entre(t, b3, c - .4, .4), ORO, True, rev=u(t, b3, .6))
    # solo percibe aquello para lo que está preparado
    z = entre(t, c - .3, d - .4, .4)
    if z > .01:
        for m in range(9):
            y = -1.2 + .42 * m; bueno = m in (3, 6); q = ((t - c + .3) * .42 + m * .27) % 1; xx = mez(2.4, -7.6 if not bueno else -1.95, q); L = np.linspace(0, .75, 24)
            yy = y + (.12 * np.sin(L * 22) if m % 3 == 0 else .12 * np.sign(np.sin(L * 17)) if m % 3 == 1 else .12 * (2 * ((L * 3.2) % 1) - 1)); X = np.stack([xx + L, yy], 1)
            if bueno: r.append(linea(X, ORO, 3, z * math.sin(PI * min(1, q * 1.02)) ** .5)); r += [aro((-1.95, y), .5 * u(q, .86, .14), ORO, 2.4, z * (1 - u(q, .86, .14)))] if q > .86 else []
            else:
                pn = mez(2.4, -1.35, min(1, q * 2)); X = np.stack([pn + L, yy + (y - .3) * 1.5 * max(0, q * 2 - 1)], 1); r.append(linea(X, GRIS, 2, z * .8 * (1 - u(q, .45, .3)) * min(1, q * 8)))
    # afuera y adentro nacen juntos
    z = entre(t, d - .1, e - 1.0, .4)
    if z > .01:
        w = np.linspace(PI * .82, PI * .16, 60); X = np.stack([.75 + 3.4 * np.cos(w), 1.15 + 1.75 * np.sin(w)], 1); q = sale(t, d3 - .1, .9); r += traza(X, q, ORO, 3, z) if t > d3 - .1 else []
        if t > d3 - .1:
            for m in range(4): k = (t * .45 + m / 4) % 1; r += pulso(en(X, k), .06, z * math.sin(PI * k))
        r += texto("externo", 4.1, -2.75, .24, entre(t, d, e - 1.0, .4), CREMA, True) + texto("interno", -3.2, -3.4, .24, entre(t, d2, e - 1.0, .4) * 0, CREMA, True) + texto("interno", CX - .05, 2.85, .24, entre(t, d2, e - 1.0, .4), ORO, True)
    # vivir ya es conocer: el pez come, caza y huye
    z = entre(t, e - .9, f - .75, .5, .45)
    if z > .01:
        k = t - e; hu = s(t, e25 - .1, 1.0); pz = A(-1.6 + .55 * k + .5 * math.sin(k * .9), .35 * math.sin(k * 1.1) - .3) + hu * A(1.5, .6); an = .22 * math.cos(k * 1.1) + .15 * hu; PZ = pez(pz, an, t * (1 + .5 * hu), 2.5); boca = PZ["eje"][0]
        for m in range(8):   # alimento
            p = A(-.2 + .62 * m * .9 + .4, -.5 + .5 * math.sin(m * 1.9)); d_ = np.linalg.norm(p - boca); r += [disco(p, .055, ORO, z * sale(t, e - .1 + .04 * m, .3) * (1 - s(t, e2 - .3, .4)) * (1 if p[0] > boca[0] + .05 else 0))]
        q = entre(t, e2 - .15, e25 + .3, .3, .8)
        if q > .01: r += dib_pez(pez(pz + A(2.7 + .5 * hu + .5 * math.sin(k * 2), .35 + .3 * math.sin(k * 2.3)), .2 * math.sin(k * 3), t * 1.6 + 2, .85), "#A9D9D2", z * q, w=2)
        r += dib_pez(PZ, VIVO, z)
        q = sale(t, e3 - .1, .9)
        if t > e3 - .1: g_ = pez(pz + A(-4.1 - 2.6 * (1 - q) + .25 * math.sin(k * 1.4), -.25), .06 * math.sin(k), t * .8, 4.0); r += dib_pez(g_, GRIS, z * q, rel="#141A24", w=3)
        o = entre(t, e4 - .1, f - .4, .4); r += pulso(PZ["centro"], .11, o) if o > .01 else []
        for m in range(3): v = (t * .7 + m / 3) % 1; r.append(aro(PZ["centro"], .2 + 1.6 * v, ORO, 2, o * (1 - v)))
    # todos los seres vivos
    z = entre(t, f - .7, g1 - 1.05, .7, .55)
    if z > .01:
        Y = -1.75; xs = [-5.3, -2.1, 2.0, 5.3]; r.append(linea([(-7, Y), (7, Y)], CREMA, 1.8, .5 * z))
        w = np.linspace(0, TAU, 120, endpoint=False); am = A(xs[0], -.35) + (1.0 * (1 + .18 * np.sin(2 * w + t * .7) + .13 * np.sin(3 * w - t * .9) + .06 * np.sin(5 * w + t)))[:, None] * np.stack([np.cos(w), np.sin(w)], 1)
        z0 = [z * sale(t, f - .6 + .16 * m, .6) for m in range(4)]
        r.append(linea(am, VIVO, 2.8, z0[0], rel="#11262A", rop=z0[0], cerrada=True)); r += dib_arbol(xs[1], Y, sale(t, f - .5, 1.3), t, .60, z0[1]); PZ = pez(A(xs[2] + .2, -.2 + .12 * math.sin(t)), .05 * math.sin(t), t, 2.3); r += dib_pez(PZ, VIVO, z0[2]); r += dib_persona(persona("observador", (.62, 2.4 + .05 * math.sin(t)), (.2, 1.8)), xs[3], Y, .86, col=VIVO, op=z0[3], rel="#16302F")
        cs = [A(xs[0] + .05, -.35), A(xs[1], .05), PZ["centro"], A(xs[3] + .12, Y + .86 * 3.6)]
        for m, p in enumerate(cs): q = sale(t, f2 - .1 + .10 * m, .5); r += pulso(p, .10, z * q) + [aro(p, .2 + .8 * ((t * .6 + m * .3) % 1), ORO, 2, z * q * (1 - (t * .6 + m * .3) % 1))] if q > .01 else []
        q = sale(t, f3 - .1, 1.1)
        if t > f3 - .1: r += traza(curva(cs, n=30), q, ORO, 2.4, z, punta=True)
        r += texto("cognición", 0, 2.35, .30, entre(t, f2, g - .4, .4), ORO, rev=u(t, f2, .6))
    # conocer y vivir: un solo trazo
    z = sale(t, g1 - .7, .8)
    if z > .01:
        O = ocho() + A(0, .55); C2 = circ((0, 0), 2.0, 240, PI / 2, PI / 2 - TAU); qt = np.roll(O[:-1], 0, 0); Q = mez(np.vstack([qt, qt[:1]]), C2, fin); dib = sale(t, g1 - .7, 1.5)
        r += traza(Q, dib, color(ORO, CREMA, fin), mez(3.2, 2.4, fin), mez(1, .9, fin)) if fin <= 0 else [linea(Q, color(ORO, CREMA, fin), mez(3.2, 2.4, fin), 1)]
        if fin < .01:
            for m in range(3): r += pulso(en(Q, (t * .22 + m / 3) % 1), .08, s(dib, .9, .1) * (1 - s(t, T.dur - 1.9, .4)))
        w = PI / 2 - .9 * (t - T.dur); r += pulso(en(Q, ((PI / 2 - w) / TAU) % 1), .085, s(t, T.dur - 2.2, .5)) if t > T.dur - 2.2 else []
        o = 1 - s(t, T.dur - 1.9, .5); h1, h2 = max(entre(t, g1, g2, .2), entre(t, g4, T.dur - 1.5, .2)), max(entre(t, g2, g2 + .45, .15, .25), entre(t, g3, g4, .15, .25))
        r += texto("conocer", 1.62, .43, .25, z * o, color(CREMA, ORO, h1), True) + texto("vivir", -1.62, .43, .25, z * o * sale(t, g2 - .1, .4), color(CREMA, VIVO, h2), True)
        r += texto("«conocer es vivir y vivir es conocer»", 0, -2.45, .28, entre(t, g1 - .1, T.dur - 1.9, .4, .5), CREMA, True, rev=u(t, g1 - .1, max(1.5, g4 - g1 + .5)))
    if c2 - .05 < t < c2 + 1.0: q = sale(t, c2 - .05, 1.0); r.append(aro(A(CX, 1.35), .9 + .9 * q, ORO, 2.6, 1 - q))
    return r
