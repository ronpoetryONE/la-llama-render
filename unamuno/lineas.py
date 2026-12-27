"""Convierte los retratos en dibujos de línea: recorte del rostro, trazos por diferencia de gaussianas, esqueleto y polilíneas. uso: lineas.py <carpeta de fotos> [hoja.png]"""
import warnings; warnings.filterwarnings("ignore"); import sys, glob, os, json, cv2, numpy as np; from skimage.morphology import skeletonize, remove_small_objects
sys.path.insert(0, "unamuno")
AJ = json.load(open("unamuno/recortes.json")) if os.path.exists("unamuno/recortes.json") else {}   # recortes a mano: clave -> [x0,y0,x1,y1] en fracción
def recorta(im, k):
    h, w = im.shape[:2]
    if k in AJ: a, b, c, d = AJ[k]; return im[int(b * h):int(d * h), int(a * w):int(c * w)]
    g = cv2.equalizeHist(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)); F = []
    for n in ("haarcascade_frontalface_default", "haarcascade_frontalface_alt2", "haarcascade_profileface"):
        F += [tuple(map(int, f)) for f in cv2.CascadeClassifier(cv2.data.haarcascades + n + ".xml").detectMultiScale(g, 1.06, 5, minSize=(w // 12, w // 12))]
    if not F: return im[:int(min(h, w * 1.25)), :]
    x, y, a, b = max(F, key=lambda f: f[2] * f[3] * (1.3 - abs(f[0] + f[2] / 2 - w / 2) / w) * (1.4 - (f[1] + f[3] / 2) / h)); cx, cy = x + a / 2, y + b * .56; H = b * 2.15; W = H * .82
    return im[max(0, int(cy - H * .5)):int(cy + H * .5), max(0, int(cx - W / 2)):int(cx + W / 2)]
def caminos(sk):
    P = {(y, x) for y, x in zip(*np.where(sk))}; N8 = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]; ve = lambda p: [(p[0] + a, p[1] + b) for a, b in N8 if (p[0] + a, p[1] + b) in P]; R = []
    while P:
        p = next((q for q in P if len(ve(q)) == 1), None) if len(P) < 30000 and len(R) % 4 == 0 else None; p = p or next(iter(P)); L = [p]; P.discard(p)
        for lado in (0, 1):
            while True:
                V = ve(L[-1])
                if not V: break
                if len(L) > 3: d = np.subtract(L[-1], L[-4]); V.sort(key=lambda q: -np.dot(np.subtract(q, L[-1]), d) / np.hypot(*np.subtract(q, L[-1])))
                L.append(V[0]); P.discard(V[0])
            L = L[::-1]
        R.append(np.array(L, float)[:, ::-1])
    return R
FONDO = dict(ritschl=(.48, .36, .15), tomas=(.42, .48, .17), pablo=(.42, .4, .16), wordsworth=(.48, .42, .17), browning=(.5, .32, .14), plinio=(.5, .42, .14), agustin=(.3, .34, .13), leibniz=(.53, .45, .2), velazquez=(.48, .45, .2), pascal=(.5, .4, .17), savonarola=(.27, .45, .11), voltaire=(.53, .42, .19), lope=(.55, .42, .17), boccaccio=(.47, .3, .1), ruysbroeck=(.58, .42, .19), tacito=(.49, .3, .1), spener=(.47, .45, .19), francisco=(.5, .45, .2), tolstoi=(.52, .5, .2))   # clave: centro y radio de la cara (fracciones)
OSCUROS = set('leibniz velazquez pascal savonarola voltaire lope'.split())   # pintura oscura: se aclara antes de trazar
def linea(f):
    k = os.path.basename(f)[:-4]; im = cv2.imread(f)
    if im is None: return k, None
    im = recorta(im, k); im = np.clip((im / 255.) ** (.42 if k in OSCUROS else 1) * 255, 0, 255).astype(np.uint8); e = 520 / im.shape[0]; im = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    g = cv2.createCLAHE(2.6, (6, 6)).apply(cv2.bilateralFilter(g, 9, 38, 7)).astype(np.float32) / 255; H, W = g.shape; T = np.zeros((H, W), bool)
    for s, u in ((2.1, .022), (3.6, .03)):
        d = cv2.GaussianBlur(g, (0, 0), s) - .985 * cv2.GaussianBlur(g, (0, 0), s * 1.6); T |= d < np.minimum(-u + .015, np.percentile(d, 13))
    if k in FONDO:   # fondo recargado: se separa a la persona antes de trazar
        m = np.full((H, W), cv2.GC_PR_BGD, np.uint8); m[:4] = m[:, :3] = m[:, -3:] = cv2.GC_BGD; cx = FONDO[k]; cv2.ellipse(m, (int(cx[0] * W), int(cx[1] * H)), (int(cx[2] * W), int(cx[2] * W * 1.3)), 0, 0, 360, cv2.GC_FGD, -1)
        cv2.ellipse(m, (int(cx[0] * W), H), (int(.42 * W), int(H - (cx[1] * H + cx[2] * W * 1.5))), 0, 180, 360, cv2.GC_PR_FGD, -1); cv2.ellipse(m, (int(cx[0] * W), H), (int(.2 * W), int(.16 * H)), 0, 180, 360, cv2.GC_FGD, -1); cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
        F_ = np.isin(m, (1, 3)).astype(np.uint8); F_ = cv2.morphologyEx(F_, cv2.MORPH_OPEN, np.ones((9, 9))); n_, l_, st, _ = cv2.connectedComponentsWithStats(F_); F_ = (l_ == 1 + st[1:, 4].argmax()).astype(np.uint8); T &= cv2.dilate(F_, np.ones((7, 7))) > 0
        b_ = cv2.morphologyEx(F_, cv2.MORPH_GRADIENT, np.ones((3, 3))) > 0; b_[-6:] = b_[:, :6] = b_[:, -6:] = False; T |= b_
    T = remove_small_objects(T, 70 if k not in FONDO else 110); sk = skeletonize(T); C = [p for p in caminos(sk) if len(p) > 11]; C.sort(key=lambda p: -len(p)); R = []; ac = 0
    from objetos_simple import simple
    for p in C:
        if ac > 7200: break
        ac += len(p); q = np.stack([np.convolve(np.pad(p[:, j], 3, "edge"), np.ones(7) / 7, "valid") for j in (0, 1)], 1); q = simple(q, .55); R.append(np.round((q - [W / 2, H / 2]) / H, 4).tolist())
    R.sort(key=lambda p: min(z[1] for z in p)); return k, dict(w=W, h=H, p=R)
if __name__ == "__main__":
    from multiprocessing import Pool
    J = json.load(open(sys.argv[1] + "/licencias.json"))
    MAL = set("homero ciceron boecio origenes lucrecio virgilio atanasio".split())   # imágenes sin rostro legible
    F = [f for f in sorted(glob.glob(sys.argv[1] + "/*.jpg")) if os.path.basename(f)[:-4] not in MAL and (len(sys.argv) < 4 or os.path.basename(f)[:-4] in sys.argv[3].split(","))]
    F = [f for f in F if J.get(os.path.basename(f)[:-4], {}).get("usable")]
    with Pool() as p: R = {k: v for k, v in p.map(linea, F) if v}
    TODO = json.load(open("unamuno/retratos.json")) if len(sys.argv) > 3 else {}; TODO.update(R)
    json.dump({k: TODO[k] for k in sorted(TODO)}, open("unamuno/retratos.json", "w"), separators=(",", ":")); print(len(R), "retratos", os.path.getsize("unamuno/retratos.json") // 1024, "KB")
    if len(sys.argv) > 2:
        import cairo; C = 12; s = 200; K = list(R); su = cairo.ImageSurface(cairo.FORMAT_RGB24, C * s, -(-len(K) // C) * s); c = cairo.Context(su); c.set_source_rgb(.035, .037, .045); c.paint(); c.set_line_width(1.1)
        for i, k in enumerate(K):
            x, y = i % C * s + s / 2, i // C * s + s / 2 - 6
            for P in R[k]["p"]: c.move_to(x + P[0][0] * 180, y + P[0][1] * 180); [c.line_to(x + a * 180, y + b * 180) for a, b in P[1:]]
            c.set_source_rgb(.96, .94, .9); c.stroke(); c.move_to(x - 95, y + 100); c.show_text(k)
        su.write_to_png(sys.argv[2])
