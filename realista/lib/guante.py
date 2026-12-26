"""El guante, protagonista. Cuero negro fino SIMULADO como tela en cada escena: una mano invisible de huesos hace el gesto y el cuero la persigue, se pliega, arrastra y ondea.
Luz dorada por dentro: sale por el puno vacio y por las puntadas.  g=e.guante(); g.p(seg,'senala',gira=..); g.hornea(). Los tiempos de K van en cuadros."""
from nucleo import *
from espejo import Red
import numpy as np, bmesh, hashlib, inspect
from mathutils import Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
_M=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'telas','guante.npz')); DED=[tuple(float(v) for v in d) for d in _M['D']]
NOM=('indice','medio','anular','menique'); ORO=(1,.50,.16); PUL=[(.028,.090,-.003),(.041,.108,-.005),(.0565,.135,-.005),(.0655,.157,-.005)]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
CANALES=('x','y','z','gira','vuelca','ladea','dobla','tuerce','dedos','abre','pulgar','saluda','aplasta','vacio','hincha','indice','medio','anular','menique','yema','rueda','vida','brillo','cuenco')
ALTO=.105   # altura de la palma sobre el origen: centro de giro
def _pc2(ruta,V):
    import struct
    with open(ruta,'wb') as f: f.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,V.shape[1],1.0,1.0,V.shape[0])); f.write(V.astype('<f4').tobytes())
