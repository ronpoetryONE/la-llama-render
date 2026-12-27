"""Motor del videolibro: del guion gráfico (una línea por frase) a un lienzo continuo que se dibuja solo al ritmo de la voz.
Guion gráfico (guion/capNN.txt):  <frase> [+]: elemento ; elemento ; elemento | segunda fila
  elemento = figura[~modificador...][*tamaño] [@palabra[#n]]
  figuras:   p.<pose>[.ropa...]   persona     |  i.<nombre>  objeto     |  r.<nombre>  retrato     |  t.<texto_con_guiones_bajos>  rótulo
  relación:  ->  <-  <->  =  !=  vs  +  ...  ?  !    entre dos elementos
  dentro de: nube( ... )  globo( ... )  marco( ... )  corazon( ... )  cabeza( ... )  circulo( ... )
  modificadores: oro  tacha  late  tiembla  flota  gira  cae  sube  crece  apaga  espejo  lleno  nino  y caras: alegre triste sereno miedo grito
  «+» tras el número: se suma a la viñeta anterior en lugar de abrir otra."""
import json, os, re, math, functools, unicodedata, numpy as np, cairo
from gente import P as POSES, cuerpo
AQ = os.path.dirname(os.path.abspath(__file__)); NEGRO, TIZA, ORO, AZUL = (.035, .037, .045), (.955, .94, .895), (.95, .71, .29), (.52, .73, .80)
FIG = json.load(open(f"{AQ}/figuras.json")) if os.path.exists(f"{AQ}/figuras.json") else {}
RET = json.load(open(f"{AQ}/retratos.json")) if os.path.exists(f"{AQ}/retratos.json") else {}
ROPA = "tunica falda habito barba pelo corona sombrero birrete halo mitra capucha gafas alas casco baston lanza libro cruz vela pluma".split(); CARA = "alegre triste sereno miedo grito".split()
MOD = "oro azul tacha late tiembla flota gira cae sube crece apaga espejo lleno nino".split() + CARA; REL = ["<->", "->", "<-", "!=", "...", "vs", "=", "+", "?", "!"]; CONT = "nube globo marco corazon cabeza circulo".split()
def limpia(x): return "".join(c for c in unicodedata.normalize("NFD", x.lower()) if c.isalnum())
# ---------- lectura del guion gráfico ----------
class E:  # elemento
    __slots__ = "tipo n ropa mod k pal vez hijos w h x y t dur id par q".split()
    def __init__(s, tipo, n=""): s.tipo, s.n, s.ropa, s.mod, s.k, s.pal, s.vez, s.hijos, s.t, s.dur, s.par = tipo, n, (), set(), 1., None, 1, [], None, 1., None
def _fila(s):
    r = []; i = 0; s = s.strip(); s = re.sub(r"\)\s*(?=[^\s~*@;|)])", ") ; ", s)
    while i < len(s):
        if s[i] in " ;": i += 1; continue
        m = re.match(r"(nube|globo|marco|corazon|cabeza|circulo)\(", s[i:])
        if m:
            j = i + m.end(); n = 1
            while n: n += {"(": 1, ")": -1}.get(s[j], 0); j += 1
            e = E("cont", m.group(1)); e.hijos = [_fila(f) for f in s[i + m.end():j - 1].split("|")]; i = j
        else:
            m = re.match(r"<->|->|<-|!=|\.\.\.|vs(?=[\s;~@*]|$)|=|\+|\?|!", s[i:])
            if m: e = E("rel", m.group()); i += m.end()
            else:
                m = re.match(r"[^\s;~*@]+", s[i:]); w = m.group(); i += m.end(); z = w.split(".")
                if z[0] == "p":
                    e = E("p", z[1]); e.ropa = tuple(z[2:])
                    if z[1] not in POSES or any(q not in ROPA for q in z[2:]): raise ValueError(f"persona desconocida {w}")
                elif z[0] == "i":
                    e = E("i", w[2:])
                    if e.n not in FIG and not FALTA_OK: raise ValueError(f"objeto desconocido {w}")
                elif z[0] == "r":
                    e = E("r", z[1])
                    if e.n not in RET and not FALTA_OK:   # sin imagen libre o legible: una figura vestida según su época, nunca una cara inventada
                        k = e.n; e = E("p", ("pie", "habla", "firme", "brazoscruzados")[sum(map(ord, k)) % 4]); e.ropa = VISTE.get(k, ("barba",)); e.k = 1.05
                elif z[0] == "t": e = E("t", w[2:].replace("_", " "))
                else: raise ValueError(f"no entiendo «{w}»")
        while True:
            m = re.match(r"\s*~(\w+)|\s*\*([\d.]+)|\s*@([^\s;|)#]+)(?:#(\d+))?", s[i:])
            if not m: break
            i += m.end()
            if m.group(1):
                if m.group(1) not in MOD: raise ValueError(f"modificador desconocido ~{m.group(1)}")
                e.mod.add(m.group(1))
            elif m.group(2): e.k = float(m.group(2))
            else: e.pal, e.vez = m.group(3), int(m.group(4) or 1)
        r.append(e)
    return r
