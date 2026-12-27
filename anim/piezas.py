"""Piezas compartidas entre capítulos."""
from motor import *
AN, AL, SEP = .17, 1.12, .62   # ficha: ancho, alto; separación
REPOSO = math.radians(63)
def caida(t, t0, i, paso=.27, reposo=REPOSO):
    """ángulo de la ficha i de una fila cuya primera empieza a caer en t0"""
    x = u(t, t0 + i * paso, .5); return reposo * x * x * (1 + .10 * math.sin(min(1, x) * PI) * (x > .8))
def ficha(p, tang, th, brillo=0., op=1., e=1.):
    """rectángulo apoyado en p sobre una curva de tangente tang; cae th hacia adelante"""
    a, h = AN * e, AL * e; P = A([-a, 0], [0, 0], [0, h], [-a, h]); r = -th
    P = mov(P, g=r); P = mov(P, dx=a / 2); P = mov(P, g=tang); P = P + p
    c = color(CREMA, ORO, brillo)
    return [linea(P, c, 2.4, op, rel=color(SOMBRA, "#5A4420", brillo), rop=op * .95, cerrada=True)]
def recta(y=0., x0=-7.8, x1=7.8, n=200): return np.stack([np.linspace(x0, x1, n), np.full(n, y)], 1)
def dobla(x, L=9.3, y=0., cy=0., n=200):
    """segmento recto de largo L (x=0) que se cierra en círculo (x=1); recorre en sentido horario visto desde afuera"""
    k = max(1e-4, x) * TAU / L; ss = np.linspace(-L / 2, L / 2, n)
    X = np.sin(k * ss) / k; Y = -(1 - np.cos(k * ss)) / k; R = 1 / k
    return np.stack([X, Y + mez(y, cy + R, x) if x > .999 else Y + y + x * (L / TAU + cy - y)], 1)
def sobre(P, f):
    p = en(P, f); q = en(P, min(1, f + .004)) - en(P, max(0, f - .004)); return p, math.atan2(q[1], q[0])
def hilo(P, op=.85, col=CREMA, w=2.4): return linea(P, col, w, op)
def bola(c, r, col=CREMA, op=1., w=2.6, giro=0.):
    return [disco(c, r, SOMBRA, op), aro(c, r, col, w, op), linea(circ(c, r * .62, 20, giro + 1.9, giro + 2.9), col, w * .6, .55 * op)]
def etiqueta(tx, x, y, t, a, b=1e9, alto=.2, col=ORO, it=True, sube=.12, **k):
    o = entre(t, a, b, .45, .5); return texto(tx, x, y - sube * (1 - sale(t, a, .7)), alto, o, col, it, **k) if o > .01 else []
# ---------- árbol ----------
def _rama(p, g, l, n, k, R, r0):
    q = p + l * A(math.cos(g), math.sin(g)); m = (p + q) / 2 + A(-math.sin(g), math.cos(g)) * l * .09 * (1 if k % 2 else -1)
    R.append((curva([p, m, q], n=8), n, k))
    if n < 6:
        for j, d in enumerate((-.46, .40) if n else (-.55, .05, .55)): _rama(q, g + d * (1 + .25 * r0.standard_normal()) - .06 * math.cos(g), l * (.76 + .07 * r0.standard_normal()), n + 1, 2 * k + j, R, r0)
@functools.lru_cache(None)
def arbol():
    R = []; _rama(A(0, 0), PI / 2, 1.15, 0, 1, R, np.random.default_rng(12)); return R
def dib_arbol(x, y, f, t, e=1., op=1., col=CREMA, hoja=VIVO, punteado=False):
    """f 0..1: crecimiento desde el tronco"""
    r = []
    for P, n, k in arbol():
        g = min(1, max(0, f * 7.6 - n)); 
        if g <= 0: continue
        bal = .018 * n * math.sin(t * 1.3 + P[-1][0]); Q = mov(P, x + bal, y, e)
        q = parte(Q, 0, g, 10)
        if punteado:
            if k % 1 == 0: r += [disco(z, .014, col, op) for z in res(Q, 5 if n < 3 else 3)[:-1]]
        else:
            r.append(linea(q, col, max(1.1, 5.2 - n * .85), op))
            if n >= 5 and hoja:
                h = min(1, max(0, f * 7.6 - n - .6)); d = P[-1] - P[0]; a = math.atan2(d[1], d[0]) + .25 * math.sin(t * 1.7 + k)
                if h > 0: r.append(forma(mov(A([0, 0], [.09, .055], [.22, 0], [.09, -.055]), *q[-1], e * h, a), hoja, op * (.55 + .4 * ((k * 7) % 5) / 5)))
    return r
def semilla(p, op=1., e=1., t=0):
    P = curva(mov([(0, .20), (.115, .02), (.07, -.13), (0, -.17), (-.07, -.13), (-.115, .02)], *p, e, .35), True)
    return [linea(P, ORO, 2.4, op, rel="#4A3A1C", rop=op, cerrada=True), linea(curva(mov([(0, .13), (-.03, 0), (0, -.11)], *p, e, .35)), ORO, 1.3, .7 * op)]
def veta(k):
    g = np.random.default_rng(k); a = g.uniform(-.8, .8); return curva([(a + (i - 3) * .09 * g.choice([-1, 1]) + g.normal() * .10, 4 - i * .7) for i in range(7)])
def recorta(P, C):
    """trozos de la polilínea P que caen dentro del contorno C"""
    from shapely.geometry import LineString; from shapely import Polygon as Pg
    try: x = LineString(P).intersection(Pg(C).buffer(-.02))
    except Exception: return []
    return [np.array(q.coords) for q in getattr(x, "geoms", [x]) if q.length > .03]
BLOQUE = A([-.95, 0], [.95, 0], [1.0, 1.4], [.93, 2.9], [1.0, 4.42], [.2, 4.5], [-.9, 4.4], [-1.0, 3.0], [-.92, 1.5])
def pedestal(x, y, e=1., op=1.):
    return [linea(mov(A([-.95, 0], [.95, 0], [.95, .13], [.82, .2], [-.82, .2], [-.95, .13]), x, y, e), CREMA, 2.2, op, rel=SOMBRA, rop=op, cerrada=True)]
def cincel(p, g, op=1., e=1.): return [linea(mov(A([0, 0], [.05, .1], [.05, .5], [-.05, .5], [-.05, .1]), *p, e, g), ORO, 2, op, rel="#4A3A1C", rop=op, cerrada=True)]
def mazo(p, g, op=1., e=1.):
    return [linea(mov(A([0, -.32], [0, .1]), *p, e, g), CREMA, 4, op), linea(mov(curva([(-.15, .06), (.15, .06), (.17, .34), (-.17, .34)], True), *p, e, g), CREMA, 2, op, rel=SOMBRA, rop=op, cerrada=True)]
