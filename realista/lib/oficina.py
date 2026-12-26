"""La oficina de Londres, 1930 (planos P28, P29 y P33): misma habitacion, tres horas distintas.
Ejes: la ventana esta en el muro y=3.2 (interior hacia -y). El escritorio en y=1.5, el sillon entre los dos. Piso z=0."""
import numpy as np
from nucleo import *
from nucleo import _img
DAT=os.path.join(RAIZ,'lib','datos'); YV=3.2; ESC=(0.10,1.5,0); TAPA=.775      # muro de la ventana, centro del escritorio, altura de la tapa
def cargar(nombre,m,loc=(0,0,0),rot=(0,0,0),grosor=.003,sub=1,esc=1,suave_=0):
    """Tela ya simulada (lib/datos/*.npz, hecha con herramientas/telas.py)."""
    d=np.load(f'{DAT}/{nombre}.npz'); o=malla(nombre,d['v'].tolist(),[tuple(c) for c in d['c'].tolist()],m,True); u=o.data.uv_layers.new(name='UV'); li=np.empty(len(o.data.loops),'i'); o.data.loops.foreach_get('vertex_index',li); u.data.foreach_set('uv',d['uv'][li].ravel())
    if suave_: q=o.modifiers.new('Alisa','SMOOTH'); q.factor=.5; q.iterations=suave_
    if grosor: q=o.modifiers.new('G','SOLIDIFY'); q.thickness=grosor; q.offset=0
    if sub: q=o.modifiers.new('S','SUBSURF'); q.levels=q.render_levels=sub
    o.location=loc; o.rotation_euler=rot; o.scale=(esc,)*3; return o
def torno(perfil,m,seg=64,loc=(0,0,0),nombre='Torno'):
    """Solido de revolucion. perfil=[(radio,z)]."""
    V=[];C=[];n=len(perfil)
    for r,z in perfil: V+=[(max(r,1e-5)*math.cos(2*math.pi*k/seg),max(r,1e-5)*math.sin(2*math.pi*k/seg),z) for k in range(seg)]
    for i in range(n-1): C+=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for k in range(seg)]
    o=malla(nombre,V,C,m,True); o.location=loc; e=o.modifiers.new('N','EDGE_SPLIT'); e.split_angle=.7; return o
def tubo(pts,r,m,nombre='Tubo',cerrado=False,suav=True):
    cv=bpy.data.curves.new(nombre,'CURVE'); cv.dimensions='3D'; cv.bevel_depth=r; cv.bevel_resolution=4; cv.use_fill_caps=True; cv.materials.append(m)
    sp=cv.splines.new('NURBS' if suav else 'POLY'); sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    sp.use_cyclic_u=cerrado
    if suav: sp.order_u=3; sp.use_endpoint_u=True
    o=bpy.data.objects.new(nombre,cv); bpy.context.scene.collection.objects.link(o); return o
def grupo(nombre,objs,loc=(0,0,0),rot=(0,0,0)):
    P=bpy.data.objects.new(nombre,None); bpy.context.scene.collection.objects.link(P)
    for o in objs:
        if o.parent is None: o.parent=P
    P.location=loc; P.rotation_euler=rot; return P
def nodo(N,tipo,**kw):
    n=N.nodes.new(tipo)
    for k,v in kw.items():
        if k in('operation','blend_type','data_type','noise_dimensions','attribute_name','interpolation_type'): setattr(n,k,v)
    return n

# ---------- materiales ----------
class Mats: pass
def materiales():
    q=Mats(); q.nogal=pbr('wood_table_001','2k',1.1,.7,tinte=(.62,.55,.50)); q.roble=pbr('wood_table_worn','2k',1.0,.8,tinte=(.55,.46,.40)); q.laton=mat('Laton',(.60,.40,.16),.30,1); q.negro=mat('Baquelita',(.010,.009,.009),.18,0,capa=.6)
    q.oro=mat('Oro',(.85,.58,.24),.32,1); q.papel=mat('Papel',(.80,.74,.62),.75,sss=.0); q.hierro=mat('Hierro',(.03,.028,.026),.5,.9)
    q.blanco=mat('PinturaVentana',(.62,.60,.54),.42); N=q.blanco.node_tree; t=nodo(N,'ShaderNodeTexNoise'); t.inputs['Scale'].default_value=55; t.inputs['Detail'].default_value=5; b=nodo(N,'ShaderNodeBump'); b.inputs['Strength'].default_value=.25; b.inputs['Distance'].default_value=.002; N.links.new(t.outputs[0],b.inputs['Height']); N.links.new(b.outputs[0],N.nodes['Principled BSDF'].inputs['Normal'])
    return q
