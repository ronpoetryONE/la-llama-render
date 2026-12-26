import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nucleo import *
import numpy as np, bmesh, time
VOX = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0018
SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'telas')
s = nueva(2)
obs = []
t0 = time.time()
DED = [(0.03, 0.15, 0.08, 0.0086, 0.085), (0.01, 0.156, 0.089, 0.0089, 0.02), (-0.0105, 0.151, 0.082, 0.0085, -0.045), (-0.029, 0.14, 0.064, 0.0074, -0.12)]

def casco(pts):
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=[g for g in r['geom_interior'] if isinstance(g, bmesh.types.BMVert)], context='VERTS')
    me = bpy.data.meshes.new('c')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('c', me)
    s.collection.objects.link(o)
    obs.append(o)

def esf(c, r, ez=1):
    return [(c[0] + r * math.cos(a) * math.cos(b), c[1] + r * math.sin(a) * math.cos(b), c[2] + r * ez * math.sin(b)) for a in [k * math.tau / 22 for k in range(22)] for b in [(j - 6) * math.pi / 12 for j in range(13)]]

def eli(y, w, h, z=0, x=0):
    return [(x + w * math.cos(a), y, z + h * math.sin(a)) for a in [k * math.tau / 44 for k in range(44)]]
for x, y, L, r, ab in DED:
    ts = (-0.3, -0.02, 0.18, 0.32, 0.45, 0.6, 0.74, 0.88, 0.99)
    ks = (1.1, 1.1, 1.04, 0.97, 1.06, 0.94, 0.97, 0.88, 0.66)
    p = [Vector((x + ab * t * L, y + t * L, 0)) for t in ts]
    for i in range(len(ts) - 1):
        casco(esf(p[i], r * ks[i], 0.96) + esf(p[i + 1], r * ks[i + 1], 0.96))
casco(esf((0.0265, 0.142, 0.002), 0.0112) + esf((0.0095, 0.147, 0.004), 0.0115) + esf((-0.0105, 0.143, 0.003), 0.011) + esf((-0.027, 0.132, 0.001), 0.01) + esf((0.021, 0.08, 0), 0.014) + esf((-0.021, 0.078, 0), 0.013) + esf((0, 0.11, 0.003), 0.016))
casco(esf((0.025, 0.104, -0.007), 0.0125) + esf((0.019, 0.076, -0.005), 0.014) + esf((0.01, 0.092, -0.005), 0.012))
casco(esf((-0.021, 0.108, -0.006), 0.011) + esf((-0.019, 0.076, -0.005), 0.0125))
casco(esf((0.019, 0.076, -0.003), 0.0145) + esf((0.04, 0.106, -0.005), 0.012))
casco(esf((0.04, 0.106, -0.005), 0.012) + esf((0.049, 0.121, -0.005), 0.0104))
casco(esf((0.049, 0.121, -0.005), 0.0104) + esf((0.0565, 0.135, -0.005), 0.0103))
casco(esf((0.0565, 0.135, -0.005), 0.0103) + esf((0.062, 0.147, -0.005), 0.0096))
casco(esf((0.062, 0.147, -0.005), 0.0096) + esf((0.0655, 0.157, -0.005), 0.007))
casco(eli(0.092, 0.03, 0.0145) + eli(0.062, 0.0252, 0.015))
casco(eli(0.063, 0.0252, 0.015) + eli(0.044, 0.0262, 0.017))
casco(eli(0.045, 0.0262, 0.017) + eli(0.022, 0.031, 0.0215))
casco(eli(0.023, 0.031, 0.0215) + eli(0.004, 0.035, 0.026))
casco(eli(0.005, 0.035, 0.026) + eli(-0.018, 0.042, 0.033))
casco(eli(-0.017, 0.042, 0.033) + eli(-0.044, 0.052, 0.043))
vl = bpy.context.view_layer
vl.update()
for o in obs:
    o.select_set(True)
vl.objects.active = obs[0]
bpy.ops.object.join()
o = bpy.context.object
m = o.modifiers.new('R', 'REMESH')
m.mode = 'VOXEL'
m.voxel_size = VOX
m = o.modifiers.new('S', 'SMOOTH')
m.factor = 0.5
m.iterations = max(3, int(7 * (0.00135 / VOX) ** 1.6))
me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
bm = bmesh.new()
bm.from_mesh(me)
Y0 = -0.034
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, Y0, 0), plane_no=(0.1, -1, 0.0), clear_outer=True)
bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.is_boundary or any((e.other_vert(v).is_boundary for e in v.link_edges))], dist=VOX * 0.35)
bm.to_mesh(me)
bm.free()
S = np.empty(len(me.vertices) * 3, 'f4')
me.vertices.foreach_get('co', S)
S = S.reshape(-1, 3)
C = [tuple(p.vertices) for p in me.polygons]
k = max(map(len, C))
C = np.array([c + (-1,) * (k - len(c)) for c in C], 'i4')
os.makedirs(SAL, exist_ok=True)
np.savez_compressed(f'{SAL}/guante.npz', S=S, C=C, D=np.array(DED))
print(len(S), 'verts', round(time.time() - t0, 1), 's')
