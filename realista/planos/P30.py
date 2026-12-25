from nucleo import *
from oficina import cargar, pano, nodo
import numpy as np
AJUSTES=dict(muestras=32,paso=6)
# La tumba vacia: sepulcro excavado en la roca, visto desde dentro. Lienzos en su sitio, el sudario doblado aparte (Juan 20:7),
# la piedra corrida y el sol naciente que entra hasta el banco. La camara camina hacia la luz.
YF=2.2                                            # cara interior del muro de la puerta
def rug(p,sem=0):
    """Relieve de roca picada a mano: bultos, vetas inclinadas y golpes de cincel."""
    v=Vector(p); a=noise.noise(v*.9+Vector((sem,0,0)))*.085+noise.noise(v*2.6+Vector((0,sem,3)))*.036+noise.noise(v*7)*.012
    c=(v.z*1.0+v.x*.45+v.y*.35)*21+noise.noise(v*2.2)*3; return a+.016*abs(math.sin(c))**.7*(.5+noise.noise(v*4+Vector((7,1,0))))
def rejilla(f,nu,nv,m,nombre,falta=None,sem=0):
    """f(u,v)->(punto,normal hacia adentro)."""
    V=[];C=[]
    for j in range(nv+1):
        for i in range(nu+1): p,nn=f(i/nu,j/nv); p=Vector(p); V.append(p+Vector(nn)*rug(p,sem))
    for j in range(nv):
        for i in range(nu):
            if falta and falta((i+.5)/nu,(j+.5)/nv): continue
            C.append((j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i))
    return malla(nombre,V,C,m,True)
def puerta(t,g=0):
    """Contorno de la puerta baja: jambas a plomo y dintel apenas curvo. t en 0..1 desde el piso izquierdo al derecho."""
    a,h=.47+g,1.18+g; L=2*h+2*a; s=t*L
    if s<h: x,z=-a,s
    elif s<h+2*a: x,z=-a+(s-h),h
    else: x,z=a,h-(s-h-2*a)
    k=.055; dx,dz=max(0,abs(x)-(a-k)),max(0,z-(h-k)); r=math.hypot(dx,dz)
    if dx>0 and dz>0: q=k/max(dx,dz)*max(dx,dz)/r; x=math.copysign(a-k+dx*k/r*max(dx,dz)/k,x); z=h-k+dz*k/r*max(dx,dz)/k
    return x,z+.03*math.cos(x/a*1.4)*(z/h)**4
