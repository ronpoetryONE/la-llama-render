from pano import *
AJUSTES=dict(muestras=26)
SONIDOS=[(143.82,'cuenco',.5,'D3'),(146.42,'toque',.3),(146.64,'tela_corre',.5),(147.28,'tela_cae',.45),(150.62,'golpe_madera',.6),(150.90,'golpe_madera',.6)]
def construir(s,n):
    """Un espejo a medio tapar: en el estan el guante y, lejos, la puerta con luz. Resbala el pano, tapa la puerta, y sin esa luz el es solo un bulto oscuro."""
    e=Escena(s,n); taller(e,relleno=.45); F=e.f; mu=pbr('clay_plaster','2k',.55,1.1,tinte=(.70,.76,.86)); caja((5.4,.05,4.2),(0,-2.7,1.3),mu)
    Y=-.30; L,cj,alto=espejo((0,Y,0)); W=.40; nx=46
    # el pano, recogido a un lado; al resbalar se abre y tapa la puerta
    X0,ps,jt=colgado(.285,.165,W,Y-.008,alto,.24,.36,.036,nx,pliegues=5)
    def fijos(f):
        t=(f-1)/24+e.ini; a=e.curva([(142,.0),(146.44,0),(146.52,.03,'e'),(146.66,.05),(147.26,1,'i'),(151.6,1)],f); b=.03*math.exp(-max(0,t-147.26)*5)*math.sin(max(0,t-147.26)*22); x1=.165-(.165+.012)*(a+b*.5); return {(jt,i):(.285+(x1-.285)*i/(nx-1),Y-.008,alto+.005) for i in range(0,nx,5)}
    pa,V=pano(e,X0,ps,fijos,[cj],mat_lino((.030,.046,.090)),previo=46)
    cu=cuenco((.02,.17,0),.056); cu.rotation_mode='XYZ'
    for f in range(F(143.82),F(145.6)): t=(f-F(143.82))/24; cu.rotation_euler=(math.radians(1.5)*math.sin(t*34)*math.exp(-t*1.8),math.radians(1.1)*math.cos(t*31)*math.exp(-t*1.8),0); cu.keyframe_insert('rotation_euler',frame=f)
    lc=luz('SPOT',(.10,-.10,.34),0,(.02,.17,.02),.02,(1,.70,.38),angulo=math.radians(34),mezcla=.6); e.valor(lc.data,'energy',[(142,.8),(143.78,.8),(143.86,4.2,'e'),(145.3,2.0),(147,.8),(147.4,.1)])
    g=e.guante(loc=(-.16,.06,.02),semilla=41); g.K['gira']=[(1,150.,'s')]
    g.a(142.5,'relajada',x=-.125,y=-.04,z=.035,gira=20,dobla=10); g.p(143.14,'pinza',dobla=22,rueda=10,gira=8,ant=5); g.a(143.75,rueda=-6,dobla=14); g.a(144.8,'relajada',gira=14)
    g.p(145.44,'abierta',dobla=2,rueda=0,gira=0,ant=4); g.p(146.40,'senala',y=-.075,dobla=16,gira=-8,x=-.10,ant=7,dur=1); g.p(146.66,'susto',y=-.03,dobla=-10,x=-.125,ant=1,dur=2); g.a(147.1,'relajada',gira=-14,dobla=0); g.p(147.32,'susto',dobla=-14,ant=2); g.a(147.95,'triste',dobla=12,gira=0,brillo=.7)
    g.a(148.6,rueda=-7); g.p(149.30,'triste',dobla=24,brillo=.32,ant=6,dur=5); g.a(149.86,'triste',dobla=44,z=.012,rueda=4,brillo=.18,ant=8,dur=6)
    g.p(150.64,'susto',z=.05,dobla=-4,ant=0,dur=2,brillo=.6); g.p(150.92,'susto',gira=96,z=.045,rueda=-8,ant=1,dur=3); g.a(151.4,'relajada',gira=112,dobla=4,brillo=.9)
    g.hornea(); estela(e,g,ritmo=1.4)
    # la luz de la puerta rebota en el vidrio y lo alumbra; cuando el pano la tapa, se queda a oscuras
    re=luz('AREA',(.08,Y+.03,.25),0,(-.125,-.02,.13),.16,(1,.66,.34)); re.visible_camera=False; re.visible_glossy=False; e.valor(re.data,'energy',[(142,1.5),(146.66,1.5),(147.28,.10,'i'),(149.2,.06),(149.5,.0),(151.6,.0)])
    fr=luz('AREA',(-.42,Y-.10,.52),0,(-.125,-.02,.12),.20,(.50,.66,1)); fr.visible_camera=False; fr.visible_glossy=False; e.valor(fr.data,'energy',[(142,1.5),(146.66,1.5),(147.3,.7),(149.2,.45),(149.5,.12),(151.6,.12)])
    for q in e.relleno+[e.luna,e.ventana]: v=q.data.energy; e.valor(q.data,'energy',[(142,v),(147.2,v),(149.1,v*.5),(149.45,v*.10),(151.6,v*.10)])
    e.camara([(142.0,dict(ve=(),l=(.07,.52,.225),m=(-.01,Y,.225),l2=(.06,.45,.225),lente=30,f=4.5,foco=(-.06,Y-.35,.15))),
     (143.74,dict(ve=(),l=(.17,-.02,.115),m=(.015,.17,.030),l2=(.15,-.005,.105),lente=46,f=4.5,foco=(.02,.15,.03))),
     (145.38,dict(ve=(),l=(.06,.46,.22),m=(-.01,Y,.225),l2=(.055,.41,.22),lente=31,f=4.5,foco=(-.06,Y-.35,.15))),
     (148.80,dict(ve=(),l=(.02,.46,.205),m=(-.085,Y,.190),l2=(.015,.40,.200),m2=(-.090,Y,.180),lente=39,f=4.5,foco=(-.11,Y-.30,.13)))])
