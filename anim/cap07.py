from piezas import *
T = Tiempos(7)
a, a2, a3 = T("c07f01", "final"), T("c07f01", "Wiener"), T("c07f01", "círculo")
bA, bB, bC, bD = T("c07f02", "A"), T("c07f02", "B"), T("c07f02", "C"), T("c07f02", "D")
c, c2 = T("c07f03", "curva"), T("c07f03", "vuelve"); d, d2 = T("c07f04", "retroalimentación"), T("c07f04", "acción")
e, e2, e3 = T("c07f05", "uróboro"), T("c07f05", "serpiente", gesto=False), T("c07f05", "cola"); f, f2, f3 = T("c07f06", "integran"), T("c07f06", "empuja"), T("c07f06", "fin")
g, g2, g3, g4 = T("c07f07", "aprender"), T("c07f07", "aprender", 2), T("c07f07", "Cambiar"), T("c07f07", "cambio", gesto=False); h, h2 = T("c07f08", "equilibrio"), T("c07f08", "biológicos"); h3 = T("c07f08", "circular")
R = 2.0; L = TAU * R; W = .9
def dobla2(x, n=240):
    """línea centrada que se curva hacia abajo hasta ser el círculo de radio R con centro 0; empieza en la izquierda"""
    k = max(1e-4, x) * TAU / L; ss = np.linspace(-L / 2, L / 2, n); X = np.sin(k * ss) / k; Y = -(1 - np.cos(k * ss)) / k + x * R; return np.stack([X, Y], 1)
def serpiente(rot, f, t, op):
    """anillo con cuerpo de grosor variable: la cabeza muerde la cola"""
    n = 260; z = np.linspace(0, 1, n); m = max(4, int(n * f)); w = rot + .30 - z * (TAU * 1.0); lat = .022 * np.sin(w * 6 + t * 2)
    cu = (R + lat)[:, None] * np.stack([np.cos(w), np.sin(w)], 1); N = np.stack([np.cos(w), np.sin(w)], 1)
    gr = .20 * (np.interp(z, [0, .012, .035, .06, .085, .115, .45, .8, 1], [.45, .80, 1.18, 1.22, .92, .86, 1.0, .55, .10]))
    cu, N, gr = cu[:m], N[:m], gr[:m]; C = np.vstack([cu + N * gr[:, None], (cu - N * gr[:, None])[::-1]])
    r = [linea(C, VIVO, 2.6, op, rel="#16302F", rop=op, cerrada=True)]
    for i in range(34, m - 14, 5):
        q = gr[i]; r.append(linea(curva([cu[i] + N[i] * q * .8, cu[min(m - 1, i + 3)], cu[i] - N[i] * q * .8], n=6), VIVO, 1.3, .6 * op))
    if m < 30: return r
    ho = cu[14] + N[14] * .10; r += [disco(ho, .042, ORO, op), linea([cu[0], cu[11] - N[11] * .05], VIVO, 1.8, op), linea(curva([cu[24] + N[24] * gr[24], cu[27], cu[24] - N[24] * gr[24]]), VIVO, 1.6, .8 * op)]
    return r
def bobina(k, am, t):
    """círculo que da vueltas sobre sí mismo: aprender a aprender"""
    z = np.linspace(0, TAU, 700); w = PI / 2 - z; n = 12; ph = n * z - t * 1.6
    return np.stack([(R + am * np.cos(ph)) * np.cos(w) + am * .9 * np.sin(ph) * np.sin(w), (R + am * np.cos(ph)) * np.sin(w) - am * .9 * np.sin(ph) * np.cos(w)], 1)
