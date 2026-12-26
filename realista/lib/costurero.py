"""Costurero de madera que se abre en acordeon: base y dos pisos por lado, unidos por brazos de laton. Se despliega entero al tirar de la primera asa."""
from amiga import *
def costurero(e,loc,abre,tapas,W=.28,D=.150,h=.040,surtido=True,semilla=3):
    """abre=[(seg,0..1)] despliegue; tapas=[(seg,grados)] de las dos tapas; devuelve (padre, bandeja(piso,lado), asa_posicion(f))."""
    P=bpy.data.objects.new('Costurero',None); e.s.collection.objects.link(P); P.location=loc; mad=pbr('wood_table_worn','2k',3.4,1.,tinte=(1.15,.72,.44)); osc=pbr('wood_table_worn','2k',4.2,1.,tinte=(.70,.40,.24)); fie=mat('Terciopelo',(.105,.012,.016),.9); fie.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.7; br=bronce(.24,(.78,.54,.22)); t=.0046; B={}
    def vacio(n_): o=bpy.data.objects.new(n_,None); e.s.collection.objects.link(o); o.parent=P; return o
    def pon(o,pa): o.parent=pa; return o
    def cajon(k,l):   # k piso, l lado (0 la base entera)
        w=W if l==0 else W/2-.0006; cx=0 if l==0 else l*(W/4); q=vacio(f'Piso{k}{l}'); hh=h-.0008
        pon(caja((w,D,t),(cx,0,t/2),mad,.0008),q); pon(caja((w-2*t,D-2*t,.0012),(cx,0,t+.0006),fie,0),q)
        for s_ in(-1,1): pon(caja((w,t,hh),(cx,s_*(D/2-t/2),hh/2),mad,.0012),q); pon(caja((t,D,hh),(cx+s_*(w/2-t/2),0,hh/2),mad,.0012),q)
        for s_ in(-1,1): pon(caja((w+.0006,.0006,.0016),(cx,s_*(D/2),hh-.004),br,0),q)   # filete
        q['cx']=cx; q['w']=w; B[k,l]=q; return q
    cajon(0,0); [cajon(k,l) for k in(1,2) for l in(-1,1)]; T={}
    for l in(-1,1):   # tapas con bisagra en el borde de afuera
        q=bpy.data.objects.new('Tapa',None); e.s.collection.objects.link(q); q.parent=B[2,l]; q.location=(l*W/2,0,h); pon(caja((W/2-.0006,D+.003,.0070),(-l*W/4,0,.0036),osc,.002),q); pon(caja((W/2-.024,D-.024,.0014),(-l*W/4,0,.0074),mad,.0006),q); T[l]=q
        pon(torno([(0,.020),(.0045,.0195),(.0062,.0160),(.0050,.0120),(.0026,.0095),(.0034,.0070),(.0060,.0062),(0,.0062)],br,28),q).location=(-l*(W/2-.018),0,.0015)
    for s_ in(-1,1): pon(caja((W+.010,D+.010,.010),(0,0,-.0002),osc,.002),B[0,0]) if s_>0 else None
    [pon(torno([(0,-.012),(.008,-.012),(.0095,-.008),(.007,-.002),(.006,0)],br,24),B[0,0]).__setattr__('location',(sx*(W/2-.012),sy*(D/2-.012),0)) for sx in(-1,1) for sy in(-1,1)]
    for z in B[0,0].children: pass
    P.location=Vector(loc)+Vector((0,0,.012))
    # la primera asa: argolla de laton en el costado izquierdo del primer piso
    asa=bpy.data.objects.new('Asa',None); e.s.collection.objects.link(asa); asa.parent=B[1,-1]; asa.location=(-W/2-.0012,0,h*.56); pon(caja((.0022,.034,.018),(0,0,0),br,.0009),asa); an=[(-.0045-.0145*math.sin(a_),.0125*math.cos(a_),-.001) for a_ in np.linspace(0,math.pi,18)]
    import oficina as Of
    pon(Of.tubo(an,.0016,br),asa); [pon(torno([(0,-.003),(.0028,-.002),(.0028,.002),(0,.003)],br,16),asa).__setattr__('location',(-.0040,sy*.0125,-.001)) for sy in(-1,1)]
    nu=nudo(e,(0,-D/2-.0016,h*.50),.0060,(90,0,0),.7); pon(nu,B[0,0])
    # brazos
    a=W/4; R=math.hypot(a,h); BR=[]
    for k in(1,2):
        for l in(-1,1):
            for cara in(-1,1):
                for j in(0,1): o=caja((R+.008,.0016,.0062),(0,0,0),br,.0007); o.parent=P; BR.append((o,k,l,cara,j)); 
    for f in range(1,e.n+1):
        s_=e.curva(abre,f); x=a-2*a*s_; dx=a-x; dz=math.sqrt(max(0,R*R-x*x))-h; an_=e.curva(tapas,f)
        for k in(1,2):
            for l in(-1,1): q=B[k,l]; q.location=(l*k*dx,0,k*(h+dz)); q.keyframe_insert('location',frame=f)
        for l in(-1,1): T[l].rotation_euler=(0,math.radians(l*an_),0); T[l].keyframe_insert('rotation_euler',frame=f)
        for o,k,l,cara,j in BR:
            base=Vector((l*(k-1)*dx,0,(k-1)*(h+dz))); p0=base+Vector((l*(W/2-.012-j*.045),cara*(D/2+.0016+.0018*(k-1)),h*.55)); d=Vector((-l*x,0,h+dz)); c=p0+d/2; o.location=c; o.rotation_euler=(0,-math.atan2(d.z,d.x),0); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    for o in [z[0] for z in BR]+[q for k_,q in B.items() if k_!=(0,0)]+list(T.values()): e._lin(o)
    if surtido: _surtido(e,B,W,D,h,t,mad,br,semilla)
    M0=Matrix.Translation(P.location)
    def asa_en(f): s_=e.curva(abre,f); x=a-2*a*s_; dx=a-x; dz=math.sqrt(max(0,R*R-x*x))-h; return Vector(P.location)+Vector((-dx-W/2-.016,0,h+dz+h*.56-.001))
    return P,B,asa_en
