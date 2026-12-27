"""Motor de dibujo sobre Manim: cada capítulo es una función dibuja(t) que devuelve los trazos del instante t.
Así cualquier cuadro se puede revisar suelto y el render se reparte por rangos de tiempo."""
import json, os, math, functools, numpy as np, manimpango
from manim import *
AQUI = os.path.dirname(os.path.abspath(__file__))
for f in ("Regular", "Italic", "Medium", "MediumItalic", "SemiBold"): manimpango.register_font(f"{AQUI}/fuentes/EBGaramond-{f}.otf")
FONDO, CREMA, ORO, VIVO, SOMBRA, GRIS = "#0D1117", "#F3EAD7", "#E8B04A", "#4FB8AE", "#1B2431", "#6F7684"
config.background_color = FONDO; config.frame_height = 8.0; config.frame_width = 8.0 * 16 / 9
PI, TAU = math.pi, 2 * math.pi
A = lambda *p: np.array(p, dtype=float)

# ---------- tiempo ----------
class Tiempos:
    """Tiempos por palabra de la narración. T('c03f02','árbol') = segundo, dentro del capítulo, en que empieza la palabra."""
    def __init__(s, cap):
        s.d = json.load(open(f"{AQUI}/../voz/tiempos.json")); s.cap = cap
        s.c = s.d["capitulos"][str(cap)]; s.dur = s.c["fin"] - s.c["ini"]; s.usados = []
    def __call__(s, fr, pal=None, n=1, gesto=True):
        f = s.d["frases"][fr]
        if pal is None: return f["ini"] - s.c["ini"]
        k = [w for w in f["palabras"] if w[0].lower().strip(".,;:¿?¡!«»") == pal.lower()]
        if len(k) < n: raise KeyError((fr, pal, [w[0] for w in f["palabras"]]))
        t = k[n - 1][1] - s.c["ini"]
        if gesto and (fr, pal, n, round(t, 3)) not in s.usados: s.usados.append((fr, pal, n, round(t, 3)))
        return t
    def fin(s, fr): return s.d["frases"][fr]["fin"] - s.c["ini"]

def u(t, a, d): return min(1., max(0., (t - a) / d)) if d > 0 else float(t >= a)
def s(t, a, d=.8):
    x = u(t, a, d); return x * x * x * (x * (6 * x - 15) + 10)
def sale(t, a, d=.8):  # arranque inmediato, llegada suave: el gesto se nota en el primer cuadro
    x = u(t, a, d); return 1 - (1 - x) ** 3
def entre(t, a, b, d=.7, d2=None): return sale(t, a, d) * (1 - s(t, b, d2 or d))
def mez(a, b, x): return a + (b - a) * x
def muelle(t, a, d=1.2, k=2.5):
    x = u(t, a, d); return 0. if x <= 0 else 1 - math.exp(-6 * x) * math.cos(k * TAU * x * .6) * (1 - x)
def color(a, b, x): return interpolate_color(ManimColor(a), ManimColor(b), min(1, max(0, x)))

# ---------- cámara ----------
CAM = dict(z=1., c=A(0, 0), g=0., d=A(0, 0))
def camara(z=1., cx=0., cy=0., g=0.): CAM.update(z=z, c=A(cx, cy), g=g)
def pr(P):
    P = (np.atleast_2d(np.asarray(P, dtype=float))[:, :2] - CAM["c"]) * CAM["z"] + CAM["d"]
    if CAM["g"]: c, q = math.cos(CAM["g"]), math.sin(CAM["g"]); P = P @ np.array([[c, q], [-q, c]])
    return P

# ---------- trazos ----------
def _bez(P):  # polilínea a cúbicas
    n = len(P) - 1; Q = np.zeros((4 * n, 3)); a, b = P[:-1], P[1:]
    for i, f in enumerate((0, 1 / 3, 2 / 3, 1)): Q[i::4, :2] = a + (b - a) * f
    return Q
