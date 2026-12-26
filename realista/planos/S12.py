from cosas import *
import P20
from bloque_c import cada_cuadro
AJUSTES=dict(muestras=24)
SONIDOS=[(114.42,'libro_abre',.4),(116.32,'laton_pone',.45,'A4'),(117.08,'laton_cae',.35),(118.22,'orden',.7,'D3'),(119.68,'cuero_mesa',.55),(120.86,'pisadas_hilo',.4)]
def construir(s,n):
    """Las Escrituras: las letras flotan revueltas. De la nada, nada. «Organizo»: cada letra cae en su renglon; y el guante vuelve, entero, de pie."""
    e=Escena(s,n); taller(e,relleno=.55); F=e.f
    P20.ORDEN=F(118.22)-37; P20.ASIENTA=F(118.22)+4; pl,mv=P20.libro(s); pl.rotation_euler=(0,0,math.radians(-7)); pl.location=(-.10,.0,0); cada_cuadro(mv); bpy.context.view_layer.update(); w=lambda x,y,z:pl.matrix_world@Vector((x,y,z)); T1,T2=(1,F(116.16)-1),(F(117.62),F(118.92)-1)
    for o in pl.children_recursive: visible(o,[T1,T2])
    sl=luz('SPOT',(-1.1,.75,.62),0,(-.08,.02,0),.018,(1,.76,.48),angulo=math.radians(19),mezcla=.4); e.valor(sl.data,'energy',[(114.1,20),(114.36,20),(114.48,150,'e'),(116.15,150),(116.16,0,'h'),(117.61,0),(117.62,110,'h'),(118.12,110),(118.24,330,'e'),(118.9,240),(118.92,0,'h')])
    # de la nada, nada: el truco del vaso, y debajo no hay nada
    cp=centrada(suelta(modelo('brass_goblets','2k'),'brass_goblet_01'),.52,True); cp.visible_shadow=True; h=cp['h']/2; V=Vector((-.06,-.10,0))
    e.mueve(cp,loc=[(114.1,tuple(V+Vector((0,0,h)))),(116.86,tuple(V+Vector((0,0,h)))),(117.08,tuple(V+Vector((.015,.01,h+.115))),'f'),(117.7,tuple(V+Vector((.022,.01,h+.122))))],rot=[(114.1,(0,0,20)),(116.86,(0,0,20)),(117.10,(0,28,24),'f'),(117.7,(0,34,24))]); visible(cp,[(F(116.16),F(117.62)-1)])
    ag=aguja(.12,.0017,mat('AceroCal',(.95,.86,.72),.27,1,emision=(1,.62,.28),fuerza=.10)); K=[(114.1,(.20,-.16,.28)),(116.16,(.20,-.15,.27)),(116.34,tuple(V+Vector((.030,-.010,2*h+.004))),'e'),(116.50,tuple(V+Vector((.060,-.02,2*h+.05))),'f'),(116.90,tuple(V+Vector((.10,-.03,2*h+.02)))),(117.08,tuple(V+Vector((.13,-.03,2*h+.115))),'f'),(117.6,tuple(V+Vector((.135,-.03,2*h+.12))))]
    e.mueve(ag,loc=K,rot=[(114.1,(0,30,0)),(116.16,(0,34,0)),(116.34,(0,24,0),'e'),(116.7,(0,40,0)),(117.08,(0,62,0),'f'),(117.6,(0,58,0))]); visible(ag,[(F(116.16),F(117.62)-1)])
    hh=e.soga(lambda f:tuple(ag.matrix_basis@Vector((0,0,.105)) if 0 else Vector(e.curva(K,f))+Vector((.075,0,.085))),lambda f:(.55,.25,.55),.62,k=24,radio=.0007,nombre='HiloAguja'); visible(hh,[(F(116.16),F(117.62)-1)])
    # vuelve: el hilo lo rodea en espiral, se cierra y cae de pie
    g=e.guante(loc=(-.06,-.03,.26),semilla=15); g.K['gira']=[(1,20.,'s')]; g.K['dedos']=[(1,50.,'s')]
    g.p(119.12,'puno',brillo=2.4,gira=150,z=.25,ant=8,dur=1); g.a(119.50,'abierta',gira=360,z=.24,ant=6,dur=0); g.p(119.68,'puno',z=-.012,gira=372,dobla=14,brillo=2.2,ant=4,dur=1); g.p(119.98,'abierta',z=.02,dobla=-8,brillo=1.8,hincha=.35,ant=4); g.a(120.25,'relajada',z=.012,hincha=0,rueda=14,gira=350,brillo=1.3); g.a(120.6,rueda=-12,gira=372,dedos=4); g.a(121.7,rueda=8)
    g.hornea(); es=estela(e,g,extra=[(119.14,70,1),(119.68,60,1)]); g.solo((119.14,120.52),mas=[es]); polvareda(e,F(119.68),(-.06,-.03,.002),n=130,fuerza=.42,semilla=4)
    N=150; T=np.zeros((n,N,3))
    for f in range(1,n+1):
        t=e.ini+(f-1)/24; k=(t-118.92); c=Vector(g.V[f-1].mean(0)); q=max(0,min(1,(k+.05)/.34)); r=mezcla(.24,.045,suave(q)); u=np.linspace(0,1,N); a=u*math.tau*4.2+k*17; T[f-1]=np.stack([c.x+r*np.cos(a)*(1-.25*u),c.y+r*np.sin(a)*(1-.25*u),c.z-.11+.24*u+.0*a],1)
    ti=tubo(e,T,.0008,mat_hebra((.80,.42,.12),1.2,.006,2.0),'Espiral'); visible(ti,[(F(118.92),F(119.20))])
    L=moldes_guante(); rd=random.Random(2)
    for i,o in enumerate(L):
        a=i*math.tau/6; e.mueve(o,loc=[(114.1,(-.06+.22*math.cos(a),-.03+.22*math.sin(a),.24+rd.uniform(-.08,.08))),(118.92,(-.06+.20*math.cos(a),-.03+.20*math.sin(a),.24+rd.uniform(-.06,.06))),(119.13,(-.06,-.03,.25),'e')],rot=[(114.1,(80,0,a*57)),(118.92,(80,rd.uniform(-50,50),a*57)),(119.13,(90,0,a*57+160),'e')],esc=[(114.1,1),(119.05,1),(119.14,.55,'e')]); visible(o,[(F(118.92),F(119.14)-1)])
    lg=luz('AREA',(-.55,-.55,.55),0,(-.06,0,.15),.25,(1,.80,.56)); lg.visible_camera=False; e.valor(lg.data,'energy',[(114.1,0),(116.14,0),(116.16,9,'h'),(117.61,9),(117.62,0,'h'),(118.9,0),(118.92,5,'h'),(119.12,5),(119.18,22,'e'),(119.7,8),(120.5,6),(120.52,0,'h')])
    # huellas: puntadas que caminan por el cuero
    Q=Vector((0,60,20)); from guante import cuero
    m=cuero((.0085,.0076,.0074),.36); B=[(-.09+.18*i/60,-.03) for i in range(60)]+[(.09,-.03+.30*i/90) for i in range(90)]+[(.09-.18*i/60,.27) for i in range(60)]+[(-.09,.27-.30*i/90) for i in range(90)]; c=pieza(B,m,.0036,.0011,.0030,semilla=8,nombre='Duna'); c.location=Q; bpy.context.view_layer.update(); bv=BVHTree.FromObject(c,bpy.context.evaluated_depsgraph_get()); mh=mat_hebra((.90,.55,.20),.55,.0022,.01); ho=mat('Hoyo',(.002,.002,.002),1); NP=22
    for i in range(NP):
        y=.012+.0092*i; x=.007*math.sin(y*26)+(.0042 if i%2 else -.0042); x1=.007*math.sin((y+.004)*26)+(.0042 if i%2 else -.0042); z=bv.ray_cast(Vector((x,y,.1)),Vector((0,0,-1)))[0]; no=bv.ray_cast(Vector((x,y,.1)),Vector((0,0,-1)))[1]
        cv=bpy.data.curves.new('Paso','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.00075; cv.bevel_resolution=4; cv.materials.append(mh); sp=cv.splines.new('POLY'); sp.points.add(20); [setattr(q,'co',((j/20-.5)*(x1-x)*1.0,(j/20-.5)*.0058,.0011*math.sin(math.pi*j/20)-.0003,1)) for j,q in enumerate(sp.points)]; o=bpy.data.objects.new('Paso',cv); s.collection.objects.link(o); t=120.60+.052*i if i<5 else 120.86+(i-5)*.050; p=Q+z
        e.mueve(o,loc=[(114.1,tuple(p+Vector((0,0,.010)))),(t-.09,tuple(p+Vector((0,0,.010)))),(t,tuple(p),'e')]); visible(o,[(F(t-.07),n)])
        for d in(-1,1): hh_=torno([(0,.0),(.0009,.0),(.0011,-.0004)],ho,14,'Hoyo'); hh_.location=p+Vector((0,.0029*d,.00025))
    for w_,l_,c_,t_ in((.42,(-.16,.20,.060),(.62,.76,1),.03),(.22,(.13,.30,.05),(1,.64,.32),.05)): L_=luz('AREA',tuple(Q+Vector(l_)),0,tuple(Q+Vector((0,.08,0))),t_,c_); L_.visible_camera=False; e.valor(L_.data,'energy',[(114.1,0),(120.5,0),(120.52,w_,'h'),(121.8,w_)])
    al,_=alma(e,lambda f:tuple(Q+Vector((.007*math.sin((.012+.0092*max(0,(F(120.60)<=f)*((f-F(120.60))/24/.0505)))*26),.012+.0092*max(0,(f-F(120.60))/24/.0505)+.010,.022))),.8,energia=.03,fuerza=lambda f:1. if f>=F(120.52) else 0.,cola=1.5,brillo=14)
    m1=w(.043,-.004,.016); m2=w(.070,.024,.016)
    e.camara([(114.1,dict(ve=(),l=tuple(m1+Vector((.040,-.30,.24))),m=tuple(m1),l2=tuple(m1+Vector((.030,-.25,.20))),lente=50,f=8,foco=tuple(m1))),
     (116.16,dict(ve=(),con=[],l=(.10,-.60,.17),m=(.0,-.06,.10),l2=(.07,-.54,.15),m2=(.0,-.06,.095),lente=36,f=4.0,foco=(-.06,-.10,.06))),
     (117.62,dict(ve=(),l=tuple(m2+Vector((.030,-.215,.20))),m=tuple(m2),l2=tuple(m2+Vector((.020,-.165,.175))),lente=58,f=9,foco=tuple(m2))),
     (118.92,dict(con=[(-.06,-.03,.0)],l=(-.02,-.70,.10),m=(-.06,.0,.19),l2=(-.04,-.52,.12),m2=(-.06,.0,.13),lente=32,f=3.4,foco=(-.06,-.05,.14),golpes=[(119.68,.006)])),
     (120.52,dict(ve=(),l=tuple(Q+Vector((.030,-.060,.040))),m=tuple(Q+Vector((.0,.055,.0))),l2=tuple(Q+Vector((.012,-.005,.036))),m2=tuple(Q+Vector((.0,.130,.0))),lente=32,f=9,foco=tuple(Q+Vector((0,.030,0))),foco2=tuple(Q+Vector((0,.105,0)))))])
