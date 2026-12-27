"""Convierte los retratos en dibujos de línea: recorte del rostro, trazos por diferencia de gaussianas, esqueleto y polilíneas. uso: lineas.py <carpeta de fotos> [hoja.png]"""
import warnings; warnings.filterwarnings("ignore"); import sys, glob, os, json, cv2, numpy as np; from skimage.morphology import skeletonize, remove_small_objects
sys.path.insert(0, "eterno")
AJ = json.load(open("eterno/recortes.json")) if os.path.exists("eterno/recortes.json") else {}   # recortes a mano: clave -> [x0,y0,x1,y1] en fracción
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
FONDO = dict(chesterton=(.42, .39, .16), confucio=(.4, .53, .17), ritschl=(.48, .36, .15), tomas=(.42, .48, .17), pablo=(.42, .4, .16), wordsworth=(.48, .42, .17), browning=(.5, .32, .14), plinio=(.5, .42, .14), agustin=(.3, .34, .13), leibniz=(.53, .45, .2), velazquez=(.48, .45, .2), pascal=(.5, .4, .17), savonarola=(.27, .45, .11), voltaire=(.53, .42, .19), lope=(.55, .42, .17), boccaccio=(.47, .3, .1), ruysbroeck=(.58, .42, .19), tacito=(.49, .3, .1), spener=(.47, .45, .19), francisco=(.5, .45, .2), tolstoi=(.52, .5, .2))   # clave: centro y radio de la cara (fracciones)
OSCUROS = set('chesterton leibniz velazquez pascal savonarola voltaire lope'.split())   # pintura oscura: se aclara antes de trazar
TRAZOS = dict(chesterton=[[(0.3857, 0.4155), (0.3865, 0.4257), (0.3825, 0.4363), (0.3742, 0.4464), (0.3623, 0.4549), (0.348, 0.4611), (0.3328, 0.4643), (0.318, 0.4642), (0.3052, 0.4608), (0.2956, 0.4545), (0.2901, 0.4459), (0.2893, 0.4357), (0.2933, 0.4251), (0.3016, 0.415), (0.3135, 0.4065), (0.3278, 0.4003), (0.3431, 0.3971), (0.3578, 0.3972), (0.3706, 0.4006), (0.3802, 0.4069), (0.3857, 0.4155)], [(0.5363, 0.3637), (0.537, 0.3739), (0.5327, 0.3846), (0.524, 0.3948), (0.5115, 0.4036), (0.4966, 0.4099), (0.4807, 0.4133), (0.4653, 0.4134), (0.4521, 0.4102), (0.4422, 0.404), (0.4366, 0.3953), (0.4359, 0.3852), (0.4402, 0.3744), (0.449, 0.3642), (0.4614, 0.3555), (0.4763, 0.3491), (0.4922, 0.3457), (0.5076, 0.3456), (0.5208, 0.3489), (0.5307, 0.3551), (0.5363, 0.3637)], [(0.3816, 0.4072), (0.3969, 0.3817), (0.4187, 0.3753), (0.4384, 0.3881)], [(0.2986, 0.4542), (0.3052, 0.5117), (0.3052, 0.5864), (0.2899, 0.6716), (0.2833, 0.7676), (0.2855, 0.8635)], [(0.3707, 0.6034), (0.3751, 0.565), (0.3969, 0.5309), (0.4231, 0.5181), (0.4537, 0.516), (0.4886, 0.5203), (0.5192, 0.5373), (0.5411, 0.565), (0.528, 0.5736), (0.493, 0.5608), (0.4581, 0.5522), (0.4275, 0.5586), (0.4013, 0.5778), (0.3794, 0.6077)], [(0.4187, 0.5821), (0.4493, 0.5906), (0.4843, 0.5778)], [(0.3925, 0.565), (0.4056, 0.5458)], [(0.4712, 0.5309), (0.4886, 0.548)], [(0.3183, 0.4435), (0.3379, 0.4328), (0.3619, 0.4371)], [(0.4668, 0.3881), (0.4908, 0.3795), (0.5127, 0.3817)], [(0.3903, 0.4968), (0.4056, 0.5139), (0.4362, 0.5139), (0.4668, 0.4968), (0.4755, 0.4755)]])   # rasgos propios que la foto no deja: quevedos, cordón y bigote; en fracción del recorte
TAPA = dict(chesterton=(.21, .3, .53, .56))   # zona donde mandan esos trazos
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
    if k in TAPA: a_, b_, c_, d_ = TAPA[k]; T[int(b_ * H):int(d_ * H), int(a_ * W):int(c_ * W)] = False
    T = remove_small_objects(T, 70 if k not in FONDO else 110); sk = skeletonize(T); C = [p for p in caminos(sk) if len(p) > 11]; C.sort(key=lambda p: -len(p)); R = []; ac = 0
    from objetos_simple import simple
    for p in C:
        if ac > 7200: break
        ac += len(p); q = np.stack([np.convolve(np.pad(p[:, j], 3, "edge"), np.ones(7) / 7, "valid") for j in (0, 1)], 1); q = simple(q, .55); R.append(np.round((q - [W / 2, H / 2]) / H, 4).tolist())
    R += [[[round((x * W - W / 2) / H, 4), round(y - .5, 4)] for x, y in l] for l in TRAZOS.get(k, [])]; R.sort(key=lambda p: min(z[1] for z in p)); return k, dict(w=W, h=H, p=R)
if __name__ == "__main__":
    from multiprocessing import Pool
    J = json.load(open(sys.argv[1] + "/licencias.json"))
    MAL = set("boecio origenes".split())   # imágenes sin rostro legible
    F = [f for f in sorted(glob.glob(sys.argv[1] + "/*.jpg")) if os.path.basename(f)[:-4] not in MAL and (len(sys.argv) < 4 or os.path.basename(f)[:-4] in sys.argv[3].split(","))]
    F = [f for f in F if J.get(os.path.basename(f)[:-4], {}).get("usable")]
    with Pool() as p: R = {k: v for k, v in p.map(linea, F) if v}
    TODO = json.load(open("eterno/retratos.json")) if len(sys.argv) > 3 else {}; TODO.update(R)
    json.dump({k: TODO[k] for k in sorted(TODO)}, open("eterno/retratos.json", "w"), separators=(",", ":")); print(len(R), "retratos", os.path.getsize("eterno/retratos.json") // 1024, "KB")
    if len(sys.argv) > 2:
        import cairo; C = 12; s = 200; K = list(R); su = cairo.ImageSurface(cairo.FORMAT_RGB24, C * s, -(-len(K) // C) * s); c = cairo.Context(su); c.set_source_rgb(.035, .037, .045); c.paint(); c.set_line_width(1.1)
        for i, k in enumerate(K):
            x, y = i % C * s + s / 2, i // C * s + s / 2 - 6
            for P in R[k]["p"]: c.move_to(x + P[0][0] * 180, y + P[0][1] * 180); [c.line_to(x + a * 180, y + b * 180) for a, b in P[1:]]
            c.set_source_rgb(.96, .94, .9); c.stroke(); c.move_to(x - 95, y + 100); c.show_text(k)
        su.write_to_png(sys.argv[2])
