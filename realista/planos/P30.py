from nucleo import *
from oficina import cargar, pano, nodo
from halo import halo
import numpy as np
AJUSTES=dict(muestras=24,paso=4)
SONIDOS=[]
# La tumba vacia: sepulcro excavado en la roca, visto desde dentro. Lienzos en su sitio, el sudario doblado aparte (Juan 20:7),
# la piedra corrida. Roca azul de madrugada; la camara camina junto a los lienzos y el sol recien nacido asoma por la jamba.
YF=2.2                                            # cara interior del muro de la puerta
SOL_X,SOL_Z=.24,.050                              # el sol: cuanto se corre a la izquierda y cuanto sube por metro (2,9 grados sobre el horizonte)
def azar(p,k): return math.sin(p.x*127.1+p.y*311.7+p.z*74.7+k*19.19)*43758.5453%1-.5
def faceta(p,e,am):
    """Golpe de pico: cada trozo de roca queda como un plano roto con su propia inclinacion."""
    c=noise.voronoi(p*e)[1][0]; d=p*e-c; return am*(d.x*azar(c,1)+d.y*azar(c,2)+d.z*azar(c,3)+.55*azar(c,4))
def rug(p,sem=0):
    """Relieve de roca picada: muro desigual, planos rotos grandes y chicos."""
    v=Vector(p)+Vector((sem*3.7,0,sem*1.3)); w=v+noise.noise_vector(v*3.1)*.045; return noise.noise(v*.9)*.075+faceta(w,3.0,.105)+faceta(w*1.0+Vector((9,2,5)),7.5,.034)+noise.noise(v*14)*.004
