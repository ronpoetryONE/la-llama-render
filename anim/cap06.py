from piezas import *; from figuras import *
T = Tiempos(6)
a, a2, a3 = T("c06f01", "Aristóteles"), T("c06f01", "vivos"), T("c06f01", "distinto"); b, b2 = T("c06f02", "dirigido"), T("c06f02", "mueve")
c, c2, c3, c4 = T("c06f03", "unido"), T("c06f03", "Eidos"), T("c06f03", "unifica"), T("c06f03", "alma")
d, d2, d3 = T("c06f04"), T("c06f04", "entelequia"), T("c06f04", "alma", 2); d4 = T.fin("c06f04"); e, e2 = T("c06f05", "posible"), T("c06f05", "realidad")
f = T("c06f06", "giro"); g0 = T("c06f07"); g, g2, g3, g4 = T("c06f07", "cerrado"), T("c06f07", "precursor"), T("c06f07", "Maturana"), T("c06f07", "clausura")
g1 = T("c06f07", "externas")
SUP = .55
_r = np.random.default_rng(3); POL = np.stack([_r.uniform(0, 1, 210), _r.uniform(-1, 1, 210), _r.uniform(0, TAU, 210), _r.uniform(.6, 3.3, 210)], 1)
def dibuja(t):
    r = []; sube = s(t, a - .9, 1.3); fuera = s(t, f - .6, 1.4); fin = s(t, T.dur - 1.7, 1.4)
    # superficie del agua: el hilo
    y0 = mez(mez(-1, SUP, sube), 4.8, fuera); x = np.linspace(-7.8, 7.8, 200); am = .07 * sube
    if fuera < .99: r.append(hilo(np.stack([x, y0 + am * np.sin(1.7 * x - t * 1.6) * (1 / (1 + np.exp(-(x + 3.2) * 2)))], 1)))
    if t < a - .3: r += pulso((0, y0), op=1 - s(t, a - .8, .5))
    # Aristóteles en la orilla
    o = sale(t, a - .1, .9) * (1 - s(t, f - .8, .7))
    if o > .01:
        P = persona("aristoteles", (.72 + .05 * math.sin(t), 2.35 + .12 * math.sin(t * .7)), (.42, 2.0), incl=.05, cab=-.22 + .05 * math.sin(t * .6))
        r += dib_persona(P, -5.55, y0, .78, f=sale(t, a - .1, 1.3), op=o, rop=s(t, a + .3, .8))
    # el pez: recorrido
    gira = s(t, f - .5, 2.0); w = -(t - f) * .95 + PI / 2; w0 = min(1, max(0, (t - a2 + .4)))
    lib = A(.5 + 2.3 * math.sin(t * .42 - .9), -1.75 + .42 * math.sin(t * .84)); vx = 2.3 * .42 * math.cos(t * .42 - .9); sg = 1 if vx >= 0 else -1
    quieto = s(t, c4 - .1, .9); pos = mez(lib, A(.6, -1.45), quieto); ang = 0.
    # nado libre: el rumbo sigue la velocidad de una órbita ancha
    q = t * .62 - a2 * .62 + PI; orb = A(2.7 * math.cos(q), -1.50 + .42 * math.sin(q)); rumbo = math.atan2(.42 * math.cos(q), -2.7 * math.sin(q))
    obj = 2 * PI * round((rumbo) / TAU); pos = mez(orb + A(0, .5 * math.sin(rumbo) ** 2 * (max(0, math.cos(q)) ** 2 - .6 * max(0, -math.cos(q)) ** 2)), A(.6, -1.45), quieto); ang = mez(rumbo, obj, quieto)
    pos = pos + A(0, .10 * math.sin(t * 1.1)) * quieto
    RC = 1.5; pc = A(0, .1) + RC * A(math.cos(w), math.sin(w)); L = mez(2.7, 2.5, gira); curv = 0 + 1.55 * gira
    if gira > 0: pos = mez(pos, pc, gira); ang = mez(ang, (w - PI / 2 - PI * 0), gira) if True else ang
    if gira > 0: tgt = w - PI / 2; base = obj; tgt = base + ((tgt - base + PI) % TAU - PI) if gira < 1 else tgt; ang = mez(base, tgt, gira)
    P = pez(pos, ang, t, L, curv, amp=mez(1, .5, gira))
    # dispersión en materia suelta y reunión desde dentro
    disp = s(t, c - .45, .9) * (1 - s(t, c3 - .1, 1.6)); cuerpo = sale(t, a2 - .05, 1.4) * (1 - s(t, c - .5, .6)) + s(t, c3 + .5, 1.2)
    op = 1 - s(t, T.dur - 1.7, .7)
    pot = entre(t, e - .55, f - .5, .5, .4)
    luz = sale(t, c2 - .05, .6)
    vida = entre(t, d3, d4 + .1, .5)
    if cuerpo * op > .01 and t > a2 - .05:
        solid = mez(1, mez(.12, 1, s(t, e2 - .1, .8)), pot)
        r += dib_pez(P, VIVO, op * min(1, cuerpo) * solid, f=1 if t > c else sale(t, a2 - .05, 1.4), w=2.8 + 1.2 * vida)
        if pot > .01:
            for k, z in enumerate(res(P["C"], 90)): r.append(disco(z, .022, ORO, pot * (1 - s(t, e2, .8)) * (.6 + .4 * math.sin(k + t * 4)) * sale(t, e - .1, .5)))
    if disp > .01 or (t > c - .5 and t < c3 + 2):
        E = P["eje"]; N = len(E) - 1
        for u_, v_, w_, rr in POL:
            i = int(u_ * N); wd = 2.9 * .13 * math.sin(PI * min(1, u_ + .06) ** .62); tg = E[i] + A(0, v_ * wd); z = tg + disp * rr * A(math.cos(w_ + t * .5), .55 * math.sin(w_ + t * .5)) * 1.15; z[1] = min(z[1], SUP - .15) if disp > .3 else z[1]
            r.append(disco(z, .026, color(CREMA, VIVO, 1 - disp), .75 * max(disp, .0) + .0 + .5 * entre(t, c - .4, c3 + 1.2, .3, .9) * (1 - disp)))
    if luz > 0:
        ce = P["centro"]; k = .5 + .5 * math.sin(t * 2.4); o = luz * op; r += pulso(ce, .10 + .02 * k + .05 * vida, o)
        for m in range(3): z = ((t * .45 + m / 3) % 1); r.append(aro(ce, .2 + 1.5 * z, ORO, 1.8, .55 * o * (1 - z) * entre(t, c2, d + 1.0, .3, 1)))
        for m in range(14):   # hilos que reúnen desde el interior
            z = entre(t, c3 - .1, d + .2, .6)
            if z > .01: i = int((m + .5) / 14 * (len(P["C"]) - 1)); r.append(linea(parte(np.array([ce, P["C"][i]]), 0, sale(t, c3 - .1 + .03 * m, .7), 10), ORO, 1.3, .6 * z * op))
    r += texto("Eidos", 5.2, -.55, .32, entre(t, c2, d2 - .3, .3), ORO, True, rev=u(t, c2, .35))
    r += texto("entelequia", 5.1, -.55, .29, entre(t, d2, f - .6, .35), ORO, True, rev=u(t, d2, .5))
    r += texto("«el alma es la vida»", 2.4, 2.3, .30, entre(t, d3 - .15, e - .2, .4), CREMA, True, rev=u(t, d3 - .15, 1.1))
    # intentos de dirigirlo desde fuera: se curvan y no entran
    o = entre(t, b - .25, c4 - 1.0, .4)
    if o > .01:
        for m in range(4):
            w_ = [2.95, .2, -.75, -2.4][m]; k = sale(t, b - .25 + .08 * m, 1.0); v = A(math.cos(w_), .8 * math.sin(w_)); n = A(-v[1], v[0]) * (1 if m % 2 else -1); ce = pos + A([0, 1.25, 1.45, 0][m], 0); q0 = ce + v * (2.85 if m in (1, 2) else 3.1); r += flecha(None, None, CREMA, 2.2, o * (1 - s(t, b2 - .1, .8)) * .8, k, P=curva([q0, ce + v * 2.2, ce + v * 1.75 + n * .65, ce + v * 2.1 + n * 1.5]))
        r += pulso(P["centro"], .07, entre(t, b2, c4 - .8, .3)); z = u(t, b2, .9); r.append(aro(P["centro"], .15 + .9 * z, ORO, 2, 1 - z)) if 0 < z < 1 else None
    # el círculo se cierra; las órdenes de fuera no entran; Aristóteles y Maturana a los lados
    o = 1 - s(t, T.dur - 1.6, .8)
    if t > g - .6:
        k = sale(t, g - .1, 1.6); abre = s(t, T.dur - 1.7, 1.4); C = circ((0, .1), 2.45, 200, PI / 2, PI / 2 - TAU)
        Q = morf(circ((0, .1), 2.45, 200, PI / 2, PI / 2 + TAU), recta(0.), abre) if abre > 0 else parte(C, 0, k, 200)
        r.append(linea(Q, color(ORO, CREMA, abre), 3 - .6 * abre, mez(1, .85, abre)))
        if k < 1 and len(Q): r += pulso(Q[-1], .06)
        z = entre(t, g1 - .15, g2 + .4, .4, .8)
        if z > .01:
            for m, w_ in enumerate((2.75, .4, -.4, -2.75)):
                v = A(math.cos(w_), math.sin(w_)); n = A(-v[1], v[0]) * (1 if m % 2 else -1); q0 = A(0, .1) + v * 4.6; r += flecha(None, None, CREMA, 2.2, z * .85, sale(t, g1 - .15 + .06 * m, .9), P=curva([q0, A(0, .1) + v * 3.3, A(0, .1) + v * 2.8 + n * .7, A(0, .1) + v * 3.2 + n * 1.5]))
        z = sale(t, g2 - .1, .7) * o
        if z > .01:
            P2 = persona("aristoteles", (.90, 2.85 + .05 * math.sin(t)), (.40, 2.0), incl=.04, cab=.05 * math.sin(t * .7)); r += dib_persona(P2, -5.3, -2.35, 1.02, op=z, f=sale(t, g2 - .1, 1.0), rop=z)
        z = sale(t, g3 - .1, .8) * o
        if z > .01: P2 = persona("maturana", (.88, 2.75 + .06 * math.sin(t * 1.1)), (.30, 1.85), incl=.03, cab=.04 * math.sin(t * .8 + 1)); r += dib_persona(P2, 5.3, -2.35, 1.02, espejo=True, op=z, f=sale(t, g3 - .1, 1.2), rop=z)
        r += texto("clausura operativa", 0, -3.2, .28, entre(t, g4, T.dur - 1.2, .4, .6), ORO, rev=u(t, g4, .8))
        z = s(t, T.dur - 1.2, .8); r += pulso((mez(-4, 0, z), mez(0, 0, z)), op=z)
    if a3 - .05 < t < a3 + 1.1: q = sale(t, a3 - .05, 1.1); r.append(aro(P["centro"], .4 + 1.6 * q, VIVO, 2.4, 1 - q))
    return r
