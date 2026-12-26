"""La firma. Una pluma escribe sola: la espiral del orden (P19) se desenrolla en una rubrica; la tinta humeda madura en oro."""
from bloque_c import *
from nucleo import *
AJUSTES=dict(muestras=20,paso=2)
ESCRIBE,LEVANTA=10,172   # la punta toca el papel y lo deja
SONIDOS=[(ESCRIBE,'pen',.09,'largo'),(ESCRIBE+31,'pen',.08,'largo'),(ESCRIBE+62,'pen',.09,'largo'),(ESCRIBE+93,'pen',.08,'largo'),(ESCRIBE+124,'pen',.09,'largo')]   # la ultima termina al levantar la pluma
MM=.001
def trazo():
    """Puntos (mm) de la rubrica: espiral aurea que se abre, tres lazos que decrecen, y la rubrica que vuelve por debajo."""
    # una sola formula de principio a fin: el centro esta quieto (espiral) y luego avanza (lazos que se serenan)
    P=[]; cx=-34.; fin=-math.pi/2+2*math.pi*5.0
    for i in range(121):
        u=i/120; th=-math.pi/2+(fin+math.pi/2)*u; v=th/(2*math.pi)+.25   # vueltas
        if v<2.5: r=.95*math.exp(v*1.01); cx=-34; sx=1; av=0
        else: q=(v-2.5)/2.5; r=(8.4*(1-q)**.85+4.5); av=1
        k=0 if v<2.5 else min(1,(v-2.5)/.5); r=min(r,11.9); cx=-34+(0 if v<2.5 else 37*((v-2.5)/2.5)**.88); y0=2.2 if v<2.5 else 2.2-5.2*k*(1-(v-2.5)/2.5)-1.2*k
        P.append((cx+r*math.cos(th)*(1-.38*k)+(.30-.12*max(0,v-3))*k*r*math.sin(th),y0+r*math.sin(th)*(1+.18*k)))
    P+=[(12,-4.0),(20,-3.4),(29,-.4),(38,6.0),(45,11.2),(50.5,11.4),(50,6.8),(42,-2.0),(29,-10.2),(8,-15.2),(-14,-17.0),(-33,-15.6),(-43,-13.4),(-41,-11.6),(-30,-12.4),(-8,-14.6),(16,-17.0),(40,-16.4),(56,-12.4)]
    P=[Vector((*p,0)) for p in P]; R=[]
    for k in range(len(P)-1):   # Catmull-Rom centripeta
        a,b,c,d=P[max(0,k-1)],P[k],P[k+1],P[min(len(P)-1,k+2)]
        if k==0: a=2*b-c
        if k==len(P)-2: d=2*c-b
        t0=0;t1=t0+(b-a).length**.5;t2=t1+(c-b).length**.5;t3=t2+(d-c).length**.5
        for j in range(16):
            t=t1+(t2-t1)*j/16; A1=a*((t1-t)/(t1-t0))+b*((t-t0)/(t1-t0)); A2=b*((t2-t)/(t2-t1))+c*((t-t1)/(t2-t1)); A3=c*((t3-t)/(t3-t2))+d*((t-t2)/(t3-t2)); B1=A1*((t2-t)/(t2-t0))+A2*((t-t0)/(t2-t0)); B2=A2*((t3-t)/(t3-t1))+A3*((t-t1)/(t3-t1)); R.append(B1*((t2-t)/(t2-t1))+B2*((t-t1)/(t2-t1)))
    R.append(P[-1]); A=np.array([p[:2] for p in R]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))]; L=d[-1]; s=np.arange(0,L,.16); A=np.stack([np.interp(s,d,A[:,0]),np.interp(s,d,A[:,1])],1)
    k=np.hanning(15); k/=k.sum(); B=np.pad(A,((7,7),(0,0)),'edge'); A=np.stack([np.convolve(B[:,i],k,'valid') for i in(0,1)],1); return A*MM