def construir(s,n):
    ro=pbr('worn_rock_natural_01','2k',.62,1.3,tinte=(.90,.84,.76)); pi=pbr('rock_ground_02','2k',.7,1.2,tinte=(.85,.72,.58))
    for M in(ro,):      # golpes de cincel finos, por debajo de la malla
        K=M.node_tree; b=K.nodes['Principled BSDF']; tc=nodo(K,'ShaderNodeTexCoord'); mp=nodo(K,'ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(.5,.7,.6); mp.inputs['Scale'].default_value=(5,34,9); t=nodo(K,'ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1; t.inputs['Detail'].default_value=5; t.inputs['Distortion'].default_value=.6; K.links.new(tc.outputs['Object'],mp.inputs[0]); K.links.new(mp.outputs[0],t.inputs['Vector']); bu=nodo(K,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.75; bu.inputs['Distance'].default_value=.022; K.links.new(t.outputs[0],bu.inputs['Height']); K.links.new(b.inputs['Normal'].links[0].from_socket,bu.inputs['Normal']); K.links.new(bu.outputs[0],b.inputs['Normal'])
    W,H,Y0=1.55,1.98,-2.1; e=.30
    def seccion(u):     # boveda rebajada: de piso izquierdo a piso derecho
        t=-1.0+2.0*u; x=W*math.copysign(min(1,abs(t)*1.55),t); z=H*min(1,(1-max(0,(abs(t)-.62)/.38))) if abs(t)>.62 else H; z=min(z,H+.07-.10*(x/W)**2); return x,z
    def boveda(u,v):
        x,z=seccion(u); x2,z2=seccion(min(1,u+.004)); d=Vector((x2-x,0,z2-z)); nn=Vector((d.z,0,-d.x)).normalized() if d.length>1e-6 else Vector((0,0,-1)); return (x,Y0-.1+(YF-Y0+.30)*v,z),nn
    rejilla(boveda,190,150,ro,'Boveda')
    rejilla(lambda u,v:((-1.8+3.6*u,Y0,-.1+2.3*v),(0,1,0)),60,40,ro,'Fondo',sem=4)
    rejilla(lambda u,v:((-1.9+3.8*u,Y0-.2+(6.9)*v,0),(0,0,.35)),190,230,pi,'Piso',sem=2)
    def hueco(u,v): x,z=-2.0+4.0*u,-.15+2.75*v; return abs(x)<.52 and z<1.23
    rejilla(lambda u,v:((-2.0+4.0*u,YF,-.15+2.75*v),(0,-1,0)),190,130,ro,'Muro',hueco,sem=6)
    def tunel(u,v):
        x,z=puerta(u,.05*v); y=YF-.05+.72*v; dd=Vector((-x,0,.6-z)).normalized(); return (x,y,z),dd*1.0*min(1,.35+v*4)
    rejilla(tunel,230,44,ro,'Jambas',sem=9)
    # labio de la puerta: une muro y jambas
    rejilla(lambda u,v:((puerta(u,.085*(1-v))[0],YF-.012-.020*math.sin(math.pi*v),puerta(u,.085*(1-v))[1]),(0,-1,0)),230,6,ro,'Labio',sem=9)
    # banco y su nicho
    def banco(u,v):
        k=v*3
        if k<1: p,nn=(.60,0,.54*k),(-1,0,0)
        else: p,nn=(.60+(k-1)*.48,0,.54),(0,0,1)
        r_=.035
        if abs(k-1)<.12: q=(1-abs(k-1)/.12); p=(p[0]+r_*q*.5,0,p[2]-r_*q*.5)
        return (p[0],-1.2+3.36*u,p[2]),Vector(nn)*.42
    rejilla(banco,200,96,ro,'Banco',sem=12)
    # lienzos
    li=pano((.80,.73,.60),'Lino',2600,.15); b=li.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.25; b.inputs['Subsurface Radius'].default_value=(1,.7,.45); b.inputs['Subsurface Scale'].default_value=.006
    cargar('lienzo',li,(.665,.30,.585),(0,0,-math.pi/2),.0016,1,1.0); cargar('rollo',li,(.86,1.27,.583),(0,0,1.25),.0016,1,1.05)
    # la piedra redonda, corrida a la derecha en su canal
    R=.86; V=[];C=[];nu,nr=120,26; cp=Vector((.98,3.22,.735))
    for cara in(0,1):
        for i in range(nr+1):
            for j in range(nu):
                f=i/nr; a=2*math.pi*j/nu; rr=R*f*(1+.018*noise.noise(Vector((math.cos(a)*1.5,math.sin(a)*1.5,3)))); y=(-.15 if cara==0 else .15)*(1-max(0,(f-.90)/.10)**2*.55); p=cp+Vector((rr*math.cos(a),y,rr*math.sin(a))); V.append(p+Vector((0,-1 if cara==0 else 1,0))*rug(p*1.4,21)*.5)
    for cara in(0,1):
        o=cara*(nr+1)*nu
        for i in range(nr): C+=[((o+i*nu+j,o+i*nu+(j+1)%nu,o+(i+1)*nu+(j+1)%nu,o+(i+1)*nu+j)[::1 if cara==0 else -1]) for j in range(nu)]
    C+=[(nr*nu+j,nr*nu+(j+1)%nu,(2*nr+1)*nu+(j+1)%nu,(2*nr+1)*nu+j) for j in range(nu)]; malla('Piedra',V,C,ro,True)
    rnd=random.Random(6)                                    # cascajo que dejo el cincel
    for k in range(70):
        x=rnd.choice((-1,1))*rnd.uniform(.1,1.35)**1; y=rnd.uniform(-.9,2.05); r_=rnd.uniform(.006,.030)*(1.3 if abs(x)>1 else .8)
        if x>.5: x=rnd.uniform(.40,.56)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r_,location=(x,y,r_*.45+.012)); o=bpy.context.object; o.scale=(1,rnd.uniform(.6,1),rnd.uniform(.45,.8)); o.rotation_euler=(rnd.random(),rnd.random(),rnd.random()*6); poner(o,ro)
        for v in o.data.vertices: v.co*=1+.45*noise.noise(v.co/r_*1.1+Vector((k,0,0)))
    # afuera: huerto en bruma y cerros
    def suelo(u,v): x,y=-14+28*u,3.6+40*v**2; return (x,y,-.02+.05*v+.35*noise.noise(Vector((x*.25,y*.2,1)))*v),(0,0,1)
    rejilla(suelo,120,90,pbr('rock_ground_02','2k',.7,1.2,tinte=(.50,.40,.30)),'Huerto',sem=3)
    for i,(y,h,c_) in enumerate(((60,7,.10),(110,15,.20),(190,26,.34))):
        V=[];C=[]
        for k in range(121): x=(k/120-.5)*y*2.4; z=h*(.42+.5*noise.noise(Vector((k/120*4.5,i*7,0)))+.08*noise.noise(Vector((k/120*24,i*7,2)))); V+=[(x,y,-6),(x,y,z)]
        C=[(2*k,2*k+2,2*k+3,2*k+1) for k in range(120)]; malla('Cerro',V,C,mat('Cerro',(0,0,0),1,emision=(1.0*c_*2.6,.56*c_*2.6,.34*c_*2.6),fuerza=1.0))
    ol=modelo('island_tree_02','1k',(.35,16,-.05),(0,0,1.1),.74)          # un olivo viejo del huerto
    for o in list(ol.children_recursive):
        if o.name!='island_tree_02_LOD1': bpy.data.objects.remove(o)
        else: ar=o
    for q_ in((-5.2,31,.4,.9),(6.5,38,2.4,1.0),(1.9,47,4.0,.95)): c2=bpy.data.objects.new('Olivo',ar.data); s.collection.objects.link(c2); c2.location=(q_[0],q_[1],-.1); c2.rotation_euler=(0,0,q_[2]); c2.scale=(q_[3],)*3
    cielo('qwantani_sunrise_puresky',.6,giro=math.radians(0),color=(1,.80,.62))
    sol=luz('SUN',(0,0,5),22,(0,0,0),math.radians(.7),(1,.66,.34)); d=Vector((.50,-1,-.185)); sol.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    a=luz('AREA',(-.05,2.75,.75),14,(.2,0,.5),.9,(1,.78,.56),tam_y=1.0); a.visible_camera=False; a.visible_glossy=False
    luz('AREA',(-.6,-1.6,1.5),5.5,(.3,1,.5),.8,(.40,.56,1.0))
    N=niebla((2.9,5.2,1.9),(0,.55,.98),.045,.62,(1,.9,.78),variacion=.45); s.cycles.volume_step_rate=2; s.cycles.volume_max_steps=64
    polvo(420,(.2,.9,.8),(1.6,2.4,1.2),.0010,(.03,-.02,.02),(1,.93,.8))
    c=camara((-.5,-1.75,1.12),(0,2,.8),25,foco=(.65,.8,.6),f=4)
    recorrido(c,[(1,(-.56,-1.74,.84),(.24,2.0,.70)),(n,(-.26,-.55,.90),(.12,2.2,.76))],.006)