def dibuja(t):
    r = []; x = s(t, c - .1, max(1.2, c2 - c + .1)); P = dobla2(x); cie = x > .999; fin = s(t, T.dur - 1.6, 1.2); acer = s(t, e - .5, 1.4) * (1 - s(t, f - .7, 1.0)); camara(1 + .27 * acer, 0, -.27 * acer)
    serp = s(t, e - .1, 1.2) * (1 - s(t, f - .6, .8)); bob = s(t, g2 - .15, 1.3); bob2 = s(t, g3 - .1, 1.3); am = (.20 * bob + .32 * bob2) * (1 - s(t, h - 1.4, 1.2)); zz = 1 + .0 * serp
    # extremos de la línea, que se recogen
    ext = 1 - x
    if ext > .01:
        for q, sg in ((P[0], -1), (P[-1], 1)):
            w = -x * PI * (1 if sg > 0 else -1); r.append(linea([q, q + sg * 9 * ext ** 2 * A(math.cos(w), math.sin(w) * 1)], CREMA, 2.4, .85))
    base = (1 - serp) * (1 if am < .01 else 0); vivo = entre(t, h2 - .1, 1e9, .6) * (1 - fin)
    if am < .01: r.append(linea(P, color(CREMA, VIVO, vivo), 2.4 + 1.2 * vivo, .85 * max(.0, 1 - serp)))
    else: r.append(linea(bobina(0, am, t), color(CREMA, ORO, .5 * bob2), 2.2, .9))
    if serp > .01: r += serpiente(PI / 2 - (t - e) * .5, sale(t, e - .1, max(1.3, e3 - e)) , t, serp)
    # vuelve la causa final: una luz desde la derecha que traza un círculo pequeño
    o = 1 - s(t, bA - .9, .7)
    if o > .01:
        q = s(t, a - 1.0, 1.4); p = A(mez(7.6, 2.2, q) - 1.6 * u(t, a + .4, max(.5, a3 - a - .4)), 0); tr = sale(t, a3 - .05, 1.1); C = circ((0, 1.35), .95, 120, 0, -TAU)
        if t < a3 - .7: r += pulso(p, .10, o * s(t, a - 1.0, .3)); r += [linea(np.stack([np.linspace(p[0] + .1, p[0] + 1.6 * (1 - q) + .1, 8), np.zeros(8)], 1), ORO, 4, .5 * o * (1 - q))]
        else: k = s(t, a3 - .7, .65); pp = mez(p, C[0], k) if tr <= 0 else en(C, tr if tr < 1 else ((t - a3 - 1.05) * .5) % 1); r += traza(C, tr, ORO, 3, o); r += pulso(pp, .10, o)
        r += texto("causa final", 4.6, .75, .25, entre(t, a, bA - .8, .4) * (1 - s(t, a2 - .4, .5)), ORO, True, rev=u(t, a, .5))
        r += texto("Wiener", 3.9, 1.3, .27, entre(t, a2, bA - .8, .4), CREMA, rev=u(t, a2, .4))
    if t < a - .6: r += pulso((0, 0), op=1 - s(t, a - 1.4, .6))
    # nodos a b c d
    fr = [.125, .375, .625, .875]; on = 1 - s(t, e - .7, .7); nod = [en(P, z) for z in fr]; tt = [bA, bB, bC, bD]
    if t > bA - .1 and on > .01:
        for n in range(4):
            q = sale(t, tt[n], .4); v = nod[n] / (np.linalg.norm(nod[n]) + 1e-6); of = mez(A(0, .52), v * .58, x); of = of / (np.linalg.norm(of) + 1e-6) * .56; hot = entre(t, tt[n], tt[n] + .9, .1, .6)
            r += [disco(nod[n], .15 * q, FONDO, on), aro(nod[n], .15 * q, color(CREMA, ORO, max(hot, .0)), 2.8, on * q)] + texto("abcd"[n], *(nod[n] + of), .27, on * q, color(CREMA, ORO, hot), True)
        for n in range(3):
            q = sale(t, tt[n + 1] - .28, .32)
            if q > 0: z0, z1 = fr[n] + .018, fr[n + 1] - .018; r += flecha(None, None, ORO, 3.2, on, q, P=parte(P, z0, z1), t=.2)
        q = sale(t, c2 - .05, .6)
        if q > 0 and cie: w0 = PI / 2 - PI + .0; Q = circ((0, 0), R, 80, en_ang(fr[3]) - .075, en_ang(fr[0]) - TAU + .075); r += flecha(None, None, ORO, 3.2, on, q, P=Q, t=.2)
    # pulso circulando
    if t > bA - .1:
        ks = list(zip(tt, fr)); z = 0
        if t < bD + .1:
            z = fr[0]
            for (t0, z0), (t1, z1) in zip(ks, ks[1:]): z = mez(z0, z1, s(t, t1 - .35, .35)) if t > t1 - .36 else z
            r += pulso(en(P, z), .085, s(t, bA - .1, .2))
        elif not cie: r += pulso(en(P, fr[3]), .085)
        else:
            w = PI / 2 - W * (t - T.dur) ; w0 = en_ang(fr[3]); k = s(t, c2, 1.6); wv = w0 - (t - c2) * 1.9 * 1
            ww = wv if t < d - .2 else None; t1 = d - .2; w1 = w0 - (t1 - c2) * 1.9
            if ww is None:    # enlaza sin salto con el giro que hereda el capítulo 8
                D = (T.dur - t1); fal = (PI / 2 - w1); fal = fal - TAU * round((fal + W * D) / TAU); ww = w1 + fal * (t - t1) / D
            q = 1 - .0 * serp
            if am > .01:
                B = bobina(0, am, t); r += pulso(en(B, ((PI / 2 - ww) / TAU) % 1), .085)
            else: r += pulso(R * A(math.cos(ww), math.sin(ww)), .085, 1 - .85 * serp)
            for m in range(1, 9): r.append(disco(R * A(math.cos(ww + m * .06), math.sin(ww + m * .06)), .05 * (1 - m / 9), ORO, .4 * (1 - m / 9) * (am < .01) * (1 - serp)))
    r += texto("retroalimentación", 0, -3.05, .29, entre(t, d, e - .5, .4), ORO, rev=u(t, d, .8))
    z = entre(t, d2 - .1, e - .7, .4)
    if z > .01:
        for m in range(3): k = (t * .5 + m / 3) % 1; r.append(aro((0, 0), R * (1 - k * .8), ORO, 1.6, .4 * z * math.sin(PI * k)))
    r += texto("uróboro", 0, -3.25, .29, entre(t, e, f - .5, .4), VIVO, True, rev=u(t, e, .5))
    # la causa que empuja y la que busca un fin
    z = entre(t, f - .3, g - .4, .5)
    if z > .01:
        r.append(linea(circ((0, 0), R, 80, PI / 2 + .1, PI * 1.5 - .1), ORO, 5, z * sale(t, f2 - .1, .4) * .9)); r.append(linea(circ((0, 0), R, 80, PI / 2 - .1, -PI / 2 + .1), VIVO, 5, z * sale(t, f3 - .1, .4) * .9))
        q = sale(t, f2 - .1, .5); r += flecha(A(-5.6, 0), A(-5.6 + 3.2 * q, 0), ORO, 4, z * (q > 0), 1, t=.26) if q > 0 else []
        q = sale(t, f3 - .1, .6)
        if q > 0:
            pf = A(5.2, 0); r += [aro(pf, .55 * q, VIVO, 2.4, z), aro(pf, .30 * q, VIVO, 2.4, z), disco(pf, .09, ORO, z)]; k = np.linspace(0, 1, 40); r += [linea(np.stack([2.2 + 2.4 * k, .0 * k], 1)[:max(2, int(40 * q))], VIVO, 2.4, z * .8)]
        r += texto("empuja", -4.3, .55, .24, z * sale(t, f2, .4), ORO, True) + texto("fin", 5.2, .95, .24, z * sale(t, f3, .4), VIVO, True)
    r += texto("aprender a aprender", 0, -3.35, .27, entre(t, g2, h - 1.2, .4) , ORO, True, rev=u(t, g2, .8))
    # equilibrio: la oscilación se amortigua alrededor de un nivel
    z = entre(t, h - .5, T.dur - 1.2, .6)
    if z > .01:
        xx = np.linspace(-7.6, 7.6, 320); amo = .95 * np.exp(-(t - h + .5) * .55) * 1.0 + .10; y = amo * np.sin(xx * 1.6 - t * 2.4) * np.clip((np.abs(xx) - R) / 1.2, 0, 1); mk = np.abs(xx) > R
        for q in (xx < -R, xx > R): r.append(linea(np.stack([xx[q], y[q]], 1), VIVO, 2.4, z * .85)); 
        for sg in (-1, 1): r += [linea([(sg * 2.3, .55 * k), (sg * 7.5, .55 * k)], CREMA, 1, .30 * z) for k in (-1, 1)]
        r += texto("equilibrio", 0, -.12, .25, entre(t, h, T.dur - 1.3, .4), CREMA, True)
    if h3 - .05 < t < h3 + 1.0: q = sale(t, h3 - .05, 1.0); r.append(aro((0, 0), R * (1 + .28 * q), VIVO, 3, 1 - q))
    return r
def en_ang(f): return PI * 1.5 - f * TAU