def tiempos(A,f0,f1):
    """Ley de los dos tercios de la escritura humana: la mano frena en las curvas cerradas."""
    T=np.gradient(A,axis=0); a=np.unwrap(np.arctan2(T[:,1],T[:,0])); ds=np.hypot(T[:,0],T[:,1]); cu=np.abs(np.gradient(a))/ds; k=np.hanning(61); k/=k.sum(); cu=np.convolve(np.pad(cu,30,'edge'),k,'valid'); v=1/(cu+25)**.42; m=len(A); e=np.minimum(1,np.minimum(np.arange(m)+18,m-np.arange(m)+12)/90.)
    t=np.cumsum(ds/(v*e)); return f0+(t-t[0])/(t[-1]-t[0])*(f1-f0),a
def tinta(A,T,ang):
    N=len(A); g=np.random.default_rng(4); r=np.convolve(g.normal(size=N+40),np.hanning(41)/20,'valid'); w=(.26+.62*np.abs(np.sin(ang-math.radians(38)))**1.3)*MM*(1+.10*r[:N]); i=np.arange(N); w*=np.clip((i+6)/26,0,1)**.6*np.clip((N-i)/160,0.05,1)**.8
    n=np.stack([-np.sin(ang),np.cos(ang)],1); Q=np.linspace(-1,1,9); V=[];C=[]; at=[];bo=[]
    for k in range(N):
        for q in Q:
            p=A[k]+n[k]*w[k]*q*(1+.05*g.normal()*(abs(q)>.9)); V.append((p[0],p[1],.00002+(1-q*q)**.6*w[k]*.15+i[k]/N*.00006)); at.append(T[k]); bo.append(abs(q))
    m=len(Q)
    for k in range(N-1):
        for j in range(m-1): a=k*m+j; C.append((a,a+m,a+m+1,a+1))
    M,a=material('Tinta'); o=malla('Tinta',V,C,M,True); me=o.data
    for nom,d in(('T',at),('borde',bo)): x=me.attributes.new(nom,'FLOAT','POINT'); x.data.foreach_set('value',np.asarray(d,np.float32))
    ahora=a.valor(0); p=a.obj('Object'); fino=a.ruido(p,5200,3,.6); medio=a.ruido(p,900,4); edad=ahora-a.atrib('T'); b=a.atrib('borde')
    oro=a.rango(edad+(medio-.5)*46,34,62); seco=a.rango(edad,10,60)
    azul=a.mix(a.rango(b,.55,1),(.006,.010,.030),(.012,.030,.085)); col=a.mix(oro,azul,a.mix(medio,(1.0,.56,.16),(.90,.42,.09)))
    a.pon(Base_Color=col,Metallic=oro,Roughness=a.mix(oro,(.045,)*3,.11+fino*.13),Coat_Weight=(1-seco)*.15,Specular_IOR_Level=.35,Coat_Roughness=.03,Normal=a.bump(fino+medio*2,.00004,.12+oro*.45)); a.pon(Emission_Color=(1,.42,.10),Emission_Strength=a.rango(edad+(medio-.5)*46,30,46)*a.rango(edad+(medio-.5)*46,46,78,1,0)*.55)
    tr=a.nodo('ShaderNodeBsdfTransparent'); ms=a.nodo('ShaderNodeMixShader',{0:a.m('MULTIPLY',a.m('GREATER_THAN',edad,0),a.m('LESS_THAN',b+fino*.35,1.18))}); a.N.links.new(tr.outputs[0],ms.inputs[1]); a.N.links.new(a.b.outputs[0],ms.inputs[2]); a.sale(ms); return o,ahora
def torno(perf,m,nseg=72,nombre='Torno'):
    """Superficie de revolucion alrededor de +X. perf=[(x,radio)] en mm."""
    V=[(x*MM,r*MM*math.cos(2*math.pi*j/nseg),r*MM*math.sin(2*math.pi*j/nseg)) for x,r in perf for j in range(nseg)]; C=[(i*nseg+j,i*nseg+(j+1)%nseg,(i+1)*nseg+(j+1)%nseg,(i+1)*nseg+j) for i in range(len(perf)-1) for j in range(nseg)]; return malla(nombre,V,[c[::-1] for c in C],m,True)
