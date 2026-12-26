"""El cafe (P52, P53, P54): dos sillas vacias, mesa rojiza barnizada, dos tazas negras, lentes lila, aro dorado, sol entre las hojas.
Mesa centrada en el origen (tapa en z=.75), ventana en y=1.75, la camara mira hacia +Y: todo a contraluz."""
from taller import *
from vapor_hilos import tarjeta
ZM=.75; TAZA_CUERO=(-.150,.035); TAZA_MEZ=(.120,-.030); YV=1.75; VX=(-1.55,1.35); VZ=(.86,2.75)
SOL_DIR=Vector((-.10,1.0,.62)).normalized()   # hacia el sol
def taza(loc,rot=0,semilla=1,cuchara=True):
    """espresso: ceramica negra satinada por fuera, blanca por dentro, crema dorada"""
    g=vacio('Taza',loc,(0,0,rot)); ne=mat('CeramicaNegra',(.011,.010,.010),.16,capa=.6); N=ne.node_tree; b=N.nodes['Principled BSDF']; t=nodo(N,'ShaderNodeTexNoise'); t.inputs['Scale'].default_value=60; t.inputs['Detail'].default_value=5; tc=nodo(N,'ShaderNodeTexCoord'); N.links.new(tc.outputs['Object'],t.inputs['Vector']); r=nodo(N,'ShaderNodeMapRange'); r.inputs[1].default_value=.4; r.inputs[2].default_value=.75; r.inputs[3].default_value=.12; r.inputs[4].default_value=.30; N.links.new(t.outputs[0],r.inputs[0]); N.links.new(r.outputs[0],b.inputs['Roughness']); bl=mat('CeramicaBlanca',(.80,.77,.71),.14,capa=.5)
    torno([(0,.0050),(.018,.0050),(.0225,.0040),(.026,.0035),(.040,.0055),(.052,.0085),(.0605,.0125),(.0625,.0142),(.0618,.0152),(.0595,.0148),(.050,.0108),(.038,.0080),(.0275,.0066),(.0262,.0074),(.0240,.0066),(0,.0064)],ne,(0,0,0),72,g,2); torno([(.0225,.0040),(.0215,.0008),(.0195,.0004),(.0185,.0030),(0,.0035)],ne,(0,0,0),48,g,1)
    z=.0066; torno([(.0190,z+.0022),(.0200,z+.0002),(.0215,z),(.0225,z+.0015),(.0262,z+.0080),(.0310,z+.0200),(.0338,z+.0350),(.0350,z+.0500),(.0353,z+.0560),(.0349,z+.0574),(.0341,z+.0577)],ne,(0,0,0),80,g,2)
    torno([(.0341,z+.0577),(.0334,z+.0572),(.0330,z+.0550),(.0324,z+.0480),(.0308,z+.0330),(.0275,z+.0190),(.021,z+.0100),(0,z+.0080)],bl,(0,0,0),80,g,2)
    P=[(.0335,0,z+.0470),(.0400,0,z+.0490),(.0490,0,z+.0475),(.0535,0,z+.0390),(.0500,0,z+.0285),(.0420,0,z+.0215),(.0315,0,z+.0190)]; o=tubo(P,.0036,ne,g,radios=[1.25,1.0,.95,.95,.95,1.0,1.3]); o.scale=(1,1.35,1)
    # crema: tostado con vetas y burbujas finas, menisco en el borde
    cr=mat('Crema',(.30,.13,.035),.30); N=cr.node_tree; b=N.nodes['Principled BSDF']; tc=nodo(N,'ShaderNodeTexCoord'); w=nodo(N,'ShaderNodeTexNoise'); w.inputs['Scale'].default_value=55; w.inputs['Detail'].default_value=6; w.inputs['Distortion'].default_value=2.2; mp=nodo(N,'ShaderNodeMapping'); mp.inputs['Location'].default_value=(semilla,0,0); N.links.new(tc.outputs['Object'],mp.inputs[0]); N.links.new(mp.outputs[0],w.inputs['Vector']); c=nodo(N,'ShaderNodeValToRGB'); e=c.color_ramp.elements; e[0].position=.36; e[0].color=(.055,.016,.004,1); e[1].position=.66; e[1].color=(.46,.22,.065,1); N.links.new(w.outputs[0],c.inputs[0]); N.links.new(c.outputs[0],b.inputs['Base Color']); v=nodo(N,'ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=900; N.links.new(tc.outputs['Object'],v.inputs['Vector']); bu=nodo(N,'ShaderNodeBump'); bu.inputs['Distance'].default_value=.0003; bu.inputs['Strength'].default_value=.5; N.links.new(v.outputs[0],bu.inputs['Height']); N.links.new(bu.outputs[0],b.inputs['Normal']); b.inputs['Coat Weight'].default_value=.6
    torno([(0,z+.0440),(.024,z+.0440),(.0305,z+.0441),(.0322,z+.0452)],cr,(0,0,0),64,g,2)
    if cuchara:
        ac=mat('Acero',(.62,.60,.57),.16,1); q=cubierto('cuchara',ac,(.018,-.052,.0112),.0,g); q.scale=(.62,.55,.62); q.rotation_euler=(0,math.radians(0),math.radians(96)); q.location=(.050,-.040,.0125); q.rotation_euler=(0,math.radians(-3),math.radians(64))
    return g
def lentes(loc,rot=0):
    """montura fina dorada, cristales lila"""
    g=pieza('round_spectacles',[],res='2k'); g.location=loc; g.rotation_euler=(0,0,rot); la=laton(.18,(.88,.62,.28)); cr=vidrio_fino((.70,.48,.98),1.6,.0); N=cr.node_tree; o_=N.nodes['Material Output']; s_=o_.inputs['Surface'].links[0].from_socket; df=nodo(N,'ShaderNodeBsdfTranslucent'); df.inputs[0].default_value=(.42,.24,.80,1); d2=nodo(N,'ShaderNodeBsdfDiffuse'); d2.inputs[0].default_value=(.42,.24,.80,1); ad=nodo(N,'ShaderNodeMixShader'); N.links.new(df.outputs[0],ad.inputs[1]); N.links.new(d2.outputs[0],ad.inputs[2]); mx=nodo(N,'ShaderNodeMixShader'); mx.inputs[0].default_value=.24; N.links.new(s_,mx.inputs[1]); N.links.new(ad.outputs[0],mx.inputs[2]); N.links.new(mx.outputs[0],o_.inputs['Surface']); g.scale=(.93,)*3
    for o in mallas(g):
        for i,s in enumerate(o.material_slots): s.material=cr if 'glass' in s.material.name else la
        q=o.modifiers.new('S','SUBSURF'); q.levels=0; q.render_levels=1
    return g
def aro(loc,rot=0,inc=1.25):
    """arete de aro dorado apoyado en la mesa"""
    or_=mat('Oro',(1.0,.70,.29),.10,1); g=vacio('Aro',loc,(0,0,rot)); r=.0165; P=[(r*math.cos(a),r*math.sin(a),0) for a in [math.radians(18)+math.radians(328)*i/40 for i in range(41)]]; tubo(P,.00135,or_,g,radios=[.55+.75*math.sin(math.pi*i/40) for i in range(41)]); a=math.radians(18); tubo([P[0],(r*math.cos(.12),r*math.sin(.12),0),(r*math.cos(-.12),r*math.sin(-.12),0),P[-1]],.0005,or_,g)
    for x in g.children: x.location.z=.0016
    return g
def mesa():
    ma=pbr('rosewood_veneer_02','2k',.83,.5,tinte=(.60,.39,.29),rug=.55); N=ma.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat IOR'].default_value=1.5
    # barniz con uso: aros de tazas, huellas y rayitas finas que solo se ven a contraluz
    g=nodo(N,'ShaderNodeNewGeometry'); n=nodo(N,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; n.inputs['Detail'].default_value=8; N.links.new(g.outputs['Position'],n.inputs['Vector']); mp=nodo(N,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3,260,1); mp.inputs['Rotation'].default_value=(0,0,.25); N.links.new(g.outputs['Position'],mp.inputs[0]); n2=nodo(N,'ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=1.5; n2.inputs['Detail'].default_value=3; N.links.new(mp.outputs[0],n2.inputs['Vector'])
    r=nodo(N,'ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.72; r.inputs[3].default_value=.045; r.inputs[4].default_value=.20; N.links.new(n.outputs[0],r.inputs[0]); r2=nodo(N,'ShaderNodeMapRange'); r2.inputs[1].default_value=.60; r2.inputs[2].default_value=.72; r2.inputs[3].default_value=0; r2.inputs[4].default_value=.10; N.links.new(n2.outputs[0],r2.inputs[0]); s=nodo(N,'ShaderNodeMath',operation='ADD'); N.links.new(r.outputs[0],s.inputs[0]); N.links.new(r2.outputs[0],s.inputs[1]); N.links.new(s.outputs[0],b.inputs['Coat Roughness'])
    bu=nodo(N,'ShaderNodeBump'); bu.inputs['Distance'].default_value=.0002; N.links.new(n.outputs[0],bu.inputs['Height']); N.links.new(bu.outputs[0],b.inputs['Coat Normal'])
    o=caja((1.16,.74,.032),(0,0,ZM-.016),ma,.007); o.modifiers['Bisel'].segments=5
    caja((.98,.56,.075),(0,0,ZM-.070),ma,.004)
    for sx in(-1,1):
        for sy in(-1,1): caja((.052,.052,.66),(sx*.46,sy*.255,.33),ma,.008)
    return o
def arbol(semilla=4,n=4200,vaiven=1.0,centro=None,hueco=.10,ojos=(),dist=5.2,tam=(.055,.045),radio=1.55,ramas=38,suelto=.080):
    """follaje frente a la ventana: hojas de verdad (instanciadas) en racimos que se mecen; dibujan la sombra viva sobre la mesa.
    Deja un claro alrededor de la linea mesa-sol para que el sol asome."""
    r=random.Random(semilla); vh=mat('HojaArbol',(.05,.075,.012),.62); N=vh.node_tree; oi=nodo(N,'ShaderNodeObjectInfo'); cr=nodo(N,'ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=(.040,.062,.005,1); e[1].color=(.30,.19,.012,1); x=e.new(.55); x.color=(.15,.145,.010,1); N.links.new(oi.outputs['Random'],cr.inputs[0]); tr=nodo(N,'ShaderNodeBsdfTranslucent'); N.links.new(cr.outputs[0],tr.inputs[0]); mx=nodo(N,'ShaderNodeMixShader'); mx.inputs[0].default_value=.55; N.links.new(N.nodes['Principled BSDF'].outputs[0],mx.inputs[1]); N.links.new(tr.outputs[0],mx.inputs[2]); N.links.new(mx.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    # hoja ovalada con nervio doblado
    V=[];C=[];m=7
    for i in range(m+1): t=i/m; w=.30*math.sin(math.pi*t**.85)**.9*(1-.25*t); y=t; z=-.10*t*t; V+=[(-w,y,z+.10*w),(0,y,z),(w,y,z+.10*w)]
    for i in range(m): a=i*3; C+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    base=malla('Hoja0',V,C,vh,True); base.hide_render=True; ram=mat('Rama',(.045,.030,.020),.9); c0=Vector(centro) if centro else Vector((0,0,ZM))+SOL_DIR*dist; e1=SOL_DIR.cross(Vector((0,0,1))).normalized(); e2=e1.cross(SOL_DIR).normalized(); F=C2.scene.frame_end; G=[]
    k=0; R_=ramas
    for ig in range(R_):
        a=ig*2.39996; rr=radio*math.sqrt((ig+.6)/R_); pc=c0+e1*rr*math.cos(a)*1.35+e2*rr*math.sin(a)+SOL_DIR*(r.random()-.5)*1.4
        g=vacio('Racimo',tuple(pc)); G.append(g); d=Vector((r.random()-.5,r.random()-.5,.15*(r.random()-.6))).normalized(); L=.85+r.random()*.5; pts=[tuple(d*L*(t-.5)+Vector((0,0,-.18*(t-.3)**2))+noise.noise_vector(Vector((t*2,ig,0)))*.10) for t in [i/7 for i in range(8)]]; tubo(pts,.011,ram,g,radios=[1.5-1.2*i/7 for i in range(8)],res=2)
        for j in range(n//R_):
            t=r.random(); p=Vector(pts[0]).lerp(Vector(pts[-1]),t); q=int(t*6.99); p=Vector(pts[q]).lerp(Vector(pts[q+1]),t*7-q)+Vector((r.gauss(0,suelto),r.gauss(0,suelto),r.gauss(-.03,suelto))); w=pc+p; ax=(w-Vector((0,0,ZM))); lat=(ax-SOL_DIR*ax.dot(SOL_DIR)).length
            if lat<hueco*(.6+.8*r.random()) or any(((w-Vector(q))-SOL_DIR*(w-Vector(q)).dot(SOL_DIR)).length<h*(.6+.8*r.random()) for q,h in ojos): continue
            o=bpy.data.objects.new('H',base.data); C2.scene.collection.objects.link(o); o.parent=g; o.location=p; o.rotation_euler=(r.gauss(-.5,.5),r.gauss(0,.6),r.random()*6.28); s=tam[0]+tam[1]*r.random(); o.scale=(s,s,s); k+=1
        for f in range(1,F+1,4):
            f_=f*vaiven; g.rotation_euler=(.10*math.sin(f_*.041+ig)+.035*math.sin(f_*.13+ig*2),.09*math.sin(f_*.036+ig*1.7)+.03*math.sin(f_*.15+ig),.06*math.sin(f_*.03+ig*.6)); g.keyframe_insert('rotation_euler',frame=f)
    return G
def local(fondo='pretoria_gardens',fuerza=5,giro=0,sol=8,visillo=True,dorado=.96,ang=.0105,repisa=True):
    """muros umbra, zocalo de madera, ventanal con visillo de cafe, sol bajo. Devuelve la luz del sol"""
    bg=cielo(fondo,fuerza,giro=giro,color=(1,1,1)); N=C2.scene.world.node_tree; s0=bg.inputs[0].links[0].from_socket; bw=nodo(N,'ShaderNodeRGBToBW'); N.links.new(s0,bw.inputs[0]); r=nodo(N,'ShaderNodeValToRGB'); N.links.new(bw.outputs[0],r.inputs[0]); e=r.color_ramp.elements
    # hora dorada: el jardin de afuera se reduce a umbra, miel y crema
    e[0].position=0; e[0].color=(.010,.008,.003,1); e[1].position=1; e[1].color=(1.0,.50,.145,1)
    for p_,c_ in((.12,(.115,.062,.015,1)),(.40,(.52,.235,.045,1))): x=e.new(p_); x.color=c_
    mz=nodo(N,'ShaderNodeMix',data_type='RGBA'); mz.inputs[0].default_value=dorado; N.links.new(s0,mz.inputs[6]); N.links.new(r.outputs[0],mz.inputs[7]); N.links.new(mz.outputs[2],bg.inputs[0]); osc=pbr('dark_wood','2k',.8,.7,tinte=(1.0,.68,.50),rug=.8); par=pbr('plastered_wall','2k',.6,.8,tinte=(.62,.44,.27)); pi=pbr('old_wooden_floor_02','1k',.5,1,tinte=(.8,.7,.6)); mr=pintura_oscura()
    X0,X1=-3.2,3.2; e=.22
    plano(8,(0,-.6,0),pi); caja((8,6,.1),(0,-.8,3.15),par,0)
    def m(x0,x1,z0,z1,ma=par): caja((x1-x0,e,z1-z0),((x0+x1)/2,YV+e/2,(z0+z1)/2),ma,0)
    m(X0-.3,VX[0],0,3.1); m(VX[1],X1+.3,0,3.1); m(VX[0],VX[1],0,VZ[0]); m(VX[0],VX[1],VZ[1],3.1)
    for x in(X0,X1): caja((.2,7,3.1),(x,-1.4,1.55),par,0)
    caja((7,.2,3.1),(0,-4.2,1.55),par,0)
    # zocalo de tablas
    x=X0
    while x<X1-.01: caja((.128,.022,.84),(x+.065,YV-.011,.42),osc,.005); x+=.131
    caja((X1-X0,.05,.045),(0,YV-.022,.862),osc,.010)
    # ventanal
    w=VX[1]-VX[0]; cx=(VX[0]+VX[1])/2; y=YV+.08
    for z in(VZ[0]+.03,VZ[1]-.03): caja((w,.07,.07),(cx,y,z),mr,.010)
    for q in(0,1/3,2/3,1): caja((.055,.07,VZ[1]-VZ[0]),(VX[0]+.03+(w-.06)*q,y,(VZ[0]+VZ[1])/2),mr,.010)
    caja((w,.05,.040),(cx,y,2.16),mr,.008)
    if repisa: caja((w+.24,.20,.035),(cx,YV-.05,VZ[0]-.004),mr,.010)
    for sx in(VX[0]-.05,VX[1]+.05): caja((.12,.035,VZ[1]-VZ[0]+.22),(sx,YV-.016,(VZ[0]+VZ[1])/2),mr,.010)
    caja((w+.30,.045,.13),(cx,YV-.02,VZ[1]+.06),mr,.012)
    g=plano(1,(cx,y,(VZ[0]+VZ[1])/2),vidrio_fino((.98,.97,.94),.7,.0),1); g.scale=(w-.06,VZ[1]-VZ[0]-.06,1); g.rotation_euler=(math.pi/2,0,0)
    if visillo:
        la=laton(.25); zv=1.36; tubo([(VX[0]-.02,YV-.045,zv),(VX[1]+.02,YV-.045,zv)],.007,la)
        vi=tejido((.80,.74,.62),'rough_linen',4,.5,.05,.15,pasa=.45); import habitacion as HB
        for a,b,s in((VX[0]+.02,VX[0]+.98,1),(VX[1]-.98,VX[1]-.02,2)):
            c=HB.cortina(-b,-a,VZ[0]+.035,zv+.012,0,vi,9,.020,s,mueve=.010); c.rotation_euler=(0,0,-math.pi/2); c.location=(0,YV-.045,0)
            for i in range(10): xx=a+(b-a)*(i+.5)/10; tubo([(xx,YV-.045+.0105*math.cos(t),zv+.0105*math.sin(t)) for t in [2*math.pi*j/10 for j in range(10)]],.0016,la,ciclo=True,res=2)
    L=luz('SUN',(0,0,0),sol,(0,0,0),ang,(1,.61,.29)); L.rotation_euler=SOL_DIR.to_track_quat('Z','Y').to_euler(); return L
def pintura_oscura():
    from habitacion import pintura
    return pintura((.060,.075,.055),.32,.35)
def servicio(t1=TAZA_CUERO,t2=TAZA_MEZ,cosas=True):
    """todo lo que hay sobre la mesa y las dos sillas con sus prendas"""
    R={}; mesa(); R['t1']=taza((*t1,ZM),math.radians(205),1); R['t2']=taza((*t2,ZM),math.radians(-30),4)
    if cosas: lentes((.255,-.165,ZM),math.radians(152)); aro((.045,-.185,ZM),.6)
    sm=pbr('dark_wood','2k',1.3,.6,tinte=(.8,.52,.40),rug=.75)
    R['cuero']=chaqueta('cuero',(-.60,.70,0),math.radians(33),madera=sm); R['mez']=chaqueta('mezclilla',(.62,.66,0),math.radians(-36),madera=sm)
    return R

def sol_visible(cam,dist=60,tam=1.0,fuerza=260):
    """disco del sol y su resplandor; el resplandor vive en una tarjeta delante de la camara, en la linea del sol"""
    m=mat('Sol',(0,0,0),1,emision=(1,.72,.38),fuerza=fuerza); bpy.ops.mesh.primitive_uv_sphere_add(radius=tam,location=tuple(SOL_DIR*dist)); o=C2.object; o.data.materials.append(m)
    for a in('visible_diffuse','visible_glossy','visible_shadow','visible_transmission'): setattr(o,a,False)
    M=bpy.data.materials.new('Resplandor'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); tc=nodo(N,'ShaderNodeTexCoord'); ln=nodo(N,'ShaderNodeVectorMath',operation='LENGTH'); N.links.new(tc.outputs['Object'],ln.inputs[0])
    def mt(op,x,y,s=False):
        m_=nodo(N,'ShaderNodeMath',operation=op,use_clamp=s)
        for i,v in enumerate((x,y)):
            if isinstance(v,(int,float)): m_.inputs[i].default_value=v
            else: N.links.new(v,m_.inputs[i])
        return m_.outputs[0]
    d=ln.outputs['Value']; caida=mt('POWER',mt('SUBTRACT',1,d,True),2.2); nucleo_=mt('DIVIDE',1,mt('ADD',1,mt('POWER',mt('DIVIDE',d,.042),2))); ancho=mt('DIVIDE',.13,mt('ADD',1,mt('POWER',mt('DIVIDE',d,.22),2))); k_=mt('MULTIPLY',mt('ADD',nucleo_,ancho),caida)
    em=nodo(N,'ShaderNodeEmission'); em.inputs[0].default_value=(1,.62,.27,1); g_=nodo(N,'ShaderNodeMath',operation='MULTIPLY'); g_.inputs[1].default_value=1; N.links.new(k_,g_.inputs[0]); N.links.new(g_.outputs[0],em.inputs[1]); tr=nodo(N,'ShaderNodeBsdfTransparent'); ad=nodo(N,'ShaderNodeAddShader'); N.links.new(tr.outputs[0],ad.inputs[0]); N.links.new(em.outputs[0],ad.inputs[1]); N.links.new(ad.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    q=malla('Resplandor',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],M)
    for a in('visible_diffuse','visible_glossy','visible_shadow','visible_transmission'): setattr(q,a,False)
    for f in range(1,C2.scene.frame_end+1):
        C2.scene.frame_set(f); q.location=cam.matrix_world.translation+SOL_DIR*.55; q.keyframe_insert('location',frame=f)
    q.rotation_euler=SOL_DIR.to_track_quat('Z','Y').to_euler(); q.scale=(.50,)*3; return g_.inputs[1]
