"""Bloque J, el acto del origen: cielos de oro fotografiados, horizontes con aire, nieblas calidas y agua que recibe el sol."""
from nucleo import *
from lago import _N, vacio
import numpy as np
SOLES=dict(belfast_sunset_puresky=(.6047,2.11),industrial_sunset_02_puresky=(.5996,2.29),kloppenheim_06_puresky=(.6118,4.66),qwantani_sunset_puresky=(.5999,6.15),qwantani_sunrise_puresky=(.6001,2.20),kloppenheim_01_puresky=(.5981,3.34),industrial_sunset_puresky=(.6011,4.04),scythian_tombs_puresky=(.5989,13.18))
def cielo_oro(nombre,fuerza=1.0,az=0.0,res='4k',tinte=(1,1,1),sat=1.0,gama=1.0,alto=None,luz_f=None,baja=0.0,tope=None,comprime=None):
    """HDRI de cielo girado para que su sol quede en el acimut az (radianes desde +Y hacia +X). baja: hunde (rad) el cielo. alto: color por el que se multiplica el cenit.
    luz_f: factor de la luz que da a la escena frente a lo que ve la camara. tope: recorta el sol (evita ruido). Devuelve (k, color final, bg)."""
    w=bpy.context.scene.world; k=_N(w.node_tree); bg=w.node_tree.nodes['Background']; u,_=SOLES[nombre]; g=-(u-.5)*2*math.pi-math.pi/2+az
    tc=k.n('ShaderNodeTexCoord').outputs['Generated']; v=tc
    if baja:
        r=k.n('ShaderNodeMapping'); k.pon(r.inputs[0],v); r.inputs['Rotation'].default_value=(-baja,0,0); v=r.outputs[0]
    m=k.n('ShaderNodeMapping'); k.pon(m.inputs[0],v); m.inputs['Rotation'].default_value=(0,0,g)
    e=k.n('ShaderNodeTexEnvironment',interpolation='Cubic'); e.image=bpy.data.images.load(hdri(nombre,res),check_existing=True); k.pon(e.inputs[0],m.outputs[0]); c=e.outputs[0]
    if tope:
        q=k.n('ShaderNodeVectorMath',operation='MINIMUM'); k.pon(q.inputs[0],c); q.inputs[1].default_value=(tope,)*3; c=q.outputs[0]
    if comprime:      # rodilla suave: c/(1+c/comprime), para que el horizonte no se queme y las siluetas finas se lean
        q=k.n('ShaderNodeVectorMath',operation='MULTIPLY_ADD'); k.pon(q.inputs[0],c); q.inputs[1].default_value=(1/comprime,)*3; q.inputs[2].default_value=(1,1,1); q2=k.n('ShaderNodeVectorMath',operation='DIVIDE'); k.pon(q2.inputs[0],c); k.pon(q2.inputs[1],q.outputs[0]); c=q2.outputs[0]
    if gama!=1: q=k.n('ShaderNodeGamma'); k.pon(q.inputs[0],c); q.inputs[1].default_value=gama; c=q.outputs[0]
    if sat!=1: q=k.n('ShaderNodeHueSaturation'); k.pon(q.inputs['Color'],c); q.inputs['Saturation'].default_value=sat; c=q.outputs[0]
    c=k.mix(1.,c,tinte,'MULTIPLY')
    if alto:
        sx=k.n('ShaderNodeSeparateXYZ'); k.pon(sx.inputs[0],tc); c=k.mix(k.mr(sx.outputs[2],.02,.36),c,k.mix(1.,c,alto,'MULTIPLY'))
    k.pon(bg.inputs[0],c); bg.inputs[1].default_value=fuerza
    if luz_f is not None:
        lp=k.n('ShaderNodeLightPath'); vis=k.m('MAXIMUM',lp.outputs['Is Camera Ray'],k.m('MAXIMUM',lp.outputs['Is Glossy Ray'],lp.outputs['Is Transmission Ray'])); k.pon(bg.inputs[1],k.m('MULTIPLY',fuerza,k.mr(vis,0,1,luz_f,1,'LINEAR')))
    return k,c,bg
