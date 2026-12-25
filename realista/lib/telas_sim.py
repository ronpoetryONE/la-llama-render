"""Simula UNA vez las telas del bloque I (mantel, cama, almohadas, chaquetas) y guarda las mallas ya caidas en lib/telas/*.npz.
Los planos solo cargan el resultado con habitacion.tela(). Uso: python3 lib/telas_sim.py mantel edredon ..."""
import sys, os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from nucleo import *
import numpy as np, time
from mathutils.geometry import delaunay_2d_cdt
SAL=os.path.join(os.path.dirname(os.path.abspath(__file__)),'telas')
def choca(o,grosor=.004,friccion=30):
    for x in ([o] if o.type=='MESH' else mallas(o)):
        x.modifiers.new('C','COLLISION'); x.collision.thickness_outer=grosor; x.collision.cloth_friction=friccion; x.collision.damping=.9; x.collision.use_culling=False   # con el descarte por normales la tela atraviesa el respaldo
    return o
def tela(o,masa=.3,tension=15,flexion=.5,calidad=8,propia=True,presion=0,aire=1,dist=.004,encoge=0,amort=5):
    m=o.modifiers.new('Tela','CLOTH'); t=m.settings; t.quality=calidad; t.mass=masa; t.tension_stiffness=t.compression_stiffness=t.shear_stiffness=tension; t.bending_stiffness=flexion; t.air_damping=aire
    t.tension_damping=t.compression_damping=t.shear_damping=amort; t.bending_damping=.5
    t.shrink_min=t.shrink_max=encoge
    if presion: t.use_pressure=True; t.uniform_pressure_force=presion
    c=m.collision_settings; c.distance_min=dist; c.collision_quality=3; c.use_self_collision=propia; c.self_distance_min=dist*.8; c.self_friction=8; return m
def correr(o,cuadros):
    s=bpy.context.scene; s.frame_end=cuadros
    for x in s.objects:
        for m in x.modifiers:
            if m.type=='CLOTH': m.point_cache.frame_end=cuadros
    t=time.time()
    for f in range(1,cuadros+1):
        s.frame_set(f)
        if os.environ.get('DEPURA') and f in(1,2,4,8,15,30,60,90):
            e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); w=np.array([tuple(x.co) for x in e.data.vertices]); q=w[np.abs(w[:,0])<.12]; d=q[:,1]-(.285+(q[:,2]-.955)*.155)
            for z in(.5,.6,.7,.8,.9): k=abs(q[:,2]-z)<.04; print('##',f,z,k.sum(),'fuera',(d[k]>.02).sum(),'dentro',(abs(d[k])<.018).sum(),'delante',(d[k]<-.02).sum(),flush=True)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3).copy(); e.to_mesh_clear(); print(o.name,len(v),'verts',round(time.time()-t,1),'s',v.min(0),v.max(0),flush=True); return v
def guardar(n,v,o,uv,extra={}):
    c=[tuple(p.vertices) for p in o.data.polygons]; k=max(map(len,c)); c=np.array([x+(-1,)*(k-len(x)) for x in c],np.int32)
    np.savez_compressed(f'{SAL}/{n}.npz',v=v.astype(np.float32),c=c,uv=np.asarray(uv,np.float32),**extra)
def fija(o,v):   # vuelve estatica una tela ya caida, para que otra choque con ella
    o.modifiers.clear(); o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
def rejilla(nx,ny,lx,ly,z,cx=0,cy=0,rnd=.0,semilla=1):
    r=random.Random(semilla); V=[(cx+(i/nx-.5)*lx,cy+(j/ny-.5)*ly,z+(r.random()-.5)*rnd) for j in range(ny+1) for i in range(nx+1)]; C=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    return malla('Tela',V,C,None,True),[(v[0]-cx,v[1]-cy) for v in V]
