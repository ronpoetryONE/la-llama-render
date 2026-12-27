from piezas import *; from figuras import *
T = Tiempos(2)
a_ari, a_nat, a_mov = T("c02f01", "Aristóteles"), T("c02f01", "naturaleza"), T("c02f01", "movimiento", gesto=False)
b_lin, b_cir, b_com = T("c02f02", "lineal"), T("c02f02", "circular"), T("c02f02", "combinación")
c0, c_mue = T("c02f03"), T("c02f03", "mueva"); d0 = T("c02f04"); d_tod, d_movi = T("c02f04", "Todo"), T("c02f04", "movido"); d_fin = T.fin("c02f04")
e_A, e_emp, e_B, e_mue = T("c02f05", "A"), T("c02f05", "empuja"), T("c02f05", "B"), T("c02f05", "mueve")
f_pas, f_pre = T("c02f06", "pasado"), T("c02f06", "presente"); g_inf, g_sen, g_nun = T("c02f07"), T("c02f07", "sentido"), T("c02f07", "nunca")
h_cau, h_efe = T("c02f08", "causa"), T("c02f08", "efecto"); i0, i_fle, i_nun = T("c02f09"), T("c02f09", "flecha"), T("c02f09", "nunca", gesto=False)
R = .8
def paisaje(t, f, op):
    r = []; Y = -1.2
    for k in range(4):   # olas
        x = np.linspace(.2, 7.6, 120); P = np.stack([x, Y - .28 - .30 * k + .07 * np.sin(2.1 * x + t * (1.6 + .2 * k) + k * 1.3)], 1); r += traza(P, sale(f, .10 * k, .7), VIVO, 1.8, op * (.8 - .15 * k))
    for k in range(5):   # juncos
        x = -.5 + .30 * k; h = 1.0 + .35 * ((k * 3) % 4) / 3; z = .16 * math.sin(t * 1.4 + k * .6)
        P = curva([(x, Y), (x + .05 + z * .3, Y + h * .5), (x + .12 + z, Y + h)]); r += traza(P, sale(f, .05 * k, .6), VIVO, 2.2, op)
    for k in range(3):   # aves
        x = 1.6 + 1.35 * k + .35 * t % 9 * .25; y = 1.9 + .42 * ((k * 2) % 3) + .1 * math.sin(t + k); q = .22 * math.sin(t * 5 + k * 2); e = .30
        r += traza(curva([(x - e, y + q), (x - e * .45, y + .10 + q * .4), (x, y), (x + e * .45, y + .10 + q * .4), (x + e, y + q)]), sale(f, .2 + .1 * k, .4), CREMA, 2.2, op)
    g = t * .25; c = A(5.3, 1.7); r += traza(circ(c, .62), sale(f, .2, .7), CREMA, 2, op * .9) + traza(circ(c, 1.0, 80, g, g + TAU * .8), sale(f, .3, .7), CREMA, 1, op * .35)
    r += [disco(c + 1.0 * A(math.cos(g + TAU * .8), math.sin(g + TAU * .8)), .07 * sale(f, .8, .2), ORO, op)]
    return r
