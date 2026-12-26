"""Fabrica UNA vez la forma del guante (mano esbelta, puno corto) en reposo y la guarda en lib/telas/guante.npz.  python3 lib/guante_molde.py [voxel]"""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from nucleo import *
import numpy as np, bmesh, time
VOX=float(sys.argv[1]) if len(sys.argv)>1 else .0018; SAL=os.path.join(os.path.dirname(os.path.abspath(__file__)),'telas'); s=nueva(2); obs=[]; t0=time.time()
# x, y del nudillo, largo, radio, apertura
DED=[(.0300,.150,.080,.0086,.085),(.0100,.156,.089,.0089,.020),(-.0105,.151,.082,.0085,-.045),(-.0290,.140,.064,.0074,-.120)]
def casco(pts):
    bm=bmesh.new()
    for p in pts: bm.verts.new(p)
    r=bmesh.ops.convex_hull(bm,input=bm.verts[:]); bmesh.ops.delete(bm,geom=[g for g in r['geom_interior'] if isinstance(g,bmesh.types.BMVert)],context='VERTS'); me=bpy.data.meshes.new('c'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('c',me); s.collection.objects.link(o); obs.append(o)
def esf(c,r,ez=1): return [(c[0]+r*math.cos(a)*math.cos(b),c[1]+r*math.sin(a)*math.cos(b),c[2]+r*ez*math.sin(b)) for a in[k*math.tau/22 for k in range(22)] for b in[(j-6)*math.pi/12 for j in range(13)]]
def eli(y,w,h,z=0,x=0): return [(x+w*math.cos(a),y,z+h*math.sin(a)) for a in[k*math.tau/44 for k in range(44)]]
for x,y,L,r,ab in DED:
    ts=(-.30,-.02,.18,.32,.45,.60,.74,.88,.99); ks=(1.10,1.10,1.04,.97,1.06,.94,.97,.88,.66); p=[Vector((x+ab*t*L,y+t*L,0)) for t in ts]
    for i in range(len(ts)-1): casco(esf(p[i],r*ks[i],.96)+esf(p[i+1],r*ks[i+1],.96))
casco(esf((.0265,.142,.002),.0112)+esf((.0095,.147,.004),.0115)+esf((-.0105,.143,.003),.0110)+esf((-.0270,.132,.001),.0100)+esf((.021,.080,0),.0140)+esf((-.021,.078,0),.0130)+esf((0,.110,.003),.016))
casco(esf((.025,.104,-.007),.0125)+esf((.019,.076,-.005),.0140)+esf((.010,.092,-.005),.012)); casco(esf((-.021,.108,-.006),.0110)+esf((-.019,.076,-.005),.0125))
casco(esf((.019,.076,-.003),.0145)+esf((.040,.106,-.005),.0120)); casco(esf((.040,.106,-.005),.0120)+esf((.049,.121,-.005),.0104)); casco(esf((.049,.121,-.005),.0104)+esf((.0565,.135,-.005),.0103)); casco(esf((.0565,.135,-.005),.0103)+esf((.062,.147,-.005),.0096)); casco(esf((.062,.147,-.005),.0096)+esf((.0655,.157,-.005),.0070))
casco(eli(.092,.0300,.0145)+eli(.062,.0252,.0150)); casco(eli(.063,.0252,.0150)+eli(.044,.0262,.0170)); casco(eli(.045,.0262,.0170)+eli(.022,.0310,.0215)); casco(eli(.023,.0310,.0215)+eli(.004,.0350,.0260)); casco(eli(.005,.0350,.0260)+eli(-.018,.0420,.0330)); casco(eli(-.017,.0420,.0330)+eli(-.044,.0520,.0430))
vl=bpy.context.view_layer; vl.update()
for o in obs: o.select_set(True)
vl.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object; m=o.modifiers.new('R','REMESH'); m.mode='VOXEL'; m.voxel_size=VOX; m=o.modifiers.new('S','SMOOTH'); m.factor=.5; m.iterations=max(3,int(7*(.00135/VOX)**1.6))
me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm=bmesh.new(); bm.from_mesh(me); Y0=-.034   # el puno termina corto, poco mas abajo de la muneca, y un poco al sesgo
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,Y0,0),plane_no=(.10,-1,.0),clear_outer=True); bmesh.ops.remove_doubles(bm,verts=[v for v in bm.verts if v.is_boundary or any(e.other_vert(v).is_boundary for e in v.link_edges)],dist=VOX*.35); bm.to_mesh(me); bm.free()
S=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',S); S=S.reshape(-1,3); C=[tuple(p.vertices) for p in me.polygons]; k=max(map(len,C)); C=np.array([c+(-1,)*(k-len(c)) for c in C],'i4'); os.makedirs(SAL,exist_ok=True); np.savez_compressed(f'{SAL}/guante.npz',S=S,C=C,D=np.array(DED)); print(len(S),'verts',round(time.time()-t0,1),'s')