def triangula(bordes,h,semilla=1):
    """bordes: lista de puntos (poligono). Devuelve puntos y triangulos isotropos; los primeros len(bordes) puntos son el borde."""
    from mathutils.geometry import intersect_point_tri_2d
    r=random.Random(semilla); B=np.array(bordes); x0,y0=B.min(0); x1,y1=B.max(0); P=[]
    X2=np.roll(B,-1,0); j=0; y=y0
    while y<y1:
        x=x0+(h/2 if j%2 else 0)
        while x<x1:
            p=np.array((x+(r.random()-.5)*h*.5,y+(r.random()-.5)*h*.5)); a=B; b=X2; cr=((a[:,1]>p[1])!=(b[:,1]>p[1])); 
            with np.errstate(all='ignore'): xi=(b[:,0]-a[:,0])*(p[1]-a[:,1])/(b[:,1]-a[:,1])+a[:,0]
            if (cr&(p[0]<xi)).sum()%2:
                d=b-a; t=np.clip(((p-a)*d).sum(1)/(d*d).sum(1),0,1); q=a+d*t[:,None]
                if np.hypot(*(q-p).T).min()>h*.6: P.append(tuple(p))
            x+=h
        y+=h*.866; j+=1
    n=len(bordes); co=[Vector(p) for p in list(map(tuple,bordes))+P]; v,e,f,ov,_,_=delaunay_2d_cdt(co,[(i,(i+1)%n) for i in range(n)],[],1,1e-7)
    # reordena para que coincida con la entrada
    vuelta={}
    for i,o_ in enumerate(ov):
        if o_: vuelta[i]=o_[0]
    return [tuple(p) for p in co],[tuple(vuelta[i] for i in t) for t in f if all(i in vuelta for i in t)]
def muestrea(pts,h):
    """remuestrea una polilinea a paso h"""
    P=[Vector(p) for p in pts]; out=[tuple(P[0])]
    for a,b in zip(P,P[1:]):
        k=max(1,round((b-a).length/h)); out+=[tuple(a.lerp(b,i/k)) for i in range(1,k+1)]
    return out
def curva(p0,p1,p2,n=10): return [tuple(Vector(p0)*(1-t)**2+Vector(p1)*2*t*(1-t)+Vector(p2)*t*t) for t in [i/n for i in range(n+1)]]

# ---------- piezas ----------
def mantel(n='mantel',radio_mesa=.60,alto=.755,radio=1.02):
    nueva(1); bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=radio_mesa,depth=.05,location=(0,0,alto-.025)); m=bpy.context.object; b=m.modifiers.new('b','BEVEL'); b.width=.01; b.segments=3; b.limit_method='ANGLE'; choca(m,.003,40)
    choca(plano(4),.003); bd=[(radio*math.cos(a),radio*math.sin(a)) for a in [2*math.pi*i/430 for i in range(430)]]; P,T=triangula(bd,.0165)
    r=random.Random(3); o=malla('Mantel',[(x+.02,y-.015,alto+.012+r.random()*.002) for x,y in P],T,None,True); tela(o,.35,18,.8,8,True,0,1.2,.004,-.006); v=correr(o,130); guardar(n,v,o,P)
def _colchon(): return caja((1.42,2.02,.30),(0,0,.40),None,.07)
def cama():
    """colchon centrado en el origen, cabecera en +Y; arriba del colchon z=.55"""
    nueva(1); c=_colchon(); c.modifiers['Bisel'].segments=6; choca(c,.003,25); choca(plano(5),.003)
    ed,uv=rejilla(150,128,2.06,1.72,.585,0,-.20,.004); 
    for v in ed.data.vertices: v.co.z+=.012*noise.noise(Vector((v.co.x*3,v.co.y*3,1)))+.010*noise.noise(Vector((v.co.x*9,v.co.y*7,4)))
    tela(ed,.6,14,4,8,True,0,1.5,.006,-.022); v=correr(ed,100); guardar('edredon',v,ed,uv); fija(ed,v); choca(ed,.010,30)
    # doblez de la sabana sobre el edredon, cerca de las almohadas
    do,uv=rejilla(150,30,2.04,.40,.66,0,.50,.004,5)
    for x in do.data.vertices: x.co.z+=.012*noise.noise(Vector((x.co.x*5,x.co.y*4,7)))
    tela(do,.3,14,.6,8,True,0,1,.005,-.018); v=correr(do,90); guardar('doblez',v,do,uv); fija(do,v); choca(do,.004,30)
    # manta de lana a los pies
    ma,uv=rejilla(160,46,2.00,.58,.67,.03,-.66,.004,9)
    for x in ma.data.vertices: x.co.y+=.06*x.co.x+.01*math.sin(x.co.x*5); x.co.z+=.02*noise.noise(Vector((x.co.x*4,x.co.y*6,2)))
    tela(ma,.6,16,2.5,8,True,0,1,.006,-.02); v=correr(ma,90); guardar('manta',v,ma,uv); fija(ma,v)
