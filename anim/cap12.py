from piezas import *; from figuras import *; import cap01 as K1; from cap07 import bobina
T = Tiempos(12)
a, a1, a2 = T("c12f01", "no"), T("c12f01", "movimiento"), T("c12f01", "ni"); afin = T.fin("c12f01")
b, b2, b3 = T("c12f02", "posible"), T("c12f02", "cambio"), T("c12f02", "cambiar"); c, c2, c3, c4 = T("c12f03", "dos", gesto=False), T("c12f03", "final"), T("c12f03", "Aristóteles"), T("c12f03", "círculo"); c5 = T("c12f03", "encuentran")
d0, d = T("c12f04"), T("c12f04", "causa"); e, e2 = T("c12f05", "Mira"), T("c12f05", "fichas"); f, f2, f3 = T("c12f06", "círculo"), T("c12f06", "comienzo"), T("c12f06", "final"); f0 = T("c12f06")
g, g2, g3, g4 = T("c12f07", "principio"), T("c12f07", "fin"), T("c12f07", "tiempo"), T.fin("c12f07")
N = 15; R = 2.0; L = SEP * N; Y = -1.2; CR = g4 + 1.1
def dibuja(t):
    r = []; W0 = PI / 2 - .9 * t
    # 1. el círculo se abre en flecha: la causalidad que no vuelve
    ab = s(t, a - 1.7, 1.5); ci = s(t, b - .1, 1.0); mz = s(t, b2 - .1, 1.2); mz2 = s(t, b3 - .15, 1.2); am = .22 * mz + .30 * mz2; o1 = 1 - s(t, c5 - .4, .7)
    if t < c5 + .4:
        yr = -.6
        if t < b - .15:
            C = circ((0, 0), R, 220, -PI / 2, -PI / 2 - TAU); H = np.stack([np.linspace(-5.6, 5.6, 220), np.full(220, yr)], 1); Q = morf(C, H, ab, 220); r.append(linea(Q, color(CREMA, ORO, ab), mez(2.4, 4, ab), mez(.9, 1, ab)))
            if ab > .9: r += [linea([A(5.2, yr + .2), A(5.6, yr), A(5.2, yr - .2)], ORO, 4, (ab - .9) * 10)]
            if ab < .4: r += pulso(en(Q, ((-PI / 2 - W0) / TAU) % 1), .085, 1 - ab * 2.5)
            else:
                for m in range(4): k = (t * .30 + m / 4) % 1; r += pulso(en(Q, k), .07, (ab - .4) / .6 * math.sin(PI * k) ** .5)
            # el intento de volver sobre sí mismo se borra
            for tt, x0 in ((a1, -.9), (a2 + .3, 2.6)):
                k = u(t, tt - .1, 1.6)
                if 0 < k < 1: P = curva([(x0 + 1.2, yr + .15), (x0 + .9, yr + 1.0), (x0 - .2, yr + 1.1), (x0 - .75, yr + .2)]); r += flecha(None, None, CREMA, 2.4, (1 - k) ** .8, min(.72, k * 1.6), P=P)
        elif o1 > .01:
            C = circ((0, .1), R, 220, -PI / 2, -PI / 2 - TAU); H = np.stack([np.linspace(-5.6, 5.6, 220), np.full(220, yr)], 1)
            if am < .01: Q = morf(H, C, ci, 220); r.append(linea(Q, ORO, 4 - ci, o1))
            else: Q = bobina(0, am, t) + A(0, .1); r.append(linea(Q, ORO, 2.8, o1))
            for m in range(3): r += pulso(en(Q, (t * .22 + m / 3) % 1), .08, o1)
    o = entre(t, a - .05, afin + .5, .4, .5)
    r += texto("«no hay movimiento del movimiento,", 0, 2.35, .27, o, CREMA, True, rev=u(t, a - .05, 1.7)) + texto("ni cambio del cambio»", 0, 1.62, .27, entre(t, a2 - .05, afin + .5, .4, .5), CREMA, True, rev=u(t, a2 - .05, 1.1))
    # 2. Aristóteles y la cibernética se encuentran en lo vivo
    z = entre(t, c5 - .1, d0 - .7, .8, .75)
    if z > .01:
        j = s(t, c4 + .5, 1.3); sa = 1
        P = persona("aristoteles", (.98, 2.80 + .06 * math.sin(t)), (.40, 2.0), incl=.04, cab=.05 * math.sin(t * .7)); r += dib_persona(P, -5.3, -2.35, 1.02, op=z, f=sale(t, c5 - .1, 1.2)); mA = punto_de(P["mano"], -5.3, -2.35, 1.02) + A(.22, .18)
        P = persona("maturana", (.94, 2.75 + .06 * math.sin(t * 1.1)), (.30, 1.85), incl=.03, cab=.04 * math.sin(t * .8 + 1)); r += dib_persona(P, 5.3, -2.35, 1.02, espejo=True, op=z, f=sale(t, c5 - .1, 1.2)); mB = punto_de(P["mano"], 5.3, -2.35, 1.02, True) + A(-.6, .45)
        q = sale(t, c2 - .1, .6); p = mez(mA, A(0, .1), j); r += pulso(p, .13 + .04 * j, z * q); r += [aro(mA, .15 + .7 * u(t, c2, .8), ORO, 2, z * (1 - u(t, c2, .8)))] if t > c2 else []
        q = sale(t, c4 - .1, .8); p = mez(mB, A(0, .1), j); Rr = mez(.42, 1.75, j); w = np.linspace(0, TAU, 150); vv = j * (.03 * np.sin(3 * w + t) + .02 * np.sin(5 * w - t * 1.4)); X = p + (Rr * (1 + vv))[:, None] * np.stack([np.cos(PI / 2 - w), np.sin(PI / 2 - w)], 1)
        r += traza(X, q, VIVO, 3 + j, z); ww = -t * 1.4; r += pulso(p + Rr * A(math.cos(ww), math.sin(ww)), .06, z * q)
        if j > .5: r += [aro(p, .35 + 1.3 * ((t * .5 + m / 3) % 1), ORO, 1.8, z * (j - .5) * 1.4 * (1 - (t * .5 + m / 3) % 1)) for m in range(3)]
        r += texto("causa final", -2.75, 2.15, .23, entre(t, c2, c4 + 1.0, .4) * z, ORO, True) + texto("círculo", 2.8, 2.15, .23, entre(t, c4, c4 + 1.6, .4, .5) * z, VIVO, True)
    # 3. las fichas del comienzo, ahora en círculo
    if t > d0 - .45:
        nace = s(t, d0 - .45, .8); x = s(t, f0 - .5, max(1.0, f - f0 + .8)); cr = s(t, CR - .9, 1.6)
        zc = mez(1.2, 1.38, x) * mez(1, .92, cr); camara(zc, mez(0, 3.0, cr), mez(-.55, mez(-.2, -.2, cr), x))
        P = dobla(x, L, Y, -.2); ext = 1 - x
        if ext > .01:
            (pa, ta), (pb, tb) = sobre(P, 0), sobre(P, 1); q = 8 * ext ** 2; r += [linea([pa - A(math.cos(ta), math.sin(ta)) * q, pa], CREMA, 2.4, .85 * nace), linea([pb, pb + A(math.cos(tb), math.sin(tb)) * q], CREMA, 2.4, .85 * nace)]
        r.append(hilo(P, .85 * nace)); giro = max(0, t - f) ; onda = s(t, f, 1.0)
        ln = sale(t, d - .1, .5)
        for i in range(N):
            p, ta = sobre(P, (i + .5) / N); fase = (giro * .24 - i / N) % 1; q = onda * .50 * math.exp(-((min(fase, 1 - fase)) / .085) ** 2)
            sube = sale(t, d0 - .35 + .04 * i, .6); b_ = 0
            if i == 0: b_ = max(entre(t, d - .1, e - .2, .3), entre(t, f2 - .1, g - .2, .3))
            if i == N - 1: b_ = max(b_, entre(t, f3 - .1, g - .2, .3))
            b_ = max(b_, onda * math.exp(-((min(fase, 1 - fase)) / .09) ** 2), entre(t, e2 - .1 + .03 * i, f0 - .4, .25, .4) * .7)
            tod = sale(t, g - .1, .6); b_ = max(b_, tod * .85 * (1 - s(t, CR, 1.5)))
            if sube > .02:
                pt = ficha(p, ta, q, b_, sube, e=mez(1, .72, x) * mez(.3, 1, sube)); r += pt
                if x < .02: r.append(linea(mov(A([-AN / 2, 0], [AN / 2, 0], [AN / 2, AL], [-AN / 2, AL]), ex=1, e=-.55) + p, CREMA, 1.4, .13 * sube, cerrada=True))
        # el pulso
        if t < f: k = ((t - d0) * .16) % 1; pp = en(P, min(.98, k)); r += pulso(pp, .085, nace * min(1, 12 * min(k, 1 - k)))
        else: r += pulso(en(P, ((giro * .24) + .5 / N) % 1), .085)
        if t > d - .1: q = entre(t, d - .1, e - .2, .3); p, _ = sobre(P, .5 / N); k = sale(t, d - .1, 1.0); r.append(aro(p + A(.12, .55), .75 + .2 * k, ORO, 2.4, q)) if q > .01 else None
        q = entre(t, g2 - .1, CR + 1, .5, 1.2)
        if q > .01:
            for m in range(3): k = (t * .35 + m / 3) % 1; r.append(aro(en(P, 0) * 0 + A(0, -.2 + L / TAU - L / TAU), 1.48 + 1.3 * k, ORO, 1.8, .5 * q * (1 - k)))
        z = entre(t, g - .1, CR - .7, .4, .6)
        camara(); r += texto("principio", -3.0 * cr * zc, .17, .24, z, ORO, True) + texto("y fin", -3.0 * cr * zc, -.42, .24, entre(t, g2 - .1, CR - .7, .3, .6), ORO, True)
    if g3 - .05 < t < g3 + 1.2: q = sale(t, g3 - .05, 1.2); r.append(aro((0, -.2), 1.9 + 1.5 * q, ORO, 2.6, 1 - q))
    # 4. créditos
    def cr_(t0, t1, filas):
        o = entre(t, t0, t1, .6, .6)
        return [texto(tx, .15, y, al, o, co, it, anc="i") for tx, y, al, co, it in filas] if o > .01 else []
    p3 = (T.dur - CR - 1.0) / 3; q0 = CR + .5
    r += cr_(q0, q0 + p3 - .5, [("Basado en el artículo de", 2.0, .18, CREMA, True), ("Ricardo De la Cruz Gil", 1.3, .27, ORO, False), ("«Cibernética y causalidad aristotélica", .5, .165, CREMA, True), ("en la biología cognitiva", .02, .165, CREMA, True), ("de Humberto Maturana»", -.46, .165, CREMA, True), ("Revista MAD 47 (2022), 36-49", -1.15, .175, CREMA, False), ("DOI 10.5354/0719-0527.2023.71661", -1.7, .175, CREMA, False), ("Licencia CC BY-NC 3.0 CL", -2.25, .175, CREMA, False)])
    r += cr_(q0 + p3, q0 + 2 * p3 - .5, [("Animación", 1.75, .175, ORO, True), ("Manim Community y FFmpeg", 1.2, .2, CREMA, False), ("Voz sintética", .35, .175, ORO, True), (VOZ, -.2, .2, CREMA, False), ("Tipografía", -1.05, .175, ORO, True), ("EB Garamond", -1.6, .2, CREMA, False)])
    r += cr_(q0 + 2 * p3, T.dur - .9, [("Música y efectos", 1.3, .175, ORO, True), ("originales, creados por síntesis", .75, .2, CREMA, False), ("Mediciones de voz", -.1, .175, ORO, True), ("Whisper, wav2vec 2.0 y UTMOS", -.65, .2, CREMA, False), ("Video sin fines comerciales", -1.6, .21, ORO, True)])
    return r
VOZ = "Qwen3-TTS"