def cuero(tinte=(.0085,.0076,.0074),rug=.33,vejez=None,aceite=None):
    """Cabritilla: grano finisimo, brillo de seda, cantos apenas gastados."""
    M=mat('Cuero',tinte,rug); N=M.node_tree; R=Red(N); b=N.nodes['Principled BSDF']; at=R.nodo('ShaderNodeAttribute',attribute_name='reposo'); V=at.outputs['Vector']; sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(V,sx.inputs[0]); y=sx.outputs[1]
    vo=R.nodo('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value=1150; de=R.nodo('ShaderNodeVectorMath',operation='ADD'); nz=R.nodo('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=300; R.une(V,nz.inputs['Vector']); sc=R.nodo('ShaderNodeVectorMath',operation='SCALE'); sc.inputs['Scale'].default_value=.0012; R.une(nz.outputs['Color'],sc.inputs[0]); R.une(V,de.inputs[0]); R.une(sc.outputs[0],de.inputs[1]); R.une(de.outputs[0],vo.inputs['Vector'])
    gra=R.rango(vo.outputs['Distance'],0,.10); fino=R.ruido(V,260,5); h=R.m('ADD',R.m('MULTIPLY',gra,.5),R.m('MULTIPLY',fino,.9)); gr=None
    if vejez is not None:
        ve=vejez(R); fr=R.rango(ve,0,1,-.03,.30,False); pasa=R.rango(R.m('SUBTRACT',fr,R.m('ADD',y,R.m('MULTIPLY',R.m('SUBTRACT',R.ruido(V,28,2),.5),.05))),0,.018); gs=[]
        for es,an in((150,.030),(420,.05)):
            q=R.nodo('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); q.inputs['Scale'].default_value=es; R.une(de.outputs[0],q.inputs['Vector']); gs.append(R.rango(q.outputs['Distance'],0,an,1,0))
        gr=R.m('MULTIPLY',R.m('MULTIPLY',R.m('MAXIMUM',gs[0],R.m('MULTIPLY',gs[1],.5)),R.rango(R.ruido(V,38,3),.46,.64,.0,1)),pasa); h=R.m('SUBTRACT',h,R.m('MULTIPLY',gr,3)); es_=R.nodo('ShaderNodeVectorMath',operation='MULTIPLY'); es_.inputs[1].default_value=(1,2.6,1); R.une(de.outputs[0],es_.inputs[0]); ar=R.m('ABSOLUTE',R.m('SUBTRACT',R.ruido(es_.outputs[0],62,5),.5)); h=R.m('ADD',h,R.m('MULTIPLY',R.m('MULTIPLY',R.rango(ar,0,.07),3.2),pasa))   # surcos de piel cansada
    bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.00030; bu.inputs['Strength'].default_value=.34; R.une(h,bu.inputs['Height']); R.une(bu.outputs[0],b.inputs['Normal'])
    ge=R.nodo('ShaderNodeNewGeometry'); gas=R.rango(ge.outputs['Pointiness'],.52,.62); mx=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.m('MULTIPLY',gas,R.rango(R.ruido(V,40,4),.35,.7,.15,.9)),mx.inputs[0]); mx.inputs[6].default_value=(*tinte,1); mx.inputs[7].default_value=(tinte[0]*4.2,tinte[1]*3.6,tinte[2]*3.2,1); base=mx.outputs[2]
    if gr is not None:
        q=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(pasa,q.inputs[0]); R.une(base,q.inputs[6]); q.inputs[7].default_value=(.0175,.0150,.0132,1); q2=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.m('MULTIPLY',gr,.9),q2.inputs[0]); R.une(q.outputs[2],q2.inputs[6]); q2.inputs[7].default_value=(.125,.100,.078,1); base=q2.outputs[2]
    R.une(base,b.inputs['Base Color']); ru=R.m('ADD',rug-.10,R.m('MULTIPLY',R.ruido(V,55,4),.22))
    if vejez is not None: ru=R.m('ADD',ru,R.m('MULTIPLY',pasa,.13))
    if aceite is not None: ru=R.m('SUBTRACT',ru,R.m('MULTIPLY',aceite(R),.16),sat=True)
    R.une(ru,b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.45; b.inputs['Sheen Weight'].default_value=.02; return M
def forrar(M,vb,color=(.040,.0055,.0025),luz_=(1,.27,.03),limite=.052):
    """El reverso del cuero: seda vino, casi apagada en el borde y encendida solo en lo hondo, con pliegues a lo largo. Una sola piel de dos caras: nunca se atraviesa."""
    N=M.node_tree; R=Red(N); fu=N.nodes['Principled BSDF']; sal=N.nodes['Material Output']; b=N.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.38; b.inputs['Sheen Weight'].default_value=.25; at=R.nodo('ShaderNodeAttribute',attribute_name='reposo'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(at.outputs['Vector'],sx.inputs[0])
    es=R.nodo('ShaderNodeVectorMath',operation='MULTIPLY'); es.inputs[1].default_value=(1,.10,1); R.une(at.outputs['Vector'],es.inputs[0]); pl=R.rango(R.ruido(es.outputs[0],150,3),.36,.64)   # pliegues de seda, a lo largo del puno
    ho=R.rango(sx.outputs[1],-.036,.056); ho3=R.m('POWER',ho,2.4)
    mc=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(pl,mc.inputs[0]); mc.inputs[6].default_value=(*[c*.35 for c in color],1); mc.inputs[7].default_value=(*color,1); R.une(mc.outputs[2],b.inputs['Base Color'])
    bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0012; bu.inputs['Strength'].default_value=.7; R.une(pl,bu.inputs['Height']); R.une(bu.outputs[0],b.inputs['Normal'])
    b.inputs['Emission Color'].default_value=(*luz_,1); R.une(R.m('MULTIPLY',R.m('MULTIPLY',R.m('ADD',R.m('MULTIPLY',ho3,1.5),.006),R.m('ADD',R.m('MULTIPLY',pl,.6),.55)),vb(R)),b.inputs['Emission Strength'])
    ge=R.nodo('ShaderNodeNewGeometry'); mx=N.nodes.new('ShaderNodeMixShader'); R.une(R.m('MULTIPLY',ge.outputs['Backfacing'],R.m('LESS_THAN',sx.outputs[1],limite)),mx.inputs[0]); R.une(fu.outputs[0],mx.inputs[1]); R.une(b.outputs[0],mx.inputs[2]); R.une(mx.outputs[0],sal.inputs['Surface']); return M
class Guante:
    """Canales en grados salvo x,y,z (m) y vacio, hincha, vida, brillo, cuenco (0..1). gira 0: la palma mira a +y; 180: mira a la camara de -y.
    vuelca +: cae hacia atras. dobla +: se inclina hacia la palma. dedos +: se cierran. abre +: separa. vacio 1: el cuero queda suelto y cae de verdad."""
    def __init__(g,s,n,nombre='Guante',loc=(0,0,0),esc=1.0,tinte=(.0085,.0076,.0074),rug=.33,luz_e=.20,cortes=(),vejez=None,aceite=None,semilla=1,color_luz=(1,.52,.18),mesa=None,firme=1.0,flexion=.35,sobra=.045,interior=.6,memoria=.20,aire=7,forro=None,puntadas=1.0):
        g.s,g.n,g.nombre,g.semilla,g.esc=s,n,nombre,semilla,esc; g.tinte,g.rug=tinte,rug; g._vj=vejez; g.vo=[]; g.K={c:[(1,0.0,'s')] for c in CANALES}; g.K['x'][0]=(1,loc[0],'s'); g.K['y'][0]=(1,loc[1],'s'); g.K['z'][0]=(1,loc[2],'s'); g.K['dedos'][0]=(1,14.,'s'); g.K['vida'][0]=(1,1.,'s'); g.K['brillo'][0]=(1,1.,'s'); g.K['cuenco'][0]=(1,.5,'s'); g.cortes=set(cortes); g.par=[]; g.fis=dict(firme=firme,flexion=flexion,sobra=sobra,mesa=mesa,interior=interior,memoria=memoria,aire=aire)
        g.S=_M['S'].astype('f8'); g.C=[tuple(int(i) for i in c if i>=0) for c in _M['C']]; g.vb=[]; g.pegados=[]; g._ini={c:g.K[c][0] for c in CANALES}; v=lambda cl:(None if cl is None else (lambda R:R.valor(cl) if isinstance(cl,list) else R.valor(None,cl)))
        def vbr(R): q=R.nodo('ShaderNodeValue'); q.outputs[0].default_value=1; g.vb.append(q); return q.outputs[0]
        g.vbr=vbr; me=bpy.data.meshes.new(nombre); me.from_pydata(g.S.tolist(),[],g.C); me.update(); g._reposo(me,g.S); me.shade_smooth(); me.materials.append(forrar(cuero(tinte,rug,v(vejez),v(aceite)),vbr,*(forro or ()))); o=bpy.data.objects.new(nombre,me); s.collection.objects.link(o); g.o=o
        g.raiz=bpy.data.objects.new(nombre+'_raiz',None); g.tum=bpy.data.objects.new(nombre+'_tum',None); g.mundo=bpy.data.objects.new(nombre+'_mundo',None)
        for q in(g.raiz,g.tum,g.mundo): s.collection.objects.link(q)
        g.tum.parent=g.raiz; g.raiz.parent=g.mundo; g.raiz.scale=(esc,)*3; g._huesos(); g._pesos(); g.luces=[]
        for hu,loc_,k,tam in(('base',(0,-.012,0),1.0,.013),('palma',(0,-.050,0),.30,.008)):   # la luz vive en el hueco: baja por el puno y bana lo que tiene debajo
            L=luz('POINT',(0,0,0),luz_e*k,tam=tam,color=color_luz); L.visible_camera=False; L.visible_glossy=False; L['k']=k; L['h']=hu; L['p']=(0,.066,0) if hu=='base' else (0,.075,0); g.luces.append(L)
        g.luz_e=luz_e; g.brillo_hilo=puntadas; g.estrella=[]
        for off,en,tam,col in((( -.42,-.30,.34),.62,.11,(1,.95,.88)),((.34,.30,.30),.55,.09,(.62,.76,1)),((.10,-.42,-.02),.35,.30,(1,.74,.48))):
            L=luz('AREA',(0,0,0),en,(0,0,0),tam,col); L.visible_camera=False; L['off']=off; L.data.spread=math.radians(70); g.estrella.append(L)
        if puntadas: g._puntadas(); g._bordado()
    def _reposo(g,me,P): at=me.attributes.new('reposo','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',np.asarray(P,'f4').ravel())
    def _huesos(g):
        ad=bpy.data.armatures.new(g.nombre+'_h'); A=bpy.data.objects.new(g.nombre+'_h',ad); g.s.collection.objects.link(A); g.arm=A; A.parent=g.tum; A.rotation_euler=(math.pi/2,0,0); A.location=(0,0,-ALTO); vl=bpy.context.view_layer; vl.update()
        for x in list(vl.objects):
            if x: x.select_set(False)
        vl.objects.active=A; A.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); E=ad.edit_bones; g.padre={}
        def h(n,a,b,p=None): e=E.new(n); e.head=a; e.tail=b; e.align_roll(Vector((0,0,1))); e.parent=E[p] if p else None; g.padre[n]=p
        h('base',(0,0,0),(0,.052,0)); h('palma',(0,.052,0),(0,.100,0),'base')
        for nm,(x,y,L,r,ab) in zip(NOM,DED):
            h('m_'+nm,(x*.62,.074,0),(x,y,0),'palma'); q=[(x+ab*t*L,y+t*L,0) for t in(.0,.45,.74,1.0)]
            for i in range(3): h(f'{nm}{i}',q[i],q[i+1],'m_'+nm if i==0 else f'{nm}{i-1}')
        for i in range(3): h(f'pulgar{i}',PUL[i],PUL[i+1],'palma' if i==0 else f'pulgar{i-1}')
        bpy.ops.object.mode_set(mode='OBJECT')
        for b in A.pose.bones: b.rotation_mode='QUATERNION'
        g.reposo={b.name:b.matrix_local.copy() for b in ad.bones}
    def _pesos(g):
        S=g.S; x,y=S[:,0],S[:,1]; W={}; seg=np.array([p[:2] for p in PUL]); T=np.concatenate([np.linspace(seg[i],seg[i+1],12) for i in range(3)]); dt=np.linalg.norm(S[:,None,:2]-T[None],axis=2).min(1); l=[np.linalg.norm(seg[i+1]-seg[i]) for i in range(3)]; e_=(seg[3]-seg[0])/np.linalg.norm(seg[3]-seg[0]); sp=(S[:,:2]-seg[0])@e_; pg=ss(-.004,.018,sp)*(1-ss(.0125,.019,dt))*(x>.018)
        def rep(k): 
            c=np.array([np.exp(-((x-(a+ab*(y-b)))/k)**2) for a,b,L,r,ab in DED])+1e-9; return c/c.sum(0)
        c1,c2=rep(.0055),rep(.010); R=1-pg; b=ss(.034,.072,y); q=ss(.078,.118,y); W['base']=R*(1-b); W['palma']=R*b*(1-q)
        for k,(a,b0,L,r,ab) in enumerate(DED):
            f0,f1,f2=ss(b0-.010,b0+.012,y),ss(b0+.45*L-.007,b0+.45*L+.007,y),ss(b0+.74*L-.006,b0+.74*L+.006,y); w=c1[k]*R; n=NOM[k]; W['m_'+n]=c2[k]*R*b*q*(1-(c1*np.array([ss(d[1]-.010,d[1]+.012,y) for d in DED])).sum(0)); W[n+'0']=w*f0*(1-f1); W[n+'1']=w*f0*f1*(1-f2); W[n+'2']=w*f0*f1*f2
        t1,t2=ss(l[0]-.008,l[0]+.008,sp),ss(l[0]+l[1]-.007,l[0]+l[1]+.007,sp); W['pulgar0']=pg*(1-t1); W['pulgar1']=pg*t1*(1-t2); W['pulgar2']=pg*t1*t2; g.W=W; tip=np.zeros(len(S))
        for k,(a,b0,L,r_,ab) in enumerate(DED): tip=np.maximum(tip,ss(b0+.80*L,b0+.96*L,y)*c1[k])
        tip=np.maximum(tip,pg*ss(.052,.068,sp)); g.meta=np.clip(np.interp(y,[-.045,-.02,.005,.030,.055,.09,.14,.17],np.array([.7,.8,1.0,1.15,1.35,1.8,2.2,2.5])*g.fis.get('memoria',.17))+tip*.3,0,.95)
    def _da_pesos(g,o,W):
        for nm,w in W.items():
            vg=o.vertex_groups.new(name=nm); q=np.round(w,2)
            for v in np.unique(q[q>.004]): vg.add(np.where(q==v)[0].tolist(),float(v),'REPLACE')
    # ---- cosas cosidas al cuero: cada punto queda atado al triangulo mas cercano y viaja con el
    def _prep(g):
        if not hasattr(g,'_bvh'): g._tri=[(c[0],c[i],c[i+1]) for c in g.C for i in range(1,len(c)-1)]; g._bvh=BVHTree.FromPolygons([tuple(v) for v in g.S],g._tri)
    def pega(g,vs,fs,m,nombre='Cosido',liso=True):
        g._prep()
        P=np.array(vs); I=np.empty((len(P),3),int); B=np.empty((len(P),3)); H=np.empty(len(P))
        for i,p in enumerate(P):
            q,nr,k,_=g._bvh.find_nearest(Vector(p)); t=g._tri[k]; a,b,c=g.S[t[0]],g.S[t[1]],g.S[t[2]]; v0,v1,v2=b-a,c-a,np.array(q)-a; d00,d01,d11,d20,d21=v0@v0,v0@v1,v1@v1,v2@v0,v2@v1; de=d00*d11-d01*d01 or 1e-12; v_=(d11*d20-d01*d21)/de; w_=(d00*d21-d01*d20)/de; I[i]=t; B[i]=(1-v_-w_,v_,w_); H[i]=(Vector(p)-q).dot(nr)
        o=malla(nombre,P.tolist(),fs,m,liso); g._reposo(o.data,P); g.pegados.append((o,I,B,H)); return o
    def _viaja(g,V,I,B,H):
        a,b,c=V[I[:,0]],V[I[:,1]],V[I[:,2]]; n=np.cross(b-a,c-a); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; return a*B[:,:1]+b*B[:,1:2]+c*B[:,2:]+n*(H*g.esc)[:,None]
    def _sobre(g,p,lado):
        """Punto de la superficie en (x,y) por el dorso (lado 1) o la palma (-1)."""
        g._prep()
        q=g._bvh.ray_cast(Vector((p[0],p[1],.2*lado)),Vector((0,0,-lado))); return q[0],q[1]
    def cose(g,camino,paso=.0038,largo=.0026,r=.00022,m=None,alto=.0002):
        """Puntadas de hilo sobre un camino de (punto,normal)."""
        vs,fs=[],[]; P=[Vector(p) for p,_ in camino]; N=[Vector(n) for _,n in camino]; L=[0]
        for a,b in zip(P,P[1:]): L.append(L[-1]+(b-a).length)
        def en(s_):
            s_=max(0,min(L[-1],s_)); k=min(len(P)-2,max(0,int(np.searchsorted(L,s_))-1)); t=(s_-L[k])/max(1e-9,L[k+1]-L[k]); return P[k].lerp(P[k+1],t),N[k].lerp(N[k+1],t).normalized()
        k=max(1,round(L[-1]/paso))
        for i in range(k):
            s0=(i+.5)*L[-1]/k-largo/2; n0=len(vs); A=5
            for u in(0,.12,.5,.88,1):
                p,n=en(s0+u*largo); q,_=en(s0+u*largo+.0004); d=(q-p).normalized() if (q-p).length>1e-7 else Vector((0,1,0)); l=d.cross(n).normalized(); rr=r*(.35 if u in(0,1) else 1); al=alto+r*.9*math.sin(math.pi*u)
                vs+=[tuple(p+n*(al+rr*math.sin(w))+l*rr*1.15*math.cos(w)) for w in[j*math.tau/A for j in range(A)]]
            fs+=[(n0+a*A+j,n0+a*A+(j+1)%A,n0+(a+1)*A+(j+1)%A,n0+(a+1)*A+j) for a in range(4) for j in range(A)]
        return vs,fs
    def _bordado(g,brillo=1.0):
        """Enredadera de hilo de oro en el dorso: nace en el puno, sube y se abre en volutas. Un pulso de luz la recorre y sigue por los tres puntos."""
        T=[]; tallo=lambda t:(.0050*math.sin(t*7.4+.2)*(1-.5*t),mezcla(-.026,.078,t)); T.append(([tallo(t) for t in np.linspace(0,1,80)],0.,.70,.00050))
        def voluta(t0,lado,largo,cierre,g_=.00036):   # sale tangente al tallo, se separa y se enrosca sobre si misma
            x,y=tallo(t0); x1,y1=tallo(t0+.01); a=math.atan2(y1-y,x1-x); P=[(x,y)]; N=90
            for i in range(N): u=i/(N-1); a+=-lado*(.055*math.exp(-u*7)+cierre*(u**1.5)*15.5/N); d=largo/N*(1-.35*u); P.append((P[-1][0]+d*math.cos(a),P[-1][1]+d*math.sin(a)))
            T.append((P,t0*.70,t0*.70+.25,g_)); return P
        def hoja(p,a,h,a0):
            c,q=math.cos(a),math.sin(a); H=[]
            for i in range(31): w=i/30*math.tau; u=(1-math.cos(w))/2; v=.27*math.sin(w)*math.sin(math.pi*min(1,.12+u*.88))**.7; H.append((p[0]+h*(u*c-v*q),p[1]+h*(u*q+v*c)))
            T.append((H,a0,a0+.08,.00030)); T.append(([(p[0]+h*.80*t*c,p[1]+h*.80*t*q) for t in np.linspace(0,1,9)],a0,a0+.06,.00022))
        for t0,l,L,c in((.06,1,.052,1.0),(.20,-1,.050,1.0),(.36,1,.046,1.0),(.52,-1,.046,1.0),(.68,1,.040,1.0),(.80,-1,.036,1.0)):
            P=voluta(t0,l,L,c); k=26; b_=math.atan2(P[k+1][1]-P[k][1],P[k+1][0]-P[k][0]); hoja(P[k],b_+l*.75,.0085,t0*.70+.08)
        for t0,l in((.13,1),(.28,-1),(.44,1),(.60,-1),(.75,1)): p_=tallo(t0); q_=tallo(t0+.01); hoja(p_,math.atan2(q_[1]-p_[1],q_[0]-p_[0])+l*.62,.0095,t0*.70)
        p_=tallo(1); [hoja(p_,math.pi/2+d,h,.70) for d,h in((0,.0110),(.62,.0085),(-.62,.0085))]
        vs,fs,ar=[],[],[]
        for P,a0,a1,gr_ in T:
            c=[g._sobre(p,1) for p in P]; c=[q for q in c if q[0]]; v,f=g.cose(c,paso=.0021,largo=.00235,r=gr_,alto=.00008); fs+=[tuple(i+len(vs) for i in q) for q in f]; vs+=v; ar+=[mezcla(a0,a1,(i//25)/max(1,len(v)//25-1)) for i in range(len(v))]
        m=mat('Bordado',(.78,.46,.15),.32,.35,emision=(1,.40,.09),fuerza=1); R=Red(m.node_tree); at=R.nodo('ShaderNodeAttribute',attribute_name='arco'); on=R.nodo('ShaderNodeValue'); g.vo.append(on); d=R.m('SUBTRACT',at.outputs['Fac'],on.outputs[0]); pul=R.m('EXPONENT',R.m('MULTIPLY',R.m('MULTIPLY',d,d),-70)); R.une(R.m('MULTIPLY',g.vbr(R),R.m('MULTIPLY',R.m('ADD',.42,R.m('MULTIPLY',pul,5.0)),brillo)),m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'])
        o=g.pega(vs,fs,m,'Bordado'); q=o.data.attributes.new('arco','FLOAT','POINT'); q.data.foreach_set('value',np.array(ar,'f4'))
    def _puntadas(g):
        """Tres puntos del dorso, costado de los dedos, pulgar y ruedo del puno."""
        cam=[]
        for x0,x1,y0,y1 in((.0165,.0205,.088,.138),(.0005,.0000,.084,.143),(-.0150,-.0200,.088,.134)):
            cam.append([g._sobre((mezcla(x0,x1,t),mezcla(y0,y1,t)),1) for t in np.linspace(0,1,24)])
        # contorno: el filo de la silueta (z=0) de cada dedo
        yb=float(g.S[:,1].min()); bm=bmesh.new(); vs=[bm.verts.new(v) for v in g.S]; [bm.faces.new([vs[i] for i in c]) for c in g.C]; bm.normal_update(); r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,-.0015),plane_no=(0,0,1)); ed=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]; ady={}
        for e in ed:
            for a,b in(e.verts,reversed(e.verts)): ady.setdefault(a,[]).append(b)
        vis=set()
        for ini in sorted(ady,key=lambda v:len(ady[v])):
            if ini in vis: continue
            c=[ini]; vis.add(ini)
            while True:
                q=[v for v in ady[c[-1]] if v not in vis]
                if not q: break
                c.append(q[0]); vis.add(q[0])
            if len(c)>20: cam.append([(v.co.copy(),v.normal.copy()) for v in c if v.co.y>yb+.010])
        bor=[v for v in bm.verts if v.is_boundary]; cen=Vector((0,yb,0)); bm.free()
        # el borde real del puno, en orden
        e_={}
        for c in g.C:
            for a,b in zip(c,c[1:]+c[:1]): k=(min(a,b),max(a,b)); e_[k]=e_.get(k,0)+1
        ad={}
        for (a,b),n_ in e_.items():
            if n_==1: ad.setdefault(a,[]).append(b); ad.setdefault(b,[]).append(a)
        lz=[next(iter(ad))]; lz.append(ad[lz[0]][0])
        while True:
            q=[v for v in ad[lz[-1]] if v!=lz[-2]][0]
            if q==lz[0]: break
            lz.append(q)
        B=g.S[lz]; B=sum(np.roll(B,k,0) for k in range(-3,4))/7; q=[]
        for p in np.r_[B,B[:1]]: h,nr,_,_=g._bvh.find_nearest(Vector((p[0]*.985,p[1]+.0048,p[2]*.985))); q.append((h,nr))
        cam.append(q); V_=[];F_=[]; A=7; T=np.roll(B,-1,0)-np.roll(B,1,0)
        for i,(p,t) in enumerate(zip(B,T)):
            t=Vector(t).normalized(); u=Vector((0,1,0)); u=(u-t*u.dot(t)).normalized(); w=t.cross(u); V_+=[tuple(Vector(p)+(u*math.cos(k)+w*math.sin(k))*.00105) for k in[z*math.tau/A for z in range(A)]]
        F_=[(i*A+k,i*A+(k+1)%A,((i+1)%len(B))*A+(k+1)%A,((i+1)%len(B))*A+k) for i in range(len(B)) for k in range(A)]
        g.pega(V_,F_,cuero(g.tinte,g.rug),'Dobladillo')
        for nom,cs,fz in(('Puntadas',cam[:3]+cam[-1:],1.7),('Canto',cam[3:-1],.42)):
            m=mat('HiloLuz',(.80,.50,.20),.4,emision=(1,.42,.10),fuerza=1); R=Red(m.node_tree); R.une(R.m('MULTIPLY',g.vbr(R),fz*g.brillo_hilo),m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']); vs,fs=[],[]
            for c in cs:
                a,b=g.cose([q for q in c if q[0]],m=m); fs+=[tuple(i+len(vs) for i in f) for f in b]; vs+=a
            g.pega(vs,fs,m,nom)
    def parche(g,c=(.001,.104),w=.021,h=.018,giro=.30,lado=-1,color=(.16,.045,.020),brillo=.9):
        """Remiendo antiguo, cosido a mano sobre el cuero."""
        N=14; ca,sa=math.cos(giro),math.sin(giro); vs=[]
        def pt(u,v,al): q,nr=g._sobre((c[0]+u*w*ca-v*h*sa,c[1]+u*w*sa+v*h*ca),lado); return q+nr*al,nr
        for j in range(N+1):
            for i in range(N+1): u,v=i/N-.5,j/N-.5; e=max(abs(u),abs(v)); k=1-.10*max(0,abs(u)+abs(v)-.8); vs.append(tuple(pt(u*k,v*k,.0011 if e<.46 else .0001)[0]))
        fs=[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(N) for i in range(N)]
        if lado<0: fs=[tuple(reversed(f)) for f in fs]
        g.pega(vs,fs,cuero(color,.55),'Parche'); m=mat('HiloParche',(.85,.58,.25),.45,emision=(1,.55,.2),fuerza=brillo); vs,fs=[],[]
        for (a,b),(x,y) in zip((((-.5,-.42),(.5,-.42)),((.42,-.5),(.42,.5)),((.5,.42),(-.5,.42)),((-.42,.5),(-.42,-.5))),((0,1),(1,0),(0,1),(1,0))):
            for k in range(7):   # puntadas atravesadas, desiguales, de mano
                t=(k+.5)/7+.02*math.sin(k*5+a[0]*9 if 0 else k*5); u,v=mezcla(a,b,t); L=[pt(u+x*d*(1 if u>=0 or not x else 1),v+y*d,.0013) for d in(-.075,-.03,.02,.085)]; q,f_=g.cose([(p_,n_) for p_,n_ in L],paso=.0034,largo=.0033,r=.00030); fs+=[tuple(i+len(vs) for i in z) for z in f_]; vs+=q
        g.pega(vs,fs,m,'PuntadasParche')
    def clave(g,c,f,v,m='s'): g.K[c].append((f,float(v),m)); return g
    def claves(g,**kw):
        for c,l in kw.items():
            for q in l: g.clave(c,*q)
        return g
    def valor(g,c,f):
        K=g.K[c]; a=K[0]
        for b in K[1:]:
            if f<b[0]:
                t=(f-a[0])/max(1e-6,b[0]-a[0]); m=b[2]
                if m=='h': return a[1]
                if m=='b': u=t-1; e=1+2.7*u**3+1.7*u*u
                elif m=='e': e=t*t
                elif m=='f': e=1-(1-t)**2.4
                elif m=='l': e=t
                else: e=suave(t)
                return a[1]+(b[1]-a[1])*e
            a=b
        return a[1]
    def estado(g,f): return {c:g.valor(c,f) for c in CANALES}
    def hornea(g,vida=1.0,simula=True):
        """Huesos cuadro a cuadro (con arrastre y respiracion) y despues el cuero, simulado."""
        for c in g.K: g.K[c].sort(key=lambda q:q[0])
        for c in g.K:   # si la primera pose llega enseguida, la escena ya empieza en ella (sin parpadeo de pose neutra)
            k=g.K[c]; ya=[q for q in k if 1<q[0]<=10]
            if ya and c not in 'xyz' and g._ini.get(c) in k: g.K[c]=[(1,ya[-1][1],'s')]+[q for q in k if q[0]>10]
        if hasattr(g,'e'): g.cortes|=g.e.cortes
        gr=math.pi/180; pb=g.arm.pose.bones; NM=6; vel=np.zeros(NM); pos=np.zeros(NM); prev=None; pv=None; g.hist=[]; g.mat={}; fase=g.semilla*1.7; W=np.array([.42,.36,.33,.38,.50,.24]); ori=None
        for f in range(1,g.n+1):
            e=g.estado(f); vi=vida*max(0,e['vida'])*(1-e['vacio']); r=lambda k,v: noise.noise(Vector((f*v,g.semilla*7.1+k*3.3,k)))*vi
            e['z']+=.0075*math.sin(f*.115+fase)*vi+.005*r(4,.035); e['x']+=.010*r(5,.025); e['y']+=.008*r(6,.022)
            if prev is not None: # se inclina hacia donde va, como un pajaro
                pass
            e['dobla']+=4*r(1,.05)+3*math.sin(f*.115+fase+.9)*vi; e['ladea']+=3.4*r(2,.045); e['tuerce']+=5*r(3,.04); e['rueda']+=4*r(7,.032)
            c_,s_=math.cos(e['gira']*gr),math.sin(e['gira']*gr); est=(e['dobla']-e['vuelca'])*gr*.12+(e['y']*c_-e['x']*s_); lat=(e['x']*c_+e['y']*s_)+(e['ladea']+e['rueda'])*gr*.10; q3=np.array([est,e['z'],lat])
            if f in g.cortes or prev is None: prev=q3; pv=np.zeros(3); vel[:]=0; pos[:]=0
            v=q3-prev; ac=v-pv; prev=q3; pv=v; F=np.empty(NM); F[:5]=-ac[0]*2300-ac[1]*900; F[5]=-v[2]*1500
            for _ in range(4): vel+=(-W*W*pos-2*.30*W*vel+F*W*.55)/4; pos+=vel/4
            np.clip(pos,-38,38,out=pos)
            g.raiz.location=(e['x'],e['y'],e['z']); g.raiz.rotation_euler=(0,0,e['gira']*gr); q=max(-.4,min(.5,e['aplasta'])); g.tum.location=(0,0,ALTO); g.tum.scale=(1+q*.42,1+q*.42,1-q); g.tum.rotation_euler=(e['vuelca']*gr,(e['rueda']+pos[5])*gr,0)
            R=lambda n,x,z=0,y=0:setattr(pb[n],'rotation_quaternion',Quaternion((0,0,1),z*gr)@Quaternion((1,0,0),x*gr)@Quaternion((0,1,0),y*gr))
            R('base',e['dobla']*.30,e['ladea']*.4,0); R('palma',-e['dobla'],-e['ladea'],e['tuerce']); cu=e['cuenco']; 
            for k,nm in enumerate(NOM): R('m_'+nm,-(2,0,7,15)[k]*cu-max(0,e['dedos']+e[nm])*.03*(k>1)); 
            for k,nm in enumerate(NOM):
                on=4.2*math.sin(f*.095+fase-k*.80)*vi   # ola suave de un dedo a otro
                c=e['dedos']+e[nm]+pos[k]*.9+6*r(10+k,.06)+on; s2=(1.6,.4,-.7,-1.9)[k]*e['abre']/1.5+2.2*r(30+k,.045); y=e['yema']
                R(nm+'0',-c*.74,-s2); R(nm+'1',-max(-4,c*1.0+y)); R(nm+'2',-max(-3,c*.60+y*.7))
            c=e['pulgar']+pos[4]*.6+5*r(20,.055); R('pulgar0',-12*cu-c*.48,-e['saluda']*.55+c*.22,-10*cu-c*.22); R('pulgar1',-c*.20,-e['saluda']*.25+c*.36); R('pulgar2',-c*.12,c*.46)
            for b in pb: b.keyframe_insert('rotation_quaternion',frame=f)
            for o,rs in((g.raiz,('location','rotation_euler')),(g.tum,('location','rotation_euler','scale'))):
                for ru in rs: o.keyframe_insert(ru,frame=f)
            br=max(0,e['brillo'])*(1+.13*math.sin(f*.115+fase)*vi+.12*r(40,.14)); e['br']=br
            for n_ in g.vb: n_.outputs[0].default_value=br; n_.outputs[0].keyframe_insert('default_value',frame=f)
            for n_ in g.vo: n_.outputs[0].default_value=((f+g.semilla*11)%58)/58*1.7-.3; n_.outputs[0].keyframe_insert('default_value',frame=f)
            g._fk(e,f)
            for L in g.luces: L.data.energy=g.luz_e*L['k']*br; L.data.keyframe_insert('energy',frame=f); L.location=g.punto(f,L['h'],L['p']); L.keyframe_insert('location',frame=f)
            ce=Vector((e['x'],e['y'],e['z']+ALTO*.9)); cs=ce if f in g.cortes or f==1 else cs.lerp(ce,.35)
            for L in g.estrella: L.location=cs+Vector(L['off']); L.rotation_euler=(-Vector(L['off'])).to_track_quat('-Z','Y').to_euler(); L.keyframe_insert('location',frame=f)
            g.hist.append(e)
        for ow in[g.arm,g.raiz,g.tum]+g.luces+g.estrella: constante(ow,g.cortes)
        if simula: g._simula()
        return g
    def _simula(g):
        s=g.s; cl=hashlib.sha1(repr((g.n,sorted(g.fis.items(),key=str),g.esc,[[round(v,5) for v in h.values()] for h in g.hist],len(g.S),inspect.getsource(Guante._simula),inspect.getsource(Guante._pesos))).encode()).hexdigest()[:16]; dr=os.path.join(RAIZ,'salida','sim'); os.makedirs(dr,exist_ok=True); g.s['_k']=g.s.get('_k',0)+1; pre=f"{os.environ.get('PLANO','X')}_{g.s['_k']}"; import glob as _g; ya=_g.glob(f'{dr}/{pre}_*.pc2') if os.environ.get('GITHUB_ACTIONS') else []; cl=sorted(ya,key=len)[0].split('/')[-1][:-4] if ya else f'{pre}_{cl}'; ruta=f'{dr}/{cl}.pc2'; g.ruta_sim=ruta; n=len(g.S)
        if not os.path.exists(ruta):
            import time; t0=time.time(); me=bpy.data.meshes.new('Sim'); me.from_pydata(g.S.tolist(),[],g.C); me.update(); q=bpy.data.objects.new('Sim',me); s.collection.objects.link(q); g._da_pesos(q,dict(g.W,meta=g.meta,holgura=np.clip(1-ss(.125,.155,g.S[:,1])*.72-sum(g.W[f'pulgar{k}'] for k in range(3))*.5,.02,1))); g.mundo.scale=(10,)*3; q.parent=g.arm; gv=tuple(s.gravity); s.gravity=(0,0,-98.1)
            a=q.modifiers.new('A','ARMATURE'); a.object=g.arm; a.use_deform_preserve_volume=True; m=q.modifiers.new('Tela','CLOTH'); t=m.settings; t.quality=7; t.mass=.3; t.tension_stiffness=t.shear_stiffness=t.compression_stiffness=45; t.bending_model='ANGULAR'; t.bending_stiffness=g.fis['flexion']; t.tension_damping=t.compression_damping=t.shear_damping=4; t.bending_damping=.5; t.air_damping=1.2; t.vertex_group_mass='meta'; t.pin_stiffness=g.fis['firme']; t.vertex_group_shrink='holgura'; t.shrink_min=0; t.shrink_max=-g.fis['sobra']; t.effector_weights.gravity=.35; c=m.collision_settings; c.use_collision=False; c.distance_min=.012
            if any(h['vacio']>0 for h in g.hist) or g.fis['mesa'] is not None:
                c.use_collision=True; c.distance_min=.012; c.collision_quality=3; mm=plano(30,(0,0,(g.fis['mesa'] or 0)*10)); mm.modifiers.new('C','COLLISION'); mm.collision.thickness_outer=.01; mm.collision.cloth_friction=20
            else: mm=None
            aire0=g.fis.get('interior',1.0); t.use_pressure=True
            for f,h in enumerate(g.hist,1):
                t.effector_weights.gravity=.35+.75*min(1,h['vacio']); t.effector_weights.keyframe_insert('gravity',frame=f); t.pin_stiffness=g.fis['firme']*(1-.78*min(1,h['vacio']))**2; t.keyframe_insert('pin_stiffness',frame=f)
                t.uniform_pressure_force=aire0*(1-2.2*min(1,h['vacio']))+h['hincha']*6; t.keyframe_insert('uniform_pressure_force',frame=f)
            # aire que mueve el puno
            bpy.ops.object.effector_add(type='TURBULENCE',location=(0,0,0)); tu=bpy.context.object; tu.field.strength=g.fis.get('aire',7); tu.field.size=2.2; tu.field.flow=.0; tu.field.noise=.6
            pre=24; s.frame_start=1-pre; m.point_cache.frame_start=1-pre; m.point_cache.frame_end=g.n; V=np.empty((g.n,n,3),'f4')
            for f in range(1-pre,g.n+1):
                s.frame_set(f)
                if f%40==0: print('  cuero',f,'de',g.n,round(time.time()-t0),'s',flush=True)
                if f>=1:
                    ev=q.evaluated_get(bpy.context.evaluated_depsgraph_get()); u=ev.to_mesh(); w=np.empty(n*3,'f4'); u.vertices.foreach_get('co',w); M=np.array(ev.matrix_world); V[f-1]=(w.reshape(-1,3)@M[:3,:3].T+M[:3,3])/10; ev.to_mesh_clear()
            s.frame_start=1; s.gravity=gv; g.mundo.scale=(1,)*3
            for z in(q,tu,mm):
                if z: bpy.data.objects.remove(z)
            _pc2(ruta+'.t',V); os.replace(ruta+'.t',ruta); print(f'cuero simulado: {g.n} cuadros en {time.time()-t0:.0f} s',flush=True)
        else: V=np.fromfile(ruta,'<f4',offset=32).reshape(g.n,n,3)
        for L,(ya,yb) in zip(g.luces,((-.030,-.012),(.022,.040))):
            k=(g.S[:,1]>ya)&(g.S[:,1]<yb); ce=V[:,k].mean(1)
            for f in range(1,g.n+1): L.location=ce[f-1].tolist(); L.keyframe_insert('location',frame=f)
            constante(L,g.cortes)
        g.boca=V[:,(g.S[:,1]<-.024)].mean(1); g.V=V; g._cache(g.o,ruta,n); g.o.modifiers.new('sb','SUBSURF').render_levels=1; g.o.modifiers['sb'].levels=0;
        for i,(o,I,B,H) in enumerate(g.pegados):
            r2=f'{dr}/{cl}_cosido{i}_{len(H)}.pc2'; U=np.stack([g._viaja(V[k],I,B,H) for k in range(g.n)]); _pc2(r2,U); g._cache(o,r2,len(H))
    def corta(g,dedo,f0,ancla=lambda f:None,largo=lambda f:.07,pega=lambda f:0.,empuje=(.10,-.25,.35)):
        """Desde f0 el dedo se suelta y cuelga de un hilo con fisica de pendulo. pega(f) 0..1: vuelve a su sitio. Devuelve (objeto, socket(f), base(f))."""
        w=g.W[dedo+'0']+g.W[dedo+'1']+g.W[dedo+'2']; esta=w>.5; ma=forrar(cuero(g.tinte,g.rug,(lambda R:R.valor(g._vj)) if g._vj else None),g.vbr,limite=9.)
        idx=np.where(esta)[0]; pos=-np.ones(len(g.S),int); pos[idx]=range(len(idx)); caras=[c for c in g.C if all(esta[i] for i in c)]; resto=[c for c in g.C if not all(esta[i] for i in c)]
        me=bpy.data.meshes.new('SinDedo'); me.from_pydata(g.S.tolist(),[],resto); me.update(); g._reposo(me,g.S); me.shade_smooth(); me.materials.append(ma); o2=bpy.data.objects.new('SinDedo',me); g.s.collection.objects.link(o2); g._cache(o2,g.ruta_sim,len(g.S)); o2.modifiers.new('sb','SUBSURF').render_levels=1
        V0=g.V[f0-1][idx]; bi=np.where((w[idx]<.75))[0]; B0=V0[bi].mean(0); d=malla('Dedo',(V0-B0).tolist(),[tuple(int(pos[i]) for i in c) for c in caras],ma,True); g._reposo(d.data,g.S[idx]); d.modifiers.new('sb','SUBSURF').render_levels=1
        visible(g.o,[(1,f0-1)]); visible(o2,[(f0,g.n)]); visible(d,[(f0,g.n)])
        tri=np.array(g._tri)   # las puntadas que iban en el dedo se van con el
        for o,I,Bc,H in g.pegados:
            k=np.where(esta[I].all(1))[0]
            if len(k)==0: continue
            nv=len(I); ruta=o.modifiers['Cache'].filepath; U=np.fromfile(ruta,'<f4',offset=32).reshape(g.n,nv,3); U[f0-1:,k]=np.array([0,0,-50.]); _pc2(ruta,U)
        ejes=V0[np.argmax(g.S[idx,1])]-B0; ejes/=np.linalg.norm(ejes); so=lambda f: Vector(g.V[max(1,min(g.n,f))-1][idx[bi]].mean(0)); M0=g.mat[f0]['m_'+dedo].inverted(); p=np.array(so(f0)); v=np.array(empuje); dirv=Vector(ejes); G=[]; d.rotation_mode='QUATERNION'; sub=8
        for f in range(1,g.n+1):
            if f<f0: G.append(so(f)); continue
            A=np.array(so(f)); L=max(.001,largo(f)); u=pega(f)
            for _ in range(sub):
                v[2]-=9.8/24/sub; v*=.993; p=p+v/24/sub; r=p-A; R_=np.linalg.norm(r)
                if R_>L: n_=r/R_; p=A+n_*L; v-=n_*max(0,v@n_)
            r=Vector(p-A); cae=(r.normalized() if r.length>.004 else Vector((0,0,-1))); dirv=dirv.lerp(cae,.16).normalized(); q=Vector(ejes).rotation_difference(dirv); M=g.mat[f]['m_'+dedo]@M0; qm=M.to_quaternion(); pm=M@Vector(B0)
            Q=q.slerp(qm,u); P=Vector(p).lerp(pm,u)
            if u>.98: p=np.array(pm); v=np.zeros(3); dirv=(qm@Vector(ejes)).normalized()
            d.location=P; d.rotation_quaternion=Q; d.keyframe_insert('location',frame=f); d.keyframe_insert('rotation_quaternion',frame=f); G.append(P.copy())
        constante(d,g.cortes); g.dedo=d; return d,so,lambda f:G[max(1,min(g.n,f))-1]
    def solo(g,*tramos,mas=()):
        """El guante (con su luz, sus puntadas y lo que se pase en mas) solo existe en esos tramos de segundos."""
        t=[(max(1,g.e.f(a)),min(g.n,g.e.f(b)-1)) for a,b in tramos]
        for q in[g.o]+[z[0] for z in g.pegados]+g.luces+g.estrella+list(mas): visible(q,t)
    def _cache(g,o,ruta,n):
        m=o.modifiers.new('Cache','MESH_CACHE'); m.cache_format='PC2'; m.filepath=ruta; m.frame_start=1; m.interpolation='LINEAR'; m.forward_axis='POS_Y'; m.up_axis='POS_Z'; m.deform_mode='OVERWRITE'
    def _fk(g,e,f):
        A=Matrix.LocRotScale(g.raiz.location,g.raiz.rotation_euler,g.raiz.scale)@Matrix.LocRotScale(g.tum.location,g.tum.rotation_euler,g.tum.scale)@Matrix.LocRotScale(g.arm.location,g.arm.rotation_euler,g.arm.scale); P={}
        for b,pa in g.padre.items(): R0=g.reposo[b]; Q=g.arm.pose.bones[b].rotation_quaternion.to_matrix().to_4x4(); P[b]=(R0 if pa is None else P[pa]@(g.reposo[pa].inverted()@R0))@Q
        g.mat[f]={b:A@m@g.reposo[b].inverted() for b,m in P.items()}   # reposo -> mundo
    def punto(g,f,hueso,p): return g.mat[max(1,min(g.n,f))][hueso]@Vector(p)
    def yema(g,f,dedo='indice'): 
        if dedo=='pulgar': return g.punto(f,'pulgar2',PUL[3])
        x,y,L,r,ab=DED[NOM.index(dedo)]; return g.punto(f,dedo+'2',(x+ab*L,y+L,0))
    def piel(g,f,p,alto=0):
        """Punto del cuero ya simulado mas cercano a p (en reposo)."""
        i=int(np.argmin(np.linalg.norm(g.S-np.array(p),axis=1))); return Vector(g.V[max(1,min(g.n,f))-1,i])
    def puno(g,f): return g.piel(f,(.030,.004,0))
    # ---- actuacion por segundos: g.p(t,pose,canal=valor): el gesto arranca antes y LLEGA en la palabra
    def p(g,t,pose=None,ant=6,dur=2,modo='b',**k):
        f=g.e.f(t); d=dict(POSES[pose]) if pose else {}; d.update(k); f0=f-ant; f1=f+dur
        for c,v in d.items():
            K=g.K[c]; 
            if K[-1][0]>=f0: f0c=min(K[-1][0]+1,f1-1)
            else: f0c=f0
            if K[-1][0]<f0c: K.append((f0c,g.valor(c,f0c),'l'))
            K.append((max(f1,K[-1][0]+1),float(v),modo))
        return g
    def a(g,t,pose=None,**k): k.setdefault('modo','s'); k.setdefault('ant',12); k.setdefault('dur',8); return g.p(t,pose,**k)   # la version suave
    def apunta(g,t,hacia,pose='senala',desde=None,**k):
        f=g.e.f(t); o=Vector(desde) if desde else Vector((g.valor('x',f),g.valor('y',f),g.valor('z',f)+.12)); d=Vector(hacia)-o; an=math.degrees(math.acos(max(-1,min(1,d.z/d.length)))); gi=-math.degrees(math.atan2(d.x,d.y)); g0=g.valor('gira',f)
        while gi-g0>180: gi-=360
        while gi-g0<-180: gi+=360
        return g.p(t,pose,gira=gi,dobla=an*.55,vuelca=-an*.45,**k)
_F=dict(indice=0,medio=0,anular=0,menique=0,yema=0,saluda=0)
POSES=dict(relajada=dict(_F,dedos=14,medio=4,anular=10,menique=15,abre=3,pulgar=12),abierta=dict(_F,dedos=-5,abre=11,pulgar=-6),puno=dict(_F,dedos=86,pulgar=64,abre=0),senala=dict(_F,dedos=80,indice=-80,pulgar=52,abre=0),
 uno=dict(_F,dedos=84,indice=-86,pulgar=60,abre=0),dos=dict(_F,dedos=84,indice=-86,medio=-86,pulgar=66,abre=7),tres=dict(_F,dedos=-4,menique=96,pulgar=88,abre=8),pinza=dict(_F,dedos=34,indice=8,medio=14,anular=26,menique=30,pulgar=44,abre=1),toma=dict(_F,dedos=44,pulgar=34,abre=5),
 susto=dict(_F,dedos=-9,abre=15,pulgar=-14,yema=-4),triste=dict(_F,dedos=30,medio=6,anular=10,menique=12,pulgar=26,abre=1),pecho=dict(_F,dedos=22,medio=4,anular=8,menique=10,pulgar=92,abre=3),llama=dict(_F,dedos=62,pulgar=8,abre=2),plana=dict(_F,dedos=4,abre=2,pulgar=4))
def constante(o,cortes):
    for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for kp in fc.keyframe_points: kp.interpolation='CONSTANT' if int(kp.co.x)+1 in cortes else 'LINEAR'
def visible(o,tramos):
    """tramos=[(desde,hasta)]: solo se ve en esos cuadros."""
    for q in[o]+list(o.children_recursive):
        n=bpy.context.scene.frame_end; fs={1}|{a for a,b in tramos}|{b+1 for a,b in tramos}
        for f in sorted(fs): q.hide_render=not any(a<=f<=b for a,b in tramos); q.keyframe_insert('hide_render',frame=f)