def almohadas():
    nueva(1); c=_colchon(); choca(c,.003,25); choca(caja((1.6,.06,1.0),(0,1.05,.7),None,.01),.003,20); L=[]
    for k,(cx,inc,s) in enumerate(((-.36,.42,1),(.37,.50,2))):
        lx,ly=.66,.46; h=.0145; bd=[]
        for i in range(140):   # rectangulo con esquinas suaves
            a=2*math.pi*i/140; ca,sa=math.cos(a),math.sin(a); r=(abs(ca)**7+abs(sa)**7)**(-1/7); bd.append((r*ca*lx/2,r*sa*ly/2))
        P,T=triangula(bd,h,s); nb=len(bd); idx=[i if i<nb else len(P)+i-nb for i in range(len(P))]; V=[]
        rot=Matrix.Rotation(inc,3,'X')@Matrix.Rotation(.05*(1 if k else -1),3,'Z')
        def pon(x,y,z): q=rot@Vector((x,y,z)); return (q.x+cx,q.y+.80,q.z+.70)
        for i,(x,y) in enumerate(P): V.append(pon(x,y,.0 if i<nb else .012))
        for i,(x,y) in enumerate(P[nb:]): V.append(pon(x,y,-.012))
        o=malla('Almohada',V,T+[tuple(idx[i] for i in t[::-1]) for t in T],None,True); tela(o,.35,22,1.2,8,False,5.5,1,.004,-.03); L.append((o,P+P[nb:]))
    s=bpy.context.scene; correr(L[0][0],90)
    for k,(o,uv) in enumerate(L):
        e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); v=np.array([tuple(x.co) for x in e.data.vertices]); print(v.min(0),v.max(0)); guardar(f'almohada{k+1}',v,o,uv)
def silla_modelo(): 
    p=modelo('painted_wooden_chair_01','1k'); bpy.context.view_layer.update(); return p
def patron_chaqueta(largo=.60,h=.0125):
    """contornos planos (metros): espalda entera y dos delanteros. u hacia la derecha, v hacia arriba, dobladillo en v=0."""
    H=largo; hom=(.232,H-.035); cue=(.082,H+.005); d=Vector((math.cos(math.radians(-62)),math.sin(math.radians(-62)))); pe=Vector((d.y,-d.x)); ML=.60; W=.118
    ax=(.283,H-.235); ce=(hom[0]+d.x*ML,hom[1]+d.y*ML); ci=(ce[0]+pe.x*W,ce[1]+pe.y*W)
    dob=(.268,0); lado=muestrea([dob,(.272,H*.3),ax],h); man1=muestrea([ax,(ax[0]+(ci[0]-ax[0])*.12,ax[1]+(ci[1]-ax[1])*.06),ci],h); puno=muestrea([ci,ce],h); man2=muestrea([ce,(hom[0]+d.x*.12+.006,hom[1]+d.y*.12+.006),(hom[0]+.02,hom[1]-.018),hom],h); hb=muestrea([hom,cue],h)
    der=lado+man1[1:]+puno[1:]+man2[1:]+hb[1:]   # del dobladillo derecho al cuello
    ns=len(der); costura=[True]*len(der); i0=len(lado)+len(man1)-2; i1=i0+len(puno)-1
    for i in range(i0+1,i1): costura[i]=False
    cu_b=muestrea(curva(cue,(.05,H-.018),(0,H-.020)),h)[1:-1]; 
    izq=[(-x,y) for x,y in der[::-1]]
    baj=muestrea([(-dob[0],0),(dob[0],0)],h)[1:-1]
    esp=der+cu_b+[(0,H-.020)]+[(-x,y) for x,y in cu_b[::-1]]+izq+baj
    m_e=costura+[False]*(2*len(cu_b)+1)+costura[::-1]+[False]*len(baj)
    ab=.006; cu_f=muestrea(curva(cue,(.075,H-.085),(ab,H-.098)),h)[1:]; ce_f=muestrea([(ab,H-.098),(ab,0)],h)[1:]; bj=muestrea([(ab,0),dob],h)[1:-1]
    fd=der+cu_f+ce_f+bj; m_f=costura+[False]*(len(cu_f)+len(ce_f)+len(bj))
    return esp,m_e,fd,m_f,dict(ns=ns,cb=len(cu_b),cf=len(cu_f),cen=len(ce_f))
