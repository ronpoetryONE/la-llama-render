from piezas import *; from figuras import *
T = Tiempos(9)
a = T("c09f01", "Maturana"); b, b2 = T("c09f02", "círculo"), T("c09f02", "vida"); c, c2 = T("c09f03", "acoplado"), T("c09f03", "medio")
d, d2 = T("c09f04", "perturba"), T("c09f04", "instrucciones"); e, e2 = T("c09f05", "organismo"), T("c09f05", "respuesta")
f, f2, f3 = T("c09f06", "clausura"), T("c09f06", "intercambia"), T("c09f06", "operaciones"); g, g2 = T("c09f07", "importar"), T("c09f07", "construirlas")
h, h1 = T("c09f08", "autopoiesis"), T("c09f08", "producir"); i, i2 = T("c09f09", "identidad"), T("c09f09", "distingue"); j, j2, j3 = T("c09f10", "causa"), T("c09f10", "efecto"), T("c09f10", "mismo")
k = T("c09f11", "tres"); l, l2 = T("c09f12", "ameba"), T("c09f12", "membrana"); m, m2, m3 = T("c09f13", "humano"), T("c09f13", "estímulos"), T("c09f13", "significado")
n, n2 = T("c09f14", "familia"), T("c09f14", "sociedad"); o1 = T("c09f15", "dos"); p1, p2 = T("c09f16", "partes"), T("c09f16", "ascendente"); q1, q2 = T("c09f17", "todo"), T("c09f17", "descendente")
R = 2.0
def membrana(c0, r0, t, viv=1., n_=150, sem=0., rel=0.):
    w = np.linspace(0, TAU, n_, endpoint=False); q = r0 * (1 + viv * (.030 * np.sin(3 * w + t * 1.1 + sem) + .022 * np.sin(5 * w - t * 1.5 + sem) + .012 * np.sin(8 * w + t * 2.1)))
    return np.stack([c0[0] + q * np.cos(w), c0[1] + q * np.sin(w)], 1)
def celula(c0, r0, t, op=1., viv=1., col=VIVO, dent=1., sem=0., w=3., nuc=1.):
    """célula: doble membrana, núcleo y partículas en movimiento"""
    M = membrana(c0, r0, t, viv, sem=sem); r = [linea(M, col, w, op, rel="#11262A", rop=op * .9, cerrada=True), linea((M - c0) * .93 + c0, col, w * .4, op * .55 * dent, cerrada=True)]
    if dent > .01:
        z = c0 + r0 * .13 * A(math.sin(t * .6 + sem), math.cos(t * .8 + sem)); r += [linea(membrana(z, r0 * .27, t * 1.2, 1.2, 50, sem), ORO, w * .7, op * dent * nuc, rel="#3A2E18", rop=op * dent * nuc, cerrada=True), disco(z, r0 * .07, ORO, op * dent * nuc)]
    return r
_o = np.random.default_rng(21); ORG = [(r_, a_, v_, s_) for r_, a_, v_, s_ in zip(_o.uniform(.42, .80, 16), _o.uniform(0, TAU, 16), _o.uniform(-.35, .35, 16), _o.uniform(.6, 1.3, 16))]
def organelos(c0, r0, t, op):
    r = []
    for x, y, v, s_ in ORG:
        w = y + v * t; pz = c0 + r0 * x * A(math.cos(w), math.sin(w)); g_ = w * 1.7; P = curva(mov([(-.09, 0), (0, .045), (.09, 0), (0, -.045)], *pz, r0 * .55 * s_, g_), True, 6); r.append(linea(P, VIVO, 1.6, op * .75, rel="#1C4644", rop=op, cerrada=True))
    return r
def humano(x, y, e_, t, op=1., f_=1.): return persona("observador", (.42, 2.15 + .05 * math.sin(t * 1.3 + x)), (.20, 1.75), incl=.02 * math.sin(t * .8 + x), cab=.04 * math.sin(t * .9 + x))
_ph = persona("observador", (.35, 1.95), (.10, 1.75))
from shapely.geometry import Polygon as _Pg, Point as _Pt
def _celulas():
    S_ = _Pg(_ph["cuerpo"]).union(_Pg(_ph["brazo"]).buffer(0)); r_ = []; g_ = np.random.default_rng(4)
    for y in np.arange(.05, 4, .125):
        for x in np.arange(-.6, 1.1, .125):
            q = _Pt(x + (.06 if int(y / .125) % 2 else 0) + g_.normal() * .012, y + g_.normal() * .012)
            if S_.buffer(-.045).contains(q): r_.append((q.x, q.y))
    return np.array(r_)
