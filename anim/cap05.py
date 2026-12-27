from piezas import *; from cap04 import LUZ
T = Tiempos(5)
a, a2 = T("c05f01", "tiempo"), T("c05f01", "Newton"); b = T("c05f02", "perdió"); c = T("c05f03", "medir")
d, d2, d3 = T("c05f04", "sola"), T("c05f04", "eficiente"), T("c05f04", "empuja"); e, e2, e3 = T("c05f05", "apagando"), T("c05f05", "final"), T("c05f05", "olvidada")
f = T("c05f06", "mundo"); g, g2, g3, g4, g5 = T("c05f07", "universo"), T("c05f07", "verdad"), T("c05f07", "preciso"), T("c05f07", "medible"), T("c05f07", "ordenado")
h, h2, h3 = T("c05f08", "fenómeno"), T("c05f08", "causa"), T("c05f08", "antes")
NOM = ["materia", "forma", "eficiente", "final"]; ALT = 2.9; LH = 3.6; RB = .46
def dibuja(t):
    r = []; arma = s(t, a - .1, 1.3); y0 = mez(0, ALT, arma); mundo = s(t, f - .3, 1.6); fin = s(t, T.dur - 1.6, 1.3)
    # riel del péndulo: es el mismo hilo
    yy = mez(mez(y0, 5.2, mundo), -1.0, fin); 
    if fin < .01 or fin > .3: r.append(hilo(recta(yy if fin < .3 else mez(-4.6, -1., s(t, T.dur - 1.3, 1.0)))))
    # cuatro causas colgadas como esferas que se transmiten el impulso
    tn = t - a2; per = 1.9
    for n in range(4):
        x = mez(LUZ[n], (n - 1.5) * 2 * RB * 1.01, arma); fase = (tn % per) / per; am = .62 * u(t, a2 - .02, .15) * (1 - s(t, d - .1, .9))
        th = 0
        if tn > 0:
            v = math.sin(fase * TAU)
            if n == 0 and v < 0: th = v * am
            if n == 3 and v > 0: th = v * am
        solo = s(t, e3 - .4, 1.6)       # queda sola la eficiente
        if n >= 2 and t > d3:
            z = t - d3; am2 = .5 * math.exp(-z * .12); v = math.sin(z * 2.9); x = mez(x, 0, solo) if n == 2 else x
            if n == 2: th = am2 * v * solo - .16 * max(0, 1 - abs(z - .0) / .35) * (1 - solo) if solo > 0 or z < .35 else 0
            else: th = am2 * max(0, v)
        elif n == 2: x = mez(x, 0, solo)
        apag = [s(t, e - .1, .9), s(t, e + .5, .9), 0, s(t, e2 - .05, 1.8)][n]; cae = 0 if n == 2 else s(t, [e + .9, e + 1.4, 0, e3 - .1][n], 1.5)
        th *= 1 - apag * .9
        an = A(x, y0); p = an + (LH * arma) * A(math.sin(th), -math.cos(th)); p = p + A(0, -2.2 * cae ** 2) ; o = (1 - cae) * (1 - s(t, f - .2, .6))
        if o <= .01: continue
        luz = 1 - apag; q = arma
        if n == 3 and t < e2 + 1: luz *= 1 - .55 * entre(t, b - .1, c - .4, .15, .5) * (.5 + .5 * math.sin(t * 26))
        r.append(linea([an, p], CREMA, 1.6, .7 * q * (1 - cae) * o)) if cae < .05 else None
        esp = max(0, entre(t, d2, e, .4) if n == 2 else 0)
        if q > .05: r += [disco(p, RB * q, color(SOMBRA, "#4A3A1C", luz * (.45 + .55 * esp)), o), aro(p, RB * q, color(GRIS, ORO, luz), 2.4 + 1.6 * esp, o * mez(.45, 1, luz))]
        r += pulso(p, .075 * (1 + .5 * esp), o * luz)
        if cae > 0:
            for m in range(7): w = m * 2.4; r.append(disco(p + A(math.cos(w), math.sin(w) - .5) * cae * .9, .03, GRIS, (1 - cae) * .9))
    # nombres
    for n in (2, 3):
        o = entre(t, d2 if n == 2 else e2, f - .4 if n == 2 else e3 + .5, .4, .8)
        if n == 2: r += texto("eficiente", mez((.5) * 2 * RB, 0, s(t, e3 - .4, 1.6)) , y0 - LH - 1.55, .28, o, ORO, rev=u(t, d2, .5))
        else: r += texto("final", 3.3, y0 - LH + .55, .26, o, color(ORO, GRIS, s(t, e2 + .6, 1.0)), True, rev=u(t, e2, .4))
    # medir: transportador y regla
    o = entre(t, c - .05, e - .2, .5, .8)
    if o > .01:
        k = sale(t, c - .05, 1.0); an = A(0, y0); w = np.linspace(-PI / 2 - .85 * k, -PI / 2 + .85 * k, 60); Rm = LH + .72
        r.append(linea(an + Rm * np.stack([np.cos(w), np.sin(w)], 1), CREMA, 1.8, o * .8))
        for m, w in enumerate(np.linspace(-.85, .85, 35)):
            if abs(w) <= .85 * k: L = .24 if m % 5 == 2 else .12; v = A(math.sin(w), -math.cos(w)); r.append(linea([an + Rm * v, an + (Rm - L) * v], ORO if m % 5 == 2 else CREMA, 1.7, o * .85))
        x = np.linspace(-6.4, 6.4, 65)
        for m, xx in enumerate(x):
            z = sale(t, c + .012 * m, .4)
            if z > 0: r.append(linea([(xx, -3.45), (xx, -3.45 + (.34 if m % 8 == 0 else .16) * z)], CREMA, 1.6, .7 * o))
        r.append(linea([(-6.4, -3.45), (-6.4 + 12.8 * k, -3.45)], CREMA, 2, .8 * o))
    # un mundo: planetario ordenado
    o = s(t, f - .1, 1.2) * (1 - s(t, T.dur - 1.7, 1.0))
    if o > .01:
        z = mez(1.5, 1, s(t, f - .3, 2.2)); ce = A(0, 0); RU = 3.25 * z
        ph = lambda n: (t - h - 1) * .5 / (n + 1) ** .8 + 2.6 - n * .62
        r += pulso(ce, .13 + .03 * entre(t, g2, g3, .3), o); r += [aro(ce, .3 + .9 * u(t, g2, .9), ORO, 2, o * (1 - u(t, g2, .9)))] if t > g2 else []
        for n in range(5):
            R_ = (.62 + .52 * n) * z; q = sale(t, f - .1 + .14 * n, 1.0); r += traza(circ(ce, R_, 110, ph(n), ph(n) - TAU), q, CREMA, 1.6, .55 * o); pp = ce + R_ * A(math.cos(ph(n)), math.sin(ph(n)))
            r += [disco(pp, .07 + .025 * ((n * 3) % 4), CREMA if n % 2 else "#C9BFA9", o * q)]
        q = sale(t, g - .05, 1.1)
        if t > g - .05: r += traza(circ(ce, RU, 160, PI / 2, PI / 2 - TAU), q, ORO, 3, o)
        q = sale(t, g4 - .05, .9)
        if t > g4 - .05:
            for m in range(72):
                if m / 72 < q: w = PI / 2 - m * TAU / 72; L = .22 if m % 6 == 0 else .11; v = A(math.cos(w), math.sin(w)); r.append(linea([ce + RU * v, ce + (RU - L) * v], ORO if m % 6 == 0 else CREMA, 1.7, o))
        q = sale(t, g3 - .05, .8)
        if t > g3 - .05: r += [linea([ce - A(RU * q, 0), ce + A(RU * q, 0)], CREMA, 1, .45 * o), linea([ce - A(0, RU * q), ce + A(0, RU * q)], CREMA, 1, .45 * o)]
        q = sale(t, g5 - .05, 1.0)
        if t > g5 - .05:
            for m in range(-9, 10):
                xx = m * .78
                if abs(xx) < 7.2 * q: r.append(linea([(xx, -4.2), (xx, 4.2)], VIVO if False else CREMA, .9, .13 * o * q))
                if abs(m) < 6 and abs(xx) < 4.2 * q: r.append(linea([(-7.3, xx), (7.3, xx)], CREMA, .9, .13 * o * q))
        r += texto("un único universo", -5.05, 3.05, .21, entre(t, g, T.dur - 2, .4) * o, ORO, True, rev=u(t, g, .7))
        # todo fenómeno remite a otro anterior
        if t > h - .1:
            for n in range(4, 0, -1):
                q = sale(t, h + .22 * (4 - n) if n > 2 else h2 + .22 * (2 - n), .5)
                if q <= 0: continue
                p1 = (.62 + .52 * n) * A(math.cos(ph(n)), math.sin(ph(n))); p0 = (.62 + .52 * (n - 1)) * A(math.cos(ph(n - 1)), math.sin(ph(n - 1))); d_ = p0 - p1; m_ = (p0 + p1) / 2 + .16 * A(-d_[1], d_[0]); r += flecha(None, None, ORO, 2.4, o, q * .93, P=curva([p1, m_, p0]), t=.15)
            p0 = .62 * A(math.cos(ph(0)), math.sin(ph(0))); q = sale(t, h3, .4); r += [aro(p0, .1 + .22 * q, ORO, 2.2, o * q)]
        r += texto("antes", 5.3, -3.0, .24, entre(t, h3, T.dur - 1.9, .4) * o, ORO, True)
    if fin > .3: r += pulso((mez(-7, 0, s(t, T.dur - 1.4, 1.25)), mez(-4.6, -1., s(t, T.dur - 1.3, 1.0))), op=fin)
    if d3 - .05 < t < d3 + .9: q = sale(t, d3 - .05, .9); r.append(aro(A(2 * RB, y0 - LH), .3 + .8 * q, ORO, 2.6, 1 - q))
    return r
