import numpy as np
def simple(P, e):
    if len(P) < 3: return P
    a, b = P[0], P[-1]; v = b - a; L = np.hypot(*v); d = np.abs(v[0] * (P[:, 1] - a[1]) - v[1] * (P[:, 0] - a[0])) / L if L > 1e-9 else np.hypot(*(P - a).T); i = int(d.argmax())
    return np.vstack([simple(P[:i + 1], e)[:-1], simple(P[i:], e)]) if d[i] > e else np.array([a, b])