def linea(P, col=CREMA, w=2.6, op=1., rel=None, rop=0., cerrada=False, cam=True):
    P = np.asarray(P, dtype=float)
    if len(P) < 2 or (op <= .004 and rop <= .004): return VMobject()
    P = pr(P) if cam else P[:, :2]
    if cerrada: P = np.vstack([P, P[:1]])
    m = VMobject(); m.points = _bez(P)
    m.set_stroke(col, width=w * (CAM["z"] ** .6 if cam else 1), opacity=min(1, op)); m.set_fill(rel or col, opacity=min(1, rop) if rel else 0)
    m.joint_type = LineJointType.ROUND; m.cap_style = CapStyleType.ROUND
    return m
def forma(P, col, op=1., borde=None, w=0, bop=1.): return linea(P, borde or col, w, bop if w else 0, rel=col, rop=op, cerrada=True)
def circ(c, r, n=64, a0=0., a1=TAU):
    a = np.linspace(a0, a1, n); return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], 1)
def disco(c, r, col=CREMA, op=1.): return forma(circ(c, r, 40)[:-1], col, op)
def aro(c, r, col=CREMA, w=2.6, op=1., a0=0., a1=TAU): return linea(circ(c, r, 96, a0, a1), col, w, op)
def pulso(p, r=.075, op=1., col=ORO):
    return [disco(p, r * k, col, o * op) for k, o in ((5, .05), (3.4, .09), (2.2, .2), (1.35, .55))] + [disco(p, r * .8, "#FFF3D6", op)]
def largo(P): return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
def res(P, n=160):
    P = np.asarray(P, float); L = largo(P); x = np.linspace(0, L[-1], n)
    return np.stack([np.interp(x, L, P[:, 0]), np.interp(x, L, P[:, 1])], 1)
def en(P, f):
    P = np.asarray(P, float); L = largo(P); x = (min(1, max(0, f))) * L[-1]
    return A(np.interp(x, L, P[:, 0]), np.interp(x, L, P[:, 1]))
def parte(P, a, b, n=120):
    a, b = max(0, a), min(1, b)
    if b - a < 1e-4: return np.zeros((0, 2))
    P = np.asarray(P, float); L = largo(P); x = np.linspace(a * L[-1], b * L[-1], n)
    return np.stack([np.interp(x, L, P[:, 0]), np.interp(x, L, P[:, 1])], 1)
def traza(P, f, col=CREMA, w=2.6, op=1., punta=False, a=0., **k):
    """trazo que se dibuja de a hasta f; con punta deja el pulso dorado en el extremo"""
    q = parte(P, a, f, max(120, len(P)))
    if len(q) < 2: return []
    r = [linea(q, col, w, op, **k)]
    if punta and f < 1: r += pulso(q[-1], .05, op)
    return r
def morf(P, Q, x, n=200): return mez(res(P, n), res(Q, n), x)
def curva(P, cerrada=False, n=14):
    """Catmull-Rom por los puntos dados"""
    P = np.asarray(P, float); N = len(P); r = []
    g = (lambda i: P[i % N]) if cerrada else (lambda i: P[min(N - 1, max(0, i))])
    x = np.linspace(0, 1, n, endpoint=False)[:, None]
    for i in range(N if cerrada else N - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        r.append(.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x ** 2 + (3 * b - a - 3 * c + d) * x ** 3))
    r = np.vstack(r); return r if cerrada else np.vstack([r, P[-1:]])
def mov(P, dx=0, dy=0, e=1., g=0., o=(0, 0), ex=None):
    P = np.asarray(P, float) - o; c, q = math.cos(g), math.sin(g)
    P = P * A(ex if ex is not None else e, e); return P @ np.array([[c, q], [-q, c]]) + o + A(dx, dy)
def flecha(a, b, col=ORO, w=2.6, op=1., f=1., t=.17, P=None):
    P = np.array([a, b], float) if P is None else P; q = parte(P, 0, f)
    if len(q) < 2: return []
    d = q[-1] - q[-8]; d = d / (np.linalg.norm(d) + 1e-9); n = A(-d[1], d[0]); z = q[-1]; k = t * min(1, f * 4)
    return [linea(q, col, w, op), linea([z - d * k + n * k * .55, z, z - d * k - n * k * .55], col, w, op)]
rnd = np.random.default_rng(7)