CEL = _celulas()
SOC = [(-5.1, .62), (-3.55, .80), (-2.0, .62), (2.0, .66), (3.6, .80), (5.15, .62), (-.75, .74), (.85, .56)]
def dibuja(t):
    r = []; cx = s(t, a - .8, 1.5); viv = s(t, b2 - .25, 1.0); niv = s(t, k - .6, 1.4); fin = s(t, T.dur - 1.7, 1.5)
    # --- Maturana dibuja el círculo ---
    oM = sale(t, a - .1, .9) * (1 - s(t, c - 1.1, .9))
    C0 = mez(A(0, 0), A(1.9, .15), cx * (1 - s(t, c - 1.2, 1.3))); w0 = PI / 2 - .9 * t
    if oM > .01:
        P = persona("maturana", (.86 + .08 * math.sin(w0), 2.62 + .20 * math.cos(w0)), (.26, 1.80), incl=.04, cab=-.02 + .05 * math.sin(t * .8)); r += dib_persona(P, -4.0, -2.45, 1.05, op=oM, f=sale(t, a - .1, 1.3), rop=s(t, a + .2, .8))
    # --- la célula ---
    rad = R * mez(1, 1.06 + .03 * math.sin(t * 1.4), viv)
    golpes = [(d - .05, 2.75), (d + .55, .3), (d + 1.1, -1.1), (d + 1.6, 1.4)]
    solo = 1 - s(t, k - .8, 1.2)
    if solo > .01:
        M = membrana(C0, rad, t, viv)
        for tg, w in golpes:   # el medio perturba; la membrana cede y se recupera
            if t > tg:
                z = t - tg; am = .42 * math.exp(-z * 1.5) * math.cos(z * 6.5); wa = np.arctan2(M[:, 1] - C0[1], M[:, 0] - C0[0]); df = np.angle(np.exp(1j * (wa - w))); M = M - ((M - C0) * (am * np.exp(-(df / .38) ** 2))[:, None])
        esc = mez(1, .30, niv); cen = mez(C0, A(-4.6, .1), niv); M = (M - C0) * esc + cen
        vv = color(CREMA, VIVO, viv); r += [linea(M, vv, mez(2.4, 3.4, viv), 1, rel="#11262A", rop=.9 * viv, cerrada=True), linea((M - cen) * .93 + cen, VIVO, 1.3, .55 * viv * solo, cerrada=True)]
        den = sale(t, b2 - .1, 1.0) * solo
        if den > .01:
            r += organelos(cen, rad * esc, t, den); z = cen + rad * esc * .11 * A(math.sin(t * .6), math.cos(t * .8)); resp = entre(t, e - .1, f - .3, .3)
            r += [linea(membrana(z, rad * esc * .27 * (1 + .10 * resp * math.sin(t * 7)), t, 1.2, 50), ORO, 2.4, den, rel="#3A2E18", rop=den, cerrada=True)] + pulso(z, .09 * esc ** .5, den)
            if resp > .01:       # respuesta propia: ondas que nacen en el núcleo
                for u_ in range(3): q = ((t - e) * .7 + u_ / 3) % 1; r.append(aro(z, .5 + 1.45 * q, ORO, 2, resp * (1 - q) * .9))
                q = u(t, e2, 1.0); r += [linea(M, ORO, 5, .8 * (1 - q), cerrada=True)] if 0 < q < 1 else []
        # producción de componentes: del interior a la membrana
        aut = entre(t, g2 - .1, k - .8, .6)
        if aut > .01:
            for u_ in range(26):
                q = ((t * .42 + u_ * .381) % 1); w = u_ * 2.399 + .25 * math.sin(t * .3); ro = mez(.30, 1.0, q ** .8) * rad; pz = cen + ro * A(math.cos(w + .5 * (1 - q)), math.sin(w + .5 * (1 - q))); r += [disco(pz, .045, color(ORO, VIVO, q), aut * min(1, q * 6))]
                if q > .86: wa = np.linspace(w - .16, w + .16, 12); r.append(linea(cen + rad * 1.0 * np.stack([np.cos(wa), np.sin(wa)], 1), ORO, 5, aut * (q - .86) / .14 * .9))
        if h - .1 < t < k:       # el giro completo de la autopoiesis
            q = sale(t, h - .1, 1.5); r += traza(circ(cen, rad * 1.22, 160, PI / 2, PI / 2 - TAU * .97), q, ORO, 3, solo, punta=True)
            if q > .98: r += flecha(None, None, ORO, 3, solo, 1, P=circ(cen, rad * 1.22, 160, PI / 2, PI / 2 - TAU * .97), t=.25)
    if t < b2: r += pulso(C0 + R * A(math.cos(w0), math.sin(w0)), .085, 1 - s(t, b2 - .4, .5))
    # --- el medio ---
    med = sale(t, c2 - .1, 1.0) * (1 - s(t, g - .6, .9)) + .6 * entre(t, i2 - .1, j - .1, .5)
    if med > .01:
        for u_ in range(9):
            y = -3.6 + .9 * u_; xx = np.linspace(-7.4, 7.4, 160); yy = y + .13 * np.sin(xx * 1.3 + t * 1.5 + u_ * .8); ds = np.hypot(xx - C0[0], yy - C0[1]); em = np.clip((rad * 1.42 - ds), 0, None); yy = yy + np.sign(y - C0[1] + 1e-6) * em * .95
            ds = np.hypot(xx - C0[0], yy - C0[1]); ok = (ds > rad * 1.12) & ~((np.abs(xx) < 2.6) & (yy < -2.55)); tr = np.split(np.stack([xx, yy], 1), np.where(np.diff(ok.astype(int)) != 0)[0] + 1)
            r += [linea(q, CREMA, 1.5, .30 * med) for q in tr if len(q) > 2 and np.hypot(*(q[len(q) // 2] - C0)) > rad * 1.12]
    r += texto("medio", 5.5, 3.05, .25, entre(t, c2, f - .4, .4), CREMA, True, placa=True); r += texto("organismo", 0, -3.15, .25, entre(t, c - .2, f - .5, .4) * (t > c - .3), VIVO, True, placa=True)
    ac = entre(t, c - .1, d - .3, .4)      # acoplados: flujo de ida y vuelta
    if ac > .01 or t > f2 - .2:
        ac = max(ac, entre(t, f2 - .1, g - .6, .4))
        for u_ in range(8):
            w = u_ * TAU / 8 + .2; q = (t * .6 + u_ * .37) % 1; q = q if u_ % 2 else 1 - q; pz = C0 + rad * mez(.78, 1.75, q) * A(math.cos(w), math.sin(w)); r.append(disco(pz, .055, ORO if u_ % 2 else CREMA, min(1, max(0, (pz[1] + 2.85) / .3)) * ac * math.sin(PI * q)))
    for tg, w in golpes:   # golpes del medio
        q = u(t, tg - .5, .5)
        if 0 < q and t < tg + 1.0: v = A(math.cos(w), math.sin(w)); pz = C0 + v * mez(5.2, rad * 1.02, q ** 1.5); r += pulso(pz, .09, 1 - s(t, tg, .4), CREMA) + ([aro(C0 + v * rad, .1 + .9 * u(t, tg, .8), CREMA, 2, 1 - u(t, tg, .8))] if t > tg else [])
    z = entre(t, d2 - .5, e - .2, .3, .5)       # instrucciones que no entran
    if z > .01:
        for w in (2.75, .35, -.45): v = A(math.cos(w), math.sin(w)); q = sale(t, d2 - .5, .6); n_ = A(-v[1], v[0]); r += flecha(None, None, CREMA, 2.4, z, q, P=curva([C0 + v * 4.7, C0 + v * 3.2, C0 + v * 2.6 + n_ * .6, C0 + v * 3.1 + n_ * 1.4]), t=.2)
    # --- clausura ---
    z = entre(t, f - .1, g2 - .1, .5)
    if z > .01:
        r += traza(circ(C0, rad * 1.22, 160, PI / 2, PI / 2 - TAU), sale(t, f - .1, 1.1), ORO, 3, z); q = entre(t, f3 - .1, g - .3, .4)
        for u_ in range(3): w = -t * 1.6 + u_ * TAU / 3; r += [linea(circ(C0, rad * .62, 30, w, w + 1.5), ORO, 3, .8 * q)] if q > .01 else []
    r += texto("clausura operativa", 0, -3.15, .27, entre(t, f, g - .4, .4), ORO, rev=u(t, f, .8), placa=True)
    # --- no importa estructuras: una pieza de fuera rebota ---
    z = entre(t, g - .7, g2 + .2, .3, .5)
    if z > .01: q = u(t, g - .7, .7); q2_ = u(t, g, 1.2); x = mez(6.6, rad * 1.36, q ** 1.4) + 2.4 * q2_; r += [linea(mov(A([-.3, -.3], [.3, -.3], [.3, .3], [-.3, .3]), x, .2 + 1.3 * q2_ ** 2 * .6, 1, t * 1.2 * q2_), CREMA, 2.6, z * (1 - q2_ * .8), cerrada=True)]
    r += texto("autopoiesis", 0, -3.35, .33, entre(t, h, j - .4, .4), VIVO, rev=u(t, h, .7))
    # causa y efecto a la vez
    z = entre(t, j - .1, k - .8, .4)
    if z > .01:
        w = -t * 1.3
        q = s(t, j3 - .6, .8); r += pulso(C0 + rad * 1.22 * A(math.cos(w), math.sin(w)), .10, z) + pulso(C0 + rad * 1.22 * A(math.cos(w + PI * (1 - q) + .0), math.sin(w + PI * (1 - q))), .10, z * sale(t, j2, .3), VIVO if q < .9 else ORO)
        r += texto("causa", -4.6, .0, .28, z, ORO) + texto("efecto", 4.6, .0, .28, z * sale(t, j2, .4), VIVO); r += texto("al mismo tiempo", 0, -3.2, .25, entre(t, j3, k - .8, .4), CREMA, True, rev=u(t, j3, .5))
    # --- tres niveles ---
    ab = 1 - fin; X1, X2, X3 = -4.6, 0., 4.45; am_ = s(t, o1 - 1.0, 1.0)
    if niv > .3:
        o = s(t, k - .1, .7) * ab; rA = 1
        for X_, tq, tf in ((X1, k, l), (X2, k + .18, m), (X3, k + .36, n)):   # tres lugares por ocupar
            z = entre(t, tq - .1, tf, .5, .8)
            if z > .01: ww = np.linspace(0, TAU, 60, endpoint=False) + t * .1; r += [disco((X_ + 1.62 * math.cos(v), .02 + 1.62 * math.sin(v)), .022, VIVO, z * .8) for v in ww]
        # ameba
        q = sale(t, l - .1, .8); c1 = A(X1, .1); wv = np.linspace(0, TAU, 170, endpoint=False); q0 = 1 + q * (.20 * np.sin(2 * wv + t * .7) + .15 * np.sin(3 * wv - t * .9 + 1) + .07 * np.sin(5 * wv + t * 1.3)); am = c1 + 1.12 * mez(.75, 1, q) * q0[:, None] * np.stack([np.cos(wv), np.sin(wv)], 1)
        hot = entre(t, l2 - .1, m - .6, .3); r += [linea(am, color(VIVO, ORO, hot * .8), 3 + 2.4 * hot, o, rel="#11262A", rop=o, cerrada=True), linea(membrana(c1 + A(.12, .05), .30, t, 1.5, 40), ORO, 2.2, o, rel="#3A2E18", rop=o, cerrada=True)] + [disco(c1 + .75 * A(math.cos(u_ * 1.3 + t * .4), .8 * math.sin(u_ * 1.7 + t * .3)), .035, VIVO, o) for u_ in range(9)]
        # ser humano hecho de células
        q = u(t, m - .15, 1.8) if t < q1 + 99 else 1
        if q > 0:
            y2, e2_ = -1.75, .92; f_ = sale(t, m - .15, 1.2); K = lambda P: mov(P, X2, y2, e2_); PP = _ph; r += traza(K(np.vstack([PP["cuerpo"], PP["cuerpo"][:1]])), f_, VIVO, 2.8, o)
            for u_, (x, y) in enumerate(CEL):
                z = sale(q, .55 * (y / 4) + .2 * ((u_ * 7) % 10) / 10, .25)
                if z > 0: pz = K([(x, y)])[0]; asc = entre(t, p1 - .1, q1 - .2, .3) * max(0, math.sin(t * 4 - y * 2.2)) ** 4; des_ = entre(t, q1 - .1, T.dur - 1.3, .3) * max(0, math.sin(t * 4 + y * 2.2)) ** 4; r.append(aro(pz, .048 * z, color(VIVO, ORO, asc + des_), 1.2 + 1.2 * (asc + des_), o * (.75 + .25 * math.sin(t * 2 + u_)), 0, TAU) if u_ % 1 == 0 else None)
            z = entre(t, m2 - .1, n - .5, .4)
            if z > .01:
                for u_ in range(3): qq = (t * .6 + u_ / 3) % 1; r += [linea(curva([(X2 + 2.1 - 1.4 * qq, .9 + .28 * u_), (X2 + 2.0 - 1.4 * qq, 1.0 + .28 * u_), (X2 + 1.9 - 1.4 * qq, .9 + .28 * u_), (X2 + 1.8 - 1.4 * qq, 1.0 + .28 * u_)]), CREMA, 2, o * z * math.sin(PI * qq))]
            z = entre(t, m3 - .1, n - .5, .4)
            if z > .01:   # el significado: una constelación sobre la cabeza
                cs = [(-.65, 2.35), (-.1, 2.75), (.5, 2.45), (.95, 2.85), (.15, 2.2)]; sg = [(0, 1), (1, 2), (2, 3), (2, 4), (4, 0), (1, 4)]
                r += [linea([A(*cs[x]) + A(X2, 0), mez(A(*cs[x]), A(*cs[y]), sale(t, m3 - .1 + .07 * u_, .4)) + A(X2, 0)], ORO, 1.8, z * o) for u_, (x, y) in enumerate(sg)] + [disco(A(*v) + A(X2, 0), .06, ORO, z * o) for v in cs]
        # familia y sociedad
        if t > n - .15:
            gp = [(-1.05, .40), (-.62, .46), (-.22, .27), (.35, .44), (.80, .47), (1.25, .41)]; ys = -1.05
            for u_, (x, e_) in enumerate(gp):
                z = sale(t, n - .15 + .1 * u_, .7) if u_ < 3 else sale(t, n2 - .15 + .12 * (u_ - 3), .7)
                if z > 0: r += dib_persona(_ph, X3 + x, ys, e_, espejo=u_ in (1, 4), col=VIVO, op=o * z, w=2, rel="#16302F")
            cz = [A(X3 + x, ys + e_ * 3.6) for x, e_ in gp]
            for u_ in range(6):
                for v_ in range(u_):
                    z = sale(t, (n if max(u_, v_) < 3 else n2) + .25 + .06 * (u_ + v_), .6)
                    if z > 0 and (u_ + v_) % 2: P = curva([cz[u_], (cz[u_] + cz[v_]) / 2 + A(0, .25 + .12 * abs(u_ - v_)), cz[v_]]); r += traza(P, z, ORO, 1.5, .8 * o); qq = (t * .5 + u_ * .3 + v_ * .17) % 1; r.append(disco(en(P, qq), .035, ORO, o * z))
            q = sale(t, n2 - .1, 1.2); r += traza(circ((X3 + .08, .02), 1.62, 120, PI / 2, PI / 2 - TAU), q, VIVO, 2.6, o)
        dm = entre(t, l, p1 - .7, .3, .5); nm = (("ameba", X1, l), ("ser humano", X2, m), ("sociedad", X3, n2))
        for tx, x, tt in nm: r += texto(tx, x, -2.45, .24, sale(t, tt, .4) * ab * (1 - s(t, p1 - .6, .4)), CREMA, True)
        # causalidad ascendente y descendente
        for ta, tb, y, sg, cc, tx in ((p1 - .1, p2, -2.25, 1, ORO, "causalidad ascendente"), (q1 - .1, q2, 3.0, -1, VIVO, "causalidad descendente")):
            z = sale(t, ta, .3) * ab
            if t > ta:
                xx = np.linspace(-4.7, 4.7, 90) * sg; P = np.stack([xx, y + (-.45 if sg > 0 else .35) * np.cos(xx / 4.7 * PI / 2)], 1); r += flecha(None, None, cc, 4, z, sale(t, ta, 1.1), P=P, t=.28)
                for u_ in range(3): qq = (t * .45 + u_ / 3) % 1; r += pulso(en(P, qq), .06, z * math.sin(PI * qq) * s(t, ta + .8, .4), cc)
                r += texto(tx, 0, -3.35 if sg > 0 else 2.72, .25, sale(t, tb, .4) * ab, cc, rev=u(t, tb, .7))
    # regreso al círculo
    if fin > 0: r.append(aro((0, 0), R * mez(1.6, 1, fin), CREMA, 2.4, .9 * fin)); w = PI / 2 - .9 * (t - T.dur); r += pulso(R * mez(1.6, 1, fin) * A(math.cos(w), math.sin(w)), .085, fin)
    for tt, r0, dr, co in ((b, R, .45, ORO), (h1, .5, 1.5, ORO), (i, R * 1.06, .4, VIVO)):   # ondas al nombrar el círculo, la producción y la identidad
        if tt - .05 < t < tt + 1.0: q = sale(t, tt - .05, 1.0); r.append(aro(C0, r0 + dr * q, co, 2.8, 1 - q))
    return r