def cuero(color=(.12,.035,.018),rug=.40,grano=520,nombre='Cuero',fuerza=.35,mancha=1.0,esc=11):
    M=mat(nombre,color,rug); N=M.node_tree; b=N.nodes['Principled BSDF']; tc=nodo(N,'ShaderNodeTexCoord'); v=nodo(N,'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=grano; N.links.new(tc.outputs['Object'],v.inputs['Vector'])
    t=nodo(N,'ShaderNodeTexNoise'); t.inputs['Scale'].default_value=esc; t.inputs['Detail'].default_value=7; N.links.new(tc.outputs['Object'],t.inputs['Vector'])
    r=nodo(N,'ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=rug-.14*mancha; r.inputs[4].default_value=rug+.2*mancha; N.links.new(t.outputs[0],r.inputs[0]); N.links.new(r.outputs[0],b.inputs['Roughness'])
    cr=nodo(N,'ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.32; e[0].color=(*[c*(1-.45*mancha) for c in color],1); e[1].position=.72; e[1].color=(*[min(1,c*(1+.7*mancha)) for c in color],1); N.links.new(t.outputs[0],cr.inputs[0]); N.links.new(cr.outputs[0],b.inputs['Base Color'])
    bu=nodo(N,'ShaderNodeBump'); bu.inputs['Strength'].default_value=fuerza; bu.inputs['Distance'].default_value=.0004; N.links.new(v.outputs['Distance'],bu.inputs['Height']); N.links.new(bu.outputs[0],b.inputs['Normal']); return M

# ---------- ventana con lluvia ----------
def gotas(x0,x1,z0,z1,y,n=2600,corren=26,semilla=4,hacia=1,rmin=.0009,rmax=.0052,vel=1.0,separa=()):
    """Gotas reales de agua sobre el vidrio, por fuera. Las grandes pesan, resbalan a tirones, se comen a las chicas y dejan un rosario de gotitas.
    separa: [(x,semiancho)] y rieles que no llevan gotas."""
    r=np.random.default_rng(semilla); F=bpy.context.scene.frame_end; seg,ani=14,6; th=np.linspace(0,2*np.pi,seg,endpoint=False); U=[]
    for k in range(ani+1):      # casquete bajo (angulo de contacto real), con la panza caida
        R=math.cos(k/ani*math.pi/2) if k<ani else 0.0; h=(1-R*R)**.8
        for t in th: U.append((R*math.cos(t),h*.40,R*math.sin(t)-.20*h+.10*R*(math.sin(t)<0)*math.sin(t)))
    U=np.array(U); nU=len(U); B=np.array([(np.cos(t),0,np.sin(t)*1.0+.10*(np.sin(t)<0)*np.sin(t)) for t in th]); U=np.vstack((U,B)); nV=len(U)
    ca=[(k*seg+i,k*seg+(i+1)%seg,(k+1)*seg+(i+1)%seg,(k+1)*seg+i) for k in range(ani) for i in range(seg)]; fondo=tuple(reversed([nU+i for i in range(seg)]))
    px=r.uniform(x0,x1,n); pz=r.uniform(z0,z1,n); rr=np.clip(rmin*(1-r.random(n))**-.62,rmin,rmax); el=r.uniform(.85,1.2,n); aparece=np.full(n,-9.); muere=np.full(n,1e9)
    # las que se tocan se funden: quedan solo las grandes
    od=np.argsort(-rr); viva=np.ones(n,bool)
    for a_ in range(n):
        i=od[a_]
        if viva[i]: k=(np.hypot(px-px[i],pz-pz[i])<(rr+rr[i])*1.12)&(rr<=rr[i]); k[i]=False; viva&=~k
    px,pz,rr,el=px[viva],pz[viva],rr[viva],el[viva]; n=len(px); aparece,muere=aparece[:n],muere[:n]
    for (sx,sw) in separa: k=np.abs(px-sx)<sw; px[k]+=np.where(px[k]<sx,-1,1)*sw
    # corredoras
    cab=[]; ex,ez,er,et=[],[],[],[]
    for j in range(corren):
        x=r.uniform(x0+.02,x1-.02); z=r.uniform(z0+.2*(z1-z0),z1+.12); rj=r.uniform(.0030,.0050); Z=[];X=[]; v=0; fr=r.uniform(-90,F*.6); xf=x
        for f in range(1,F+2):
            tir=max(0,noise.noise(Vector((f*.035,j*3.7,1)))+.18); obj=(.0055*tir*2.6*vel) if f>fr else 0; v+=(obj-v)*.12; z-=v; xf+=.00055*noise.noise(Vector((z*60,j*5.1,4)))*(v>2e-4)*3; Z.append(z); X.append(xf)
            if v>.0006 and r.random()<.75: ex.append(xf+r.normal(0,.0006)); ez.append(z+rj*1.1); er.append(rj*r.uniform(.12,.46)); et.append(f)
        Z=np.array(Z);X=np.array(X); cab.append((X,Z,rj))
        for i in range(n):
            if abs(px[i]-x)<.012:
                g=np.flatnonzero((np.abs(Z-pz[i])<rj)&(np.abs(X-px[i])<rj+rr[i]*.6)); 
                if len(g): muere[i]=g[0]
    px=np.r_[px,ex]; pz=np.r_[pz,ez]; rr=np.r_[rr,er]; aparece=np.r_[aparece,et]; muere=np.r_[muere,np.full(len(ex),1e9)]; el=np.r_[el,r.uniform(.8,1.3,len(ex))]; ne=len(px); T=ne+corren
    fa,fb=r.uniform(0,6.28,(2,T)); aa,ab=np.abs(r.normal(0,.10,T)),np.abs(r.normal(0,.055,T)); an=np.arctan2(U[:,2],U[:,0]); defo=1+aa[:,None]*np.cos(2*an[None]+fa[:,None])+ab[:,None]*np.cos(3*an[None]+fb[:,None])
    def pos(f):
        a=np.clip((f-aparece)/3,0,1)*np.clip((muere-f)/2,0,1); R=rr*a; cx=np.r_[px,[c[0][f-1] for c in cab]]; cz=np.r_[pz,[c[1][f-1] for c in cab]]; R=np.r_[R,[c[2] for c in cab]]; E=np.r_[el,[1.35]*corren]
        fuera=(cz<z0)|(cz>z1); R=np.where(fuera,1e-6,np.maximum(R,1e-6)); P=U[None]*R[:,None,None]; P[:,:,0]*=defo; P[:,:,2]*=defo; P[:,:,2]*=E[:,None]; P[:,:,0]+=cx[:,None]; P[:,:,2]+=cz[:,None]; P[:,:,1]=y+hacia*(P[:,:,1]+.0001); return P.reshape(-1,3).astype('f')
    base=np.arange(T)*nV; caras=(np.array(ca)[None]+base[:,None,None]).reshape(-1,4); fo=(np.array(fondo)[None]+base[:,None]); me=bpy.data.meshes.new('Gotas'); nq=len(caras); nl=nq*4+T*seg
    me.vertices.add(T*nV); me.loops.add(nl); me.polygons.add(nq+T); me.loops.foreach_set('vertex_index',np.r_[caras.ravel(),fo.ravel()].astype('i')); me.polygons.foreach_set('loop_start',np.r_[np.arange(nq)*4,nq*4+np.arange(T)*seg].astype('i')); me.vertices.foreach_set('co',pos(1).ravel()); me.update(calc_edges=True); me.validate(); me.shade_smooth()
    m=mat('AguaGota',(1,1,1),.0,trans=1,ior=1.333); me.materials.append(m); o=bpy.data.objects.new('Gotas',me); bpy.context.scene.collection.objects.link(o); o.visible_shadow=False; o.visible_diffuse=False
    def cuadro(esc,*_): 
        q=bpy.data.meshes.get('Gotas')
        if q and len(q.vertices)==T*nV: q.vertices.foreach_set('co',pos(max(1,min(F,esc.frame_current))).ravel()); q.update()
    bpy.app.handlers.frame_change_pre.append(cuadro); return o
def ventana(q,vaho=.35,lluvia=2600,corren=26,abierta=False,**kw):
    """Ventana de guillotina de 3x4 vidrios, 1.44 m de ancho, de z=.80 a 2.62."""
    x0,x1,z0,z1=-.72,.72,.80,2.62; o=[]; B=q.blanco
    for x in(x0-.06,x1+.06): o.append(caja((.12,.16,z1-z0+.26),(x,YV+.02,(z0+z1)/2),B,.006)); o.append(caja((.03,.05,z1-z0+.26),(x+(.055 if x<0 else -.055),YV-.055,(z0+z1)/2),B,.008))
    o.append(caja((x1-x0+.34,.17,.13),(0,YV+.02,z1+.06),B,.008)); o.append(caja((x1-x0+.40,.21,.03),(0,YV-.06,z1+.135),B,.008))
    o.append(caja((x1-x0+.36,.30,.045),(0,YV-.06,z0-.022),B,.010)); o.append(caja((x1-x0+.24,.03,.10),(0,YV-.07,z0-.10),B,.006))
    zm=(z0+z1)/2
    for (a,b,y) in((z0,zm+.02,YV),(zm-.02,z1,YV+.045)):
        for z in(a+.024,b-.018): o.append(caja((x1-x0,.038,.044 if z<a+.03 else .036),(0,y,z),B,.005))
        for x in(x0+.02,x1-.02): o.append(caja((.04,.038,b-a),(x,y,(a+b)/2),B,.005))
        for x in(-.24,.24): o.append(caja((.018,.030,b-a-.06),(x,y,(a+b)/2),B,.005))
        o.append(caja((x1-x0-.06,.030,.018),(0,y,(a+b)/2),B,.005))
        V=mat('Vidrio',(1,1,1),0); N=V.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); tr=nodo(N,'ShaderNodeBsdfTransparent'); gl=nodo(N,'ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.01; fr=nodo(N,'ShaderNodeFresnel'); fr.inputs[0].default_value=1.45; mx=nodo(N,'ShaderNodeMixShader'); N.links.new(fr.outputs[0],mx.inputs[0]); N.links.new(tr.outputs[0],mx.inputs[1]); N.links.new(gl.outputs[0],mx.inputs[2]); sal=mx
        if vaho:   # aliento frio: se empanan las orillas de cada hoja
            tl=nodo(N,'ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(.75,.8,.86,1); g=nodo(N,'ShaderNodeNewGeometry'); sx=nodo(N,'ShaderNodeSeparateXYZ'); N.links.new(g.outputs['Position'],sx.inputs[0]); ns=nodo(N,'ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=4; ns.inputs['Detail'].default_value=5; N.links.new(g.outputs['Position'],ns.inputs['Vector'])
            mr=nodo(N,'ShaderNodeMapRange'); mr.inputs[1].default_value=a+.34; mr.inputs[2].default_value=a; mr.inputs[3].default_value=0; mr.inputs[4].default_value=1; N.links.new(sx.outputs[2],mr.inputs[0]); mu=nodo(N,'ShaderNodeMath',operation='MULTIPLY'); N.links.new(mr.outputs[0],mu.inputs[0]); m2=nodo(N,'ShaderNodeMapRange'); m2.inputs[1].default_value=.3; m2.inputs[2].default_value=.7; m2.inputs[4].default_value=vaho*1.5; N.links.new(ns.outputs[0],m2.inputs[0]); N.links.new(m2.outputs[0],mu.inputs[1])
            m3=nodo(N,'ShaderNodeMixShader'); N.links.new(mu.outputs[0],m3.inputs[0]); N.links.new(mx.outputs[0],m3.inputs[1]); N.links.new(tl.outputs[0],m3.inputs[2]); sal=m3
        N.links.new(sal.outputs[0],N.nodes['Material Output'].inputs[0]); g=malla('Cristal',[(x0,y,a),(x1,y,a),(x1,y,b),(x0,y,b)],[(0,1,2,3)],V); g.visible_shadow=False; o.append(g)
    o.append(caja((.05,.03,.03),(0,YV-.03,zm+.03),q.laton,.006))
    if lluvia: gotas(x0+.045,x1-.045,z0+.05,zm-.01,YV+.0005,lluvia,corren,separa=((-.24,.012),(.24,.012)),**kw)
    return o
def londres(fuerza=1.0,y=13,ancho=19):
    """Techos y ventanas de enfrente bajo la lluvia: imagen propia (herramientas/imagenes_e.py), siempre fuera de foco."""
    M=bpy.data.materials.new('Londres'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); t=nodo(N,'ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{DAT}/londres.jpg',check_existing=True); e=nodo(N,'ShaderNodeEmission'); e.inputs[1].default_value=fuerza; N.links.new(t.outputs[0],e.inputs[0]); N.links.new(e.outputs[0],N.nodes['Material Output'].inputs[0])
    h=ancho*.5625; o=malla('Londres',[(-ancho/2,y,2.1-h*.45),(ancho/2,y,2.1-h*.45),(ancho/2,y,2.1+h*.55),(-ancho/2,y,2.1+h*.55)],[(0,1,2,3)],M); u=o.data.uv_layers.new(name='UV')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): u.data[i].uv=c
    o.visible_diffuse=False; o.visible_shadow=False; return e
def cuarto(q,estante=True):
    muro=pbr('beige_wall_001','2k',.6,1.0,tinte=(.17,.21,.16)); piso=pbr('herringbone_parquet','2k',.55,1.0,tinte=(.36,.25,.17),rug=.9); x=2.5; y0=-1.9; al=3.05
    plano(5.0,(0,(YV+y0)/2,0),piso,tam_y=YV-y0+.2)
    for a,b in((-x,-.78),(.78,x)): caja((b-a,.24,al),((a+b)/2,YV+.12,al/2),muro,0)
    caja((1.56,.24,.76),(0,YV+.12,.38),muro,0); caja((1.56,.24,al-2.70),(0,YV+.12,(al+2.70)/2),muro,0)
    for s in(-1,1): caja((.2,YV-y0+.4,al),(s*(x+.1),(YV+y0)/2,al/2),muro,0); caja((.03,YV-y0,.16),(s*(x-.015),(YV+y0)/2,.08),q.roble,.006); caja((.035,YV-y0,.05),(s*(x-.017),(YV+y0)/2,.98),q.roble,.01)
    caja((5.2,.2,al),(0,y0-.1,al/2),muro,0); caja((5.2,5.6,.1),(0,(YV+y0)/2,al+.05),mat('Cielorraso',(.25,.23,.2),.9),0)
    if estante: estanteria(q,(-.55,y0+.17,0),3.7,2.55); 
def libros_fila(ancho,alto,semilla,m,fondo=.17):
    """Una fila de libros de lomo redondeado, cada uno con su alto, su color y su inclinacion."""
    r=random.Random(semilla); V=[];C=[];T=[];Z=[]; x=0; incl=0
    while x<ancho-.05:
        if r.random()<.05: x+=r.uniform(.03,.12); incl=r.choice((-.16,.13)); continue
        g=r.uniform(.016,.052); h=min(alto-.02,r.gauss(.225,.028)); d=fondo*r.uniform(.72,1.0); t=r.random(); ret=r.uniform(0,.018); perf=[(0,d)]+[(g/2-g/2*math.cos(a),-ret-.010*math.sin(a)) for a in [math.pi*k/8 for k in range(9)]]+[(g,d)]; b=len(V); niveles=(0,.004,.10,.12,.24,.26,.70,.72,.86,.88,.996,1)
        for w in niveles:
            e=.0016 if w in(0,1) else 0
            for (px,py) in perf: V.append((x+px*(1-2*e/g)+e+math.sin(incl)*w*h,py+(e if py<=0 else 0),w*h)); T.append(t); Z.append(w)
        n=len(perf)
        for i in range(len(niveles)-1): C+=[(b+i*n+k,b+i*n+k+1,b+(i+1)*n+k+1,b+(i+1)*n+k) for k in range(n-1)]
        C.append(tuple(b+(len(niveles)-1)*n+k for k in range(n))); x+=g+r.uniform(.0004,.002); incl*=.6 if r.random()<.6 else 0
    o=malla('Libros',V,C,m,False); a=o.data.attributes.new('tono','FLOAT','POINT'); a.data.foreach_set('value',T); a=o.data.attributes.new('alto','FLOAT','POINT'); a.data.foreach_set('value',Z); return o
def mat_libros():
    M=mat('Lomos',(.1,.04,.02),.45); N=M.node_tree; b=N.nodes['Principled BSDF']; a=nodo(N,'ShaderNodeAttribute',attribute_name='tono'); cr=nodo(N,'ShaderNodeValToRGB'); cr.color_ramp.interpolation='CONSTANT'; e=cr.color_ramp.elements; pal=[(.13,.030,.018),(.035,.055,.035),(.20,.095,.035),(.022,.030,.060),(.055,.022,.014),(.26,.17,.085),(.09,.018,.020),(.020,.018,.016),(.15,.070,.028),(.045,.050,.030)]
    e[0].color=(*pal[0],1); e[1].position=.95; e[1].color=(*pal[-1],1)
    for i in range(1,len(pal)-1): x=e.new(i/len(pal)); x.color=(*pal[i],1)
    N.links.new(a.outputs['Fac'],cr.inputs[0]); t=nodo(N,'ShaderNodeTexNoise'); t.inputs['Scale'].default_value=30; t.inputs['Detail'].default_value=6; h=nodo(N,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); h.inputs[0].default_value=.8; N.links.new(cr.outputs[0],h.inputs[6]); N.links.new(t.outputs[0],h.inputs[7])
    z=nodo(N,'ShaderNodeAttribute',attribute_name='alto'); w=nodo(N,'ShaderNodeValToRGB'); w.color_ramp.interpolation='CONSTANT'; g=w.color_ramp.elements; g[0].color=(0,0,0,1); g[1].position=.105; g[1].color=(1,1,1,1)
    for p,c in((.118,0),(.245,1),(.258,0),(.705,1),(.718,0),(.865,1),(.878,0)): x=g.new(p); x.color=(c,c,c,1)
    N.links.new(z.outputs['Fac'],w.inputs[0]); m2=nodo(N,'ShaderNodeMix',data_type='RGBA'); N.links.new(w.outputs[0],m2.inputs[0]); N.links.new(h.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(.62,.40,.14,1); N.links.new(m2.outputs[2],b.inputs['Base Color']); N.links.new(w.outputs[0],b.inputs['Metallic']); return M
def estanteria(q,loc,ancho=3.7,alto=2.5,niveles=6,semilla=1):
    o=[]; f=.27; w=ancho; mod=3; M=mat_libros()
    o.append(caja((w,.02,alto),(0,-.13,alto/2),q.roble,0)); o.append(caja((w+.08,f+.08,.05),(0,.02,alto),q.roble,.012)); o.append(caja((w+.04,f+.05,.12),(0,.02,.06),q.roble,.008))
    for k in range(mod+1): o.append(caja((.035,f,alto),(-w/2+k*w/mod,.01,alto/2),q.roble,.004))
    dz=(alto-.17)/niveles; r=random.Random(semilla)
    for i in range(niveles):
        z=.12+i*dz; o.append(caja((w,f,.026),(0,.01,z),q.roble,.004))
        for k in range(mod):
            a=w/mod-.05; b=libros_fila(a*(1 if r.random()<.65 else r.uniform(.6,.85)),dz-.03,semilla*97+i*7+k,M); b.location=(w/2-k*w/mod-.025,.13,z+.013); b.rotation_euler=(0,0,math.pi); o.append(b)
    return grupo('Estanteria',o,loc)

# ---------- muebles y objetos ----------
def escritorio(q,loc=ESC,l=1.62,p=.82,verde=(.012,.045,.028)):
    o=[]; z=TAPA; N=q.nogal; o.append(caja((l,p,.034),(0,0,z-.017),N,.009)); o.append(caja((l-.03,p-.03,.022),(0,0,z-.044),N,.008)); cu=cuero(verde,.64,700,'CueroMesa',.25,.35,26); o.append(caja((l-.20,p-.20,.0016),(0,0,z+.0004),cu,.0006))
    for d,e in((.112,.0014),(.120,.0006)):
        for s in(-1,1): o.append(caja((l-2*d,e*2,.0005),(0,s*(p/2-d),z+.0014),q.oro,0)); o.append(caja((e*2,p-2*d,.0005),(s*(l/2-d),0,z+.0014),q.oro,0))
    for s in(-1,1):
        cx=s*(l/2-.25); o.append(caja((.42,p-.08,z-.12),(cx,0,(z-.12)/2+.06),N,.006)); o.append(caja((.46,p-.04,.07),(cx,0,.035),N,.010))
        for lado in(-1,1):
            for k in range(3):
                h=(z-.17)/3; zz=.095+h*(k+.5); o.append(caja((.36,.018,h-.02),(cx,lado*(p/2-.040),zz),N,.007)); o.append(caja((.31,.012,h-.06),(cx,lado*(p/2-.031),zz),N,.005))
                o.append(tubo([(cx-.042,lado*(p/2-.024),zz+.012),(cx-.040,lado*(p/2+.0),zz-.008),(cx-.02,lado*(p/2+.006),zz-.020),(cx+.02,lado*(p/2+.006),zz-.020),(cx+.040,lado*(p/2+.0),zz-.008),(cx+.042,lado*(p/2-.024),zz+.012)],.0034,q.laton))
    o.append(caja((l-.9,.02,.10),(0,-(p/2-.05),z-.10),N,.005)); o.append(caja((l-.9,.02,.10),(0,(p/2-.05),z-.10),N,.005)); return grupo('Escritorio',o,loc)
def lampara_banco(q,loc,rot=0,energia=16,encendida=None,alto=.36):
    """Lampara de banquero (Emeralite, patentada en 1909): laton y pantalla de vidrio verde de doble capa. Devuelve (padre, luz)."""
    L=q.laton; o=[torno([(0,0),(.092,0),(.094,.006),(.088,.013),(.080,.015),(.072,.022),(.040,.028),(.022,.036),(.013,.050),(.010,.070),(.013,.078),(.016,.084),(.013,.090),(.0075,.098),(.0075,alto-.06),(.012,alto-.055),(.012,alto-.045),(.006,alto-.04)],L)]
    for s in(-1,1): o.append(tubo([(0,0,alto-.05),(s*.05,0,alto-.055),(s*.120,0,alto-.045),(s*.142,0,alto-.012),(s*.142,0,alto+.016)],.0042,L)); o.append(torno([(0,-.008),(.009,-.006),(.011,0),(.009,.006),(0,.009)],L,24,(s*.146,0,alto+.018)))
    M=mat('PantallaVerde',(.004,.062,.028),.10,capa=1); N=M.node_tree; b=N.nodes['Principled BSDF']; tl=nodo(N,'ShaderNodeBsdfTranslucent'); tco=nodo(N,'ShaderNodeTexCoord'); sz=nodo(N,'ShaderNodeSeparateXYZ'); N.links.new(tco.outputs['Object'],sz.inputs[0]); az=nodo(N,'ShaderNodeValToRGB'); ea=az.color_ramp.elements; ea[0].position=0; ea[0].color=(.0022,.026,.0095,1); ea[1].position=1; ea[1].color=(.0002,.0040,.0022,1); mz=nodo(N,'ShaderNodeMapRange'); mz.inputs[1].default_value=-.006; mz.inputs[2].default_value=.062; N.links.new(sz.outputs[2],mz.inputs[0]); N.links.new(mz.outputs[0],az.inputs[0]); N.links.new(az.outputs[0],tl.inputs[0]); mx=nodo(N,'ShaderNodeMixShader'); mx.inputs[0].default_value=.40; N.links.new(b.outputs[0],mx.inputs[1]); N.links.new(tl.outputs[0],mx.inputs[2]); di=nodo(N,'ShaderNodeBsdfDiffuse'); di.inputs[0].default_value=(.86,.82,.70,1); ge=nodo(N,'ShaderNodeNewGeometry'); m2=nodo(N,'ShaderNodeMixShader'); N.links.new(ge.outputs['Backfacing'],m2.inputs[0]); N.links.new(mx.outputs[0],m2.inputs[1]); N.links.new(di.outputs[0],m2.inputs[2]); N.links.new(m2.outputs[0],N.nodes['Material Output'].inputs[0])
    V=[];C=[];nu,nv=72,18; sg=lambda v,e: math.copysign(abs(v)**e,v)
    for j in range(nv+1):
        f=-.10+(math.pi/2+.10)*j/nv; ce=max(0,math.cos(f)); se=math.sin(f)
        for i in range(nu): t=2*math.pi*i/nu; V.append((.142*sg(math.cos(t),.42)*sg(ce,.55),.068*sg(math.sin(t),.75)*sg(ce,.70),.068*sg(se,.80)))
    for j in range(nv): C+=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for i in range(nu)]
    pa=malla('Pantalla',V,C,M,True); pa.location=(0,0,alto+.018); pa.rotation_euler=(-.10,0,0); pa.visible_shadow=False; o.append(pa); o.append(tubo([(*[c for c in V[i][:2]],V[i][2]+alto+.018) for i in range(nu)],.0016,L,cerrado=True,suav=False)); o[-1].rotation_euler=(0,0,0)
    tapa=torno([(0,.012),(.006,.011),(.009,.006),(.020,.002),(.022,-.004)],L,32,(0,0,alto+.086)); o.append(tapa)
    fo=mat('Foco',(1,.9,.7),.4,emision=(1,.66,.32),fuerza=60); bo=torno([(0,-.022),(.011,-.019),(.0195,-.008),(.021,.002),(.016,.014),(.010,.022),(0,.024)],fo,32,(0,0,alto+.022)); bo.visible_shadow=False; bo.visible_diffuse=False; o.append(bo)
    l=luz('POINT',(0,0,alto+.018),energia,tam=.02,color=(1,.60,.28)); l.visible_camera=False; l.visible_glossy=False; l.visible_transmission=False; o.append(l)
    cad=[torno([(0,-.0016),(.0016,0),(0,.0016)],L,10,(.045,-.012,alto-.012-k*.0042)) for k in range(18)]+[torno([(0,-.006),(.003,-.004),(.0036,0),(.002,.005),(0,.006)],L,16,(.045,-.012,alto-.094))]; o+=cad
    P=grupo('LamparaBanco',o,loc,(0,0,rot))
    if encendida:
        e=fo.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; anima(l.data,'energy',[(f,energia*v) for f,v in encendida]); anima(e,'default_value',[(f,60*v) for f,v in encendida])
    return P,l
def sillon(loc=(0,2.45,0),rot=0,color=(.13,.040,.020),res='2k'):
    """Sillon tallado, retapizado en cuero viejo: donde la foto es tela clara va cuero; la madera queda."""
    p=modelo('ArmChair_01',res,loc,(0,0,rot)); M=mallas(p)[0].data.materials[0]; N=M.node_tree; b=next(n for n in N.nodes if n.type=='BSDF_PRINCIPLED'); lk=b.inputs['Base Color'].links[0].from_socket
    bw=nodo(N,'ShaderNodeRGBToBW'); N.links.new(lk,bw.inputs[0]); mr=nodo(N,'ShaderNodeMapRange'); mr.inputs[1].default_value=.16; mr.inputs[2].default_value=.28; N.links.new(bw.outputs[0],mr.inputs[0]); tc=nodo(N,'ShaderNodeTexCoord'); t=nodo(N,'ShaderNodeTexNoise'); t.inputs['Scale'].default_value=7; t.inputs['Detail'].default_value=8; N.links.new(tc.outputs['Object'],t.inputs['Vector']); cr=nodo(N,'ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.3; e[0].color=(*[c*.70 for c in color],1); e[1].position=.75; e[1].color=(*[c*1.45 for c in color],1); N.links.new(t.outputs[0],cr.inputs[0])
    mx=nodo(N,'ShaderNodeMix',data_type='RGBA'); N.links.new(mr.outputs[0],mx.inputs[0]); N.links.new(lk,mx.inputs[6]); N.links.new(cr.outputs[0],mx.inputs[7]); N.links.new(mx.outputs[2],b.inputs['Base Color']); r=nodo(N,'ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; r.inputs[3].default_value=.20; r.inputs[4].default_value=.40; N.links.new(t.outputs[0],r.inputs[0]); mz=nodo(N,'ShaderNodeMix'); mz.inputs[2].default_value=.38; N.links.new(mr.outputs[0],mz.inputs[0]); N.links.new(r.outputs[0],mz.inputs[3]); N.links.new(mz.outputs[0],b.inputs['Roughness'])
    v=nodo(N,'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=330; N.links.new(tc.outputs['Object'],v.inputs['Vector']); bu=nodo(N,'ShaderNodeBump'); bu.inputs['Distance'].default_value=.0006; N.links.new(mr.outputs[0],bu.inputs['Strength']); N.links.new(v.outputs['Distance'],bu.inputs['Height'])
    if b.inputs['Normal'].links: N.links.new(b.inputs['Normal'].links[0].from_socket,bu.inputs['Normal'])
    N.links.new(bu.outputs[0],b.inputs['Normal'])
    for i in('Sheen Weight',): b.inputs[i].default_value=0
    return p
def sombrero(loc,rot=(0,0,0),color=(.045,.036,.030)):
    """Fedora de fieltro, 1930: copa hundida con dos pellizcos, ala que cae al frente (-y) y sube atras."""
    M=mat('Fieltro',color,.92); b=M.node_tree.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value=.6; b.inputs['Sheen Roughness'].default_value=.5; b.inputs['Sheen Tint'].default_value=(.8,.7,.6,1); N=M.node_tree; t=nodo(N,'ShaderNodeTexNoise'); t.inputs['Scale'].default_value=900; bu=nodo(N,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.0006; N.links.new(t.outputs[0],bu.inputs['Height']); N.links.new(bu.outputs[0],b.inputs['Normal'])
    perf=[(0,.118),(.03,.118),(.055,.117),(.071,.111),(.079,.100),(.083,.080),(.086,.055),(.088,.030),(.089,.010),(.092,.003),(.100,.0005),(.118,0),(.138,.001),(.150,.003),(.1515,.0045)]; seg=96; V=[];C=[]
    for r,z in perf:
        for k in range(seg):
            a=2*math.pi*k/seg; ca,sa=math.cos(a),math.sin(a); x,y=r*ca*.90,r*sa*1.08; zz=z
            if r<.0895 and z>.05:
                u=(z-.05)/.068; zz-=u*.034*math.exp(-(x/.024)**2)*(1-.25*(y/.09)); zz-=u*.010*max(0,y/.09); pe=.017*math.exp(-((y+.058)/.026)**2)*u; x-=math.copysign(min(abs(x),pe),x)
            if r>.092: w=(r-.092)/.06; zz+=w*(.024*(sa>0)*sa**2-.016*(sa<0)*sa**2+.012*ca*ca)
            V.append((x,y,zz))
    for i in range(len(perf)-1): C+=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for k in range(seg)]
    o=malla('Sombrero',V,[tuple(reversed(c)) for c in C],M,True); q=o.modifiers.new('G','SOLIDIFY'); q.thickness=.0026; q=o.modifiers.new('S','SUBSURF'); q.levels=q.render_levels=1
    ci=mat('Cinta',(.010,.009,.010),.45); V=[];C=[]
    for z,ex in((.004,.0022),(.006,.0030),(.034,.0030),(.036,.0022)):
        for k in range(seg): a=2*math.pi*k/seg; r=(.0895 if z<.02 else .0878)+ex; V.append((r*math.cos(a)*.90,r*math.sin(a)*1.08,z))
    for i in range(3): C+=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for k in range(seg)]
    c=malla('Cinta',V,C,ci,True); lazo=caja((.004,.030,.026),(.0835,0,.020),ci,.0018); return grupo('Sombrero',[o,c,lazo],loc,rot)
def pano(color,nombre='Pano',esc=900,sheen=.5):
    M=mat(nombre,color,.9); N=M.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.45; tc=nodo(N,'ShaderNodeTexCoord'); w=nodo(N,'ShaderNodeTexWave'); w.inputs['Scale'].default_value=esc/6.28; w.inputs['Distortion'].default_value=1.5; w.bands_direction='DIAGONAL'; N.links.new(tc.outputs['UV'],w.inputs['Vector']); bu=nodo(N,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.4; bu.inputs['Distance'].default_value=.0006; N.links.new(w.outputs[1],bu.inputs['Height']); N.links.new(bu.outputs[0],b.inputs['Normal']); return M
def perchero(q,loc,rot=0,sombrero_=True,abrigo=True):
    """Perchero de madera curvada con el abrigo de lana colgado y el sombrero arriba."""
    W=mat('Haya',(.050,.020,.010),.28,capa=.4); o=[torno([(0,.02),(.021,.03),(.021,.6),(.017,1.2),(.016,1.80),(.026,1.81),(.028,1.83),(.018,1.85),(.012,1.86),(.020,1.875),(.022,1.89),(.014,1.905),(0,1.91)],W)]
    for k in range(4):
        a=k*math.pi/2+.4; c,s=math.cos(a),math.sin(a); o.append(tubo([(.02*c,.02*s,.42),(.10*c,.10*s,.40),(.17*c,.17*s,.24),(.24*c,.24*s,.10),(.30*c,.30*s,.016)],.013,W))
        a=k*math.pi/2; c,s=math.cos(a),math.sin(a); o.append(tubo([(.014*c,.014*s,1.58),(.05*c,.05*s,1.60),(.11*c,.11*s,1.66),(.13*c,.13*s,1.74),(.10*c,.10*s,1.80),(.115*c,.115*s,1.845)],.0085,W)); o.append(tubo([(.014*c,.014*s,1.50),(.04*c,.04*s,1.475),(.085*c,.085*s,1.50),(.090*c,.090*s,1.555)],.0075,W))
    if abrigo: o.append(cargar('abrigo',pano((.040,.034,.030),'Lana',1500,.35),(0,-.105,1.60),(0,0,0),.0045,1,suave_=7)); 
    P=grupo('Perchero',o,loc,(0,0,rot))
    if sombrero_: h=sombrero((0,-.02,1.86),(.20,.10,.6)); h.parent=P
    return P
def libro_cerrado(loc=(0,0,0),rot=(0,0,0),a=.165,l=.235,g=.062,color=(.034,.011,.008),q=None):
    """Tomo grueso encuadernado en cuero: nervios en el lomo, filetes de oro, cantos de hojas reales. Acostado; el lomo mira a -x."""
    cu=cuero(color,.52,620,'Piel',.5,.45,26); o=[]; t=.0042; e=.004
    for z in(t/2,g-t/2): o.append(caja((a,l,t),(0,0,z),cu,.0016))
    V=[];C=[];ns=20; ys=[-l/2+l*j/96 for j in range(97)]; ner=[-l*.33,-l*.14,l*.05,l*.24]
    for y in ys:
        for k in range(ns+1):
            f=-math.pi/2+math.pi*k/ns; ab=max(math.exp(-((y-n)/.0032)**4) for n in ner)*.0024; V.append((-a/2+.002-(.013+ab)*math.cos(f),y,g/2+(g/2-.0002+ab*.5)*math.sin(f)))
    for j in range(96): C+=[(j*(ns+1)+k,(j+1)*(ns+1)+k,(j+1)*(ns+1)+k+1,j*(ns+1)+k+1) for k in range(ns)]
    lo=malla('Lomo',V,C,cu,True); s=lo.modifiers.new('G','SOLIDIFY'); s.thickness=.002; s.offset=-1; o.append(lo)
    pa=mat('Hojas',(.70,.60,.42),.7); N=pa.node_tree; tc=nodo(N,'ShaderNodeTexCoord'); mp=nodo(N,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(6,6,2600); n=nodo(N,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=2; N.links.new(tc.outputs['Object'],mp.inputs[0]); N.links.new(mp.outputs[0],n.inputs['Vector']); cr=nodo(N,'ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[0].color=(.30,.21,.11,1); cr.color_ramp.elements[1].position=.62; cr.color_ramp.elements[1].color=(.80,.71,.52,1); N.links.new(n.outputs[0],cr.inputs[0]); N.links.new(cr.outputs[0],N.nodes['Principled BSDF'].inputs['Base Color']); bu=nodo(N,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.7; bu.inputs['Distance'].default_value=.0006; N.links.new(n.outputs[0],bu.inputs['Height']); N.links.new(bu.outputs[0],N.nodes['Principled BSDF'].inputs['Normal'])
    V=[];C=[];nz=16
    for k in range(nz+1):
        z=t+(g-2*t)*k/nz; h=.0055*math.sin(math.pi*k/nz); xa=-a/2+.002; xb=a/2-e-h
        V+=[(xa,-l/2+e,z),(xb,-l/2+e,z),(xb,l/2-e,z),(xa,l/2-e,z)]
    for k in range(nz): C+=[(k*4+i,k*4+(i+1)%4,(k+1)*4+(i+1)%4,(k+1)*4+i) for i in range(4)]
    o.append(malla('Bloque',V,C,pa)); or_=mat('Dorado',(.80,.52,.20),.28,1)
    for d,w in((.008,.0008),(.0105,.0004)):
        for s in(-1,1): o.append(caja((a-2*d,w,.0003),(0,s*(l/2-d),g+.00005),or_,0)); o.append(caja((w,l-2*d,.0003),(s*(a/2-d),0,g+.00005),or_,0))
    for y in ner:
        for s in(-1,1): o.append(tubo([(-a/2+.002-.0134*math.cos(f),y+s*.0062,g/2+(g/2)*math.sin(f)) for f in [-1.45+2.9*k/18 for k in range(19)]],.00035,or_))
    return grupo('LibroCerrado',o,loc,rot)
def pluma(q,loc,rot=(0,0,0)):
    """Pluma fuente de ebonita negra con plumin de oro, acostada sobre +x."""
    o=[torno([(0,-.066),(.0035,-.0655),(.0048,-.060),(.0060,-.045),(.0064,-.01),(.0064,.022),(.0050,.028),(.0046,.044),(.0044,.046),(.0030,.047)],q.negro,40),torno([(.0065,.010),(.0068,.0105),(.0068,.0125),(.0065,.013)],q.oro,40),torno([(.0065,.016),(.0067,.0165),(.0067,.0175),(.0065,.018)],q.oro,40)]
    V=[];C=[]
    for k in range(13):
        u=k/12; w=.0036*(1-u**1.7)+.0002; x=.046+u*.021
        for j in range(7): f=-1+2*j/6; V.append((w*f,.0030-.0022*f*f*(1-u)-.0012*u,x))
    for k in range(12): C+=[(k*7+j,k*7+j+1,(k+1)*7+j+1,(k+1)*7+j) for j in range(6)]
    n=malla('Plumin',V,C,q.oro,True); s=n.modifiers.new('G','SOLIDIFY'); s.thickness=.0004; o.append(n); g=grupo('p',o,(0,0,.0066),(0,math.pi/2,0)); return grupo('Pluma',[g],loc,rot)
def tintero(q,loc,rot=0):
    vi=mat('CristalTallado',(.93,.97,.95),.02,trans=1,ior=1.5); a=caja((.062,.062,.046),(0,0,.0235),vi,.010); ti=torno([(0,.010),(.018,.010),(.020,.014),(.020,.034),(0,.034)],mat('Tinta',(.004,.005,.016),.05),32); b=torno([(.019,.0465),(.021,.0475),(.021,.056),(.017,.062),(.008,.066),(.004,.070),(.006,.076),(0,.079)],q.laton,40); return grupo('Tintero',[a,ti,b],loc,(0,0,rot))
def papeles(q,loc,rot=0,n=7,a=.21,l=.275,semilla=2):
    r=random.Random(semilla); o=[]
    for k in range(n):
        V=[];C=[];m=12; rz=r.gauss(0,.035); dx,dy=r.gauss(0,.004),r.gauss(0,.004); cu=r.uniform(.2,1)*(.004 if k>n-3 else .0008)
        for j in range(m+1):
            for i in range(m+1): x,y=(i/m-.5)*a,(j/m-.5)*l; z=.0002+k*.00034+cu*(max(0,(i/m-.6)/.4)**2+max(0,(.35-j/m)/.35)**2); V.append((x*math.cos(rz)-y*math.sin(rz)+dx,x*math.sin(rz)+y*math.cos(rz)+dy,z))
        for j in range(m): C+=[(j*(m+1)+i,j*(m+1)+i+1,(j+1)*(m+1)+i+1,(j+1)*(m+1)+i) for i in range(m)]
        o.append(malla('Hoja',V,C,q.papel,True))
        u=o[-1].data.uv_layers.new(name='UV'); li=[l.vertex_index for l in o[-1].data.loops]
        for i,v in enumerate(li): u.data[i].uv=((v%(m+1))/m,(v//(m+1))/m)
    T=mat('Carta',(.8,.74,.62),.75); N=T.node_tree; im=nodo(N,'ShaderNodeTexImage'); im.image=_img(f'{DAT}/carta.png',True); mx=nodo(N,'ShaderNodeMix',data_type='RGBA'); mx.inputs[6].default_value=(.030,.028,.050,1); mx.inputs[7].default_value=(.80,.74,.62,1); N.links.new(im.outputs[0],mx.inputs[0]); N.links.new(mx.outputs[2],N.nodes['Principled BSDF'].inputs['Base Color']); poner(o[-1],T)
    return grupo('Papeles',o,loc,(0,0,rot))
def gafas(loc,rot=(0,0,0),res='2k',lente=True):
    """Gafas redondas de montura metalica (Poly Haven). Miran a -y; las patillas van hacia +y; el aro apoya en z=-.0225."""
    p=modelo('round_spectacles',res,loc,rot)
    if lente:
        for M in bpy.data.materials:
            if M.name.startswith('round_spectacles_glass'):
                N=M.node_tree; N.nodes.clear(); out=nodo(N,'ShaderNodeOutputMaterial'); tr=nodo(N,'ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.97,.98,.97,1); gl=nodo(N,'ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.0; fr=nodo(N,'ShaderNodeFresnel'); fr.inputs[0].default_value=1.55; mx=nodo(N,'ShaderNodeMixShader'); N.links.new(fr.outputs[0],mx.inputs[0]); N.links.new(tr.outputs[0],mx.inputs[1]); N.links.new(gl.outputs[0],mx.inputs[2]); N.links.new(mx.outputs[0],out.inputs[0])
    return p
def cristales(g,Rl=.16,refuerzo=2.2):
    """Cambia los cristales planos de las gafas por casquetes convexos (radio Rl): asi reflejan una llama entera, diminuta, como los de verdad."""
    o=mallas(g)[0]; me=o.data; k=next(i for i,m in enumerate(me.materials) if 'glass' in m.name); vs={v for p in me.polygons if p.material_index==k for v in p.vertices}; ls=[]
    M=bpy.data.materials.new('CristalGafas'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); tr=nodo(N,'ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.97,.98,.97,1); gl=nodo(N,'ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=0; fr=nodo(N,'ShaderNodeFresnel'); fr.inputs[0].default_value=1.55; mu=nodo(N,'ShaderNodeMath',operation='MULTIPLY'); mu.use_clamp=True; mu.inputs[1].default_value=refuerzo; mx=nodo(N,'ShaderNodeMixShader'); N.links.new(fr.outputs[0],mu.inputs[0]); N.links.new(mu.outputs[0],mx.inputs[0]); N.links.new(tr.outputs[0],mx.inputs[1]); N.links.new(gl.outputs[0],mx.inputs[2]); N.links.new(mx.outputs[0],N.nodes['Material Output'].inputs[0])
    nada=bpy.data.materials.new('Nada'); nada.use_nodes=True; T=nada.node_tree; T.nodes.remove(T.nodes['Principled BSDF']); T.links.new(nodo(T,'ShaderNodeBsdfTransparent').outputs[0],T.nodes['Material Output'].inputs[0]); me.materials[k]=nada
    for s in(-1,1):
        q=[me.vertices[v].co for v in vs if me.vertices[v].co.x*s>0]; a=[min(c[i] for c in q) for i in range(3)]; b=[max(c[i] for c in q) for i in range(3)]; c=[(u+v)/2 for u,v in zip(a,b)]; r=(b[0]-a[0])/2; V=[(c[0],b[1]-(r*r)/(2*Rl)*1.0-.0002,c[2])];C=[]; sg,an=64,14
        for i in range(1,an+1):
            for j in range(sg): t=2*math.pi*j/sg; rr=r*i/an; V.append((c[0]+rr*math.cos(t),V[0][1]+Rl-math.sqrt(Rl*Rl-rr*rr),c[2]+rr*math.sin(t)))
        C=[(0,1+j,1+(j+1)%sg) for j in range(sg)]+[(1+(i-1)*sg+j,1+i*sg+j,1+i*sg+(j+1)%sg,1+(i-1)*sg+(j+1)%sg) for i in range(1,an) for j in range(sg)]
        l=malla('CristalGafas',V,C,M,True); l.parent=o; l.visible_shadow=False; ls.append((c,r,l))
    return ls
