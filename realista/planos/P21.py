from bloque_c import *
from nucleo import *
AJUSTES = dict(muestras=16)
SONIDOS = []
R0 = 0.075
ALTO = 0.17
HUE = [(-0.215, 0.095, 0.42, 0.0265, 0.0205, 0.001, 0), (0.075, 0.1045, 0.3, 0.0275, 0.021, 0.0011, 1), (0.365, 0.101, 0.16, 0.025, 0.0195, 0.0009, 2), (-1.02, 0.08, 0.7, 0.026, 0.02, 0.0024, 1), (1.05, 0.07, -0.2, 0.026, 0.02, 0.002, 0)]

def radio(z):
    u = z / ALTO
    return R0 * (0.6 + 0.42 * math.sin(math.pi * (0.1 + 0.8 * u)) ** 1.1 - 0.1 * max(0, u - 0.72) ** 1.0 * 2.2)

def construir(s, n):
    nz, nf = (420, 1500)
    z = np.linspace(0, ALTO, nz + 1)
    f = np.linspace(-math.pi, math.pi, nf, endpoint=False)
    r = np.array([radio(q) for q in z])
    g = np.random.default_rng(3)
    F, Z = np.meshgrid(f, z)
    Rr = np.repeat(r[:, None], nf, 1)
    hel = Z + 0.0066 * F / (2 * math.pi)
    an = np.interp(hel, np.linspace(-0.02, ALTO + 0.02, 60), np.convolve(g.normal(size=66), np.ones(7) / 7, 'valid')[:60])
    Rr += 0.0005 * np.sin(2 * math.pi * hel / 0.0066 + an * 3) * (0.55 + 0.45 * np.sin(hel * 160 + F * 1.3)) + 0.0008 * np.sin(F * 2 + 1) * np.sin(Z * 30)
    for a, h, inc, la, an_, ho, _ in HUE:
        du = ((F - a + math.pi) % (2 * math.pi) - math.pi) * radio(h)
        dv = Z - h
        x = du * math.cos(inc) + dv * math.sin(inc)
        y = -du * math.sin(inc) + dv * math.cos(inc)
        q = np.sqrt((x / (an_ * 0.56)) ** 2 + ((y + 0.1 * la) / (la * 0.6)) ** 2)
        w = np.clip(1 - q, 0, 1)
        Rr -= ho * np.sin(w * math.pi / 2) ** 1.5
        Rr += ho * 0.42 * np.exp(-((q - 1.1) / 0.17) ** 2) * (1 + 0.5 * np.sin(np.arctan2(y, x) * 2 + a * 5))
    V = np.stack([Rr * np.cos(F), Rr * np.sin(F), Z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nz), np.arange(nf), indexing='ij')
    k = (j + 1) % nf
    C = np.stack([i * nf + j, i * nf + k, (i + 1) * nf + k, (i + 1) * nf + j], -1).reshape(-1, 4)
    M, a = material('Barro')
    me = bpy.data.meshes.new('Vasija')
    me.from_pydata(V.tolist(), [], C.tolist())
    me.materials.append(M)
    me.shade_smooth()
    va = bpy.data.objects.new('Vasija', me)
    s.collection.objects.link(va)
    p = a.obj('Object')
    x, y, zz = a.xyz(p)
    fi = a.m('ARCTAN2', y, x)
    D = os.path.join(os.path.dirname(REC), 'lib', 'bloque_c_img')
    cre = None
    zona = None
    for A, h, inc, la, an_, ho, im in HUE:
        I = bpy.data.images.load(f'{D}/huella_{im}.png', check_existing=True)
        I.colorspace_settings.name = 'Non-Color'
        du = (fi - A) * radio(h)
        dv = zz - h
        u = (du * math.cos(inc) + dv * math.sin(inc)) / la + 0.5
        v = (dv * math.cos(inc) - du * math.sin(inc)) / la + 0.5
        t = a.img(I, a.vec(u, v, 0), 'EXTEND') - 0.5
        d = a.vm('LENGTH', a.vec((u - 0.5) * 1.28, (v - 0.5) * 1.04, 0), sal=1)
        zo = a.rango(d, 0.4, 0.56, 1, 0)
        cre = t * zo if cre is None else cre + t * zo
        zona = zo if zona is None else zona + zo
    fino = a.ruido(p, 900, 6, 0.7)
    med = a.ruido(p, 120, 5, 0.6)
    estr = a.ruido(a.vec(fi * 3, zz * 900, 0), 1, 4, 0.65)
    gra = a.voro(p, 520, 'F1')
    grano = a.rango(gra, 0.0, 0.22, 1, 0) * a.rango(a.ruido(p, 200, 2), 0.52, 0.62)
    lib = 1 - zona * 0.92
    hum = a.rango(a.ruido(a.vec(fi * 2.2, zz * 42, 0), 1, 5, 0.62), 0.38, 0.64)
    bar = a.rango(a.ruido(a.vec(fi * 1.6, zz * 130, 3), 1, 5, 0.7), 0.52, 0.66) * lib
    a.pon(Base_Color=a.mix(cre * 0.34 + 0.5, a.mix(hum, (0.25, 0.155, 0.1), (0.145, 0.086, 0.055)), a.mix(bar, (0.29, 0.18, 0.115), (0.4, 0.27, 0.18))), Roughness=a.rango(hum, 0, 1, 0.56, 0.3) + fino * 0.1 - bar * 0.05, Coat_Weight=a.rango(hum, 0.2, 1, 0.02, 0.3), Coat_Roughness=0.16, Specular_IOR_Level=0.5)
    n0 = a.bump(estr * lib * 0.55 + med * 0.5 + bar * 0.45, 0.00055, 0.75)
    n1 = a.bump(cre, 0.00105, 1.0, n0)
    a.pon(Normal=a.bump(fino * 0.6 + grano * 0.9 * lib, 0.00012, 0.7, n1))
    pl = mat('Plato', (0.07, 0.05, 0.04), 0.35, 0.0)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.17, depth=0.02, vertices=128, location=(0, 0, -0.01))
    poner(bpy.context.object, pl)
    caja((4, 0.05, 2), (0, 1.6, 0.6), mat('Pared', (0.06, 0.045, 0.035), 0.95), 0)
    modelo('wooden_bucket_01', '1k', (-0.42, 0.75, -0.12), (0, 0, 0.4))
    modelo('ceramic_vase_01', '1k', (0.34, 0.62, -0.05), (0, 0, 0))
    gi = math.radians(-90)
    for c in range(1, n + 1):
        va.rotation_euler = (0, 0, gi + 0.02 - 0.0052 * (c - n * 0.5))
        va.keyframe_insert('rotation_euler', frame=c)
    luz('AREA', (-0.25, -0.3, 0.255), 1.7, (0.008, -0.07, 0.1), 0.026, (1.0, 0.77, 0.52))
    luz('AREA', (0.4, 0.12, 0.22), 1.0, (0, 0, 0.1), 0.35, (0.45, 0.62, 1.0))
    luz('AREA', (-0.5, 1.2, 0.9), 6, (0, 1.5, 0.3), 0.4, (1, 0.62, 0.34))
    cielo('lythwood_room', 0.03, visible=False)
    polvo(250, (0, -0.05, 0.12), (0.4, 0.3, 0.2), 0.00014, (0.004, 0.003, 0.004), (1, 0.9, 0.75))
    f0 = (0.004, -radio(0.1) + 0.0025, 0.1)
    c = camara((0.055, -0.325, 0.135), f0, 90, foco=f0, f=7.1)
    recorrido(c, [(1, (0.045, -0.335, 0.13), (0.006, -0.07, 0.099)), (n, (0.02, -0.305, 0.122), (0.002, -0.07, 0.1))], 0.0008)