def dibuja(t):
    r = []; baja = s(t, T.dur - 1.7, 1.3); Y = mez(-1.2, -2.2, baja); r.append(hilo(recta(Y)))
    # Aristóteles contempla
    o = 1 - s(t, c0 - .5, .8)
    if o > .01:
        q = .5 + .5 * math.sin(t * .8); alza = s(t, a_nat - .3, 1.0)
        P = persona("aristoteles", (mez(.45, .95, alza), mez(2.0, 2.85, alza) + .08 * q), (.38, 2.05 + .03 * q), incl=.02 * math.sin(t * .6), cab=.10 * alza + .05 * math.sin(t * .5))
        r += dib_persona(P, -5.3 - .5 * (1 - o), Y, .92, f=sale(t, a_ari - .1, 1.6), rop=s(t, a_ari + .5, 1), op=o)
    o = 1 - s(t, b_lin - .9, .8)
    if t > a_nat - .1 and o > .01: r += paisaje(t, u(t, a_nat - .05, 1.8), o)
    # tres movimientos
    o = 1 - s(t, c0 - .3, .7); PL = A([-2.6, 2.3], [6.2, 2.3])
    if t > b_lin and o > .01:
        k = t - b_lin; f = sale(t, b_lin, 1.3); r += traza(PL, f, CREMA, 2.2, .75 * o); r += pulso(en(PL, f if k < 1.3 else .5 + .5 * math.cos((k - 1.3) * 1.2)), .085, o)
        r += etiqueta("lineal", -2.6, 2.72, t, b_lin, anc="i") if o == 1 else texto("lineal", -2.6, 2.72, .2, o, ORO, True, anc="i")
    if t > b_cir and o > .01:
        k = t - b_cir; f = sale(t, b_cir, 1.2); C = circ((-1.0, .55), 1.0, 90, PI / 2, PI / 2 - TAU); r += traza(C, f, CREMA, 2.2, .75 * o); r += pulso(en(C, f if k < 1.2 else ((k - 1.2) * .3) % 1), .085, o)
        r += texto("circular", .35, .48, .2, o * sale(t, b_cir, .5), ORO, True, anc="i")
    if t > b_com and o > .01:
        k = t - b_com; f = sale(t, b_com, 1.5); z = np.linspace(0, 3.2 * TAU, 260); C = np.stack([2.65 + z * .165 - .42 * np.sin(z), .55 - .02 - .5 * np.cos(z)], 1); r += traza(C, f, CREMA, 2.2, .75 * o)
        r += pulso(en(C, f if k < 1.5 else .5 + .5 * math.cos((k - 1.5) * .8)), .085, o); r += texto("ambos", 4.35, -.62, .2, o * sale(t, b_com, .5), ORO, True)
    # la esfera en reposo y lo que la mueve
    if t > c0 - .4:
        cae = 1 - s(t, c0 - .4, .9); osc = .10 * math.sin((t - c_mue) * 5) * math.exp(-(t - c_mue) * 1.1) if t > c_mue else 0
        # empujón durante la cita
        emp = sale(t, d_movi, 1.1); xB = mez(0, 1.1, emp) - 1.1 * s(t, d_fin + .1, .8) + osc
        apA = s(t, d_fin + .1, .9); xA = -4.6 + .7 * apA; toque = -2 * R
        xA = mez(xA, .0 + toque, u(t, e_emp - .28, .30) ** 2) if t < e_mue + .02 else mez(toque, toque + .55, sale(t, e_mue, 1.4))
        xB = xB + 3.4 * (1 - (1 - u(t, e_mue - .02, 2.2)) ** 2.2)
        # en el tiempo: A queda en el pasado, B llega al presente
        z = s(t, f_pas - .8, 1.0); xA = mez(xA, -3.4, z); xB = mez(xB, 3.4, z); fin = s(t, i0 + .1, 1.0); o = 1 - s(t, i_fle - .5, .6)
        xA = mez(xA, -1.6, fin); xB = mez(xB, 1.6, fin)
        yb = Y + R + 1.3 * cae ** 2; oB = 1 - cae
        if o > .01:
            va = entre(t, f_pas, 1e9, .5)
            if t > d_fin: r += bola((xA, Y + R), R, color(CREMA, ORO, entre(t, e_A, f_pre, .3)), o * apA * mez(1, .55, va * (1 - sale(t, h_cau, .4))), giro=-xA / R)
            r += bola((xB, yb), R, color(CREMA, ORO, .9 * max(entre(t, e_B, f_pas, .3), entre(t, d_movi, d_fin, .3), entre(t, f_pre, g_inf, .3))), o * oB, giro=-xB / R)
            r += texto("A", xA, Y + R, .30, o * sale(t, e_A, .3), CREMA, cam=True) + texto("B", xB, yb, .30, o * sale(t, e_B, .3), CREMA, cam=True)
        if t < e_A and t > c_mue: r += texto("¿?", 0, Y + 2.2, .34, entre(t, c_mue, d0 - .1, .4, .4), ORO, True)
        # lo que empuja en la cita: una mano de luz
        if d_movi - .5 < t < d_fin: r += flecha(A(xB - 3.0, Y + R), A(xB - R - .12, Y + R), ORO, 3, entre(t, d_movi - .5, d_fin - .5, .4), sale(t, d_movi - .5, .5))
        # onda de choque
        if 0 < t - e_emp < .8: k = u(t, e_emp, .8); r += [aro((-R + .0, Y + R), .15 + .8 * k, ORO, 2, 1 - k)]
        r += texto("pasado", -3.4, Y - .72, .24, entre(t, f_pas, i0, .5), CREMA, True) + texto("presente", 3.4, Y - .72, .24, entre(t, f_pre, i0, .5), CREMA, True)
        r += texto("causa", -3.4, Y + 2.05, .28, entre(t, h_cau, i0, .4), ORO) + texto("efecto", 3.4, Y + 2.05, .28, entre(t, h_efe, i0, .4), ORO)
        # un solo sentido
        aa = np.linspace(PI * .83, PI * .17, 50); arc = np.stack([3.1 * np.cos(aa), Y + .75 + 2.6 * np.sin(aa)], 1); oo = entre(t, g_inf, h_cau - .2, .3, .5)
        if oo > .01:
            r += flecha(None, None, ORO, 3, oo, sale(t, g_sen - .9, 1.0) if t > g_sen - .9 else 0.001, P=arc)
            if t > g_nun:   # el intento de volver rebota y se deshace
                k = u(t, g_nun, 1.5); f = .42 * math.sin(min(1, k * 1.15) * PI); B2 = np.stack([-arc[:, 0], Y + .75 + (arc[:, 1] - Y - .75) * .62], 1); r += flecha(None, None, CREMA, 2.2, oo * (1 - k), max(.02, f), P=B2)
    # cita
    r += texto("«Todo lo que está en movimiento", 0, 2.35, .27, entre(t, d_tod, d_fin + .3, .5), CREMA, True, rev=u(t, d_tod, 1.8))
    r += texto("es movido por algo o por otro»", 0, 1.62, .27, entre(t, d_movi - .1, d_fin + .3, .5), CREMA, True, rev=u(t, d_movi - .1, 1.5))
    # la flecha del tiempo
    if t > i_fle - .5:
        f = s(t, i_fle - .15, 1.0) ; k = max(0, t - i_fle); x = -1.6 + 3.2 * sale(t, i_fle - .5, .5) + 1.15 * k + 2.4 * max(0, k - 2.2) ** 1.6
        o = 1 - s(t, T.dur - 1.9, .5); r += flecha(A(max(-7.8, -1.6 - 2.2 * k), Y + R * 1.6), A(min(8.5, x), Y + R * 1.6), ORO, 4.5, o, 1, t=.34)
        for j in range(5):
            xx = x - .8 - 1.25 * j
            if xx > -7.5: r.append(linea(A([xx - .5, Y + 2.0 + .25 * (j % 2)], [xx, Y + 2.0 + .25 * (j % 2)]), ORO, 1.5, .4 * o * (1 - j / 6)))
    # pulso
    x = 0 if t < b_lin else None
    if t < b_lin + .2 or t > c0 - .4:
        px = .0 + 1.6 * math.sin(max(0, t - .0) * .55) * (1 - s(t, b_lin - .5, .6)) if t < b_lin + 1 else mez(((t * .9) % 14) - 7, 0, s(t, T.dur - 2.2, 1.6))
        r += pulso((px, Y), op=(1 - s(t, b_lin - .3, .5)) if t < b_lin + 1 else s(t, c0 - .4, .6))
    return r
