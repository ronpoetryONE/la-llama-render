"""La amiga: el mismo guante vivo, en mezclilla gastada, con una margarita bordada. Y sus cosas: cuadernillo y farol."""
from pano import *
from guante import Guante,forrar
def mezclilla(claro=(.40,.41,.40),azul=(.008,.021,.062)):
    """Sarga de indigo: diagonal de hilos, trama clara que asoma en cantos y nudillos."""
    M=mat('Mezclilla',azul,.80); N=M.node_tree; R=Red(N); b=N.nodes['Principled BSDF']; at=R.nodo('ShaderNodeAttribute',attribute_name='reposo'); V=at.outputs['Vector']; x=R.nodo('ShaderNodeSeparateXYZ'); R.une(V,x.inputs[0]); X,Y=x.outputs[0],x.outputs[1]
    k=5200; d=R.m('SINE',R.m('MULTIPLY',R.m('ADD',X,R.m('MULTIPLY',Y,.62)),k)); u=R.m('SINE',R.m('MULTIPLY',X,k*1.0)); es=R.nodo('ShaderNodeVectorMath',operation='MULTIPLY'); es.inputs[1].default_value=(1400,60,1400); R.une(V,es.inputs[0]); hi=R.ruido(es.outputs[0],1,2); h=R.m('ADD',R.m('MULTIPLY',d,.65),R.m('ADD',R.m('MULTIPLY',u,.25),R.m('MULTIPLY',hi,.8)))
    ge=R.nodo('ShaderNodeNewGeometry'); ga=R.m('MULTIPLY',R.rango(ge.outputs['Pointiness'],.54,.64),R.rango(R.ruido(V,60,4),.3,.65,.2,1)); la=R.rango(R.ruido(V,26,5),.50,.80,0,.24); tr=R.rango(R.m('ADD',R.m('MULTIPLY',d,-1),R.m('MULTIPLY',hi,.9)),.95,1.5,0,.6)
    g_=R.m('MAXIMUM',R.m('MAXIMUM',R.m('MULTIPLY',ga,.8),la),R.m('MULTIPLY',tr,.8)); mx=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(g_,mx.inputs[0]); mx.inputs[6].default_value=(*azul,1); mx.inputs[7].default_value=(claro[0]*.42,claro[1]*.52,claro[2]*.70,1); R.une(mx.outputs[2],b.inputs['Base Color'])
    bu=R.nodo('ShaderNodeBump'); bu.inputs['Distance'].default_value=.00035; bu.inputs['Strength'].default_value=.6; R.une(h,bu.inputs['Height']); R.une(bu.outputs[0],b.inputs['Normal']); b.inputs['Sheen Weight'].default_value=.06; b.inputs['Specular IOR Level'].default_value=.22; return M
class Amiga(Guante):
    def _bordado(g,brillo=1.0):
        """Una margarita bordada a mano en el dorso, con dos hojas."""
        c=(.001,.046); L=[]
        for i in range(11):
            a=i*math.tau/11+.12*math.sin(i*5); r=.0125*(1+.09*math.sin(i*3.1))
            for o in(-.13,0,.13): L.append(('Petalo',[(c[0]+(.0042+(r-.0042)*t)*math.cos(a+o*math.sin(math.pi*min(1,.15+t*.85))),c[1]+(.0042+(r-.0042)*t)*math.sin(a+o*math.sin(math.pi*min(1,.15+t*.85)))) for t in np.linspace(0,1,7)],.00042))
        for i in range(3): r=.0010+.0011*i; L.append(('Centro',[(c[0]+r*math.cos(t),c[1]+r*math.sin(t)) for t in np.linspace(0,math.tau,14)],.00055))
        tl=[(c[0]-.0035*math.sin(t*2.2)*1.0,c[1]-.013-.052*t) for t in np.linspace(0,1,40)]; L.append(('Tallo',tl,.00042))
        for t0,s_ in((12,1),(22,-1)):
            p=tl[t0]; [L.append(('Tallo',[(p[0]+s_*(.0125*t)*math.cos(.6+o*math.sin(math.pi*t)),p[1]+(.0125*t)*math.sin(.6+o*math.sin(math.pi*t))) for t in np.linspace(0,1,10)],.00036)) for o in(-.32,-.1,.1,.32)]
        M=dict(Petalo=mat('HiloBlanco',(.80,.76,.66),.55,emision=(1,.86,.62),fuerza=.05),Centro=mat('HiloAmarillo',(.85,.50,.08),.5,emision=(1,.5,.1),fuerza=.25),Tallo=mat('HiloVerde',(.13,.26,.09),.55))
        for k,m in M.items():
            vs,fs=[],[]
            for q,P,r in L:
                if q!=k: continue
                P=[g._sobre(p,1) for p in P]; P=[z for z in P if z[0]]; v,f=g.cose(P,paso=.0019,largo=.0022,r=r,alto=.00012); fs+=[tuple(i+len(vs) for i in z) for z in f]; vs+=v
            g.pega(vs,fs,m,'Bordado'+k)