def pluma():
    """Pluma estilografica en milimetros reales. Punta en el origen, eje +X, cara dorada hacia +Z."""
    P=bpy.data.objects.new('Pluma',None); bpy.context.scene.collection.objects.link(P); O=[]
    Lp=25; n=150; m=16; rad=5.0; hoyo=11.6; rh=.95
    def ancho(x): t=min(1,x/14.5); return .30+3.95*(t**1.25*(1-.18*(1-t)*4*t*.5))-(.32*math.sin(math.pi*min(1,max(0,(x-14.5)/9))) if x>14.5 else 0)
    def dentro(x): return .035 if x<hoyo-rh else (math.sqrt(max(0,rh*rh-(x-hoyo)**2)) if x<hoyo+rh else 0)
    def caida(x): return -.0045*max(0,9-x)**2   # la punta baja hacia el papel
    M,a=material('Oro18',Metallic=1.0); e=a.atrib('e'); u=a.atrib('u'); p=a.obj('Object'); lin=a.rango(a.m('ABSOLUTE',e-.80),.012,.035,1,0); lin2=a.rango(a.m('ABSOLUTE',e-.70),.006,.018,1,0); plat=a.m('MULTIPLY',a.rango(e,.70,.705,1,0),a.rango(u,.30,.302)); rol=a.m('SINE',e*26+a.m('SINE',u*46)*2.6); vol=a.m('MULTIPLY',a.rango(rol,.55,.85),plat*a.rango(u,.52,.56))
    g=lin+lin2*.8+vol*.8; r=a.ruido(a.vm('MULTIPLY',p,(400,4000,4000)),1,4,.6)
    a.pon(Base_Color=a.mix(g*.55,a.mix(plat,(1.0,.62,.24),(.90,.86,.80)),(.16,.08,.03)),Roughness=.13+r*.14+g*.15,Normal=a.bump(g*-1,.00005,.8))
    for l in(1,-1):
        V=[];C=[];E_=[];U=[]
        for i in range(n+1):
            x=Lp*i/n; w=ancho(x); d=min(dentro(x),w*.9)
            for j in range(m+1): y=d+(w-d)*j/m; V.append((x*MM,l*y*MM,(caida(x)-(rad-math.sqrt(max(0,rad*rad-y*y))))*MM)); E_.append(y/w); U.append(i/n)
        for i in range(n):
            for j in range(m): a_=i*(m+1)+j; f=(a_,a_+m+1,a_+m+2,a_+1); C.append(f if l>0 else f[::-1])
        o=malla('Plumin',V,C,M,True)
        for k,d in(('e',E_),('u',U)): x=o.data.attributes.new(k,'FLOAT','POINT'); x.data.foreach_set('value',np.asarray(d,np.float32))
        so=o.modifiers.new('S','SOLIDIFY'); so.thickness=.00034; so.offset=1 if l<0 else 1; b=o.modifiers.new('B','BEVEL'); b.width=.00007; b.segments=2; b.limit_method='ANGLE'; O.append(o)
    ir=mat('Iridio',(.75,.72,.68),.22,1); bpy.ops.mesh.primitive_uv_sphere_add(radius=.00036,segments=32,ring_count=16); o=bpy.context.object; o.data.shade_smooth(); o.scale=(1.2,.9,.8); o.location=(.00012,0,caida(0)*MM-.0002); poner(o,ir); O.append(o)
    eb=mat('Ebonita',(.012,.011,.011),.34)   # alimentador con sus laminas
    V=[];C=[]; q=20; K=170
    for i in range(K+1):
        x=4.5+20.5*i/K; t=(x-4.5)/20.5; w=.35+3.0*min(1,t*1.9)**.7; al=-.05+caida(x)-(.35*w**2/5) ; pr=.5+2.9*min(1,t*1.7)**.8; al2=1 if not(11<x<21) else (1 if (x*1.7)%1<.55 else .80)
        for j in range(q+1): a_=math.pi*j/q; V.append((x*MM,-w*al2*math.cos(a_)*MM,(al-.35-pr*al2*math.sin(a_))*MM))
    for i in range(K):
        for j in range(q): a_=i*(q+1)+j; C.append((a_,a_+1,a_+q+2,a_+q+1))
    O.append(malla('Alimentador',V,C,eb,True))
    rs,a=material('Resina',Base_Color=(.010,.008,.009),Roughness=.10,Coat_Weight=.5,Coat_Roughness=.03); p=a.obj('Object'); a.pon(Roughness=a.rango(a.ruido(p,260,5,.7),.45,.75,.07,.22)); an=mat('Anillo',(1.0,.62,.26),.16,1)
    O.append(torno([(20.2,3.2),(20.2,4.2),(20.6,4.75),(21.4,5.0),(22.2,4.98),(23,4.9),(28,4.75),(36,4.95),(44,5.6),(46,5.8),(46.4,5.8)],rs)); O.append(torno([(46.3,5.4),(46.4,6.05),(46.8,6.22),(47.8,6.22),(48.2,6.05),(48.3,5.4)],an)); O.append(torno([(20.0,3.0),(20.05,4.3),(20.4,4.95),(20.9,4.98),(21.2,4.7)],an))
    O.append(torno([(48.2,5.4),(48.25,6.1),(48.8,6.35),(60,6.7),(90,6.8),(120,6.2),(136,5.0),(141,3.4),(142.5,0.01)],rs))
    for o in O: o.parent=P
    return P