FALTA_OK = False
VISTE = {k: v for g, v in (("homero heraclito ciceron seneca esquilo jenofonte aristofanes pindaro lucrecio virgilio origenes boecio", ("tunica", "barba")), ("marcoaurelio", ("tunica", "barba", "corona")), ("agustin atanasio", ("tunica", "barba", "mitra")), ("eckart tauler buenaventura escoto bruno campanella", ("habito",)), ("carlosi felipeii", ("barba", "corona")), ("dante boccaccio velazquez calderon vives pomponazzi", ("birrete",)), ("maistre senancour amiel desanctis melanchthon schleiermacher malebranche holberg", ("pelo",)), ("carlyle rohde hartmann joaquincosta menendezpelayo", ("barba", "sombrero"))) for k in g.split()}
def _nivel(s):  # separa por | solo fuera de paréntesis
    r = [""]; n = 0
    for c in s:
        n += {"(": 1, ")": -1}.get(c, 0)
        if c == "|" and n == 0: r.append("")
        else: r[-1] += c
    return r
def lee_guion(p):
    V = []; er = []
    for ln, l in enumerate(open(p), 1):
        l = l.split("//")[0].rstrip()
        if not l.strip(): continue
        m = re.match(r"(u\d\df\d{4})\s*(\+)?\s*:\s*(.*)", l)
        if not m: er.append((ln, "línea mal formada", l[:60])); continue
        try: V.append((m.group(1), bool(m.group(2)), [_fila(f) for f in _nivel(m.group(3))]))
        except Exception as x: er.append((ln, m.group(1), str(x)))
    return V, er
# ---------- medidas ----------
FT = {}
@functools.lru_cache(None)
def letras(tx, alto):
    """rótulo como contornos, con respaldo para griego"""
    from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
    if "f" not in FT: FT["f"] = [TTFont(f"{AQ}/fuentes/{k}.ttf") for k in ("mano", "griego", "griego2")]; FT["c"] = [f.getBestCmap() for f in FT["f"]]; FT["g"] = [f.getGlyphSet() for f in FT["f"]]
    x = 0.; G = []
    for c in tx:
        for f, cm, gs in zip(FT["f"], FT["c"], FT["g"]):
            if ord(c) in cm: break
        else: x += alto * .4; continue
        s = alto / (.72 * f["head"].unitsPerEm); g = gs[cm[ord(c)]]; p = DecomposingRecordingPen(gs); g.draw(p); L = []; q = []; u = None
        for op, a in p.value:
            a = [np.array(z, float) for z in a if z]
            if op == "moveTo": q = [a[0]]; u = a[0]
            elif op == "lineTo": q.append(a[0]); u = a[0]
            elif op == "qCurveTo":
                C = a[:-1]; on = [(C[i] + C[i + 1]) / 2 for i in range(len(C) - 1)] + [a[-1]]
                for z, w in zip(C, on): q += [(1 - t) ** 2 * u + 2 * t * (1 - t) * z + t * t * w for t in (.33, .67, 1)]; u = w
            elif op == "curveTo": q += [(1 - t) ** 3 * u + 3 * t * (1 - t) ** 2 * a[0] + 3 * t * t * (1 - t) * a[1] + t ** 3 * a[2] for t in (.25, .5, .75, 1)]; u = a[2]
            elif op in ("closePath", "endPath") and q: L.append(np.array(q + [q[0]]) * [s, -s] + [x, 0]); q = []
        G.append(L); x += g.width * s
    return G, x
ALTO = 100.
def mide(e):
    if e.tipo == "p":
        L, g, a = cuerpo(e.n, .3, e.ropa, "nino" in e.mod); B = np.array([z[1].bounds for z in L if z[0] == "p"]); e.w = (max(B[:, 2].max(), 0) - min(B[:, 0].min(), 0)) + 6; e.h = max(g - B[:, 1].min(), 60)
        if "nino" in e.mod: e.w *= .66; e.h *= .66
    elif e.tipo == "i": e.w = e.h = 78.; f = FIG.get(e.n); e.w = 78. * (f["w"] if f else 1); e.h = 78. * (f["h"] if f else 1)
    elif e.tipo == "r": e.h = 118.; e.w = 118. * (RET[e.n]["w"] / RET[e.n]["h"] if e.n in RET else .8)
    elif e.tipo == "t":
        a = 22. if len(e.n) < 14 else 17.; e.w = letras(e.n, a)[1]; e.h = a * 1.25; e.dur = a
    elif e.tipo == "rel": e.w, e.h = dict(zip(REL, ((40, 20), (36, 20), (36, 20), (24, 24), (30, 10), (30, 20), (24, 20), (22, 22), (20, 36), (12, 36))))[e.n]
    elif e.tipo == "cont":
        w, h = acomoda(e.hijos, 7); k = {"nube": (1.38, 1.5), "globo": (1.2, 1.5), "marco": (1.16, 1.2), "corazon": (1.75, 1.9), "cabeza": (1.9, 1.85), "circulo": (1.42, 1.42)}[e.n]; m = .55; e.dur = m
        w, h = max(w, 60) * m, max(h, 50) * m; e.w, e.h = w * k[0] + 10, h * k[1] + 10
        if e.n in ("circulo", "corazon", "cabeza"): e.w = e.h = max(e.w, e.h) if e.n == "circulo" else max(e.w, e.h * .95)
    e.w *= e.k; e.h *= e.k