def amiga(e,**k):
    k.setdefault('nombre','Amiga'); k.setdefault('esc',.95); k.setdefault('puntadas',.55); g=Amiga(e.s,e.n,**k); g.e=e; e.__dict__.setdefault('guantes',[]).append(g); g.o.data.materials[0]=forrar(mezclilla(),g.vbr); return g
def rotulo(texto,alto,m,loc=(0,0,0),padre=None,ancho=None,giro=0):
    """Texto impreso, plano sobre un papel (mira a +z)."""
    c=bpy.data.curves.new('Rotulo','FONT'); c.body=texto; c.font=bpy.data.fonts.load(os.path.join(RAIZ,'lib','datos','cormorant.ttf'),check_existing=True); c.size=alto; c.align_x='CENTER'; c.extrude=.00004; c.offset=.00012; c.materials.append(m); o=bpy.data.objects.new('Rotulo',c); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(0,0,math.radians(giro)); o.parent=padre; return o
def cuadernillo(e,loc,rot=0,a=.120,l=.170,abre=None,linea=None,titulo=('La Expiación','W. Cleon Skousen')):
    """Un discurso fotocopiado y grapado, muy leido. abre=[(seg,0..1)]. linea=(seg0,seg1): un renglon se enciende de oro. Lomo en x=0, cubierta hacia +x. Devuelve (padre, punto(u,v) del renglon)."""
    q=bpy.data.objects.new('Cuadernillo',None); e.s.collection.objects.link(q); q.location=loc; q.rotation_euler=(0,0,math.radians(rot)); q.rotation_mode='XYZ'; rnd=random.Random(12); ti=mat('Impreso',(.008,.006,.005),.7)
    def papel(col,n_): 
        M=mat(n_,col,.8); R=Red(M.node_tree); b=M.node_tree.nodes['Principled BSDF']; t=R.nodo('ShaderNodeTexCoord'); mx=R.nodo('ShaderNodeMix',data_type='RGBA'); R.une(R.rango(R.ruido(t.outputs['Object'],22,6),.35,.7),mx.inputs[0]); mx.inputs[6].default_value=(*col,1); mx.inputs[7].default_value=(col[0]*.78,col[1]*.70,col[2]*.58,1); R.une(mx.outputs[2],b.inputs['Base Color']); return M
    pa,cu=papel((.74,.68,.56),'PapelLibro'),papel((.60,.50,.36),'Cubierta')
    def hoja_(m,z,al,sem,nx=16):   # hoja que nace en el lomo y se comba un poco
        V=[((i/nx)*a,(j/8-.5)*l,z+al*math.sin(math.pi*min(1,i/nx*1.15))*(1-.35*i/nx)+.0006*noise.noise(Vector((i*.4,j*.5,3)))) for j in range(9) for i in range(nx+1)]; return malla('Hoja',V,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(8) for i in range(nx)],m,True)
    zt=lambda x,z,al:z+al*math.sin(math.pi*min(1,x/a*1.15))*(1-.35*x/a)
    TX=("Estas cosas habló Jesús, y levantados los ojos al cielo, dijo: Padre, la hora es llegada; glorifica á tu Hijo, para que también tu Hijo te glorifique á ti.","Esta empero es la vida eterna: que te conozcan el solo Dios verdadero, y á Jesucristo, al cual has enviado.","","*","","Jesús le dice: Yo soy el camino, y la verdad, y la vida: nadie viene al Padre, sino por mí.","Si me conocieseis, también á mi Padre conocierais: y desde ahora le conocéis, y le habéis visto.")   # Juan 17 y 14, Reina-Valera 1909
    def linea_(t,x,y,z,m,tam=.0058):
        c=bpy.data.curves.new('Linea','FONT'); c.body=t; c.font=bpy.data.fonts.load(os.path.join(RAIZ,'lib','datos','cormorant.ttf'),check_existing=True); c.size=tam; c.extrude=.00003; c.offset=.00006; c.materials.append(m); o=bpy.data.objects.new('Linea',c); e.s.collection.objects.link(o); o.location=(x,y,z); return o
    def texto(z,desde=0):
        import textwrap; q_=bpy.data.objects.new('Texto',None); e.s.collection.objects.link(q_); R_=[]; 
        for t in TX: R_+=(textwrap.wrap(t,46) or ['']) if t!='*' else ['*','*']
        for r_,t in enumerate(R_[desde:]+[]):
            if t and t!='*': linea_(t,.012,l/2-.022-r_*.0082,z,ti).parent=q_
        return q_,[l/2-.022-(r_-desde)*.0082 for r_,t in enumerate(R_) if t=='*']
    izq=bpy.data.objects.new('Tapa',None); e.s.collection.objects.link(izq); izq.parent=q; izq.location=(0,0,.0058); base=[]
    for i in range(6): o=hoja_(pa if i<5 else pa,.0006+.0006*i,.0012*(i/5),i); o.parent=q; base.append(o)
    b0=hoja_(cu,.0002,.0,9); b0.parent=q; t2,yo=texto(.0036+.0012+.0008); t2.parent=q
    # tapa y primeras hojas: giran juntas alrededor del lomo
    for i in range(4): o=hoja_(cu if i==3 else pa,.0004*i,.0,20+i); o.parent=izq
    fr=bpy.data.objects.new('Frente',None); e.s.collection.objects.link(fr); fr.parent=izq; fr.location=(0,0,.0022)
    rotulo(titulo[0],.0165,ti,(a/2,.030,0),fr); rotulo(titulo[1],.0088,ti,(a/2,-.030,0),fr); 
    for y in(.022,-.016): hilo_=caja((.05,.0004,.0002),(a/2,y,0),ti,0); hilo_.parent=fr
    for y in(-.05,.05): o=caja((.0010,.010,.0008),(.0035,y,.0002),mat('Grapa',(.6,.6,.6),.3,1),0); o.parent=fr
    ma=caja((.0012,.030,.0004),(a*.8,0,0),mat('Doblez',(.45,.36,.25),.8),0); ma.parent=fr; ma.rotation_euler=(0,0,.7); ma.location=(a*.955,l*.455,0)
    if abre: e.mueve(izq,rot=[(t,(0,-176*u,0),*m) for t,u,*m in abre])
    y=yo[0]; mo=mat('RenglonOro',(.03,.02,.014),.5,emision=(1,.27,.02),fuerza=0)
    for t,yy in zip(('Conozco a Dios, por lo tanto','puedo conocer quién soy.'),yo): linea_(t,.012,yy,.0058,mo,.0068).parent=q
    sa=mo.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    if linea: e.valor(sa,'default_value',[(e.ini,0),(linea[0],0),(linea[1],1.5,'e')])
    from mathutils import Matrix
    return q,(lambda u,z=.012:tuple(Vector(loc)+Matrix.Rotation(math.radians(rot),3,'Z')@Vector((.012+(a-.024)*u,y,z))))