def cincel(M,fondo=.0085):
    """Surcos de cincel en parches, cada uno con su direccion (sobre UV en metros), vetas y una patina que mancha."""
    K=M.node_tree; L=K.links.new; b=K.nodes['Principled BSDF']; uv=nodo(K,'ShaderNodeTexCoord').outputs['UV']
    def mt(op,x,y=None,z=None):
        m=nodo(K,'ShaderNodeMath',operation=op)
        for i,v in enumerate((x,y,z)):
            if v is None: continue
            if isinstance(v,(int,float)): m.inputs[i].default_value=v
            else: L(v,m.inputs[i])
        return m.outputs[0]
    def ruido(vec,e,det=2):
        q=nodo(K,'ShaderNodeTexNoise'); q.inputs['Scale'].default_value=e; q.inputs['Detail'].default_value=det; L(vec,q.inputs['Vector']); return q.outputs[0]
    vo=nodo(K,'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=2.7; L(uv,vo.inputs['Vector']); sc=nodo(K,'ShaderNodeSeparateColor'); L(vo.outputs['Color'],sc.inputs[0])
    ro=nodo(K,'ShaderNodeVectorRotate'); ro.rotation_type='Z_AXIS'; L(uv,ro.inputs['Vector']); L(mt('MULTIPLY_ADD',sc.outputs[0],1.5,.15),ro.inputs['Angle']); sx=nodo(K,'ShaderNodeSeparateXYZ'); L(ro.outputs[0],sx.inputs[0])
    x=mt('MULTIPLY_ADD',sx.outputs[0],31.0,mt('MULTIPLY',ruido(uv,7),1.7)); fr=mt('FRACT',x); fl=mt('FLOOR',x); cx=nodo(K,'ShaderNodeCombineXYZ'); L(mt('MULTIPLY',fl,3.17),cx.inputs[0]); L(mt('MULTIPLY',sx.outputs[1],8.0),cx.inputs[1]); L(mt('MULTIPLY',sc.outputs[1],40),cx.inputs[2])
    gol=nodo(K,'ShaderNodeMapRange'); gol.interpolation_type='SMOOTHSTEP'; gol.inputs[1].default_value=.36; gol.inputs[2].default_value=.60; L(ruido(cx.outputs[0],1,1),gol.inputs[0])
    dien=mt('MULTIPLY',mt('POWER',fr,.65),mt('SUBTRACT',1,mt('POWER',fr,9.0))); h=mt('ADD',mt('MULTIPLY',dien,gol.outputs[0]),mt('MULTIPLY',ruido(uv,55,4),.55))
    ve=nodo(K,'ShaderNodeMapRange'); ve.inputs[1].default_value=0; ve.inputs[2].default_value=.020; vt=nodo(K,'ShaderNodeMapping'); vt.inputs['Scale'].default_value=(.55,1.5,1); vt.inputs['Rotation'].default_value=(0,0,.12); L(uv,vt.inputs[0]); L(mt('ABSOLUTE',mt('SUBTRACT',ruido(vt.outputs[0],1.1,5),.5)),ve.inputs[0]); h=mt('ADD',h,mt('MULTIPLY',ve.outputs[0],1.4))
    bu=nodo(K,'ShaderNodeBump'); bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=fondo; L(h,bu.inputs['Height']); L(b.inputs['Normal'].links[0].from_socket,bu.inputs['Normal']); L(bu.outputs[0],b.inputs['Normal'])
    pa=nodo(K,'ShaderNodeValToRGB'); e=pa.color_ramp.elements; e[0].position=.36; e[0].color=(.42,.40,.38,1); e[1].position=.62; e[1].color=(1,1,1,1); L(ruido(uv,1.6,6),pa.inputs[0]); mu=nodo(K,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mu.inputs[0].default_value=1; L(b.inputs['Base Color'].links[0].from_socket,mu.inputs[6]); L(pa.outputs[0],mu.inputs[7])
    os_=nodo(K,'ShaderNodeMapRange'); os_.inputs[1].default_value=0; os_.inputs[2].default_value=.6; os_.inputs[3].default_value=.55; L(h,os_.inputs[0]); m2=nodo(K,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); m2.inputs[0].default_value=1; L(mu.outputs[2],m2.inputs[6]); gr=nodo(K,'ShaderNodeCombineColor'); [L(os_.outputs[0],gr.inputs[i]) for i in range(3)]; L(gr.outputs[0],m2.inputs[7]); L(m2.outputs[2],b.inputs['Base Color'])
def metrica(o,U):
    l=o.data.uv_layers.new(name='UV').data
    for q in o.data.loops: l[q.index].uv=U[q.vertex_index]
def rejilla(f,nu,nv,m,nombre,falta=None,sem=0,med=(4,4),rel=1.0):
    """f(u,v)->(punto,normal hacia adentro)."""
    V=[];C=[];U=[]
    for j in range(nv+1):
        for i in range(nu+1): p,nn=f(i/nu,j/nv); p=Vector(p); V.append(p+Vector(nn)*rug(p,sem)*rel); U.append((i/nu*med[0]+sem*1.7,j/nv*med[1]+sem))
    for j in range(nv):
        for i in range(nu):
            if falta and falta((i+.5)/nu,(j+.5)/nv): continue
            C.append((j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i))
    o=malla(nombre,V,C,m,True); metrica(o,U); return o
def puerta(t,g=0):
    """Contorno de la puerta baja: jambas a plomo y dintel apenas curvo. t en 0..1 desde el piso izquierdo al derecho."""
    a,h=.49+g,1.19+g; L=2*h+2*a; s=t*L
    if s<h: x,z=-a,s
    elif s<h+2*a: x,z=-a+(s-h),h
    else: x,z=a,h-(s-h-2*a)
    k=.055; dx,dz=max(0,abs(x)-(a-k)),max(0,z-(h-k)); r=math.hypot(dx,dz)
    if dx>0 and dz>0: q=k/max(dx,dz)*max(dx,dz)/r; x=math.copysign(a-k+dx*k/r*max(dx,dz)/k,x); z=h-k+dz*k/r*max(dx,dz)/k
    return x,z+.03*math.cos(x/a*1.4)*(z/h)**4
def construir(s,n):
    ro=pbr('rock_boulder_dry','2k',.55,.9,tinte=(.80,.72,.62)); cincel(ro); pi=pbr('rock_ground_02','2k',.7,1.2,tinte=(.70,.64,.58))
    W,H,Y0=1.55,1.98,-2.1; e=.30
    def seccion(u):     # boveda rebajada: de piso izquierdo a piso derecho
        t=-1.0+2.0*u; x=W*math.copysign(min(1,abs(t)*1.55),t); z=H*min(1,(1-max(0,(abs(t)-.62)/.38))) if abs(t)>.62 else H; z=min(z,H+.07-.10*(x/W)**2); return x,z
    def boveda(u,v):
        x,z=seccion(u); x2,z2=seccion(min(1,u+.004)); d=Vector((x2-x,0,z2-z)); nn=Vector((d.z,0,-d.x)).normalized() if d.length>1e-6 else Vector((0,0,-1)); return (x,Y0-.1+(YF-Y0+.30)*v,z),nn
    rejilla(boveda,250,190,ro,'Boveda',med=(6.4,4.6))
    rejilla(lambda u,v:((-1.8+3.6*u,Y0,-.1+2.3*v),(0,1,0)),60,40,ro,'Fondo',sem=4,med=(3.6,2.3))
    rejilla(lambda u,v:((-1.9+3.8*u,Y0-.2+(6.9)*v,0),(0,0,.35)),190,230,pi,'Piso',sem=2)
    def hueco(u,v): x,z=-2.0+4.0*u,-.15+2.75*v; return abs(x)<.52 and z<1.23
    rejilla(lambda u,v:((-2.0+4.0*u,YF,-.15+2.75*v),(0,-1,0)),240,166,ro,'Muro',hueco,sem=6,med=(4.0,2.75))
    def tunel(u,v):
        x,z=puerta(u,.05*v); y=YF-.05+.72*v; dd=Vector((-x,0,.6-z)).normalized(); return (x,y,z),dd*1.0*min(1,.35+v*4)
    rejilla(tunel,230,44,ro,'Jambas',sem=9,med=(3.4,.72),rel=.8)
    # labio de la puerta: une muro y jambas
    rejilla(lambda u,v:((puerta(u,.085*(1-v))[0],YF-.012-.020*math.sin(math.pi*v),puerta(u,.085*(1-v))[1]),(0,-1,0)),230,6,ro,'Labio',sem=9,med=(3.4,.085),rel=.35)
    # banco y su nicho
    def banco(u,v):
        k=v*3
        if k<1: p,nn=(.60,0,.54*k),(-1,0,0)
        else: p,nn=(.60+(k-1)*.48,0,.54),(0,0,1)
        r_=.035
        if abs(k-1)<.12: q=(1-abs(k-1)/.12); p=(p[0]+r_*q*.5,0,p[2]-r_*q*.5)
        return (p[0],-1.2+3.36*u,p[2]),Vector(nn)*.42
    rejilla(banco,220,96,ro,'Banco',sem=12,med=(3.36,1.5),rel=.9)
    # lienzos
    li=pano((.80,.73,.60),'Lino',2600,.15); b=li.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.25; b.inputs['Subsurface Radius'].default_value=(1,.7,.45); b.inputs['Subsurface Scale'].default_value=.006
    cargar('lienzo',li,(.665,-.02,.590),(0,0,-math.pi/2),.0016,1,1.0); cargar('rollo',li,(.735,.84,.590),(0,0,1.25),.0016,1,1.05)
    # la piedra redonda, corrida a la derecha en su canal
    R=.86; V=[];C=[];nu,nr=120,26; cp=Vector((1.07,3.22,.735))
    for cara in(0,1):
        for i in range(nr+1):
            for j in range(nu):
                f=i/nr; a=2*math.pi*j/nu; rr=R*f*(1+.018*noise.noise(Vector((math.cos(a)*1.5,math.sin(a)*1.5,3)))); y=(-.15 if cara==0 else .15)*(1-max(0,(f-.90)/.10)**2*.55); p=cp+Vector((rr*math.cos(a),y,rr*math.sin(a))); V.append(p+Vector((0,-1 if cara==0 else 1,0))*rug(p,21)*.55)
    for cara in(0,1):
        o=cara*(nr+1)*nu
        for i in range(nr): C+=[((o+i*nu+j,o+i*nu+(j+1)%nu,o+(i+1)*nu+(j+1)%nu,o+(i+1)*nu+j)[::1 if cara==0 else -1]) for j in range(nu)]
    C+=[(nr*nu+j,nr*nu+(j+1)%nu,(2*nr+1)*nu+(j+1)%nu,(2*nr+1)*nu+j) for j in range(nu)]; metrica(malla('Piedra',V,C,ro,True),[(p.x,p.z) for p in V])
    rnd=random.Random(6)                                    # cascajo que dejo el cincel
    for k in range(70):
        x=rnd.choice((-1,1))*rnd.uniform(.1,1.35)**1; y=rnd.uniform(-.9,2.05); r_=rnd.uniform(.006,.030)*(1.3 if abs(x)>1 else .8)
        if x>.5: x=rnd.uniform(.40,.56)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r_,location=(x,y,r_*.45+.012)); o=bpy.context.object; o.scale=(1,rnd.uniform(.6,1),rnd.uniform(.45,.8)); o.rotation_euler=(rnd.random(),rnd.random(),rnd.random()*6); poner(o,ro)
        for v in o.data.vertices: v.co*=1+.45*noise.noise(v.co/r_*1.1+Vector((k,0,0)))
    # afuera: huerto en bruma y cerros
    def suelo(u,v): x,y=-14+28*u,3.6+40*v**2; return (x,y,-.02+.05*v+.35*noise.noise(Vector((x*.25,y*.2,1)))*v),(0,0,1)
    rejilla(suelo,120,90,pbr('rock_ground_02','2k',.7,1.2,tinte=(.50,.40,.30)),'Huerto',sem=3)
    for i,(y,h,c_) in enumerate(((60,3.6,(.095,.085,.115)),(110,8,(.30,.215,.20)),(190,15,(.74,.46,.30)))):      # el cerro cede justo donde nace el sol
        V=[];C=[]
        for k in range(161): x=(k/160-.5)*y*2.4; z=.6+h*(.42+.5*noise.noise(Vector((k/160*6,i*7,0)))+.05*noise.noise(Vector((k/160*60,i*7,2))))*(1-.62*math.exp(-((x/y+SOL_X)/.13)**2)); V+=[(x,y,-6),(x,y,z)]
        C=[(2*k,2*k+2,2*k+3,2*k+1) for k in range(160)]; o=malla('Cerro',V,C,mat('Cerro',(0,0,0),1,emision=c_,fuerza=1.6)); o.visible_shadow=False; o.visible_diffuse=False
    ol=modelo('island_tree_02','1k',(-1.55,17,-.05),(0,0,1.1),.74)          # un olivo viejo del huerto
    for o in list(ol.children_recursive):
        if o.name!='island_tree_02_LOD1': bpy.data.objects.remove(o)
        else: ar=o
    for q_ in((-10.6,33,.4,.9),(-3.2,44,2.4,1.0),(1.9,40,4.0,.95),(-17.5,52,1.2,1.0)): c2=bpy.data.objects.new('Olivo',ar.data); s.collection.objects.link(c2); c2.location=(q_[0],q_[1],-.1); c2.rotation_euler=(0,0,q_[2]); c2.scale=(q_[3],)*3
    # el sol de la foto (u=.6001) girado hasta quedar en la misma direccion que el sol que alumbra
    cielo('qwantani_sunrise_puresky',.55,giro=-(.6001-.5)*2*math.pi-math.atan2(1,-SOL_X),color=(1,.86,.74))
    sol=luz('SUN',(0,0,5),26,(0,0,0),math.radians(.7),(1,.63,.30)); d=Vector((SOL_X,-1,-SOL_Z)); sol.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    a=luz('AREA',(-.05,2.75,.75),9,(.2,0,.5),.9,(.62,.76,1.0),tam_y=1.0); a.visible_camera=False; a.visible_glossy=False       # cielo que entra por la puerta
    luz('AREA',(-.7,-1.5,1.6),8,(.3,1,.5),1.1,(.34,.52,1.0))
    N=niebla((2.9,5.2,1.9),(0,.55,.98),.030,.55,(1,.92,.84)); s.cycles.volume_step_rate=2; s.cycles.volume_max_steps=64
    polvo(260,(.2,.9,.8),(1.6,2.4,1.2),.0006,(.03,-.02,.02),(1,.93,.8))
    c=camara((.05,-1.75,.96),(.2,2.2,.72),25,foco=(.735,.84,.62),f=4)
    recorrido(c,[(1,(.03,-1.78,.98),(.24,2.2,.70)),(n,(.455,-.70,.80),(.17,2.2,.76))],.004,foco=False)
    for f in range(1,n+1): s.frame_set(f); c.data.dof.focus_distance=(Vector((.735,.84,.62))-c.matrix_world.translation).length; c.data.dof.keyframe_insert('focus_distance',frame=f)
    s.frame_set(1); halo(.45,.6,1.2)