def acomoda(filas, sep=12):
    """coloca los elementos en filas centradas; las personas pisan el mismo suelo. Coordenadas del centro de cada elemento."""
    y = 0; W = 0; I = []
    for f in filas:
        for e in f: mide(e)
        I.append((sum(e.w for e in f) + sep * (len(f) - 1), max([e.h for e in f], default=0))); W = max(W, I[-1][0])
    for f, (w, h) in zip(filas, I):
        x = -w / 2; piso = any(e.tipo == "p" for e in f)
        for e in f:
            e.x = x + e.w / 2; x += e.w + sep; e.y = y + (h - e.h / 2 if piso and e.tipo in ("p", "i") and "flota" not in e.mod else h / 2)
        y += h + 16
    H = y - 16
    for f in filas:
        for e in f: e.y -= H / 2
    return W, H
# ---------- tiempo ----------
def sua(x): x = min(1, max(0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def sal(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def plano(V):
    for f in V:
        for e in f:
            yield e
            if e.tipo == "cont": yield from plano(e.hijos)
# ---------- libro ----------
class Capitulo:
    def __init__(s, n, tiempos, guion):
        s.n = n; T = json.load(open(tiempos)); s.fr = T["frases"]; s.dur = T["dur"]; B = json.load(open(f"{AQ}/libro.json"))[n - 1]; V, er = lee_guion(guion); assert not er, er[:5]
        s.V = []; par = {f["id"]: i for i, p in enumerate(B["parrafos"]) for f in p["frases"]}; sinpal = []
        for fid, suma, filas in V:
            if fid not in s.fr: continue
            f = s.fr[fid]; P = f["palabras"]; L = [limpia(w[0]) for w in P]; el = list(plano(filas)); lib = [e for e in el if not e.pal]
            for i, e in enumerate(el):
                e.t = None
                if e.pal:
                    k = [j for j, w in enumerate(L) if w == limpia(e.pal)] or [j for j, w in enumerate(L) if w.startswith(limpia(e.pal)[:5])]
                    if len(k) >= e.vez: e.t = P[k[e.vez - 1]][1]
                    else: sinpal.append((fid, e.pal))
            # los que no nombran palabra se reparten entre sus vecinos
            ks = [-1] + [i for i, e in enumerate(el) if e.t is not None] + [len(el)]
            for a, b in zip(ks, ks[1:]):
                ta = el[a].t if a >= 0 else f["ini"] - .12; tb = el[b].t if b < len(el) else max(ta + .5, f["fin"] - .7)
                for i in range(a + 1, b): e = el[i]; e.t = ta + (max(tb, ta) - ta) * ((i - a) / (b - a) if a >= 0 else (i - a - 1) / (b - a))
            for e in el: e.t = min(e.t, max(f["ini"], f["fin"] - .75))   # lo de la última palabra alcanza a trazarse
            for e in el:
                if e.tipo == "cont" and e.hijos: e.t = min([e.t] + [h.t for h in plano(e.hijos)])
            suma = suma or f["fin"] - f["ini"] < 1.25   # una frase brevísima se dibuja junto a la anterior: no hay tiempo de viajar
            if suma and s.V and s.V[-1]["par"] == par[fid] and len(s.V[-1]["filas"]) < 4: s.V[-1]["filas"] += filas; s.V[-1]["fin"] = f["fin"]
            else: s.V.append(dict(filas=filas, ini=max(f["ini"] - .1, min([e.t for e in el])) if el else f["ini"], fin=f["fin"], par=par[fid], id=fid))
        for a, b in zip(s.V, s.V[1:]): a['fin'] = max(a['fin'], b['ini'] - .3)   # la mirada no se va hasta que hay algo nuevo que ver
        s.ritmo(); s.sinpal = sinpal; s.coloca(); s.camino(); s.espera(); s.ritmo()
    def ritmo(s):   # nada queda a medio trazar: si la frase acaba pronto, el dibujo va más rápido
        for v in s.V:
            for e in plano(v["filas"]): e.q = max(1., (s.tarda(e) + (.4 if "tacha" in e.mod else 0)) / max(.45, v["fin"] - .3 - e.t))
    def espera(s):
        """el trazo empieza cuando la cámara ya lo tiene en pantalla, nunca fuera de cuadro"""
        s.fuera = []; X, Y, M = s.cam[:, 0], s.cam[:, 1], np.exp(s.cam[:, 2]) / 2
        for v in s.V:
            for f in v["filas"]:
                for e in f:
                    t0 = min(h.t for h in plano([[e]])); a = max(0, int(t0 * 30)); b = min(len(X), max(a + 2, int((v["fin"] - .35) * 30))); h = M[a:b]
                    dx = np.abs(v["x"] + e.x - X[a:b]) + e.w / 2 - h * 16 / 9; dy = np.abs(v["y"] + e.y - Y[a:b]) + e.h / 2 - h; ok = (dx <= .06 * e.w + 2) & (dy <= .06 * e.h + 2)
                    if ok[0]: continue
                    if not ok.any(): s.fuera.append((v["id"], e.tipo + "." + str(e.n))); k = int(np.argmin(np.maximum(dx, dy)))
                    else: k = int(np.argmax(ok))
                    d = k / 30
                    for z in plano([[e]]): z.t += d
    def tarda(s, e):
        if e.tipo == "i": f = FIG.get(e.n); return min(2.2, .55 + sum(np.hypot(*np.diff(np.array(P, float), axis=0).T).sum() for P in f["p"]) * 78 / 700) if f else .5
        if e.tipo == "t": n = len(e.n); return n * min(.055, 1.1 / n) + .28
        return dict(r=2.8, p=1.15, rel=.5, cont=.8)[e.tipo]
    def coloca(s):
        """cada párrafo es una lámina; las viñetas van en zigzag y las láminas siguen una a otra, siempre hacia lugar libre"""
        G = {}; 
        for v in s.V: v["w"], v["h"] = acomoda(v["filas"]); G.setdefault(v["par"], []).append(v)
        X = 0; s.L = []
        for gi, (p, L) in enumerate(G.items()):
            n = len(L); tot = sum(v["w"] + 54 for v in L); alt = np.mean([v["h"] for v in L]) + 46; meta = max(max(v["w"] for v in L), math.sqrt(tot * alt * 1.9)); fil = [[]]; w = 0   # filas de ancho parecido, proporción cercana a la pantalla
            for v in L:
                if fil[-1] and w + v["w"] > meta * 1.12: fil.append([]); w = 0
                fil[-1].append(v); w += v["w"] + 54
            an = [sum(v["w"] + 54 for v in f) - 54 for f in fil]; A = max(an); hs = [max(v["h"] for v in f) for f in fil]; ys = np.cumsum([0] + [h + 46 for h in hs]); H = ys[-1]; y0 = -H / 2 + (70 if gi % 2 else -70) * (len(fil) < 3)
            for r, f in enumerate(fil):
                x = X + (A - an[r]) / 2
                for v in (f if r % 2 == 0 else f[::-1]): v["x"] = x + v["w"] / 2; x += v["w"] + 54; v["y"] = y0 + ys[r] + hs[r] / 2 + 5 * math.sin(v["x"] * .02 + gi)
            xs = [0, A + 54]
            s.L.append(dict(ini=L[0]["ini"], fin=L[-1]["fin"], x0=X, x1=X + xs[-1] - 54, y0=y0, y1=y0 + H - 46, V=L)); X += xs[-1] + 80
    def camino(s):
        """claves de cámara: (t, x, y, alto visible). Se acerca a cada viñeta y, al cerrar la lámina, se aleja para verla entera"""
        K = []; prim = lambda v: min([e.t for e in plano(v['filas'])], default=v['ini']); sigue = {id(a): prim(b) for a, b in zip(s.V, s.V[1:])}; sigue[id(s.V[-1])] = None; breve = {id(a): b['fin'] - b['ini'] < 1.9 for a, b in zip(s.V, s.V[1:])}
        for li, L in enumerate(s.L):
            for i, v in enumerate(L["V"]):
                El = sorted(((min(h.t for h in plano([[e]])), e, r) for r, f in enumerate(v["filas"]) for e in f), key=lambda q: q[0]); ult = -9; Q = []
                for j, (t, e, r) in enumerate(El):   # encuadra lo ya trazado en esta fila y la anterior, y lo que viene enseguida
                    if t - ult < .9 and j and any(q[1] is e for q in Q): continue   # ya está en el encuadre
                    ult = t; Q = [q for q in El[:j + 1] if q[2] >= r - 1] + [q for q in El[j + 1:] if q[0] < t + 2. or (El[-1][0] - El[0][0] < 3.4 and len(v['filas']) < 3)]
                    x0, x1 = min(q[1].x - q[1].w / 2 for q in Q), max(q[1].x + q[1].w / 2 for q in Q); y0, y1 = min(q[1].y - q[1].h / 2 for q in Q), max(q[1].y + q[1].h / 2 for q in Q)
                    K.append((t + (.12 if v['fin'] - v['ini'] < 1.9 else .3) if j == 0 else max(t - .35, K[-1][0] + .2), v["x"] + (x0 + x1) / 2, v["y"] + (y0 + y1) / 2, max((y1 - y0) * 1.36, (x1 - x0) * 1.24 / 16 * 9, 150)))
                x, y, z = K[-1][1:]; sg = 1 if (li + i) % 2 else -1
                sg_ = min(v["fin"] + .1, (sigue[id(v)] or v["fin"] + 9) - (.4 if breve.get(id(v)) else .12))   # se queda hasta que la frase termina
                if sg_ > K[-1][0] + .15: d = min(1., (sg_ - K[-1][0]) / 2.5); K.append((sg_, x + sg * z * .04 * d, y - 2 * d, z * (1 - .05 * d)))
            if len(L["V"]) > 2 and not (li + 1 < len(s.L) and s.L[li + 1]["V"][0]["fin"] - s.L[li + 1]["V"][0]["ini"] < 1.9):
                w, h = L["x1"] - L["x0"], L["y1"] - L["y0"]; sig = s.L[li + 1]["ini"] if li + 1 < len(s.L) else s.dur; t = L["fin"] + .15
                K.append((min(t + .5, (t + sig) / 2 + .2), (L["x0"] + L["x1"]) / 2, (L["y0"] + L["y1"]) / 2, max(h * 1.2, w * 1.12 / 16 * 9)))
        K.sort(key=lambda k: k[0]); s.K = K; s.kt = np.array([k[0] for k in K]); s.kv = np.array([[k[1], k[2], math.log(k[3])] for k in K])
        # se recorre con un filtro de segundo orden: nunca se detiene en seco
        n = int(s.dur * 30) + 2; t = np.arange(n) / 30; obj = np.stack([np.interp(t, s.kt, s.kv[:, j]) for j in range(3)], 1); pos = np.zeros_like(obj); x = obj[0].copy(); v = np.zeros(3); w = 4.4
        ad = np.minimum(np.arange(n) + 10, n - 1); tope = np.full(n, 2.6); wn = np.full(n, 4.4)
        for v_ in s.V:   # a una frase corta hay que llegar antes
            if v_["fin"] - v_["ini"] < 1.9: a, b = max(0, int((v_["ini"] - .5) * 30)), int((v_["ini"] + .7) * 30); tope[a:b] = 4.2; wn[a:b] = 6.4
        for u_, v_ in zip(s.V, s.V[1:]):   # y si la lámina siguiente queda lejos, la cámara corre según la distancia
            if v_["par"] == u_["par"] or v_["fin"] - v_["ini"] > 5: continue
            m = (s.kt >= v_["ini"]) & (s.kt <= v_["fin"] + .5); D = math.hypot(v_["x"] - u_["x"], v_["y"] - u_["y"]) / math.exp(s.kv[m, 2].min() if m.any() else 5.); q = min(14., D / .6)
            if q > 2.6: a, b = max(0, int((v_["ini"] - .6) * 30)), int((v_["ini"] + .9) * 30); tope[a:b] = np.maximum(tope[a:b], q); wn[a:b] = np.maximum(wn[a:b], 7.)
        for i in range(n): w = wn[i]; a = w * w * (obj[ad[i]] - x) - 2 * w * v; v = v + a / 30; q = math.hypot(v[0], v[1]) / math.exp(x[2]); v[:2] *= min(1., tope[i] / max(q, 1e-9)); x = x + v / 30; pos[i] = x
        s.cam = pos
    # ---------- dibujo ----------
    def cuadro(s, t, W=1920):
        H = W * 9 // 16; su = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(su); c.set_source_rgb(*NEGRO); c.paint(); i = min(len(s.cam) - 1, max(0, t * 30)); x, y, z = s.cam[int(i)]
        x += 1.6 * math.sin(.43 * t); y += 1.1 * math.sin(.57 * t + 1); k = H / math.exp(z); vw, vh = W / k / 2, H / k / 2
        c.translate(W / 2, H / 2); c.scale(k, k); c.rotate(.004 * math.sin(.31 * t)); c.translate(-x, -y); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); s.px = k; s.t = t
        for v in s.V:
            if v["ini"] - .2 > t: break
            if abs(v["x"] - x) > vw + v["w"] / 2 + 12 or abs(v["y"] - y) > vh + v["h"] / 2 + 12: continue
            viva = 1 - sua((t - v["fin"] - .3) / 1.2); c.save(); c.translate(v["x"], v["y"]); s.op = .4 + .6 * viva; s.viva = viva
            lam = next((L for L in s.L if L["V"][0]["par"] == v["par"]), None)
            if lam and t > lam["fin"]: s.op = max(s.op,    .4 + .55 * sua((t - lam["fin"]) / .5) * (1 - sua((t - lam["fin"] - 2.2) / 1.5)))
            base = s.op; ini = [min((h.t for h in plano([[e] for e in f])), default=0) for f in v["filas"]]
            for j, f in enumerate(v["filas"]):   # una fila se atenúa cuando ya se dibuja dos más abajo
                s.op = base if j + 2 >= len(ini) or (lam and t > lam["fin"]) else min(base, .4 + .6 * (1 - sua((t - ini[j + 2]) / 1.)))
                for e in f: s.dib(c, e, 1.)
            c.restore()
        if t > s.dur - 6.4: s.creditos(c, W, H, t - s.dur + 6.4)
        return su
    def creditos(s, c, W, H, t):
        """cierre: se apaga la lámina y quedan los créditos (la licencia de los íconos pide nombrar a sus autores)"""
        c.identity_matrix(); c.set_source_rgba(*NEGRO, sua(t / 1.)); c.paint(); u = H / 1080; op = sua((t - .7) / .8) * (1 - sua((t - 5.6) / .7)); y = 372
        for tx, h, col, d in (("El hombre eterno", 46, ORO, 110), ("G. K. Chesterton, 1925", 30, TIZA, 122), ("Texto original: Proyecto Gutenberg; traducción nueva. Retratos: Wikimedia Commons, dominio público.", 19, TIZA, 46), ("Dibujos: game-icons.net, de Lorc, Delapouite y colaboradores, CC BY 3.0, adaptados;", 19, TIZA, 38), ("Tabler Icons y Health Icons, licencia MIT. Voz sintética y música original.", 19, TIZA, 40)):
            G, w = letras(tx, h); c.save(); c.scale(u, u); c.translate(960 - w / 2, y); y += d
            for L in G:
                for P in L: c.move_to(*P[0]); [c.line_to(*z) for z in P[1:]]
            c.set_source_rgba(*col, op * (1 if h > 20 else .8)); c.fill(); c.restore()
    def dib(s, c, e, esc):
        t = (s.t - e.t + .08) * e.q
        if t <= 0: return
        c.save(); c.translate(e.x, e.y); m = e.mod; vi = s.viva; w = s.t * 2 * math.pi; ph = (e.x * 7 + e.y * 3) % 6
        if "tiembla" in m: c.translate(vi * 1.1 * math.sin(w * 7 + ph), vi * .8 * math.sin(w * 9))
        if "flota" in m or "sube" in m or "cae" in m: c.translate(0, (2.4 * math.sin(w * .35 + ph)) * vi + ((1 - sal(t / 1.6)) * (26 if "sube" in m else -26) if m & {"sube", "cae"} else 0))
        if "cae" in m: c.rotate(.35 * sal((t - .7) / .9))
        if "gira" in m: c.rotate(w * .06 * 1 if e.tipo == "i" else .05 * math.sin(w * .3))
        elif e.tipo in "ir": c.rotate(.018 * math.sin(w * .27 + ph) * vi)
        q = 1.
        if "late" in m: q *= 1 + .07 * vi * max(0, math.sin(w * 1.1)) ** 3
        if "crece" in m: q *= .55 + .45 * sal(t / 2.2)
        c.scale(q, q)
        if "espejo" in m: c.scale(-1, 1)
        op = s.op * (1 - .72 * sua((t - 1.4) / 1.2) if "apaga" in m else 1); col = ORO if "oro" in m else AZUL if "azul" in m else TIZA; g = 1.55 * esc
        c.save(); getattr(s, "_" + e.tipo)(c, e, t, col, op, g); c.restore()
        if "tacha" in m and t > .9:
            f = sal((t - .9) / .35); a, b = e.w * .46, e.h * .46; s.tra(c, [np.array([[-a, -b], [a, b]]), np.array([[a, -b], [-a, b]])], f, ORO, s.op, 2.6 * esc)
        c.restore()
    def tra(s, c, L, f, col, op, g, relleno=0., negro=False, lz=None):
        """traza las líneas L hasta la fracción f de su largo total; el temblor de la mano cambia unas seis veces por segundo mientras la viñeta está viva"""
        if f <= 0: return
        if lz is None: lz = [np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))] for P in L]
        tot = sum(z[-1] for z in lz) or 1; n = max(1, len(L)); r = int(s.t * 6) if s.viva > .05 else 0; amp = .34; ac = 0
        for i, (P, z) in enumerate(zip(L, lz)):
            a = ac / tot * .62; b = a + max(z[-1] / tot, .02) * .62 + .38; ac += z[-1]; q = min(1, max(0, (f - a) / (b - a)))   # se solapan: varias líneas a la vez
            if q <= 0: continue
            u = z / 9.; h = (i * 37 + r * 101) % 997; J = np.stack([np.sin(u * 1.7 + h) + np.sin(u * 2.9 + h * 1.3), np.sin(u * 1.9 + h * .7) + np.sin(u * 3.1 + h * 2.1)], 1) * amp * .5; Q = P + J
            if len(P) > 2 and np.allclose(P[0], P[-1]): Q[-1] = Q[0]
            if q < 1:
                k = int(np.searchsorted(z, q * z[-1])); k = max(1, min(k, len(Q) - 1)); w = (q * z[-1] - z[k - 1]) / max(1e-6, z[k] - z[k - 1]); Q = np.vstack([Q[:k], Q[k - 1] + (Q[k] - Q[k - 1]) * w])
            c.move_to(*Q[0])
            for p in Q[1:]: c.line_to(*p)
        if relleno > 0: c.set_source_rgba(*col, relleno * op * sua((f - .75) / .25)); c.fill_preserve()
        c.set_source_rgba(*col, op); c.set_line_width(max(g, 1.5 / s.px)); c.stroke()
    def _i(s, c, e, t, col, op, g):
        F = FIG.get(e.n)
        if not F: return
        if "L" not in F: F["L"] = [np.array(P, float) * 78 for P in F["p"]]; F["z"] = [np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))] for P in F["L"]]; F["tot"] = sum(z[-1] for z in F["z"])
        c.scale(e.k, e.k); s.tra(c, F["L"], t / min(2.2, .55 + F["tot"] / 700), col, op, g / e.k ** .6, .85 if "lleno" in e.mod else 0, lz=F["z"])
    def _r(s, c, e, t, col, op, g):
        F = RET[e.n]; h = 118.
        if "L" not in F: F["L"] = [np.array(P, float) * h for P in F["p"]]; F["z"] = [np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))] for P in F["L"]]
        c.scale(e.k, e.k); s.tra(c, F["L"], t / 2.8, col, op, .8 / e.k ** .5, lz=F["z"])
    def _p(s, c, e, t, col, op, g):
        ca = next((x for x in CARA if x in e.mod), None) or dict(llora="triste", abatido="triste", grita="grito", alegre="alegre", baila="alegre", salta="alegre", cae="miedo", huye="miedo", encadenado="triste", aplaude="alegre", abraza="alegre", miraabajo="triste", clama="grito").get(e.n, "sereno")
        per = dict(camina=1.15, corre=.62, huye=.6, empuja=2.4, trepa=1.6, lucha=1.1, martilla=.9, cava=1.5, rema=1.8, baila=1.2, salta=1., alegre=1., grita=.8, saluda=.7, escribe=.8, aplaude=.45, habla=1.5, predica=1.9).get(e.n, 3.6); x = (s.t / per) * (1 if s.viva > .05 else 0) + .3
        ni = "nino" in e.mod; L, g0, a = cuerpo(e.n, x, e.ropa, ni, ca); q = e.k * (.66 if ni else 1); B0 = _anc(e.n, e.ropa, ni); c.scale(q, q); c.translate(-B0, e.h / 2 / q - g0); f = t / 1.15; g = 1.75 * g / 1.55 / e.k ** .6; j = 0; N = len(L)
        for it in L:
            fi = min(1, max(0, (f * 1.6 - j / N * .6))); j += 1
            if fi <= 0: continue
            if it[0] == "d":
                if fi > .8: c.arc(*it[1], it[2], 0, 7); c.set_source_rgba(*col, op); c.fill()
                continue
            P = np.array(it[1].exterior.coords) if it[0] == "p" else it[1]
            if it[0] == "p" and fi > .5: c.move_to(*P[0]); [c.line_to(*z) for z in P[1:]]; c.set_source_rgba(*NEGRO, sua((fi - .35) * 3)); c.fill()
            s.tra(c, [P], fi, ORO if it[0] == "o" and col == TIZA else col, op, g)
    def _t(s, c, e, t, col, op, g):
        G, w = letras(e.n, e.dur); c.scale(e.k, e.k); c.translate(-w / 2, e.dur * .5); n = len(G)
        for i, L in enumerate(G):
            f = (t - i * min(.055, 1.1 / n)) / .28
            if f <= 0: break
            for P in L: c.move_to(*P[0]); [c.line_to(*z) for z in P[1:]]
            c.set_source_rgba(*col, op * sua(f)); c.fill()
    def _rel(s, c, e, t, col, op, g):
        a, b = e.w / 2 / e.k, e.h / 2 / e.k; n = e.n; c.scale(e.k, e.k); g = 2.3; col = ORO if col == TIZA else col; L = []
        if n in ("->", "<-", "<->"):
            x = np.linspace(-a, a, 12); L = [np.stack([x, 1.6 * np.sin(x / a * 2.2)], 1)]
            if n != "<-": L.append(np.array([[a - 8, -6.5], [a, 1.3], [a - 8.5, 7]]))
            if n != "->": L.append(np.array([[-a + 8, -6.5], [-a, -1.3], [-a + 8.5, 7]]))
        elif n in ("=", "!="):
            L = [np.array([[-a, -5], [a, -5]]), np.array([[-a, 5], [a, 5]])] + ([np.array([[a * .55, -b], [-a * .55, b]])] if n == "!=" else [])
        elif n == "vs": L = [np.array([[4, -19], [-7, 2], [5, -3], [-5, 19]])]
        elif n == "+": L = [np.array([[-a, 0], [a, 0]]), np.array([[0, -a], [0, a]])]
        elif n == "...": [(c.arc(x, 0, 2.2, 0, 7), c.set_source_rgba(*col, op * sua(t * 3 - i)), c.fill()) for i, x in enumerate((-a * .7, 0, a * .7))]; return
        else:
            G, w = letras(n, 30.); c.translate(-w / 2, 15)
            for P in (P for q in G for P in q): c.move_to(*P[0]); [c.line_to(*z) for z in P[1:]]
            c.set_source_rgba(*col, op * sua(t * 3)); c.fill(); return
        s.tra(c, L, t / .5, col, op, g)
    def _cont(s, c, e, t, col, op, g):
        a, b = e.w / 2, e.h / 2; w = np.linspace(0, 2 * math.pi, 73); n = e.n; X = []; dy = 0
        if n == "nube":
            m = 9; r = 1 + .085 * np.abs(np.sin(w * m / 2)); P = np.stack([a * .92 * r * np.cos(w), b * .8 * r * np.sin(w) - b * .1], 1); X = [P] + [np.array([[-a * .5 - i * 7 + q * math.cos(z), b * .8 + i * 7 + q * math.sin(z)] for z in np.linspace(0, 6.3, 14)]) for i, q in enumerate((4, 2.4))]; dy = -b * .1
        elif n == "globo":
            q = .82; P = np.stack([a * .97 * np.sign(np.cos(w)) * np.abs(np.cos(w)) ** .55, b * q * np.sign(np.sin(w)) * np.abs(np.sin(w)) ** .55 - b * .16], 1); k = int(73 * .31); X = [np.vstack([P[:k], [[-a * .52, b]], P[k + 5:]])]; dy = -b * .16
        elif n == "marco": q = .97; X = [np.array([[-a, -b], [a, -b], [a, b], [-a, b], [-a, -b]]) * q, np.array([[-a + 4, -b + 4], [a - 4, -b + 4], [a - 4, b - 4], [-a + 4, b - 4], [-a + 4, -b + 4]]) * q]
        elif n == "circulo": X = [np.stack([a * .97 * np.cos(w * 1.04), a * .97 * np.sin(w * 1.04)], 1)]
        elif n == "corazon": x = 16 * np.sin(w) ** 3; y = -(13 * np.cos(w) - 5 * np.cos(2 * w) - 2 * np.cos(3 * w) - np.cos(4 * w)); X = [np.stack([x / 16.5 * a, (y + 2) / 16 * b], 1)]; dy = b * .07
        elif n == "cabeza":
            Z = np.array([(-.62, 1), (-.6, .62), (-.86, .2), (-.9, -.3), (-.62, -.8), (-.05, -1), (.5, -.86), (.8, -.45), (.8, -.12), (1, .2), (.82, .3), (.86, .48), (.76, .56), (.78, .74), (.55, .84), (.25, .78), (.22, 1)]); from numpy import vstack
            N = len(Z); H = []
            for i in range(N - 1):
                p0, p1, p2, p3 = Z[max(0, i - 1)], Z[i], Z[i + 1], Z[min(N - 1, i + 2)]
                for u in np.linspace(0, 1, 7)[:-1]: H.append(.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
            X = [np.array(H + [Z[-1]]) * [a * .95, b * .97]]; dy = -b * .16
        P = X[0]; f = t / .8
        if f > .4: c.move_to(*P[0]); [c.line_to(*z) for z in P[1:]]; c.set_source_rgba(*NEGRO, sua((f - .4) * 2) * .97); c.fill()
        s.tra(c, X, f, col, op, g * 1.1); c.translate((-a * .08 if n == "cabeza" else 0), dy); k = e.dur * e.k; c.scale(k, k)
        for F in e.hijos:
            for h in F: s.dib(c, h, 1.25)
@functools.lru_cache(None)
def _anc(n, ropa, ni):
    L, g, a = cuerpo(n, .3, ropa, ni); B = np.array([z[1].bounds for z in L if z[0] == "p"]); return (B[:, 2].max() + B[:, 0].min()) / 2