# ---------- texto ----------
TEXTOS = []  # cajas del cuadro actual, para la revisión automática
@functools.lru_cache(None)
def _glifos(tx, it, peso):
    pw = config.pixel_width; config.pixel_width = 60000  # sin salto de línea automático
    m = Text(tx, font="EB Garamond", font_size=120, slant=ITALIC if it else NORMAL, weight=peso); config.pixel_width = pw
    m.center(); g = [x.points.copy() for x in m.submobjects if len(x.points)]
    e = Text("x", font="EB Garamond", font_size=120, weight=peso).height
    return [x / e for x in g]
def texto(tx, x=0, y=0, alto=.2, op=1., col=CREMA, it=False, peso=MEDIUM, anc="c", cam=False, aire=0., rev=None):
    """alto = altura de la x en unidades (1 unidad = 135 px en 1080p). rev 0..1 descubre letra a letra."""
    if op <= .01: return []
    G = _glifos(tx, it, peso); xs = np.concatenate([g[:, 0] for g in G]); x0, x1 = xs.min(), xs.max()
    des = dict(c=-(x0 + x1) / 2, i=-x0, d=-x1)[anc]; n = len(G); z = CAM["z"] if cam else 1
    if cam: x, y = pr([[x, y]])[0]
    r = []; caja = [1e9, 1e9, -1e9, -1e9]; juntos = []
    for i, g in enumerate(G):
        q = np.zeros_like(g); q[:, 0] = (g[:, 0] + des + aire * (i - (n - 1) / 2)) * alto * z + x; q[:, 1] = g[:, 1] * alto * z + y
        caja = [min(caja[0], q[:, 0].min()), min(caja[1], q[:, 1].min()), max(caja[2], q[:, 0].max()), max(caja[3], q[:, 1].max())]
        o = 1. if rev is None else sale(rev * (1 + .35), .35 * 0 + i / n, .35)
        if o >= .999: juntos.append(q); continue
        if o <= .01: continue
        m = VMobject(); m.points = q; m.set_stroke(width=0); m.set_fill(col, opacity=op * o); r.append(m)
    if juntos:
        m = VMobject(); m.points = np.vstack(juntos); m.set_stroke(width=0); m.set_fill(col, opacity=op); r.append(m)
    TEXTOS.append(dict(tx=tx, caja=[round(float(v), 3) for v in caja], alto=alto * z, op=op)); return r

# ---------- ambiente ----------
_P = rnd.random((70, 5))
def ambiente(t, op=1.):
    r = []
    for a, b, c, d, e in _P:
        x = ((a + t * (.002 + .004 * c)) % 1 - .5) * 15; y = ((b + t * (.0015 + .003 * d)) % 1 - .5) * 8.6
        o = (.05 + .13 * e) * (.6 + .4 * math.sin(t * (.5 + d) + 9 * c)) * op
        m = VMobject(); q = circ((x, y), .008 + .014 * c, 9); m.points = _bez(q); m.set_stroke(width=0); m.set_fill(CREMA, opacity=o); r.append(m)
    return r

# ---------- escena ----------
def plano(L):
    r = []
    for x in L:
        if x is None: continue
        if isinstance(x, (list, tuple)): r += plano(x)
        elif len(x.points): r.append(x)
    return r
def cuadro(mod, t):
    camara(); TEXTOS.clear(); q = t + mod.T.c["ini"]; CAM["d"] = A(.045 * math.sin(.71 * q), .03 * math.sin(.53 * q + 1)); g = ambiente(t + mod.T.c["ini"]); return g + plano(mod.dibuja(t))
class Tramo(Scene):
    """INI y FIN en cuadros del capítulo CAP"""
    def construct(self):
        import importlib
        mod = importlib.import_module(f"cap{int(os.environ['CAP']):02d}"); a, b = int(os.environ["INI"]), int(os.environ["FIN"])
        cont = VGroup(); self.i = a
        def paso(m, dt): m.submobjects = cuadro(mod, self.i / 30); self.i += 1
        fps = config.frame_rate
        cont.submobjects = cuadro(mod, a / 30); self.add(cont)
        for i in range(a, b):
            cont.submobjects = cuadro(mod, i / 30); self.renderer.update_frame(self); self.renderer.file_writer  # dibuja
            self.renderer.add_frame(self.renderer.get_frame())