def maleta(loc=(0,0,0),rot=0,w=.190,p=.075,h=.125,color=(.115,.045,.016),etiqueta='LONDRES'):
    """Maleta de viaje de los anos treinta, a tamano de un guante: cuero cosido, cantoneras y cierres de laton, asa. De pie; el frente mira a -y."""
    import oficina as Of
    cu=Of.cuero(color,.42,260,'CueroMaleta',.45,.8,14); os_=Of.cuero((.045,.017,.008),.45,300,'CueroOscuro',.4,.6,16); br=bronce(.26,(.72,.50,.20)); hi=mat('HiloMaleta',(.62,.48,.28),.6); L=[]; m=p/2
    L.append(caja((w,p*.60,h),(0,p*.20,h/2),cu,.007)); L.append(caja((w,p*.385,h),(0,-p*.305,h/2),cu,.007)); L.append(caja((w-.004,p-.004,h-.004),(0,0,h/2),os_,.006))
    for sx in(-1,1):
        for sz in(0,1):   # cantoneras
            for sy in(-1,1): L.append(caja((.022,.022,.022),(sx*(w/2-.0098),sy*(m-.0098),.0098+sz*(h-.0196)),os_,.0065))
        x=sx*w*.27; L+=[caja((.013,p+.0022,h+.0022),(x,0,h/2),os_,.004),caja((.020,.0035,.016),(x,-m-.0018,h*.80),br,.0012),caja((.0145,.0036,.0105),(x,-m-.0022,h*.80),mat('Hueco',(.02,.012,.008),.7),.0006),caja((.002,.0032,.012),(x,-m-.0034,h*.80),br,.0005)]
    A=[(-.030,-.0,h+.001),(-.029,0,h+.012),(-.018,0,h+.019),(0,0,h+.021),(.018,0,h+.019),(.029,0,h+.012),(.030,0,h+.001)]; L.append(Of.tubo(A,.0042,os_)); L+=[caja((.012,.012,.004),(s*.030,0,h+.002),br,.001) for s in(-1,1)]
    vs=[];fs=[]
    for y in(-m-.0004,):   # pespunte del frente
        for a,b in(((-w/2+.006,.006),(w/2-.006,.006)),((-w/2+.006,h-.006),(w/2-.006,h-.006)),((-w/2+.006,.006),(-w/2+.006,h-.006)),((w/2-.006,.006),(w/2-.006,h-.006))):
            k=int(math.hypot(b[0]-a[0],b[1]-a[1])/.0052)
            for i in range(k):
                u=(i+.5)/k; q=(mezcla(a[0],b[0],u),mezcla(a[1],b[1],u)); hz=a[1]==b[1]; dx,dz=(.0016,.00035) if hz else (.00035,.0016); n0=len(vs); vs+=[(q[0]-dx,y-.0002,q[1]-dz),(q[0]+dx,y-.0002,q[1]-dz),(q[0]+dx,y-.0002,q[1]+dz),(q[0]-dx,y-.0002,q[1]+dz)]; fs.append((n0,n0+1,n0+2,n0+3))
    L.append(malla('Pespunte',vs,fs,hi,False)); pa=mat('Etiqueta',(.62,.52,.36),.8); t=caja((.052,.0006,.026),(.004,-m-.0008,h*.42),pa,0); t.rotation_euler=(0,math.radians(5),0); L.append(t)
    r=rotulo(etiqueta,.0105,mat('TintaEt',(.16,.022,.014),.7),(.004,-m-.0014,h*.42-.0030)); r.rotation_euler=(math.pi/2,math.radians(5),0); L.append(r)
    return Of.grupo('Maleta',L,loc,(0,0,math.radians(rot)))
def en_mano(e,o,fn,t0,t1,fin,rot_fin,antes=None):
    """o sigue fn(cuadro)->(posicion, giro en grados) de t0 a t1 y despues queda apoyado en fin."""
    o.rotation_mode='XYZ'
    for f in range(1,e.n+1):
        if f<e.f(t0) and antes: p,r=antes
        elif f<e.f(t1): p,r=fn(f)
        else: p,r=fin,rot_fin
        o.location=p; o.rotation_euler=[math.radians(v) for v in r]; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    e._lin(o); return o
