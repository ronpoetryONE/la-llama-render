from nucleo import *
from bloqueg import *
G_F,G_R=1.75,math.radians(-72)
AJUSTES=dict(muestras=48,paso=6)
def construir(s,n):
    # Friedrich de noche: el cielo entero esperando arriba y el instrumento mirando el barro.
    # --- cielo: Via Lactea fotografiada, girada para que el arco nazca detras del telescopio
    bg=cielo('rogland_clear_night',G_F,giro=G_R,res='4k',color=(.66,.84,1.12))
    w=s.world.node_tree; so=bg.inputs[0].links[0].from_socket; ga=w.nodes.new('ShaderNodeGamma'); ga.inputs[1].default_value=1.75; w.links.new(so,ga.inputs[0]); w.links.new(ga.outputs[0],bg.inputs[0])
    # lo que el cielo ILUMINA es mas gris y tenue que lo que se ve (si no, el barro sale azul electrico)
    hs=w.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.42; hs.inputs['Value'].default_value=.62; w.links.new(ga.outputs[0],hs.inputs['Color']); lp=w.nodes.new('ShaderNodeLightPath'); mc=w.nodes.new('ShaderNodeMix'); mc.data_type='RGBA'; w.links.new(lp.outputs['Is Camera Ray'],mc.inputs[0]); w.links.new(hs.outputs[0],mc.inputs[6]); w.links.new(ga.outputs[0],mc.inputs[7]); w.links.new(mc.outputs[2],bg.inputs[0])
    # --- loma embarrada con un charco
    def crudo(x,y):
        r=math.hypot(x,y); return -.020*r**1.55*(1 if y>0 else .55)+.30*noise.noise(Vector((x*.22,y*.22,3)))*min(1,r/4)+.05*noise.noise(Vector((x*.9,y*.9,7)))
    CX,CY=.92,-.30; H0=crudo(CX,CY)-.01
    def alto(x,y):
        d=math.sqrt(((x-CX)/.95)**2+((y-CY)/.62)**2)*(1+.28*noise.noise(Vector((x*1.1,y*1.1,12)))); w=math.exp(-(d/1.75)**4)
        return crudo(x,y)*(1-w)+H0*w+.022*noise.noise(Vector((x*3.3,y*3.3,1)))+.008*noise.noise(Vector((x*9,y*9,5)))-.085*math.exp(-d**2.6)
    V=[];C=[]; m=220; T=26
    f=lambda i: (2*i/m-1)*abs(2*i/m-1)**1.1*T/2
    for j in range(m+1):
        for i in range(m+1): x,y=f(i),f(j)+1; V.append((x,y,alto(x,y)))
    for j in range(m):
        for i in range(m): a=j*(m+1)+i; C.append((a,a+1,a+m+2,a+m+1))
    barro=pbr('brown_mud_03','2k',.55,1.4,tinte=(.20,.135,.085),rug=.55); N,K,mt,mz,ruido=nodos(barro); malla('Loma',V,C,barro,True)
    ag=mat('Charco',(.003,.0035,.004),.008,ior=1.333); pt=[(CX+1.35*math.cos(a*math.pi/32),CY+.90*math.sin(a*math.pi/32),H0-.034) for a in range(64)]; malla('Charco',pt,[tuple(range(64))],ag)   # hasta en el barro esta el cielo
    # --- telescopio refractor de laton sobre tripode de madera
    lat=metal('LatonTel',(.80,.52,.22),(.14,.08,.035),rug=.20,edad=.5,escala=16,relieve=.0001); osc=metal('LatonOscuro',(.30,.20,.10),(.06,.04,.025),rug=.35,edad=.6,escala=22,relieve=.0001); mad=pbr('dark_wood','2k',2.2,1.0,tinte=(.55,.46,.38),rug=.7)
    PV=Vector((0,0,1.18)); pv=vacio(tuple(PV)); tu=vacio((0,0,0),(0,math.radians(90),0),pv)       # el eje del tubo es Z local -> +X del pivote
    rz=lambda p,r=.003: redondea(p,r)
    torno(rz([(0,.66),(.050,.66),(.050,.665),(.0505,.70),(.062,.705),(.062,.86),(.066,.862),(.066,.874),(.058,.876),(.056,.872),(.056,.80),(0,.80)]),lat,96,padre=tu)     # parasol y objetivo
    ob=torno([(1e-6,.808),(.03,.806),(.055,.800)],mat('Objetivo',(.01,.012,.02),.02,capa=1),64,padre=tu)
    torno(rz([(.047,-.34),(.0475,.66)]),lat,96,padre=tu)
    for z in(-.34,-.02,.22,.655): torno(rz([(.046,z-.012),(.052,z-.012),(.053,z),(.052,z+.012),(.046,z+.012)],.002),osc,96,padre=tu)
    torno(rz([(.036,-.52),(.0365,-.33)]),lat,64,padre=tu); torno(rz([(.034,-.535),(.040,-.533),(.040,-.515),(.034,-.513)],.002),osc,64,padre=tu)
    torno(rz([(.024,-.66),(.0245,-.52)]),lat,64,padre=tu); torno(rz([(0,-.70),(.017,-.70),(.026,-.692),(.028,-.68),(.028,-.665),(.022,-.655),(0,-.655)],.002),osc,64,padre=tu)
    for l in(-1,1):   # perilla de enfoque
        e=vacio((.045,l*.0,-.40),(0,0,0),tu); k=torno(rz([(0,.030),(.006,.030),(.006,.052),(.019,.054),(.020,.062),(.019,.070),(0,.071)],.0015),osc,48,padre=e); k.rotation_euler=(math.radians(-90*l),0,0); k.location=(-.045,0,0)
    # buscador
    bu=vacio((-.078,0,-.12),(0,0,0),tu); torno(rz([(.012,-.13),(.0125,.12),(.016,.122),(.016,.15),(.012,.152)],.001),lat,48,padre=bu)
    for z in(-.07,.07): torno(rz([(.012,z-.004),(.017,z-.004),(.017,z+.004),(.012,z+.004)],.001),osc,48,padre=bu); caja((.030,.006,.008),(.026,0,z),osc,.001).parent=bu
    # horquilla y cabeza
    for l in(-1,1): o=caja((.05,.010,.20),(0,l*.066,1.12),osc,.003)
    caja((.07,.15,.016),(0,0,1.025),osc,.004); ej=torno(rz([(0,-.085),(.012,-.085),(.012,.085),(0,.085)],.002),osc,32); ej.location=PV; ej.rotation_euler=(math.radians(90),0,0)
    h=torno(rz([(0,.93),(.045,.93),(.070,.95),(.075,.99),(.060,1.015),(.030,1.02),(0,1.02)],.004),osc,64)
    for k in range(3):   # patas: dos listones que se juntan en una punta de hierro
        a=math.radians(100+120*k); pie=Vector((.56*math.cos(a),.56*math.sin(a),0)); pie.z=alto(pie.x,pie.y)-.03; ca=Vector((.055*math.cos(a),.055*math.sin(a),.985)); t=Vector((-math.sin(a),math.cos(a),0))
        for l in(-1,1):
            A=ca+t*l*.040; B=pie+t*l*.010+(ca-pie)*.06; d=A-B; o=caja((.030,.016,d.length),tuple((A+B)/2),mad,.004); q=d.to_track_quat('Z','Y'); q=(Matrix((t.cross(d.normalized()),t,d.normalized())).transposed()).to_quaternion(); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q
        d=(ca-pie).normalized(); u=torno(rz([(0,0),(.004,.01),(.016,.07),(.018,.13),(0,.13)],.002),osc,24); u.location=pie; u.rotation_mode='QUATERNION'; u.rotation_quaternion=d.to_track_quat('Z','Y'); M=(ca+pie)/2; o=caja((.012,.075,.03),tuple(M),osc,.002); o.rotation_euler=(0,0,a)
    # inclinacion: +39 grados hacia el barro; al final empieza a levantarse
    for f in range(1,n+1):
        g=39+.25*math.sin(f*.05)-(39+8)*suave((f-150)/(n-150+38)); pv.rotation_euler=(0,math.radians(g),0); pv.keyframe_insert('rotation_euler',frame=f)
    # pasto seco alrededor
    try:
        q=modelo('grass_medium_01','1k'); src=[o for o in mallas(q) if 'LOD0' in o.name]; rnd=random.Random(4); co=s.collection.objects
        for i in range(260):
            a=rnd.random()*6.28; r=1.5+5.5*rnd.random()**.8; x,y=r*math.cos(a),r*math.sin(a)+.6
            if y<-1.6 and abs(x)<1.3 or math.hypot(x-CX,(y-CY)*1.4)<1.15: continue
            b=src[rnd.randrange(len(src))]; o=bpy.data.objects.new('Pasto',b.data); co.link(o); o.location=(x,y,alto(x,y)-.01); e=rnd.uniform(.8,2.0); o.scale=(e,)*3; o.rotation_euler=(0,0,rnd.random()*6.28)
        for o in mallas(q): o.location.z-=50
    except Exception as e: print('pasto',e)
    # luna baja detras: canto frio sobre el laton y brillo en el barro mojado
    luz('AREA',(-3.2,3.6,2.8),30,(0,0,1.0),.9,(.66,.78,1.0)); lampara((-.62,-.50,alto(-.62,-.50)-.006),energia=34,rot=.7,semilla=6)      # la lampara espera en el suelo
    kl=luz('SPOT',(-.62,-.62,.20),75,(.10,0,1.20),.03,LLAMA,angulo=math.radians(58),mezcla=1.0); parpadeo(kl,75,.10,.3,6)   # su luz sube por el laton
    c=camara((.2,-4.2,1.3),(.3,0,.9),21,foco=(0,0,1.1),f=2.8)
    recorrido(c,[(1,(.60,-3.75,1.36),(.46,0,.90)),(n,(.42,-3.25,1.00),(.34,0,1.46))],.006)
