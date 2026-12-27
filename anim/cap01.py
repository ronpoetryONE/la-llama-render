from piezas import *
T = Tiempos(1)
t_cae, t_emp = T("c01f01", "cae"), T("c01f01", "empuja")
t_sig = T("c01f02", "siguiente"); t_preg = T("c01f03", "antes"); t_causa = T("c01f03", "causa")
t_det = T("c01f04", "detrás"); t_otro = T("c01f04", "otro")
t_ult, t_pri = T("c01f05", "última"), T("c01f05", "primera")
t_tit = T("c01f06"); t_ric = T("c01f06", "Ricardo"); t_rev = T("c01f06", "Revista")
t_ari, t_cib, t_mat = T("c01f07", "Aristóteles"), T("c01f07", "cibernética"), T("c01f07", "Maturana")
N = 15; L = SEP * N; Y = -1.2
def th(i, t):
    """la 0 cae al nombrarla; empuja a la 1 en 'empuja'; el resto en 'siguiente'"""
    if i == 0:
        x = u(t, t_cae, max(.4, t_emp - t_cae)); y = sale(t, t_emp, .5); return math.radians(33) * x ** 2 + (REPOSO - math.radians(33)) * y
    if i == 1:
        y = sale(t, t_emp, .45); z = u(t, t_sig - .22, .22) ** 2 ; return math.radians(14) * muelle(t, t_emp, 1.0) * (1 - z) + z * math.radians(32) + sale(t, t_sig, .5) * (REPOSO - math.radians(32))
    return caida(t, t_sig, i - 2, .2)
