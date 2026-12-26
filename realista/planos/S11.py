from cosas import *
AJUSTES=dict(muestras=24)
SONIDOS=[(102.56,'aguja_roce',.45,'A4'),(104.88,'hilo_ovillo_reves',.5),(107.46,'cuerdas_suben',.35),(108.92,'acorde_puerta',.5),(109.90,'puntada',.6,'D5'),(111.02,'cuero',.45),(112.30,'orden',.7,'D3'),(112.88,'cuero_mesa',.55)]
def construir(s,n):
    """Lo contrario: una aguja baja por el hilo, el ovillo devuelve todo, la luz de arriba crece y las piezas se ordenan de un golpe."""
    e=Escena(s,n); taller(e,relleno=.55); F=e.f; O=Vector((.34,.02,.045)); X0=60.
    P=subida(e,tuple(O+Vector((.03,.035,-.0435)))); hv,pt=hilo_vivo(e,P,.0010,.25,[(103.45,.60,104.75,0)],.02,8)
    # la aguja baja por el hilo, de la puerta a la mesa
    ag=aguja(.15,.0021,mat('AceroCal',(.95,.86,.72),.27,1,emision=(1,.62,.28),fuerza=.10)); ag.rotation_mode='QUATERNION'; ys=np.array([q[1] for q in P]); inv=lambda y:float(np.interp(y,ys,np.linspace(0,1,len(P)))); K=[(102.3,4.25),(102.50,4.25),(102.62,4.03,'f'),(103.20,3.88,'l'),(103.45,3.28,'e'),(104.75,.06,'l')]; Lz=luz('POINT',(0,0,0),0,tam=.02,color=(1,.62,.28)); Lz.visible_camera=False
    C=Vector((.10,-.06,.20))   # donde se queda, de pie, delante de todos
    for f in range(1,n+1):
        t=e.ini+(f-1)/24; u=inv(e.curva(K,f)); p=pt(max(0,u)); d=(pt(min(1,max(0,u)+.02))-pt(max(0,u-.02)))
        a=p+Vector((.004,0,.013)); q=Vector((0,0,1)).rotation_difference(d.normalized() if d.length>1e-6 else Vector((0,1,0)))
        if t>104.6:
            v=suave((t-104.6)/.45); v2=suave((t-105.0)/1.6); r=.075; w=(t-104.88)*5.2; a2=O+Vector((r*math.cos(w),r*math.sin(w),.02+.05*v2)); a=a.lerp(a2,v).lerp(C+Vector((0,0,.105+.004*math.sin(t*2.1))),suave((t-106.4)/.9)); q=q.slerp(Quaternion((0,0,1),w+1.57)@Quaternion((0,1,0),math.radians(38)),v).slerp(Quaternion((0,0,1),t*.9)@Quaternion((1,0,0),math.radians(180+5*math.sin(t*1.7))),suave((t-106.4)/.9))
        ag.location=a; ag.rotation_quaternion=q; ag.keyframe_insert('location',frame=f); ag.keyframe_insert('rotation_quaternion',frame=f); Lz.location=a+Vector((-.05,-.09,.05)); Lz.data.energy=(1.0 if t<104.8 else .5) if 102.5<t<109.6 else 0; Lz.keyframe_insert('location',frame=f); Lz.data.keyframe_insert('energy',frame=f)
    e._lin(ag); e._lin(Lz); visible(ag,[(F(102.52),F(109.62)-1)])
    # el ovillo gira al reves y suelta vueltas que quedan en el aire, como orbitas
    ov,cu=ovillo(.045,.0011,190,(.70,.36,.10),.05,loc=tuple(O))
    for f in range(1,n+1): t=e.ini+(f-1)/24; k=max(0,t-104.88); ov.rotation_euler=(.4,.2,1.0-(9.*k-1.1*k*k if k<4.0 else 18.4)); z=1-.72*suave(k/2.6); ov.scale=(z,)*3; ov.location=O+Vector((0,0,-(1-z)*.045)); [ov.keyframe_insert(c,frame=f) for c in('rotation_euler','scale','location')]
    e._lin(ov); N=9; pts=110; T=np.zeros((n,N,pts,3)); rn=np.random.default_rng(5); ej=[(rn.uniform(-.5,.5),rn.uniform(-.5,.5),rn.uniform(0,6.28)) for _ in range(N)]
    for f in range(n):
        t=e.ini+f/24; k=t-104.88
        for i in range(N):
            a=max(0,min(1,(k-.09*i)/1.5)); a=1-(1-a)**2.2; r=.044+(.055+.020*i)*a; w=np.linspace(0,math.tau*.985,pts)+ej[i][2]-k*(3.2-.22*i); tx,ty=ej[i][0]*a,ej[i][1]*a; B=np.stack([r*np.cos(w),r*np.sin(w),r*(tx*np.cos(w)+ty*np.sin(w))+.004*a*np.sin(w*5+k*4+i)],1); c=np.array(O)*(1-a)+np.array(C+Vector((0,.02,.0)))*a if k>1.5 else np.array(O)+np.array((0,0,.10*a)); g=suave((k-1.5)/.9); c=np.array(O)+np.array((0,0,.10*a)); c=c*(1-g)+np.array(C+Vector((0,.0,.03)))*g; h=suave((k-1.62)/.95); an=math.pi*i/N+k*.35; z=np.linspace(0,math.tau,pts)+ej[i][2]; E_=np.stack([.118*np.cos(z)*math.cos(an),.118*np.cos(z)*math.sin(an),.118*np.sin(z)],1); T[f,i]=(B+c)*(1-h)+(E_+np.array(C+Vector((0,0,.03))))*h
    mh=mat_hebra((.80,.42,.12),.9,.006,1.0); tb=[tubo(e,T[:,i],.00085,mh,'Orbita') for i in range(N)]; [visible(o,[(F(104.88),F(109.62)-1)]) for o in tb]
    e.valor(e.luz_puerta.data,'energy',[(102.3,60),(108.80,60),(108.94,240,'e'),(109.6,210),(110.8,120),(112.2,120),(112.32,210,'e'),(114.1,150)])
    ba=luz('SPOT',(.45,3.5,2.0),0,(.05,-.02,.10),.10,(1,.68,.36),angulo=math.radians(24),mezcla=.7); e.valor(ba.data,'energy',[(102.3,0),(108.80,0),(108.96,420,'e'),(110.7,300),(110.8,130),(112.24,130),(112.32,300,'e'),(114.1,200)])
    # el ojo de la aguja: su luz lo atraviesa y se lleva el hilo
    G=Vector((0,60,20)); a2=aguja(.062,.0011); a2.location=G-Vector((0,0,.0546)); visible(a2,[(F(109.62),F(110.80)-1)]); co=lambda f:(lambda k:G+Vector((.0006*math.sin(k*9)-.000,-.030*k-.0002*0,.0011*math.sin(k*5))))((F(109.92)-f)/24*3.2)
    al,_=alma(e,lambda f:tuple(co(f)),.27,energia=.008,fuerza=lambda f:1.+1.6*math.exp(-abs(f-F(109.92))/3) if F(109.62)<=f<F(110.80) else 0.,cola=1.4,brillo=9)
    H=np.zeros((n,40,3)); 
    for f in range(1,n+1):
        p=co(f); H[f-1]=[tuple(p+Vector((.0004*math.sin(i*.5+f*.2)*min(1,i/8),-.0016*i,.0006*math.sin(i*.33+f*.13)*min(1,i/8)))) for i in range(40)]
    hh=tubo(e,H,.00030,mat_hebra((.70,.36,.10),.12,.0016,.06),'Enhebra'); visible(hh,[(F(109.62),F(110.80)-1)])
    for w_,l_,c_ in((.30,(-.13,.05,.09),(.62,.76,1)),(.12,(.12,.07,-.02),(1,.66,.34))): L=luz('AREA',tuple(G+Vector(l_)),0,tuple(G),.05,c_); L.visible_camera=False; e.valor(L.data,'energy',[(102.3,0),(109.6,0),(109.62,w_,'h'),(110.78,w_),(110.80,0,'h')])
    fo=plano(3,tuple(G+Vector((0,1.4,0))),mat('FondoCal',(.10,.05,.02),1,emision=(1,.42,.14),fuerza=.012)); fo.rotation_euler=(math.pi/2,0,0); visible(fo,[(F(109.62),F(110.80)-1)])
    # las piezas: se levantan, flotan sin orden, se alinean de golpe y caen sobre el patron
    pa=patron((-.02,-.05,.0004)); L=moldes_guante(); rd=random.Random(12); Q=Vector((-.02,-.05,0))
    for i,(o,((x,y),a)) in enumerate(zip(L,SITIOS)):
        p0=Q+Vector((x+rd.uniform(-.07,.07)-.05*(i==0),y+rd.uniform(-.06,.05),.002+.002*i)); r0=a+rd.uniform(-70,70); up=Q+Vector((x*1.1+rd.uniform(-.05,.05),y*.8+rd.uniform(-.04,.04),.13+rd.random()*.09)); al_=Q+Vector((x,y,.10)); fi=Q+Vector((x,y,.0020)); r1=(rd.uniform(-60,60),rd.uniform(-60,60),r0+rd.uniform(-60,60)); r2=tuple(v+rd.uniform(-25,25) for v in r1); d=.03*i
        e.mueve(o,loc=[(102.3,tuple(p0)),(111.00,tuple(p0)),(111.45+d,tuple(up),'f'),(112.18,tuple(up+Vector((rd.uniform(-.015,.015),rd.uniform(-.01,.01),.018)))),(112.31,tuple(al_),'e'),(112.72,tuple(al_+Vector((0,0,.006)))),(112.88+.012*i,tuple(fi),'i')],rot=[(102.3,(0,0,r0)),(111.0,(0,0,r0)),(111.5+d,r1,'f'),(112.18,r2),(112.31,(0,0,a),'e'),(114.1,(0,0,a))]); visible(o,[(F(110.80),n)])
    visible(pa,[(F(110.80),n)]); polvareda(e,F(112.90),(-.02,-.05,.004),n=120,fuerza=.30,semilla=3); 
    e.camara([(102.3,dict(ve=(),mira=lambda f:pt(inv(min(4.06,e.curva(K,f))))+Vector((0,0,.01)),l=(.25,3.50,1.10),m=(.455,3.95,.985),l2=(.29,3.36,.98),m2=(.455,3.86,.93),lente=48,f=4.5,foco=(.45,4.0,1.02),foco2=(.45,3.84,.92))),
     (103.45,dict(ve=(),curva='l',mira=lambda f:pt(inv(e.curva(K,f)))+Vector((0,.03,.03)),l=(.27,2.55,.80),m=(.455,3.30,.66),l2=(.10,-.46,.15),m2=(.33,.05,.05),lente=32,f=4.0,foco=(.455,3.2,.62),foco2=(.33,.0,.05))),
     (104.80,dict(ve=(),l=(.12,-.42,.13),m=(.31,.02,.075),l2=(.02,-.50,.16),m2=(.20,.0,.15),lente=36,lente2=30,f=4.0,foco=(.33,.0,.07),foco2=(.12,-.05,.18))),
     (107.40,dict(ve=(),l=(.02,-.58,.05),m=(.18,.4,.30),l2=(.03,-.52,.05),m2=(.19,.4,.33),lente=26,f=4.5,foco=(.10,-.06,.20))),
     (109.62,dict(ve=(),l=tuple(G+Vector((.017,-.034,.007))),m=tuple(G),l2=tuple(G+Vector((.010,-.032,.005))),lente=60,f=16,foco=tuple(G))),
     (110.80,dict(ve=(),l=(-.02,-.66,.30),m=(-.02,-.02,.105),l2=(-.02,-.34,.50),m2=(-.02,-.045,.0),lente=30,lente2=32,f=4.0,foco=(-.02,-.05,.10),foco2=(-.02,-.05,.01),pausa=(.42,.72)))])