def en_az(az,d,z=0): return Vector((math.sin(az)*d,math.cos(az)*d,z))
def aire(nombre,verts,caras,cerca,lejos,alto,oro=None,az=0.,abre=.35):
    """Silueta con perspectiva aerea: 'cerca' arriba, se disuelve en 'lejos' al tocar el agua; 'oro' la enciende hacia el sol."""
    M,k,out=vacio(nombre); p=k.n('ShaderNodeNewGeometry').outputs['Position']; sx=k.n('ShaderNodeSeparateXYZ'); k.pon(sx.inputs[0],p)
    c=k.mix(k.mr(sx.outputs[2],0,alto),lejos,cerca)
    if oro:
        a=k.m('SUBTRACT',k.m('ARCTAN2',sx.outputs[0],sx.outputs[1]),az); g=k.m('EXPONENT',k.m('MULTIPLY',k.m('MULTIPLY',a,a),-1/abre**2)); c=k.mix(1.,c,k.mix(k.m('MULTIPLY',g,k.mr(sx.outputs[2],0,alto*1.6,1,.35)),(0,0,0),oro),'ADD')
    e=k.n('ShaderNodeEmission'); k.pon(e.inputs[0],c); k.pon(out.inputs[0],e.outputs[0]); o=malla(nombre,verts,caras,M); o.visible_shadow=False; o.visible_diffuse=False; return o
def arboleda(y,x0,x1,h,sem,forma=None,**kw):
    """Linea de arboles lejanos: copas redondas de distinto porte con borde de follaje, claros entre grupos."""
    R=random.Random(sem); m=int((x1-x0)/ (h*.028)); xs=np.linspace(x0,x1,m); z=np.zeros(m); x=x0
    while x<x1:
        gr=.5+.5*noise.noise(Vector((x*.9/h*.12,sem*3.3,0)))*1.7; an=h*R.uniform(.22,.62); al=h*max(.10,gr)*R.uniform(.55,1.05); q=np.clip(1-((xs-x)/an)**2,0,1)**.55*al; z=np.maximum(z,q); x+=an*R.uniform(.35,1.15)
    for i in range(m): z[i]=max(h*.05,z[i])*(forma(xs[i]) if forma else 1)*(1+.16*noise.noise(Vector((xs[i]/h*9,sem,1)))+.12*noise.noise(Vector((xs[i]/h*26,sem,2)))+.05*noise.noise(Vector((xs[i]/h*60,sem,3))))
    V=[];C=[]
    for i in range(m): V+=[(xs[i],y,-1),(xs[i],y,z[i])]
    for i in range(m-1): C.append((2*i,2*i+2,2*i+3,2*i+1))
    return aire('Arboleda',V,C,**kw)
def cerro(y,x0,x1,h,sem,esc,forma=None,m=600,**kw):
    V=[];C=[]
    for i in range(m+1):
        x=x0+(x1-x0)*i/m; b=0; a=1; fr=1/esc
        for o in range(6): b+=a*noise.noise(Vector((x*fr+sem*3.7,sem*9.1,o*3.3))); a*=.45; fr*=2.1
        V+=[(x,y,-2),(x,y,h*max(.02,(.5+b*.62))*(forma(x) if forma else 1))]
    for i in range(m): C.append((2*i,2*i+2,2*i+3,2*i+1))
    return aire('Cerro',V,C,**kw)
class Flujo:
    """Campo de flujo suave (rotacional, sin divergencia) evaluado de golpe para miles de puntos."""
    def __init__(s,sem,esc,n=14,vel=.5):
        r=np.random.default_rng(sem); k=r.normal(size=(n,3)); k/=np.linalg.norm(k,axis=1)[:,None]; mod=2*np.pi/esc*r.uniform(.5,1.7,n); q=r.normal(size=(n,3)); d=np.cross(k,q); d/=np.linalg.norm(d,axis=1)[:,None]
        s.k=k*mod[:,None]; s.d=d*(1/np.sqrt(n))*(r.uniform(.7,1.3,n))[:,None]; s.w=r.uniform(-1,1,n)*vel*2; s.f=r.uniform(0,6.28,n)
    def __call__(s,p,t): return np.cos(p@s.k.T+s.w*t+s.f)@s.d
def al_cuadro(fn):
    def h(esc,dep=None): fn(esc.frame_current)
    bpy.app.handlers.frame_change_pre.append(h); fn(bpy.context.scene.frame_current)