def construir(s,n):
    f0,f1=ESCRIBE,LEVANTA; A=trazo(); T,ang=tiempos(A,f0,f1); ti,ahora=tinta(A,T,ang)
    for f in(1,n): ahora.n.outputs[0].default_value=f; ahora.n.outputs[0].keyframe_insert('default_value',frame=f)
    for c in ahora.a.N.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in c.keyframe_points: k.interpolation='LINEAR'
    # papel de algodon: fibras, nubes y borde barbado
    M,a=material('Algodon',Roughness=.88); p=a.obj('Object'); fib=a.ruido(p,1900,5,.62,.6); gr=a.ruido(p,420,5,.62); hil=a.voro(a.vm('ADD',a.vm('MULTIPLY',p,(1,.35,1)),a.vm('SCALE',a.ruido(p,120,2,color=True),.012)),420,'DISTANCE_TO_EDGE')
    a.pon(Base_Color=a.mix(a.ruido(p,14,4),(.86,.80,.69),(.80,.72,.59)),Normal=a.bump(fib*.6+gr*1.1+a.rango(hil,0,.05,1,0)*.05,.00032,.85))
    V=[];C=[]; nx,ny=150,90
    for j in range(ny+1):
        for i in range(nx+1):
            x=(i/nx-.5)*.29; y=(j/ny-.5)*.170+.008; e=lambda q,k:noise.fractal(Vector((q*130,k,0)),.8,2,5)*.0011
            if i in(0,nx): x+=e(y,i)
            if j in(0,ny): y+=e(x,j+3)
            V.append((x,y,noise.noise(Vector((x*9,y*9,1)))*.0004*0-.00002+max(0,(abs(x)-.10))**2*.35))
    for j in range(ny):
        for i in range(nx): q=j*(nx+1)+i; C.append((q,q+1,q+nx+2,q+nx+1))
    h=malla('Papel',V,C,M,True); h.modifiers.new('S','SOLIDIFY').thickness=.0005
    plano(2,(0,.3,-.0012),pbr('wood_table_worn','2k',1.1,1.0,tinte=(.45,.32,.25),rug=.8)); modelo('brass_candleholders','1k',(-.16,.34,0),(0,0,.5)); modelo('book_encyclopedia_set_01','1k',(.22,.52,0),(0,0,-.2))
    P=pluma(); tip=lambda f:np.array([np.interp(f,T,A[:,0]),np.interp(f,T,A[:,1])])
    def mover(f):
        x,y=tip(f); L=lambda a,b:float(liso(np.array((f-a)/(b-a)))); baja=1-L(1,f0); sube=L(f1+2,f1+34); q=noise.noise_vector(Vector((f*.018,3,0))); az=math.radians(38+6*q.x+x*60); el=math.radians(50+3*q.y+8*sube)
        ex=Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el))); ez=Vector((0,0,1)); ez=(ez-ex*ez.dot(ex)).normalized(); ey=ez.cross(ex); M_=Matrix((ex,ey,ez)).transposed().to_4x4(); P.rotation_mode='QUATERNION'; P.rotation_quaternion=M_.to_quaternion()
        P.location=Vector((x,y,.00052))+Vector((.3,.25,1)).normalized()*(.012*baja)+ex*(.13*sube**1.3)+Vector((.02,.01,0))*sube
    cada_cuadro(mover)
    luz('SPOT',(-.62,.46,.30),25,(.008,-.002,0),.020,(1.0,.76,.48),angulo=math.radians(9.5),mezcla=1.0); key=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SPOT'); anima(key.data,'energy',[(1,25),(166,25),(212,13),(n,12)]); anima(key.data,'spot_size',[(1,math.radians(9.5)),(166,math.radians(9.5)),(214,math.radians(11.5)),(n,math.radians(11.5))]); mm=mat('Marco',(.02,.02,.02),.9); b=caja((.010,.010,.9),(-.42,.312,.3),mm,0); b.visible_camera=False; b.location.x+=.045; b.location.y+=.06; luz('AREA',(.5,-.1,.5),.2,(0,0,0),.5,(.5,.66,1.0)); re=luz('AREA',(-.1,.55,.34),.9,(0,0,.02),.30,(1.0,.80,.55),tam_y=.06); re.visible_glossy=False; anima(re.data,'energy',[(1,.9),(160,.9),(212,.22),(n,.22)]); cielo('lythwood_room',.05,visible=False)
    B=luz('AREA',(.02,.62,.60),1.5,(0,0,0),1.0,(1.0,.62,.24),tam_y=.10); B.visible_diffuse=False; anima(B.data,'energy',[(1,.04),(166,.04),(208,.85),(n,.85)])   # solo se ve reflejada en el oro y en la tinta humeda
    B2=luz('AREA',(0,.62,.60),0,(0,0,0),.17,(1.0,.80,.46),tam_y=.12); B2.visible_diffuse=False; anima(B2.data,'energy',[(1,0),(176,0),(194,1.9),(n,1.9)])   # destello que recorre la firma terminada
    for f in range(1,n+1): B2.location.x=-.44+.62*max(0,min(1,(f-182)/(n-182))); B2.keyframe_insert('location',frame=f)
    # la camara persigue la punta con retraso de mano; al final sube y abarca la firma
    c=camara((0,-.17,.08),(0,0,0),85,foco=.18,f=5.6); sx=[tip(f) for f in range(1,n+40)]; k=np.hanning(47); k/=k.sum(); S=np.array([[np.convolve(np.pad([q[i] for q in sx],23,'edge'),k,'valid')[f] for f in range(n)] for i in(0,1)]).T; prev=None
    for f in range(1,n+1):
        z=float(liso(np.array((f-138)/(222-138)))); t=tip(f); m1=Vector((S[f-1,0]*.92+.002,S[f-1,1]*.8+.004,.003)); m=m1.lerp(Vector((.0055,-.0035,0)),z); d=.205+(.325-.205)*z; el=math.radians(23+21*z); az=math.radians(-104+10*f/n); l=m+Vector((math.cos(el)*math.cos(az),math.cos(el)*math.sin(az),math.sin(el)))*d
        q=(m-l).to_track_quat('-Z','Y'); 
        if prev: q.make_compatible(prev)
        prev=q.copy(); c.location=l; c.rotation_quaternion=q; vis=q@Vector((0,0,-1)); pf=Vector((t[0],t[1],.001)).lerp(Vector((.0055,-.0035,0)),z); c.data.dof.focus_distance=(pf-l).dot(vis); c.data.dof.aperture_fstop=5.6+2.4*z
        c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_quaternion',frame=f); c.data.dof.keyframe_insert('focus_distance',frame=f); c.data.dof.keyframe_insert('aperture_fstop',frame=f)
    polvo(300,(0,.05,.06),(.4,.4,.12),.00012,(.004,.003,.003),(1,.9,.75))
