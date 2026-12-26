import numpy as np, cv2
_d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
_M = {}
gris = lambda x: (np.sqrt(np.clip(cv2.GaussianBlur(x, (0, 0), 0.8) @ np.array([0.0722, 0.7152, 0.2126], np.float32), 0, 1)) * 255).astype(np.uint8)

def trae(x, y, gx=None, gy=None):
    h, w = x.shape[:2]
    if (h, w) not in _M:
        _M[h, w] = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    X, Y = _M[h, w]
    F = _d.calc(gris(x) if gx is None else gx, gris(y) if gy is None else gy, None)
    return cv2.remap(y, X + F[..., 0], Y + F[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def corte(gx, gy):
    return float(np.abs(gx.astype(np.float32) - gy).mean()) > 26

def calma(leer, i, n, radio=2, tol=0.03):
    x = leer(i)
    gx = gris(x)
    s = x.copy()
    p = np.ones(x.shape[:2], np.float32)
    r = np.sqrt(np.clip(x, 0, 1))
    for lado in (-1, 1):
        ant = gx
        for k in range(1, radio + 1):
            j = i + lado * k
            if j < 0 or j >= n:
                break
            y = leer(j)
            gy = gris(y)
            if corte(ant, gy):
                break
            ant = gy
            z = trae(x, y, gx, gy)
            d = np.sqrt(np.clip(z, 0, 1)) - r
            e = np.sqrt(cv2.GaussianBlur((cv2.GaussianBlur(d, (0, 0), 1.6) ** 2).sum(2), (0, 0), 1.6))
            q = np.abs(d).max(2)
            w = np.exp(-(e / tol) ** 2) * np.exp(-(q / (tol * 5)) ** 2) * (1.0 if k == 1 else 0.75)
            s += z * w[..., None]
            p += w
    return np.clip(s / p[..., None], 0, 1)
