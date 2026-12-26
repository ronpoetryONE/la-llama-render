from nucleo import *
from nucleo import _img
from bloqueg import *
AJUSTES=dict(muestras=32,paso=3)
def cinta(n,puntos,ancho,vel):
    """Tira de papel que sigue un recorrido (x,y,z) suavizado. Las letras avanzan por la cinta: 14,8 mm por letra."""
    # Catmull-Rom fino con longitud de arco
    P=[Vector(p) for p in puntos]; P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; Q=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for k in range(24): t=k/24; Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    Q.append(P[-2]); V=[];U=[];S=0
    for i,q in enumerate(Q):
        if i: S+=(q-Q[i-1]).length
        T=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized(); lat=Vector((0,1,0)) if abs(T.y)<.9 else Vector((1,0,0)); lat=(lat-T*lat.dot(T)).normalized(); nr=T.cross(lat)
        for j in range(5): h=(j/4-.5); V.append(q+lat*(h*ancho)+nr*(.0006*(1-4*h*h))); U.append((S,j/4))
    C=[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(len(Q)-1) for j in range(4)]
    M=bpy.data.materials.new('Cinta'); M.use_nodes=True; N,K,mt,mz,ruido=nodos(M); b=N.nodes['Principled BSDF']; tc=N.nodes.new('ShaderNodeTexCoord'); mp=N.nodes.new('ShaderNodeMapping'); LP=48*.0148; mp.inputs['Scale'].default_value=(1/LP,1,1); K(tc.outputs['UV'],mp.inputs[0])
    im=N.nodes.new('ShaderNodeTexImage'); im.image=_img(os.path.join(os.path.dirname(os.path.abspath(sys.modules['nucleo'].__file__)),'carta_img','tira.png'),True); im.extension='REPEAT'; K(mp.outputs[0],im.inputs[0])
    for f in(1,n): mp.inputs['Location'].default_value=(-vel*f/24/LP,0,0); mp.inputs['Location'].keyframe_insert('default_value',frame=f)
    for fc in N.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for p in fc.keyframe_points: p.interpolation='LINEAR'
    fi=ruido(tc.outputs['UV'],700,3); c=mz(mz((.74,.66,.50),(.60,.48,.32),fi),(.02,.016,.014),mt('MULTIPLY',im.outputs[0],.95)); K(c,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8
    tl=N.nodes.new('ShaderNodeBsdfTranslucent'); K(c,tl.inputs[0]); mx=N.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.45; K(b.outputs[0],mx.inputs[1]); K(tl.outputs[0],mx.inputs[2]); K(mx.outputs[0],N.nodes['Material Output'].inputs[0])
    o=malla('Cinta',V,C,M,True); l=o.data.uv_layers.new(name='UV')
    for q in o.data.loops: l.data[q.index].uv=U[q.vertex_index]
    return o
def bata(m,som):
    """Bata blanca en su percha: hombros caidos, solapas abiertas sobre un interior oscuro, botones y bolsillos. Siempre desenfocada."""
    g=vacio(); V=[];C=[]; nu,nv=120,80
    for j in range(nv+1):
        v=j/nv; h=min(1,v/.115); an=.050+.150*h**.9+.045*suave((v-.35)/.65); pr=.030+.045*suave(v/.18)+.03*v
        for i in range(nu+1):
            a=2*math.pi*i/nu; k=suave((v-.10)/.5); pl=k*(.13*noise.noise(Vector((math.cos(a)*2.2,math.sin(a)*2.2,v*.5)))+.07*math.sin(a*11+2.5*noise.noise(Vector((v*1.6,1,1)))))
            sn=math.sin(a); V.append((an*(1+pl*.5)*math.copysign(abs(math.cos(a))**.85,math.cos(a)),pr*(1+pl*2.0)*math.copysign(abs(sn)**.8,sn),-v*.98+.010*math.sin(a*3+1)*v))
    for j in range(nv):
        for i in range(nu): a=j*(nu+1)+i; C.append((a,a+1,a+nu+2,a+nu+1))
    B=malla('Bata',V,C,m,True); B.parent=g
    for l in(-1,1):   # mangas: nacen del hombro y cuelgan pegadas al cuerpo
        V=[];C=[]; nn=28
        for j in range(51):
            v=j/50; x=l*(.172+.058*suave(v/.16)-.014*v); z=-.085-.60*v; y=-.006-.03*math.sin(v*2.4); r0=(.056-.010*v)*min(1,math.sqrt(max(0,v)/.07))
            for i in range(nn+1): a=2*math.pi*i/nn; r=r0*(1+.22*noise.noise(Vector((math.cos(a)*1.6,math.sin(a)*1.6,v*4+l*5)))); V.append((x+r*.80*math.cos(a),y+r*math.sin(a),z))
        for j in range(50):
            for i in range(nn): a=j*(nn+1)+i; C.append((a,a+1,a+nn+2,a+nn+1))
        malla('Manga',V,C,m,True).parent=g
    bpy.context.view_layer.update()
    def pega(poli,mm,sale,nombre):   # recorte apoyado sobre el frente de la bata
        A,Bb,Cc,D=[Vector(p) for p in poli]; V=[];C=[]; k=14
        for i in range(k+1):
            for j in range(k+1):
                p=(A.lerp(Bb,i/k)).lerp(D.lerp(Cc,i/k),j/k); ok,q,_,_=B.ray_cast(Vector((p.x,-1,p.y)),Vector((0,1,0))); V.append((p.x,(q.y if ok else -.04)-sale,p.y))
        for i in range(k):
            for j in range(k): a=i*(k+1)+j; C.append((a,a+1,a+k+2,a+k+1))
        o=malla(nombre,V,C,mm,True); o.parent=g; so=o.modifiers.new('S','SOLIDIFY'); so.thickness=.003; return o
    pega([(-.040,-.012),(.040,-.012),(.006,-.40),(-.006,-.40)],som,.002,'Interior')
    for l in(-1,1): pega([(l*.034,-.004),(l*.092,-.060),(l*.060,-.215),(l*.004,-.40)],m,.012,'Solapa'); pega([(l*.075,-.60),(l*.175,-.60),(l*.175,-.76),(l*.075,-.76)],m,.009,'Bolsillo'); pega([(l*.075,-.60),(l*.175,-.60),(l*.175,-.606),(l*.075,-.606)],som,.013,'Boca')
    pega([(-.002,-.40),(.003,-.40),(.006,-.97),(.001,-.97)],som,.004,'Cierre'); pega([(.080,-.235),(.150,-.235),(.150,-.32),(.080,-.32)],m,.008,'BolsilloAlto')
    for z in(-.43,-.54,-.65,-.76): b=torno([(1e-6,.004),(.0095,.003),(.010,0)],som,20,'Boton',padre=g); ok,q,_,_=B.ray_cast(Vector((.02,-1,z)),Vector((0,1,0))); b.location=(.02,q.y-.006,z); b.rotation_euler=(math.radians(90),0,0)
    return g
def construir(s,n):
    # La maquina de leer: lee cada letra, sin fin, y no hay nadie que pregunte quien escribe.
    s.cycles.transmission_bounces=8
    mic=modelo('vintage_microscope','2k',(0,0,0),(0,0,math.radians(62))); R=Matrix.Rotation(math.radians(62),3,'Z')
    ST=R@Vector((0,-.031,.1335))              # centro de la platina
    bpy.context.view_layer.update(); zt=[]
    for o in mallas(mic):
        iv=o.matrix_world.inverted(); a=iv@(ST+Vector((.024,.004,.034))); d=(iv.to_3x3()@Vector((0,0,-1))).normalized(); ok,q,_,_=o.ray_cast(a,d)
        if ok: zt.append((o.matrix_world@q).z)
    ST.z=max(zt); print('platina',ST.z)
    mesa=pbr('dark_wood','2k',1.3,1.0,tinte=(.50,.40,.34),rug=.75); caja((1.7,.95,.04),(.1,.18,-.02),mesa,.006)
    # la cinta entra por la izquierda, cruza la platina bajo el objetivo y cae en rizos
    z=ST.z+.0012; x0,y0=ST.x,ST.y
    cinta(n,[(-.62,y0+.03,.035),(-.42,y0+.02,.050),(-.24,y0+.006,.090),(-.12,y0,z-.004),(-.05,y0,z),(x0,y0,z),(x0+.05,y0,z),(x0+.11,y0,z-.004),(x0+.19,y0-.004,.092),(x0+.25,y0-.01,.040),(x0+.31,y0-.012,.004),(x0+.40,y0-.010,.006),(x0+.46,y0+.004,.040),(x0+.42,y0+.014,.074),(x0+.355,y0+.020,.060),(x0+.36,y0+.026,.018),(x0+.44,y0+.03,.004),(x0+.56,y0+.04,.012),(x0+.72,y0+.05,.003)],.0162,.034)
    # la luz nace bajo la platina: atraviesa la cinta y enciende el objetivo
    lu=luz('SPOT',tuple(ST-Vector((0,0,.003))),3.2,tuple(ST),.006,(1.0,.80,.50),angulo=math.radians(120),mezcla=.6); parpadeo(lu,3.2,.04,.2,2)
    p=luz('POINT',tuple(ST+Vector((0,0,.004))),.22,tam=.003,color=(1.0,.80,.50)); p.visible_glossy=False
    # vidrieria y libros a media distancia
    q=modelo('chemistry_set','1k'); b=[o.matrix_world@Vector(c) for o in mallas(q) for c in o.bound_box]; bpy.context.view_layer.update(); print('quimica',[(round(min(v[i] for v in b),2),round(max(v[i] for v in b),2)) for i in range(3)])
    q.location=(.50,.52,0); q.rotation_euler=(0,0,.25)
    # fondo: muro verde botella, ventana con luna y la bata en su perchero
    muro=pbr('grey_plaster_02','1k',.5,1.0,tinte=(.13,.24,.19)); w=caja((12,.1,3.4),(2,3.2,.9),muro,0)
    VN=bpy.data.materials.new('Noche'); VN.use_nodes=True; N,K,mt,mz,ruido=nodos(VN); g=N.nodes.new('ShaderNodeNewGeometry').outputs['Position']; b=N.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Roughness'].default_value=.15
    d=N.nodes.new('ShaderNodeVectorMath'); d.operation='DISTANCE'; K(g,d.inputs[0]); d.inputs[1].default_value=(.42,3.12,.80); b.inputs['Emission Color'].default_value=(.24,.42,.85,1); K(mt('ADD',mt('MULTIPLY',mt('EXPONENT',mt('MULTIPLY',d.outputs['Value'],-3.2)),1.5),mt('MULTIPLY',ruido(g,2.5,3),.22)),b.inputs['Emission Strength'])
    for i in range(3):
        for j in range(3): o=plano(.30,(.18+i*.34,3.13,.02+j*.40),VN,1,.36); o.rotation_euler=(math.radians(90),0,0)
    caja((1.12,.05,1.30),(.52,3.17,.42),mat('Marco',(.05,.045,.035),.5),.01)
    luz('AREA',(.52,3.0,.6),16,(-.4,1.2,0),1.0,(.35,.55,1.0),tam_y=1.1)
    bt=bata(mat('TelaBata',(.72,.74,.72),.9),mat('Sombra',(.045,.05,.055),.9)); bt.location=(1.92,2.75,.70); bt.rotation_euler=(0,0,-.42)
    lat=metal('LatonPerchero',escala=20); poste=caja((.045,.045,2.4),(1.92,2.86,-.37),mat('Palo',(.05,.028,.016),.4),.012); curva([(1.92,2.86,.80),(1.92,2.80,.785),(1.92,2.75,.79),(1.92,2.74,.775),(1.92,2.75,.755),(1.92,2.75,.70)],.009,lat)
    luz('SPOT',(.75,2.05,1.35),210,(2.0,2.85,.40),.25,(.42,.62,1.0),angulo=math.radians(75),mezcla=.8)
    # contraluz de laton y relleno minimo
    luz('AREA',(-.55,.62,.60),22,(0,0,.20),.22,(1.0,.72,.40)); luz('AREA',(-.15,-.95,.75),3.0,(0,0,.16),.5,FRIO)
    polvo(160,(0,0,.22),(.5,.3,.3),.00022,(.01,.004,.012),(1,.9,.7),0,semilla=4)
    c=camara((-.1,-.62,.2),tuple(ST),60,foco=tuple(ST),f=5.0)
    # empieza letra por letra y se aleja hasta mostrar el cuarto: la bata colgada, nadie
    recorrido(c,[(1,(x0-.10,y0-.27,z+.135),(x0+.020,y0,z+.006),62),(n,(x0-.30,y0-.86,z+.135),(x0+.135,y0,z+.085),44)],.0008)
import sys
