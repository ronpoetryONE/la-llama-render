from nucleo import *
from origen import *
from halo import halo
AJUSTES=dict(muestras=24,paso=4)
SONIDOS=[(1,'v2_amb_viento_olivos',.10,'largo')]
def construir(s,n):
    # El bote ya no espera: avanza. El rio lo lleva entre la hierba encendida hacia el sol que nace.
    AZ=.10; ANCHO=3.1
    k,c,bg=cielo_oro('qwantani_sunset_puresky',.24,az=AZ,res='4k',baja=math.radians(2.7),comprime=9.,gama=1.32,sat=1.15,tinte=(1.05,.86,.64),luz_f=1.5,alto=(.42,.58,.98),alto_r=(.10,.42))
    s.cycles.adaptive_threshold=.05; s.cycles.transparent_max_bounces=24; s.cycles.max_bounces=4; s.cycles.diffuse_bounces=2
    rio=lambda y:1.25*math.sin(y/15.+.35)*min(1,.35+max(0,y)/30)+ max(0,y-26)*AZ*.9
    orilla=lambda y,l:rio(y)+l*(ANCHO*(1+.10*math.sin(y*.31+l))+.42*noise.noise(Vector((y*.35,l*4,2)))+max(0,y-30)*.035)
    def suelo(x,y):
        d=max(orilla(y,-1)-x,x-orilla(y,1)); return -.35+ .62*suave((d+.55)/1.25)+.22*suave(d/9)+(.10*noise.noise(Vector((x*.5,y*.5,1))) if d>0 else 0)
    # terreno: malla que se abre con la distancia
    ys=[-12+i*.45 for i in range(127)]+[45+1.06**i*.5*i for i in range(1,62)]; xs=[]
    V=[];C=[]; mx=[(-1 if i<0 else 1)*(abs(i)/42)**2.4*170 for i in range(-42,43)]; mx=[x if abs(x)>.0 else 0 for x in mx]
    mx=sorted([-(2.0+q*.16) for q in range(26)]+[2.0+q*.16 for q in range(26)]+[-(6.2+1.16**q*.6*q) for q in range(1,22)]+[6.2+1.16**q*.6*q for q in range(1,22)])
    for y in ys:
        for x in mx: X=rio(y)*1.+x*(1+max(0,y-30)*.02); V.append((X,y,suelo(X,y)))
    m=len(mx)
    for j in range(len(ys)-1):
        for i in range(m-1): a=j*m+i; C.append((a,a+1,a+m+1,a+m))
    malla('Tierra',V,C,pbr('brown_mud_03','2k',.5,1.0,tinte=(.62,.48,.30)),True)
    EST=bpy.data.objects.new('Estela',None); s.collection.objects.link(EST); agua(3000,onda=.012,escala=.9,vel=.35,color=(.010,.012,.010),loc=(0,1400,0),estela=EST)
    # hierba: cuatro matas distintas, densas en la orilla y cada vez mas grandes y ralas a lo lejos
    mh=mat_hierba(); MA=[mata(i,mh,hojas=60+8*i,espigas=(16,22,9,28)[i],alto=(1.0,1.12,.85,1.22)[i]) for i in range(4)]
    R=random.Random(4); pts=[]
    def siembra(y0,y1,den,dmax,e0,e1):
        for _ in range(int((y1-y0)*dmax*2*den)):
            y=R.uniform(y0,y1); l=R.choice((-1,1)); d=dmax*R.random()**1.7; x=orilla(y,l)+l*(d-.10)
            if noise.noise(Vector((x*.28,y*.28,7)))<-.32 and d>.5: continue
            pts.append((x,y,suelo(x,y)-.02,R.uniform(e0,e1)*(.72 if d<.35 else 1)))
    siembra(-8,16,8.5,6.5,.75,1.15); siembra(16,42,5.0,11,.85,1.3); siembra(42,95,1.5,26,1.2,1.9); siembra(95,190,.42,60,1.8,2.9)
    pradera(pts,MA,2)
    # lejania
    cerro(1900,-1900,1900,110,6.2,560,alto=95,cerca=(.27,.145,.065),lejos=(.62,.36,.15),oro=(.55,.26,.07),az=AZ,abre=.30)
    arboleda(420,-420,420,17,21,alto=22,cerca=(.110,.058,.026),lejos=(.46,.25,.095),oro=(.60,.26,.06),az=AZ,abre=.26)
    arboleda(230,-240,-14,12,4,forma=lambda x:min(1,max(0,(-14-x)/40)),alto=16,cerca=(.060,.034,.018),lejos=(.30,.16,.062),oro=(.45,.18,.04),az=AZ,abre=.26)
    for y,h,a,se in((330,20,.55,3.1),(170,10,.42,5.2),(95,5.5,.34,7.7),(58,3.4,.28,1.4),(36,2.3,.36,9.3),(24,1.7,.30,4.4),(17,1.2,.22,6.1)): bruma_oro(y,y*2.4+16,h,a,se,color=(.95,.52,.19),sombra=(.30,.19,.11),az=AZ,vel=.14,k0=(.30,.72))
    # ---- bote y camara, los dos llevados por la corriente
    P,F,fl,l=bote((0,0,0),rumbo=math.pi/2,energia=14,mece=.8); EST.parent=P; EST.location=(.9,0,0); P.animation_data_clear(); fondo_bote(P); perfil_farol(P); nucleo_llama(fl,60.,.010); yb=lambda f:3.0+(f-1)/24*.62
    for f in range(1,n+1):
        y=yb(f); x=rio(y)*.75+.10; dx=(rio(y+1.6)-rio(y-1.2))*.75/2.8; P.location=(x,y,.004*math.sin(f*.06)); P.rotation_euler=(math.sin(f*.035)*.013,math.sin(f*.027+1)*.007,math.pi/2-math.atan(dx)*.9); P.keyframe_insert('location',frame=f); P.keyframe_insert('rotation_euler',frame=f)
    S=luz('SUN',(0,50,10),5.2,(0,0,0),.022,(1.,.56,.24)); al=math.radians(5.5); S.rotation_euler=Vector((-math.sin(AZ),-math.cos(AZ),-math.tan(al))).to_track_quat('-Z','Y').to_euler(); S.visible_glossy=False
    # semillas y mosquitos encendidos por el contraluz
    polvo(240,(.5,9,1.3),(9,15,2.2),.0030,(.05,-.03,.012),(1.,.50,.14),1.0,5); polvo(70,(.2,1.5,1.5),(4,5,1.6),.0013,(.04,-.02,.010),(1.,.50,.14),1.0,9)
    halo(.30,.7,1.0)
    cam=camara((0,-3,1.7),(0,8,1),35,foco=9.,f=5.0)
    def fn(f):
        q=(f-1)/(n-1); y=yb(f)-9.2-1.3*q; ym=y+13; return (rio(y+4)*.6-.75+.45*q,y,2.55+.35*q),(rio(ym)*.55+.45,ym,1.02+.42*q),35,9.4+1.3*q
    camina(cam,fn)