def _copia(e,o):
    c=o.copy(); e.s.collection.objects.link(c)
    for h in o.children: d=h.copy(); e.s.collection.objects.link(d); d.parent=c
    return c
def _surtido(e,B,W,D,h,t,mad,br,semilla):
    """Todo en su sitio: carretes por color, botones por color, agujas en fila, ovillos, dedales, cinta y tijeras."""
    r=random.Random(semilla); pon=lambda o,q:(setattr(o,'parent',q),o)[1]; z0=t+.0013
    tonos=[(.42,.035,.035),(.55,.13,.05),(.66,.34,.07),(.60,.50,.20),(.20,.32,.10),(.06,.22,.20),(.05,.13,.30),(.13,.07,.26),(.34,.07,.20),(.70,.62,.50)]
    def div(q,cx,w,nx,ny):
        for i in range(1,nx): pon(caja((.0024,D-2*t,h*.62),(cx-w/2+t+(w-2*t)*i/nx,0,h*.31),mad,.0005),q)
        for j in range(1,ny): pon(caja((w-2*t,.0024,h*.62),(cx,-D/2+t+(D-2*t)*j/ny,h*.31),mad,.0005),q)
    # base: carretes de pie, del rojo al claro
    nx,ny=10,4
    for i in range(nx):
        for j in range(ny): c=carrete((0,0,0),.034,tonos[i],simple=False); c.parent=B[0,0]; c.location=(-W/2+t+.0135+(W-2*t-.027)*i/(nx-1),-D/2+t+.0352*(j+1)-.0004,z0+.0124); c.rotation_euler=(math.pi/2,0,0)
    # piso 1 izquierda: botones por color; derecha: agujas y dedales
    q=B[1,-1]; cx,w=q['cx'],q['w']; div(q,cx,w,3,3); cw,cd=(w-2*t)/3,(D-2*t)/3
    for i in range(3):
        for j in range(3):
            m0=boton(.0062,tonos[(i*3+j)%10],4)
            for k in range(15): c=m0 if k==0 else _copia(e,m0); c.parent=q; a=r.random()*6.28; ra=math.sqrt(r.random())*.0095; c.location=(cx-w/2+t+cw*(i+.5)+ra*math.cos(a)*1.15,-D/2+t+cd*(j+.5)+ra*math.sin(a)*1.25,z0+.0018+.0021*(k//4)); c.rotation_euler=(r.gauss(0,.16),r.gauss(0,.16),r.random()*6)
    q=B[1,1]; cx,w=q['cx'],q['w']; div(q,cx,w,1,2)
    for i in range(13): c=aguja(.050-.0016*i,.00055+.00002*(13-i)); c.parent=q; c.location=(cx-w/2+t+.012+.0088*i,-D/4+.022,z0+.0012); c.rotation_euler=(math.pi/2,0,0)
    for i in range(4): c=torno([(.0092,0),(.0096,.0006),(.0086,.012),(.0070,.0185),(.0035,.0212),(0,.0216)],br,36); c.parent=q; c.location=(cx-w/2+t+.018+.0285*i,D/4,z0)
    # piso 2 izquierda: ovillos; derecha: cinta y tijeras
    q=B[2,-1]; cx,w=q['cx'],q['w']; div(q,cx,w,3,3)
    for i in range(3):
        for j in range(3): o,_=ovillo(.0162,.0009,46,tonos[(i*3+j*2+2)%10],.0,semilla=5+i*3+j); o.parent=q; o.location=(cx-w/2+t+cw*(i+.5),-D/2+t+cd*(j+.5),z0+.0158)
    q=B[2,1]; cx,w=q['cx'],q['w']; tj=tijeras(.118); tj=tj[0]; tj.parent=q; tj.location=(cx+.022,-.018,z0+.005); tj.rotation_euler=(math.pi/2,0,math.radians(8)) 
    vs=[];fs=[]; N=520
    for i in range(N+1): a_=i/N*math.tau*8.5; ra=.0035+.0155*i/N; vs+=[(cx-w/2+.030+ra*math.cos(a_),.036+ra*math.sin(a_),z0),(cx-w/2+.030+ra*math.cos(a_),.036+ra*math.sin(a_),z0+.013)]
    fs=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(N)]; c=malla('Cinta',vs,fs,mat('CintaMetrica',(.70,.50,.13),.55),True); c.parent=q
