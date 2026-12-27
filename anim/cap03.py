from piezas import *; from figuras import *
T = Tiempos(3)
a = T("c03f01", "semilla"); b, b2 = T("c03f02", "árbol"), T("c03f02", "todavía"); c, c2 = T("c03f03", "potencia"), T("c03f03", "posibilidad")
d, d2 = T("c03f04", "cumple"), T("c03f04", "acto"); e, e2, e3, e4 = T("c03f05", "potencia"), T("c03f05", "futuro"), T("c03f05", "acto"), T("c03f05", "presente")
f = T("c03f06", "mármol"); g, g2, g3, g4 = T("c03f07", "escultor"), T("c03f07", "potencia"), T("c03f07", "sale"), T("c03f07", "acto")
h, h2 = T("c03f08", "paso"), T("c03f08", "movimiento"); i, i2, i3 = T("c03f09", "mármol"), T("c03f09", "esculpirse"), T("c03f09", "mueva"); i1 = T("c03f09", "Necesita")
E0 = .98; E1 = e
def dibuja(t):
    zz = s(t, a - 1.6, 1.8) * (1 - s(t, b - .5, 1.6)); camara(mez(1, 2.6, zz), 0, mez(0, -2.45, zz) * (1 if zz < 1 else 1))
    r = []; Y = mez(-2.2, -2.6, s(t, f - 1.6, 1.4)); r.append(hilo(recta(Y)))
    # semilla bajo tierra
    ent = s(t, a - .75, .75); ps = A(0, mez(-2.2, -2.95, ent)); o = 1 - s(t, f - 1.2, .8)
    if t > a - .8 and o > 0:
        r += semilla(ps, o * s(t, a - .3, .4), 1.25 + .07 * math.sin(t * 2.2)); r += [aro(ps, .32 + .5 * ((t * .5) % 1), ORO, 1.6, .5 * o * (1 - (t * .5) % 1) * s(t, a, .5))]
        for k in range(5):  # raíces
            q = (k - 2) * .42; P = curva([ps + A(q * .1, -.1), ps + A(q * .9, -.35 - .1 * (k % 2)), ps + A(q * 1.9, -.55 - .12 * ((k + 1) % 2))]); r += traza(P, .55 * sale(t, a + .3 + .1 * k, 2) + .45 * sale(t, d, 2), CREMA, 1.4, .6 * o)
    # árbol en potencia: puntos; en acto: trazo
    og = sale(t, b, .8) * mez(1, .62, s(t, b2, .8)) * (1 - s(t, d + .4, 1.5)) * (.8 + .2 * math.sin(t * 2.4)) * (1 + .9 * entre(t, c2 - .05, d, .4, .6))
    if og > .01: r += dib_arbol(0, Y, sale(t, b, 1.3), t, 1.02, og, CREMA, punteado=True)
    cre = sale(t, d, 2.4) * (1 - s(t, f - 1.5, 1.4))
    if t > d and cre > .01: r += dib_arbol(0, Y, cre, t, 1.02, 1, CREMA)
    if t > d and cre > .05:   # savia: el pulso sube por el tronco
        for k in range(3): z = ((t * .55 + k / 3) % 1); r += pulso((.03 * math.sin(z * 9), mez(ps[1], Y + 2.6 * cre, z)), .05, math.sin(z * PI) * min(1, cre * 1.5))
    oo = 1 - s(t, f - 1.4, .6)
    r += texto("potencia", -4.3, -1.15, .27, sale(t, c, .4) * oo, ORO, rev=u(t, c, .6)); r += texto("acto", 4.5, .9, .27, sale(t, d2, .4) * oo, ORO, rev=u(t, d2, .4))
    r += texto("futuro", -4.3, -1.72, .2, sale(t, e2, .4) * oo, CREMA, True); r += texto("presente", 4.5, .33, .2, sale(t, e4, .4) * oo, CREMA, True)
    if t > c: r += traza(curva([(-3.2, -1.25), (-1.6, -1.6), (-.35, ps[1] + .15)]), sale(t, c, .7), ORO, 1.4, .6 * oo)
    if t > d2: r += traza(curva([(3.75, .85), (3.0, 1.0), (2.35, .75)]), sale(t, d2, .6), ORO, 1.4, .6 * oo)
    for tt, p, co in ((E1, ps, ORO), (e3, A(0, 1.0), VIVO)):   # potencia y acto, nombrados otra vez
        if tt - .05 < t < tt + 1.1: q = sale(t, tt - .05, 1.1); r.append(aro(p, .35 + (1.0 if co == ORO else 2.2) * q, co, 2.4, (1 - q) * oo))
    # el mármol
    C, I, S = estatua(); yb = Y + .2 * E0
    if t > f - .35:
        m = sale(t, f - .25, 1.1); r += pedestal(0, Y, E0, m)
        esc = s(t, g3 - .1, max(1.2, g4 - g3 + .1)) * (1 - s(t, i - .75, .95)) + s(t, i3 - .05, 1.2); B = mov(BLOQUE, 0, yb, E0); Cs = mov(C, 0, yb, E0)
        # talla: el bloque baja como un velo de arriba hacia abajo
        corte = mez(4.6, -.05, esc) * E0 + yb
        bl = Polygon(B).intersection(Polygon([(-3, -5), (3, -5), (3, corte), (-3, corte + .25)])) if esc < .999 else None
        gh = sale(t, g2 - .1, .8) if t < i - .8 else .8 * sale(t, i1, .6)
        if esc > 0: r += dib_estatua(0, yb, E0, op=min(1, esc * 3), esf=s(t, g4 - .2, .8) * (1 - s(t, i - .8, .3)) + s(t, i3 + .5, .6), t=t)
        if bl is not None and not bl.is_empty:
            Q = np.array(bl.exterior.coords)[:-1]; r += [linea(Q, CREMA, 0, 0, rel=SOMBRA, rop=.93 * m, cerrada=True)] + traza(np.vstack([Q, Q[:1]]), m, CREMA, 2.4, 1)
            for k in range(7):
                for v in recorta(mov(veta(k), 0, yb, E0), Q): r += traza(v, m, CREMA, 1, .28)
            if gh > 0:   # la estatua en potencia, adentro
                pu = res(np.vstack([Cs, Cs[:1]]), 150)
                r += [disco(p, .016, ORO, gh * (.55 + .4 * math.sin(t * 3 + k * .2))) for k, p in enumerate(pu) if p[1] < corte - .05]
    # el escultor
    os_ = entre(t, g - .1, h - .5, .8, .8); vuelve = sale(t, i1 - .1, .9)
    o2 = max(os_, vuelve * (1 - s(t, T.dur - 1.3, .8)))
    if o2 > .01:
        tra = s(t, g3 - .4, .4) * (1 - s(t, g4 + .2, .5)); gol = max(0, math.sin(t * 9)) ** 3 * tra; yy = mez(3.1, 1.6, s(t, g3, max(1.2, g4 - g3))) if t < i1 - .5 else 2.7
        cerca = sale(t, i3 - .05, .35) if t > i1 - .5 else 0
        m1 = A(.78 - .28 * gol, yy + .28 + .22 * gol) if t < i1 - .5 else A(.55 + .47 * cerca, 2.35 + .33 * cerca + .04 * math.sin(t)); m2 = A(1.0, yy) if t < i1 - .5 else A(.7, 2.1)
        x = -2.55 - 1.0 * (1 - o2); e = 1.08; r += dib_persona(persona("escultor", m1, m2, incl=.10 + .05 * gol, cab=-.05 + .12 * s(t, g3, 2)), x, Y, e, op=o2, f=1)
        if t < i1 - .5:
            pc = A(x, Y) + e * m2; r += cincel(pc + A(.36, -.02), PI / 2 + .1, o2); r += mazo(A(x, Y) + e * m1 + A(.10, .10), -.9 + .7 * gol, o2)
            if tra > .1:   # esquirlas
                for k in range(16):
                    v = (t * 1.6 + k * .37) % 1; an = 2.4 + 1.3 * math.sin(k * 5.1); q = pc + A(.42, 0) + A(math.cos(an) * 1.3 * v, math.sin(an) * .9 * v - 1.8 * v * v); r.append(forma(mov(A([0, 0], [.07, .02], [.03, .08]), *q, .9, k + t * 4), CREMA, tra * (1 - v)))
        elif cerca > .02:
            pc = A(x, Y) + e * (m1 + A(.12, .05)); k = u(t, i3, 1.0); r += pulso(pc, .06 + .05 * (1 - k), cerca * o2) + [aro(pc, .2 + 1.0 * k, ORO, 2.2, 1 - k)]
    # paso de la potencia al acto
    q = entre(t, h - .1, i - .3, .5, .5)
    if q > .01:
        r += texto("potencia", -4.6, .55, .25, q, CREMA, True) + texto("acto", 4.2, .55, .25, q, CREMA, True)
        P1 = curva([(-3.3, .6), (-2.3, 1.2), (-1.45, 1.35)]); P2 = curva([(1.45, 1.35), (2.4, 1.2), (3.3, .72)]); r += flecha(None, None, ORO, 2.6, q, sale(t, h, .7), P=P2) + traza(P1, sale(t, h, .5), ORO, 2.6, q)
        z = (t * .5) % 1; r += pulso(en(np.vstack([P1, P2]), z), .06, q * math.sin(z * PI)); r += texto("movimiento", 0, 2.95, .27, entre(t, h2, i - .3, .4), ORO, rev=u(t, h2, .6))
    # el mármol solo no puede: herramientas quietas que caen
    q = entre(t, i - .1, i1 + .1, .4, .5)
    if q > .01:
        k = u(t, i2 - .1, .75) ** 2; flo = .08 * math.sin(t * 3) * (1 - k)
        r += cincel(A(2.6, mez(.6 + flo, Y + .06, k)), mez(.5, PI / 2, k), q) + mazo(A(3.4, mez(1.1 - flo, Y + .18, k)), mez(.4, -PI / 2, k), q)
    # pulso
    if t < a - .05: r += pulso(ps if t > a - .75 else (0, -2.2), op=1 - s(t, a - .35, .3))
    if t > f - 1.2:
        z = mez(((t - f) * 1.2 + 7.0) % 14 - 7, 0, s(t, T.dur - 1.5, 1.3)); r += pulso((z, Y), op=s(t, f - 1.2, .6))
    return r