def dibuja(t):
    r = []; levanta = s(t, t_ult - 1.5, 1.3)            # las fichas se enderezan antes de cerrar el círculo
    x = s(t, t_ult - .1, max(1.0, t_pri - t_ult + .1)); abre = s(t, t_tit - 1.0, 1.7); fuera = s(t, t_tit - 1.1, 1.0)
    dx = -1.2 * (1 - s(t, 0, 3.5)) - .5 * s(t, t_sig, 5) * (1 - levanta); z = mez(mez(2.3, 1.2, s(t, t_sig - .3, 2.2)), mez(1.2, 1.3, x), levanta) * (1 - (1 - 1 / 1.3) * abre)
    camara(z, mez(mez(-3.7, 0, s(t, t_sig - .3, 2.2)), 0, levanta), mez(-.75, mez(-.7, -.2, x), s(t, t_sig - .3, 2.2)) * (1 - abre))
    P = dobla(x * (1 - abre), L, Y, -.2)
    # el hilo: la línea entera, que se recoge en el círculo
    ext = 1 - x + abre
    if ext > .01:
        a, ta = sobre(P, 0); b, tb = sobre(P, 1); d = 8 * min(1, ext) ** 2
        r += [linea([a - A(math.cos(ta), math.sin(ta)) * d, a], CREMA, 2.4, .85), linea([b, b + A(math.cos(tb), math.sin(tb)) * d], CREMA, 2.4, .85)]
    r.append(hilo(P))
    # preguntarse por la causa: la luz recorre las fichas hacia atrás hasta la primera
    atras = N * (1 - s(t, t_preg - .1, max(.7, t_causa - t_preg + .1)))
    for i in range(N):
        p, ta = sobre(P, (i + .5) / N); q = th(i, t) * (1 - levanta); op = 1 - s(t, t_tit - 1.1 + .03 * i, .5); bx = (p[0] - CAM["c"][0]) * CAM["z"]; op *= u(6.85 - .2 * CAM["z"] - bx, 0, 1.3) if x < .02 else 1
        b = max(0, 1 - 1.2 * abs(i - atras)) if t_preg - .1 < t < t_causa + .1 else 0
        if i == 0: b = max(b, entre(t, .0, t_emp + .3, .8) * .9, entre(t, t_causa, t_det, .25, .8), entre(t, t_pri, t_tit - .6, .12, .5))
        if i == N - 1: b = max(b, entre(t, t_ult, t_pri + .5, .25))
        b = max(b, .8 * entre(t, t_det + .1 * (N - i), t_ult - 1.2, .3, .6) * (i % 2 == 0), .8 * entre(t, t_otro + .06 * (N - i), t_ult - 1.2, .3, .6) * (i % 2))
        # toque de la última sobre la primera
        if x > .9: q += math.radians(24) * (sale(t, t_pri - .25, .25) if i == N - 1 else muelle(t, t_pri, .9) * math.exp(-i * .5) * .5 if i < 5 else 0)
        if op > .01:
            if x < .02: r.append(linea(mov(mov(mov(A([-AN, 0], [0, 0], [0, AL], [-AN, AL]), g=-q), dx=AN / 2), ex=1, e=-.55) + p, CREMA, 1.4, .13 * op, cerrada=True))
            r += ficha(p, ta, q, b, op, e=mez(1, .72, x))
        # arcos hacia la ficha anterior
        if i and t > t_det:
            f = sale(t, t_det + .10 * (N - i), .4); o = 1 - s(t, t_ult - 1.7, .6)
            if f > 0 and o > .01:
                a2, _ = sobre(P, (i - .5) / N); aa = np.linspace(0, PI, 24); m = (p + a2) / 2
                r += traza(np.stack([m[0] + SEP / 2 * np.cos(aa), m[1] + 1.0 + .34 * np.sin(aa)], 1), f, ORO, 1.8, .85 * o)
    # signo de causa en el origen
    o = entre(t, t_causa, t_det, .3)
    if o > .01:
        p, _ = sobre(P, .5 / N); k = sale(t, t_causa, 1.0); r.append(aro(p + A(.25, .45), .55 + .5 * k, ORO, 2.2, o * (1 - .6 * k)))
        r += texto("¿una causa?", p[0] + 1.2, p[1] + 1.65, .22, o, ORO, it=True, cam=True)
    # pulso
    if t < t_preg - .1: p = mez(A(-7.6, Y), en(P, min(1, .02 + max(0, (t - t_sig)) * .28 if t > t_sig else 0)), s(t, .0, max(.6, t_cae - .1)))
    elif x < .02: p = en(P, (atras + .3) / N) if t < t_det else en(P, .02 + .96 * (.5 + .5 * math.cos((t - t_det) * .9 + PI)))
    else: p = en(P, ((t - t_ult) * .24 + .02) % 1)
    camara(z, *CAM["c"]); p0 = p
    if abre > 0:   # recorrido final bajo el título, que ilumina las tres etapas
        ks = [(t_tit, -6.6), (t_ric, -5.6), (t_ari, -4.2), (t_cib, 0.), (t_mat, 4.2), (T.dur, 0.)]
        xq = ks[0][1]
        for (ta, xa), (tb, xb) in zip(ks, ks[1:]):
            if t >= ta: xq = mez(xa, xb, s(t, max(ta, tb - 1.5) if tb < T.dur else tb - 1.3, 1.5 if tb < T.dur else 1.3))
        p = mez(p0, A(xq, Y), s(t, t_tit - .8, .9))
    camara()
    if abre > 0:   # se apaga sobre el círculo que se abre y renace cuando el hilo ya es recto
        camara(z, mez(mez(-3.7, 0, s(t, t_sig - .3, 2.2)), 0, levanta), mez(-.75, mez(-.7, -.2, x), s(t, t_sig - .3, 2.2)) * (1 - abre)); r += pulso(p0, op=1 - s(t, t_tit - 1.0, .5)); camara(); r += pulso(A(xq, Y), op=s(t, t_tit + .3, .5))
    if abre <= 0:
        camara(z, mez(mez(-3.7, 0, s(t, t_sig - .3, 2.2)), 0, levanta), mez(-.75, mez(-.7, -.2, x), s(t, t_sig - .3, 2.2))); r += pulso(p0); camara()
    # título
    fin = 1 - s(t, T.dur - 1.6, 1.0)
    r += texto("Cibernética y causalidad aristotélica", 0, 2.35, .30, sale(t, t_tit, .5) * fin, rev=u(t, t_tit, 1.4), peso=MEDIUM)
    r += texto("en la biología cognitiva de Humberto Maturana", 0, 1.55, .225, sale(t, t_tit + .5, .5) * fin, rev=u(t, t_tit + .5, 1.4), it=True)
    r += texto("Ricardo De la Cruz Gil", 0, .62, .19, sale(t, t_ric, .5) * fin, ORO, rev=u(t, t_ric, .8))
    r += texto("Revista MAD 47, 2022", 0, .08, .165, sale(t, t_rev, .5) * fin, CREMA)
    # tres etapas del viaje sobre el hilo: flecha, círculo, célula
    q = 1 - s(t, T.dur - 1.5, 1.1)
    f = sale(t, t_ari, .9)
    if f > 0: r += flecha(A(-5.3, Y - 1.35), A(-3.1, Y - 1.35), ORO, 3, q, f)
    f = sale(t, t_cib, 1.0)
    if f > 0:
        C = circ((0, Y - 1.35), .8, 90, PI / 2, PI / 2 - TAU * .94); r += flecha(None, None, ORO, 3, q, f, P=C)
    f = sale(t, t_mat, 1.0)
    if f > 0:
        a = np.linspace(0, TAU, 90); R = .84 + .06 * np.sin(5 * a + t * 1.7); C = np.stack([4.2 + R * np.cos(a), Y - 1.35 + R * np.sin(a)], 1)
        r += traza(C, f, VIVO, 3, q); r.append(disco((4.2 + .08 * math.sin(t), Y - 1.35), .24 * f, VIVO, .8 * q))
        r += [disco(A(4.2, Y - 1.35) + .5 * A(math.cos(k * 1.26 + t * .5), math.sin(k * 1.26 + t * .5)), .035, VIVO, f * q) for k in range(5)]
    return r