def sol(k,c,alt,az=0.0,radio=.0080,fuerza=40.,color=(1.,.50,.14),aura=1.0,rug=None):
    """Disco del sol en el cielo, con su aureola. alt: funcion f->altura (rad). radio en rad (.0047 es el real; con bruma se ve mayor). Se puede llamar tras cielo_oro."""
    w=bpy.context.scene.world; bg=w.node_tree.nodes['Background']; F=bpy.context.scene.frame_end; tc=k.n('ShaderNodeTexCoord').outputs['Generated']; v=k.n('ShaderNodeCombineXYZ')
    for f in range(1,F+1):
        a=alt(f)
        for i,x in enumerate((math.sin(az)*math.cos(a),math.cos(az)*math.cos(a),math.sin(a))): v.inputs[i].default_value=x; v.inputs[i].keyframe_insert('default_value',frame=f)
    d=k.n('ShaderNodeVectorMath',operation='DISTANCE'); k.pon(d.inputs[0],tc); k.pon(d.inputs[1],v.outputs[0]); r=d.outputs['Value']
    e=k.m('MULTIPLY',k.mr(r,radio*.94,radio*1.05,1,0),fuerza)
    for am,es in((.55,.018),(.16,.060),(.045,.22)): e=k.m('ADD',e,k.m('MULTIPLY',k.m('EXPONENT',k.m('MULTIPLY',r,-1/es)),am*aura))
    q=k.n('ShaderNodeVectorMath',operation='SCALE'); q.inputs[0].default_value=color; k.pon(q.inputs['Scale'],e); c=k.mix(1.,c,q.outputs[0],'ADD'); k.pon(bg.inputs[0],c); return c
def camina(cam,fn):
    """Camara libre: fn(f)->(posicion, punto que mira, lente, distancia de foco). La suavidad es de quien la escribe."""
    prev=None
    for f in range(1,bpy.context.scene.frame_end+1):
        l,m,le,fo=fn(f); l,m=Vector(l),Vector(m); q=(m-l).to_track_quat('-Z','Y')
        if prev is not None: q.make_compatible(prev)
        prev=q.copy(); cam.location=l; cam.rotation_quaternion=q; cam.data.lens=le; cam.data.dof.focus_distance=fo
        cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f); cam.data.keyframe_insert('lens',frame=f); cam.data.dof.keyframe_insert('focus_distance',frame=f)
def bruma_oro(y,ancho,alto,alfa,sem,color=(.55,.30,.13),az=0.,vel=.12,x=0,rizo=1.0,k0=(.38,.70),caida=1.6,sombra=(.12,.09,.10),pie=.02):
    """Sabana de niebla baja a contraluz: dorada hacia el sol, fria lejos de el."""
    M,k,out=vacio('BrumaOro'); g=k.n('ShaderNodeNewGeometry').outputs['Position']; sx=k.n('ShaderNodeSeparateXYZ'); k.pon(sx.inputs[0],g); s=max(1.,y/12.)
    co=k.n('ShaderNodeCombineXYZ'); k.pon(co.inputs[0],k.m('ADD',sx.outputs[0],k.tiempo(vel))); co.inputs[1].default_value=sem*13.7; k.pon(co.inputs[2],sx.outputs[2])
    d=k.mr(k.ruido(k.mapa(co.outputs[0],(.42/s*rizo,1,1.3/s*rizo)).outputs[0],1,5,w=k.tiempo(.05),rug=.56),*k0); z=k.m('DIVIDE',sx.outputs[2],alto)
    d=k.m('MULTIPLY',k.m('MULTIPLY',d,k.m('POWER',k.m('SUBTRACT',1.,z,sat=True),caida)),k.mr(sx.outputs[2],-.01,alto*pie,.0,1))
    a=k.m('SUBTRACT',k.m('ARCTAN2',sx.outputs[0],sx.outputs[1]),az); w=k.m('EXPONENT',k.m('MULTIPLY',k.m('MULTIPLY',a,a),-1/.30**2))
    e=k.n('ShaderNodeEmission'); k.pon(e.inputs[0],k.mix(w,sombra,color)); tr=k.n('ShaderNodeBsdfTransparent'); ms=k.n('ShaderNodeMixShader'); k.pon(ms.inputs[0],k.m('MULTIPLY',d,alfa)); k.pon(ms.inputs[1],tr.outputs[0]); k.pon(ms.inputs[2],e.outputs[0]); k.pon(out.inputs[0],ms.outputs[0])
    o=malla('BrumaOro',[(x-ancho/2,y,0),(x+ancho/2,y,0),(x+ancho/2,y,alto),(x-ancho/2,y,alto)],[(0,1,2,3)],M); o.visible_shadow=False; o.visible_diffuse=False; return o