def chaqueta(n,flexion=1.5,tension=22,masa=.12,largo=.60,semilla=1,giro=0,cuadros=150,h=.0125,dx=0):
    nueva(1); a=math.atan(.155)
    r=caja((.372,.040,.50),(0,.285-.2475*.155,.957-.2475),None,.016); r.rotation_euler=(-a,0,0); choca(r,.009,40); choca(caja((.434,.470,.022),(0,-.004,.440),None,.008),.004,30)
    for sx in(-1,1): choca(caja((.034,.034,.43),(sx*.182,.205,.215),None,.004),.004,30)
    choca(plano(4),.004)
    esp,me,fd,mf,inf=patron_chaqueta(largo,h); H=largo
    Pe,Te=triangula(esp,h,semilla); Pf,Tf=triangula(fd,h,semilla+7); clave={}; V=[];UV=[];cap=[]
    B=[np.array(esp),np.array([(x,y) for x,y in fd])]
    def dbor(p,b): 
        a=b; c=np.roll(b,-1,0); d=c-a; t=np.clip(((p-a)*d).sum(1)/((d*d).sum(1)+1e-12),0,1); return float(np.hypot(*((a+d*t[:,None]-p).T)).min())
    # el respaldo se inclina: y del respaldo segun z
    def yres(z): return .285+(z-.955)*.155
    z0=.985-(H-.022)
    B0=np.array([p for p,m in zip(esp,me) if m]); 
    def pon(x,y,lado,db):
        z=z0+y; g=.052*min(1,(db/.085))**.5; 
        if abs(x)>.285 or (abs(x)>.24 and y<H-.05 and y>H-.24): g=.040*min(1,(db/.06))**.5
        return (x+dx,yres(z)+lado*g,z)
    def agrega(P,T,m,lado,esq):
        idx=[]
        for i,(x,y) in enumerate(P):
            cos=i<len(m) and m[i]; k=(round(x,5),round(y,5))
            if cos and k in clave: idx.append(clave[k]); continue
            j=len(V); V.append(pon(x,y,lado,0 if cos else float(np.hypot(*(B0-np.array((x,y))).T).min()))); UV.append((x,y)); cap.append(0 if lado>0 else 1)
            if cos: clave[k]=j
            idx.append(j)
        return idx,[tuple(idx[i] for i in t) for t in T]
    ie,ce=agrega(Pe,Te,me,1,1); id_,cd=agrega(Pf,Tf,mf,-1,1); Pi=[(-x,y) for x,y in Pf]; ii,ci=agrega(Pi,Tf,mf,-1,-1)
    ns,cb=inf['ns'],inf['cb']
    cuello=ii[ns-1:ns-1+inf['cf']+1][::-1]+[ie[k] for k in range(ns+2*cb+1,ns-1,-1)][1:-0 or None]
    cuello=ii[ns-1:ns+inf['cf']][::-1]+[ie[k] for k in range(ns+2*cb,ns-1,-1)]+id_[ns-1:ns+inf['cf']]
    C=[t[::-1] for t in ce]+cd+[t[::-1] for t in ci]
    o=malla('Chaqueta',V,C,None,True)
    for v in o.data.vertices: v.co+=noise.noise_vector(v.co*14+Vector((semilla,)*3))*.004
    if giro: 
        c0=Vector((0,.26,0)); R=Matrix.Rotation(giro,3,'Z')
        for v in o.data.vertices: v.co=c0+R@(v.co-c0)
    vg=o.vertex_groups.new(name='Fijo'); vg.add([i for i,(x,y) in enumerate(UV) if .115<abs(x)<.20 and y>H-.05 and V[i][1]==yres(V[i][2])],1,'REPLACE'); print('fijos',sum(1 for x in o.data.vertices if x.groups))
    m=tela(o,masa,tension,flexion,8,True,0,2,.005,0,8); m.settings.vertex_group_mass='Fijo'
    v=correr(o,cuadros); 
    guardar(n,v,o,UV,dict(capa=np.array(cap,np.int8),cuello=np.array(cuello,np.int32),largo=np.float32(H)))
def servilleta():
    nueva(1); choca(plano(2),.002,20); choca(caja((.13,.05,.012),(0,0,.006),None,.004),.002,20); o,uv=rejilla(70,46,.40,.27,.03,0,0,.004,4)
    for x in o.data.vertices: a=x.co.x; x.co.z+=.018*math.sin(a*42)*(1-abs(x.co.y)*2)+.02*noise.noise(x.co*7); x.co.x*=.62
    tela(o,.2,12,.25,8,True,0,1,.003); v=correr(o,70); guardar('servilleta',v,o,uv)
if __name__=='__main__':
    for a in sys.argv[1:]:
        if a=='cuero': chaqueta('chaqueta_cuero',2.0,24,.12,.585,2,0,100,h=.0115)
        elif a=='mezclilla': chaqueta('chaqueta_mezclilla',.7,20,.12,.545,4,0,100,h=.0115)
        elif a=='prueba': chaqueta('zz_prueba',2.0,24,.12,.575,2,0,40,h=.024)
        else: globals()[a]()
