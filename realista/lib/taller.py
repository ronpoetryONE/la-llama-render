"""Taller del bloque I: utileria hecha a mano (telas ya caidas, tornos, tulipanes, regalo, cubiertos, vapor, chaquetas)."""
from nucleo import *
import numpy as np
from mathutils.kdtree import KDTree
TEL=os.path.join(os.path.dirname(os.path.abspath(__file__)),'telas')
C2=bpy.context
# ---------- mallas ----------
def tela(nombre,m=None,loc=(0,0,0),rot=(0,0,0),grosor=.002,sub=1,padre=None,relleno=0,offset=1):
    if not os.path.exists(f"{TEL}/{nombre}.npz"): print("FALTA TELA",nombre); return vacio(nombre)
    d=np.load(f'{TEL}/{nombre}.npz'); v=d['v']; c=d['c']; uv=d['uv']; me=bpy.data.meshes.new(nombre); me.from_pydata([tuple(x) for x in v.tolist()],[],[tuple(i for i in f if i>=0) for f in c.tolist()]); 
    l=me.uv_layers.new(name='UV'); li=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li); l.data.foreach_set('uv',uv[li].ravel()); me.update(); me.shade_smooth()
    o=bpy.data.objects.new(nombre,me); C2.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    if m: me.materials.append(m)
    if grosor: q=o.modifiers.new('G','SOLIDIFY'); q.thickness=grosor; q.offset=offset
    if sub: q=o.modifiers.new('S','SUBSURF'); q.levels=0; q.render_levels=sub
    if padre: o.parent=padre
    return o
def torno(perfil,m,loc=(0,0,0),n=64,padre=None,sub=1,rot=(0,0,0)):
    """perfil: [(radio,z)] de abajo arriba"""
    V=[];C=[];k=len(perfil)
    for i in range(n):
        a=2*math.pi*i/n; V+=[(r*math.cos(a),r*math.sin(a),z) for r,z in perfil]
    for i in range(n):
        for j in range(k-1): a=i*k+j; b=((i+1)%n)*k+j; C.append((a,b,b+1,a+1))
    o=malla('Torno',V,C,m,True); o.location=loc; o.rotation_euler=rot
    if sub: q=o.modifiers.new('S','SUBSURF'); q.levels=0; q.render_levels=sub
    if padre: o.parent=padre
    return o
def tubo(pts,r,m,padre=None,radios=None,loc=(0,0,0),ciclo=False,res=4,suave_=True):
    cv=bpy.data.curves.new('Tubo','CURVE'); cv.dimensions='3D'; cv.bevel_depth=r; cv.bevel_resolution=res; cv.use_fill_caps=True
    if suave_ and len(pts)>2:
        s=cv.splines.new('NURBS'); s.points.add(len(pts)-1); s.order_u=min(4,len(pts)); s.use_endpoint_u=not ciclo; s.resolution_u=6
    else: s=cv.splines.new('POLY'); s.points.add(len(pts)-1)
    for i,(p,q) in enumerate(zip(s.points,pts)): p.co=(*q,1); p.radius=radios[i] if radios else 1
    s.use_cyclic_u=ciclo; s.use_smooth=True; o=bpy.data.objects.new('Tubo',cv); C2.scene.collection.objects.link(o); cv.materials.append(m); o.location=loc
    if padre: o.parent=padre
    return o
def cinta(pts,anchos,normales,m,padre=None,grosor=.0004,sub=2):
    """cinta plana a lo largo de pts; normales = direccion del ancho en cada punto"""
    V=[];C=[]
    for p,w,n in zip(pts,anchos,normales): p=Vector(p); n=Vector(n).normalized(); V+=[tuple(p-n*w/2),tuple(p),tuple(p+n*w/2)]
    for i in range(len(pts)-1): a=i*3; C+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    o=malla('Cinta',V,C,m,True); q=o.modifiers.new('G','SOLIDIFY'); q.thickness=grosor; q.offset=0; q=o.modifiers.new('S','SUBSURF'); q.levels=0; q.render_levels=sub
    if padre: o.parent=padre
    return o
def vacio(nombre='Grupo',loc=(0,0,0),rot=(0,0,0),esc=1,padre=None):
    e=bpy.data.objects.new(nombre,None); C2.scene.collection.objects.link(e); e.location=loc; e.rotation_euler=rot; e.scale=(esc,)*3
    if padre: e.parent=padre
    return e
def pieza(nombre,partes,loc=(0,0,0),rot=(0,0,0),esc=1.0,centrar=True,res='1k'):
    """Extrae de un modelo las mallas cuyo nombre contiene alguna de 'partes' y las apoya en z=0 centradas en su propio origen."""
    p=modelo(nombre,res); C2.view_layer.update(); g=vacio(nombre); q=[o for o in mallas(p) if any(x in o.name for x in partes)] if partes else [o for o in mallas(p) if o.name.startswith(nombre[:6])]
    cs=[o.matrix_world@Vector(b) for o in q for b in o.bound_box]; lo=Vector([min(c[i] for c in cs) for i in range(3)]); hi=Vector([max(c[i] for c in cs) for i in range(3)]); cen=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z)) if centrar else Vector((0,0,0))
    ms=[o.matrix_world.copy() for o in q]
    for o,mw in zip(q,ms): o.parent=g; o.matrix_parent_inverse=Matrix(); o.matrix_basis=Matrix.Translation(-cen)@mw
    for o in [p]+hijos(p):
        if o not in q: o.hide_render=True; o.hide_viewport=True
    g.location=loc; g.rotation_euler=rot; g.scale=(esc,)*3; return g
# ---------- materiales ----------
def nodo(N,tipo,**k):
    n=N.nodes.new(tipo)
    for a,v in k.items(): setattr(n,a,v)
    return n
def tejido(color,tex='rough_linen',escala=2.5,relieve=.6,variacion=.12,brillo=.25,pasa=0,res='2k',rug=1.0):
    """tela con trama real (normal y rugosidad de Poly Haven) y color propio, con pelusa en el borde"""
    M=pbr(tex,res,escala,relieve,caja=False,rug=rug); N=M.node_tree; b=N.nodes['Principled BSDF']; bc=b.inputs['Base Color']
    for l in list(bc.links): N.links.remove(l)
    t=nodo(N,'ShaderNodeTexNoise'); t.inputs['Scale'].default_value=6; t.inputs['Detail'].default_value=5; tc=nodo(N,'ShaderNodeTexCoord'); N.links.new(tc.outputs['UV'],t.inputs['Vector']); r=nodo(N,'ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.3; e[1].position=.7
    e[0].color=(*[c*(1-variacion) for c in color],1); e[1].color=(*[min(1,c*(1+variacion*.6)) for c in color],1); N.links.new(t.outputs[0],r.inputs[0]); N.links.new(r.outputs[0],bc); b.inputs['Sheen Weight'].default_value=brillo; b.inputs['Sheen Roughness'].default_value=.45
    if pasa:
        o=N.nodes['Material Output']; tr=nodo(N,'ShaderNodeBsdfTranslucent'); N.links.new(r.outputs[0],tr.inputs[0]); mx=nodo(N,'ShaderNodeMixShader'); mx.inputs[0].default_value=pasa; N.links.new(b.outputs[0],mx.inputs[1]); N.links.new(tr.outputs[0],mx.inputs[2]); N.links.new(mx.outputs[0],o.inputs['Surface'])
    return M
def vidrio_fino(tinte=(1,1,1),reflejo=1.0,rug=.0,ondas=0):
    """vidrio delgado barato: deja pasar la luz y las sombras, refleja segun el angulo"""
    M=bpy.data.materials.new('VidrioFino'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); o=N.nodes['Material Output']; t=nodo(N,'ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*tinte,1); g=nodo(N,'ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=rug; f=nodo(N,'ShaderNodeFresnel'); f.inputs[0].default_value=1.5; m=nodo(N,'ShaderNodeMath',operation='MULTIPLY'); m.inputs[1].default_value=reflejo; mx=nodo(N,'ShaderNodeMixShader')
    if ondas:
        w=nodo(N,'ShaderNodeTexNoise'); w.inputs['Scale'].default_value=5; b=nodo(N,'ShaderNodeBump'); b.inputs['Distance'].default_value=ondas; N.links.new(w.outputs[0],b.inputs['Height']); N.links.new(b.outputs[0],g.inputs['Normal'])
    N.links.new(f.outputs[0],m.inputs[0]); lp=nodo(N,'ShaderNodeLightPath'); m2=nodo(N,'ShaderNodeMath',operation='MULTIPLY'); inv=nodo(N,'ShaderNodeMath',operation='SUBTRACT'); inv.inputs[0].default_value=1; N.links.new(lp.outputs['Is Shadow Ray'],inv.inputs[1]); N.links.new(m.outputs[0],m2.inputs[0]); N.links.new(inv.outputs[0],m2.inputs[1])
    N.links.new(m2.outputs[0],mx.inputs[0]); N.links.new(t.outputs[0],mx.inputs[1]); N.links.new(g.outputs[0],mx.inputs[2]); N.links.new(mx.outputs[0],o.inputs['Surface']); return M
def laton(rug=.28,tono=(.72,.46,.17)):
    M=mat('Laton',tono,rug,1); N=M.node_tree; b=N.nodes['Principled BSDF']; t=nodo(N,'ShaderNodeTexNoise'); t.inputs['Scale'].default_value=28; t.inputs['Detail'].default_value=6; tc=nodo(N,'ShaderNodeTexCoord'); N.links.new(tc.outputs['Object'],t.inputs['Vector']); r=nodo(N,'ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.7; r.inputs[3].default_value=rug*.75; r.inputs[4].default_value=rug*1.7; N.links.new(t.outputs[0],r.inputs[0]); N.links.new(r.outputs[0],b.inputs['Roughness'])
    c=nodo(N,'ShaderNodeValToRGB'); e=c.color_ramp.elements; e[0].position=.38; e[0].color=(*tono,1); e[1].position=.75; e[1].color=(tono[0]*.55,tono[1]*.45,tono[2]*.4,1); N.links.new(t.outputs[0],c.inputs[0]); N.links.new(c.outputs[0],b.inputs['Base Color']); return M
# ---------- tulipanes ----------
def _petalo(R,h,phi,ancho,abre,m,pad,nu=9,nt=14,punta=1.0,s=0):
    V=[];C=[]
    for j in range(nt+1):
        t=j/nt; r=R*(math.sin(math.pi*min(1,.10+.72*t**.8))**.75)+abre*t**3; w=ancho*(math.sin(math.pi*(.13+.87*t))**.62 if t<.999 else .02)
        for i in range(nu+1):
            u=i/nu*2-1; a=phi+u*w; rr=r*(1+.05*u*u)+.0012*noise.noise(Vector((u*2,t*4,s*9.1))); z=h*t*(1-.05*u*u)+.002*noise.noise(Vector((u*3,t*3,s*5+3))); V.append((rr*math.cos(a),rr*math.sin(a),z))
    for j in range(nt):
        for i in range(nu): k=j*(nu+1)+i; C.append((k,k+1,k+nu+2,k+nu+1))
    o=malla('Petalo',V,C,m,True); q=o.modifiers.new('G','SOLIDIFY'); q.thickness=.0006; q=o.modifiers.new('S','SUBSURF'); q.levels=0; q.render_levels=1; o.parent=pad; return o
def mat_petalo(c0,c1):
    M=mat('Petalo',c1,.42); N=M.node_tree; b=N.nodes['Principled BSDF']; tc=nodo(N,'ShaderNodeTexCoord'); sx=nodo(N,'ShaderNodeSeparateXYZ'); N.links.new(tc.outputs['Object'],sx.inputs[0]); r=nodo(N,'ShaderNodeMapRange'); r.inputs[1].default_value=0; r.inputs[2].default_value=.05; N.links.new(sx.outputs[2],r.inputs[0]); c=nodo(N,'ShaderNodeValToRGB'); e=c.color_ramp.elements; e[0].color=(*c0,1); e[0].position=.05; e[1].color=(*c1,1); e[1].position=.55; N.links.new(r.outputs[0],c.inputs[0])
    n=nodo(N,'ShaderNodeTexNoise'); mp=nodo(N,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(260,260,14); N.links.new(tc.outputs['Object'],mp.inputs[0]); N.links.new(mp.outputs[0],n.inputs['Vector']); mx=nodo(N,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=.35; N.links.new(c.outputs[0],mx.inputs[6]); N.links.new(n.outputs[0],mx.inputs[7]); N.links.new(mx.outputs[2],b.inputs['Base Color'])
    tr=nodo(N,'ShaderNodeBsdfTranslucent'); N.links.new(mx.outputs[2],tr.inputs[0]); s=nodo(N,'ShaderNodeMixShader'); s.inputs[0].default_value=.38; N.links.new(b.outputs[0],s.inputs[1]); N.links.new(tr.outputs[0],s.inputs[2]); N.links.new(s.outputs[0],N.nodes['Material Output'].inputs['Surface']); return M
def _hoja(base,dirh,largo,ancho,caida,m,pad,s):
    r=random.Random(s); V=[];C=[];n=16; d=Vector((math.cos(dirh),math.sin(dirh),0)); p=Vector(base); t=Vector((d.x*.25,d.y*.25,1)).normalized(); lat=Vector((-d.y,d.x,0))
    for i in range(n+1):
        k=i/n; w=ancho*math.sin(math.pi*min(1,k*.93+.06))**.7*(1-.25*k); nrm=t.cross(lat).normalized(); tw=lat*math.cos(k*.8)+nrm*math.sin(k*.8); V+=[tuple(p-tw*w+nrm*w*-.35),tuple(p),tuple(p+tw*w+nrm*w*-.35)]
        t=(t+d*caida*.09*(1+2.2*k)+Vector((0,0,-caida*.085*(k*2.2)))).normalized(); p=p+t*largo/n
    for i in range(n): a=i*3; C+=[(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)]
    o=malla('Hoja',V,C,m,True); q=o.modifiers.new('G','SOLIDIFY'); q.thickness=.0009; q=o.modifiers.new('S','SUBSURF'); q.levels=0; q.render_levels=2; o.parent=pad
def tulipanes(loc,boca,n=11,semilla=5,alto=.20,abanico=.75,colores=None,padre=None):
    """ramo fresco que nace en 'boca' (radio de la boca del florero). alto = largo visible del tallo"""
    g=vacio('Ramo',loc,padre=padre); r=random.Random(semilla); cs=colores or [((.75,.60,.18),(.55,.035,.05)),((.80,.72,.30),(.86,.80,.66)),((.75,.55,.20),(.72,.16,.14))]; ms=[mat_petalo(*c) for c in cs]
    vt=mat('Tallo',(.12,.24,.06),.45,sss=.1,sesc=.004); vh=mat('HojaT',(.07,.17,.06),.38); N=vh.node_tree; tr=nodo(N,'ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.14,.30,.05,1); mx=nodo(N,'ShaderNodeMixShader'); mx.inputs[0].default_value=.35; N.links.new(N.nodes['Principled BSDF'].outputs[0],mx.inputs[1]); N.links.new(tr.outputs[0],mx.inputs[2]); N.links.new(mx.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    for i in range(n):
        an=i*2.39996+r.random()*.5; f=math.sqrt((i+.4)/n); inc=abanico*f*(.85+r.random()*.3); L=alto*(1.12-.32*f+r.random()*.16); d=Vector((math.cos(an),math.sin(an),0)); p=d*boca*.75*f-Vector((0,0,.05)); t=(Vector((0,0,1))+d*inc*.55).normalized(); pts=[tuple(p)]
        for k in range(7): t=(t+d*inc*.085*(k/3)+Vector((r.random()-.5,r.random()-.5,0))*.05).normalized(); p=p+t*(L+.05)/7; pts.append(tuple(p))
        tubo(pts,.0032,vt,g,radios=[1.15]*4+[1]*4); fl=vacio('Flor',tuple(p-t*.002),t.to_track_quat('Z','Y').to_euler(),1,g); m=ms[0 if i%5 in(0,2,3) else 1 if i%5==1 else 2]; e=.92+r.random()*.22; ab=.002+.012*r.random()**2
        for q in range(3): _petalo(.0185*e,.052*e,q*2.0944+an,1.08,ab*.5,m,fl,s=i*7+q)
        for q in range(3): _petalo(.0215*e,.050*e,q*2.0944+1.047+an,1.02,ab,m,fl,s=i*7+q+3)
    for i in range(9): _hoja((math.cos(i*2.4)*boca*.6,math.sin(i*2.4)*boca*.6,-.03),i*2.4+r.random(),alto*(.95+r.random()*.5),.013+r.random()*.006,.7+r.random()*.9,vh,g,i)
    return g
# ---------- regalo ----------
def regalo(tam=(.24,.17,.095),papel=(.30,.022,.030),cinta_=(.80,.68,.46),loc=(0,0,0),rotz=0,etiqueta=True):
    g=vacio('Regalo',loc,(0,0,rotz)); x,y,z=tam; mp=tejido(papel,'rough_linen',4,.10,.10,0,rug=.8); mp.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.15
    V=[];C=[];n=22   # caja con papel que cede un poco y arrugas suaves en las puntas
    bpy.ops.mesh.primitive_cube_add(size=1); o=C2.object; o.scale=(x,y,z); o.location=(0,0,z/2); bpy.ops.object.transform_apply(location=True,scale=True); b=o.modifiers.new('B','BEVEL'); b.width=.0035; b.segments=3; o.data.materials.append(mp); o.parent=g; bpy.ops.object.modifier_apply(modifier='B')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.subdivide(number_cuts=8); bpy.ops.uv.cube_project(cube_size=1); bpy.ops.object.mode_set(mode='OBJECT')
    nv=[x_.normal.copy() for x_ in o.data.vertices]
    for v,nn in zip(o.data.vertices,nv):
        p=v.co.copy(); e=abs(p.x)/(x/2); d=.0016*noise.noise(p*26)+.0016*e**4*noise.noise(Vector((p.x*8,p.y*70,p.z*70))); v.co=p+nn*d
    o.data.shade_smooth()
    # solapas dobladas en los costados
    for s in(1,-1):
        q=malla('Solapa',[(s*(x/2+.0014),-y*.46,.004),(s*(x/2+.0014),y*.46,.004),(s*(x/2+.0022),y*.13,z*.60),(s*(x/2+.0022),-y*.13,z*.60)],[(0,1,2,3)] if s>0 else [(3,2,1,0)],mp); q.modifiers.new('G','SOLIDIFY').thickness=.0008; q.parent=g
    mc=tejido(cinta_,'crepe_satin',8,.25,.05,.1,rug=.8); mc.node_tree.nodes['Principled BSDF'].inputs['Anisotropic'].default_value=.5; w=.021; e=.0012; cx,cy=-x*.10,y*.02
    def vuelta(eje):   # la cinta envuelve la caja por fuera, con la esquina doblada
        L=(x if eje=='x' else y)/2; h_=e*(1.8 if eje=='x' else 3.0); q=[(-L-h_,0),(-L-h_,z*.35),(-L-h_,z*.7),(-L-h_,z-.006),(-L-h_*.75,z+h_*.55),(-L+.007,z+h_),(-L*.6,z+h_*.95),(-L*.2,z+h_*1.1),(L*.2,z+h_*1.1),(L*.6,z+h_*.95),(L-.007,z+h_),(L+h_*.75,z+h_*.55),(L+h_,z-.006),(L+h_,z*.7),(L+h_,z*.35),(L+h_,0)]
        return ([(a,cy,c) for a,c in q],[(0,1,0)]*16) if eje=='x' else ([(cx,a,c) for a,c in q],[(1,0,0)]*16)
    for k in 'xy': P,Nn=vuelta(k); cinta(P,[w]*16,Nn,mc,g,sub=2)
    c0=Vector((cx,cy,z+.004))
    for s,ang,L,al in((1,.25,.062,.030),(-1,.10,.058,.034)):   # lazos
        d=Vector((s*math.cos(ang),s*math.sin(ang),0)); l=Vector((-d.y,d.x,0)); P=[];W=[];Nn=[]
        for i in range(17):
            t=i/16; a=t*2*math.pi; rr=math.sin(math.pi*t)**.8; P.append(tuple(c0+d*L*rr+Vector((0,0,al*(.55*rr-.62*math.sin(a)*rr*.8)+.004))));  W.append(w*(.55+.55*rr)); Nn.append(tuple(l+Vector((0,0,.35*math.sin(a)))))
        cinta(P,W,Nn,mc,g)
    for s,ang,L in((1,-.9,.085),(-1,.75,.095)):   # colas que caen por la tapa
        d=Vector((s*math.cos(ang),s*math.sin(ang),0)); l=Vector((-d.y,d.x,0)); P=[tuple(c0+d*L*t+Vector((0,0,.012*math.sin(math.pi*min(1,t*1.5))*(1-t)+.004*math.sin(t*9)-.001))) for t in [i/9 for i in range(10)]]; cinta(P,[w*(.6+.5*min(1,i/3)) for i in range(10)],[tuple(l+Vector((0,0,.3*math.sin(i)))) for i in range(10)],mc,g)
    k=torno([(.0,-.007),(.008,-.006),(.0115,0),(.008,.006),(0,.007)],mc,tuple(c0+Vector((0,0,.009))),20,g); k.scale=(1.05,.85,.95)
    if etiqueta:   # etiqueta de carton con ojal y cordel
        cr=tejido((.80,.70,.50),'rough_linen',9,.12,.08,0,rug=1.2); eh=vacio('Etiqueta',(cx+.052,-y/2-.010,z*.50),(math.radians(78),math.radians(11),.10),1,g); a,b=.026,.043; q=malla('Etiq',[(-a,-b,0),(a,-b,0),(a,b*.62,0),(a*.45,b,0),(-a*.45,b,0),(-a,b*.62,0)],[(0,1,2,3,4,5)],cr); q.modifiers.new('G','SOLIDIFY').thickness=.0011; q.parent=eh
        tubo([(.0045*math.cos(t),b*.74+.0045*math.sin(t),.0012) for t in [2*math.pi*i/12 for i in range(12)]],.0009,laton(),eh,ciclo=True); co=mat('Cordel',(.42,.30,.16),.9)
        tubo([(cx+.045,-y/2-.004,z*.50+b*.80),(cx+.040,-y/2-.010,z*.86),(cx+.030,-y/2-.002,z+.006),(cx+.012,cy-.02,z+.010),(cx,cy,z+.012)],.0008,co,g)
        for i in range(3): tubo([(-.015,.012-.013*i,.0013),(-.004,.013-.013*i,.0013),(.004+.004*i%.01,.0115-.013*i,.0013),(.014-.005*(i==2),.0125-.013*i,.0013)],.00035,mat('Tinta',(.03,.02,.03),.8),eh)
    return g
# ---------- cubiertos ----------
def cubierto(tipo,m,loc,rotz,padre=None):
    """tenedor, cuchillo o cuchara, acostado sobre la mesa y apuntando a +Y"""
    def perfil(t):
        w=.0040+.0062*max(0,1-t/.55)**1.6 if t<.62 else .0036
        if tipo=='cuchillo': w=w if t<.52 else .0095*(1-max(0,(t-.80)/.20)**2.2)
        if tipo=='cuchara' and t>.70: w=.0036+.0165*math.sin(math.pi*min(1,(t-.70)/.30))**.6
        if tipo=='tenedor' and t>.66: w=.0036+.0082*min(1,(t-.66)/.10)**.8
        return w
    L=.205; V=[];C=[];n=48
    for i in range(n+1):
        t=i/n; w=perfil(t); z=.004+.010*max(0,(t-.45))**1.0*math.sin(math.pi*min(1,(t-.45)/.55)) if t>.45 else .004+.002*(1-t); h=.0014
        co=-.004*math.sin(math.pi*min(1,(t-.70)/.30)) if tipo=='cuchara' and t>.7 else 0
        V+=[(-w,t*L,z),(0,t*L,z+h+co*1.4),(w,t*L,z),(0,t*L,z-h+co)]
    for i in range(n): a=i*4; C+=[(a+k,a+(k+1)%4,a+4+(k+1)%4,a+4+k) for k in range(4)]
    if tipo=='tenedor': n0=int(n*.80)*4*1; V=V[:n0+4]; C=[c for c in C if max(c)<n0+4]
    C=[tuple(c[::-1]) for c in C]+[(0,1,2,3)]; e=len(V)-4; C.append((e+3,e+2,e+1,e)); g=vacio('Cubierto',loc,(0,0,rotz),1,padre); o=malla(tipo,V,C,m,True); o.parent=g; q=o.modifiers.new('S','SUBSURF'); q.levels=0; q.render_levels=2
    if tipo=='tenedor':
        y0=.80*L
        for k in range(4): x=(k-1.5)*.0055; tubo([(x*.95,y0-.003,.0090),(x,y0+.012,.0075),(x,y0+.026,.0075),(x*.97,y0+.040,.0105)],.0013,m,g,radios=[1.25,1.1,1,.45])
    return g
# ---------- chaquetas ----------
def _costuras(nombre,tipo,largo):
    """Pinta el mapa de costuras del patron: R relieve (altura), G pespunte, B desgaste. Mitad izquierda espalda, mitad derecha delanteros."""
    f=f'{TEL}/{nombre}_mapa.png'
    if os.path.exists(f): return f
    from PIL import Image,ImageDraw,ImageFilter
    S=1700; W=int(1.24*S); H=int(.70*S); im=Image.new('RGB',(W*2,H),(128,0,0)); al=np.full((H,W*2),.5,np.float32); pe=Image.new('L',(W*2,H),0); de=Image.new('L',(W*2,H),0); ra=Image.new('L',(W*2,H),0); dp,dd,dr=ImageDraw.Draw(pe),ImageDraw.Draw(de),ImageDraw.Draw(ra)
    def P(p,lado): return ((p[0]+.62)*S+(W if lado else 0),H-1-(p[1]+.02)*S)
    def costura(pts,lados,pesp=(.005,),esp=True):
        for l in lados:
            for sx in((1,-1) if esp else (1,)):
                q=[P((sx*x,y),l) for x,y in pts]; dr.line(q,fill=255,width=5); dd.line(q,fill=255,width=30)
                for d in pesp:
                    acc=0
                    for a,b in zip(pts,pts[1:]):
                        a=Vector((sx*a[0],a[1]));b=Vector((sx*b[0],b[1])); t=(b-a); L=t.length; t.normalize(); nn=Vector((-t.y,t.x))*d*sx; k=0
                        while k<L: dp.line([P(a+nn+t*k,l),P(a+nn+t*min(L,k+.0032),l)],fill=255,width=3); k+=.0050
    h=largo
    if tipo=='mezclilla':
        costura([(0,h-.155),(.12,h-.150),(.275,h-.165)],(0,),(.005,.011)); costura([(.10,h-.153),(.075,.05)],(0,),(.005,.011)); costura([(0,.045),(.27,.045)],(0,1),(.005,-.036))
        costura([(.012,h-.175),(.27,h-.170)],(1,),(.005,.011)); costura([(.075,h-.175),(.060,.05)],(1,),(.005,.011)); costura([(.215,h-.175),(.115,.05)],(1,),(.005,.011)); costura([(.035,.05),(.035,h-.10)],(1,),(.004,))
        costura([(.080,h-.175),(.080,h-.215),(.145,h-.235),(.205,h-.215),(.205,h-.175)],(1,),(.005,.010))
    else:
        costura([(0,h-.125),(.13,h-.128),(.262,h-.145)],(0,),(.005,)); costura([(.16,h-.13),(.150,.05)],(0,),(.004,)); costura([(0,.052),(.27,.052)],(0,1),(.004,)); costura([(.205,h-.13),(.16,.055)],(1,),(.004,)); costura([(.135,h*.50),(.215,h*.24)],(1,),(.006,-.006)); costura([(.030,.055),(.030,h-.10)],(1,),(.004,))
    d=Vector((math.cos(math.radians(-62)),math.sin(math.radians(-62)))); hom=Vector((.232,h-.035)); pe_=Vector((d.y,-d.x))
    a=hom+d*(.60-.055); costura([tuple(a),tuple(a+pe_*.118)],(0,1),(.004,)); costura([(.232,h-.035),(.250,h-.12),(.283,h-.235)],(0,1),(.005,.010) if tipo=='mezclilla' else (.004,)); costura([tuple(hom+pe_*.06+d*.05),tuple(hom+pe_*.055+d*.545)],(0,),(.005,))
    ra=ra.filter(ImageFilter.GaussianBlur(2.2)); an=ra.filter(ImageFilter.GaussianBlur(9)); de=de.filter(ImageFilter.GaussianBlur(10)); A=np.asarray(ra,np.float32)/255; B=np.asarray(an,np.float32)/255; pp=np.asarray(pe.filter(ImageFilter.GaussianBlur(.8)),np.float32)/255
    r=np.clip(.5-A*.9+B*.9-pp*.12*(tipo!='mezclilla')+pp*.12*(tipo=='mezclilla'),0,1); Image.fromarray((np.stack([r,pp,np.asarray(de,np.float32)/255],-1)*255).astype(np.uint8)).save(f,optimize=True); return f
def chaqueta(tipo='cuero',loc=(0,0,0),rotz=0,madera=None,silla=True):
    """Silla de madera con la chaqueta colgada. El asiento mira a -Y y el respaldo queda en +Y (rotz gira todo)."""
    g=vacio('SillaChaqueta',loc,(0,0,rotz)); n='chaqueta_'+tipo
    if silla:
        s=modelo('painted_wooden_chair_01','2k'); s.parent=g
        if madera: poner(s,madera)
    d=np.load(f'{TEL}/{n}.npz'); H=float(d['largo']); cap=d['capa']; uv=d['uv'].copy(); mapa=_costuras(n,tipo,H)
    if tipo=='cuero': M=pbr('brown_leather','2k',2.6,.8,tinte=(1.25,.82,.62),caja=False,rug=.80)
    else: M=pbr('denim_fabric_04','2k',3.0,1.0,tinte=(.80,.88,1.0),caja=False,rug=1.05)
    o=tela(n,M,grosor=.0026 if tipo=='cuero' else .0020,sub=1,padre=g); me=o.data; l=me.uv_layers.new(name='Mapa'); li=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',li)
    q=np.stack([(uv[:,0]+.62)/1.24*.5,(uv[:,1]+.02)/.70],-1); fr=np.empty(len(me.polygons),np.int32)
    lc=np.array([min(1,sum(1-cap[i] for i in p.vertices)) for p in me.polygons]); ql=q[li]; tot=np.repeat(1-lc,[len(p.vertices) for p in me.polygons]); ql[:,0]+=.5*tot; l.data.foreach_set('uv',ql.astype(np.float32).ravel())
    N=M.node_tree; b=N.nodes['Principled BSDF']; u=nodo(N,'ShaderNodeUVMap',uv_map='Mapa'); im=nodo(N,'ShaderNodeTexImage'); im.image=_img_(mapa); N.links.new(u.outputs[0],im.inputs[0]); sp=nodo(N,'ShaderNodeSeparateColor'); N.links.new(im.outputs[0],sp.inputs[0])
    nm=next(x for x in N.nodes if x.type=='NORMAL_MAP'); bu=nodo(N,'ShaderNodeBump'); bu.inputs['Distance'].default_value=.0035; bu.inputs['Strength'].default_value=1; N.links.new(sp.outputs[0],bu.inputs['Height']); N.links.new(nm.outputs[0],bu.inputs['Normal']); N.links.new(bu.outputs[0],b.inputs['Normal'])
    base=b.inputs['Base Color'].links[0].from_socket; ge=nodo(N,'ShaderNodeNewGeometry'); tn=nodo(N,'ShaderNodeTexNoise'); tn.inputs['Scale'].default_value=9; tn.inputs['Detail'].default_value=6; uvn=nodo(N,'ShaderNodeTexCoord'); N.links.new(uvn.outputs['UV'],tn.inputs['Vector'])
    pu=nodo(N,'ShaderNodeMapRange'); pu.inputs[1].default_value=.50; pu.inputs[2].default_value=.58; N.links.new(ge.outputs['Pointiness'],pu.inputs[0]); su=nodo(N,'ShaderNodeMath',operation='MULTIPLY_ADD'); su.inputs[1].default_value=.55; N.links.new(sp.outputs[2],su.inputs[0]); N.links.new(pu.outputs[0],su.inputs[2]); mu=nodo(N,'ShaderNodeMath',operation='MULTIPLY',use_clamp=True); N.links.new(su.outputs[0],mu.inputs[0]); N.links.new(tn.outputs[0],mu.inputs[1])
    claro=(.34,.17,.085) if tipo=='cuero' else (.36,.47,.62); hilo=(.10,.05,.025) if tipo=='cuero' else (.62,.36,.12)
    m1=nodo(N,'ShaderNodeMix',data_type='RGBA'); N.links.new(mu.outputs[0],m1.inputs[0]); N.links.new(base,m1.inputs[6]); m1.inputs[7].default_value=(*claro,1); m2=nodo(N,'ShaderNodeMix',data_type='RGBA'); N.links.new(sp.outputs[1],m2.inputs[0]); N.links.new(m1.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(*hilo,1); N.links.new(m2.outputs[2],b.inputs['Base Color'])
    if tipo=='mezclilla': b.inputs['Sheen Weight'].default_value=.2
    else: b.inputs['Coat Weight'].default_value=.12; b.inputs['Coat Roughness'].default_value=.35
    # cuello: banda que sube y se dobla hacia fuera, cosida al borde real de la tela caida
    v=d['v']; cu=v[d['cuello']].astype(np.float64)
    for _ in range(6): cu[1:-1]=.25*cu[:-2]+.5*cu[1:-1]+.25*cu[2:]
    cen=cu.mean(0); prof=[(0,-.004),(.003,.010),(.005,.022),(.010,.031),(.018,.030),(.025,.018),(.031,.002),(.037,-.016),(.042,-.034)] if tipo!='cuero' else [(0,-.004),(.003,.010),(.005,.024),(.009,.036),(.016,.038),(.023,.027),(.029,.010),(.035,-.010),(.039,-.028)]
    k=len(cu); tg=np.gradient(cu,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9; V=[];C=[];U=[]; s_=0
    for i in range(k):
        ou=np.array([cu[i][0]-cen[0],cu[i][1]-cen[1],0]); ou-=tg[i]*ou.dot(tg[i]); ou[2]=0; ou/=np.linalg.norm(ou)+1e-9; up=np.cross(tg[i],ou); up*=np.sign(up[2]) if abs(up[2])>.2 else 1; up=.6*up+np.array([0,0,.4]); up/=np.linalg.norm(up); e=min(1,min(i,k-1-i)/6+.45); s_+=np.linalg.norm(cu[i]-cu[i-1]) if i else 0
        for j,(a,z) in enumerate(prof): V.append(tuple(cu[i]+ou*a+up*z*(1 if j<4 else 1)-np.array([0,0,0]))); U.append((s_,j*.011))
    p=len(prof)
    for i in range(k-1):
        for j in range(p-1): a=i*p+j; C.append((a,a+p,a+p+1,a+1))
    V=[tuple(Vector(x)+noise.noise_vector(Vector(x)*18)*.0025) for x in V]
    mc=M.copy(); NN=mc.node_tree   # el cuello usa el mismo cuero sin el mapa del patron
    for lk in list(NN.links):
        if lk.to_node.type=='BSDF_PRINCIPLED' and lk.to_socket.name=='Base Color': NN.links.remove(lk)
    tm=next((x for x in NN.nodes if x.type=='MIX' and x.blend_type=='MULTIPLY'),None); NN.links.new(tm.outputs[2],NN.nodes['Principled BSDF'].inputs['Base Color'])
    for lk in list(NN.links):
        if lk.to_node.type=='BUMP' and lk.to_socket.name=='Height': NN.links.remove(lk)
    c=malla('Cuello',V,C,mc,True); c.parent=g; l=c.data.uv_layers.new(name='UV')
    for lo in c.data.loops: l.data[lo.index].uv=U[lo.vertex_index]
    q=c.modifiers.new('G','SOLIDIFY'); q.thickness=.0034; q.offset=0; q=c.modifiers.new('S','SUBSURF'); q.levels=0; q.render_levels=2
    # herrajes: botones dorados o cierre, pegados a la tela en coordenadas del patron
    f=np.where(cap==1)[0]; met=laton(.24,(.90,.62,.24)) if tipo=='mezclilla' else laton(.35,(.45,.36,.24)); me.update(); nor=np.array([tuple(x.normal) for x in me.vertices])
    def en(x,y,capa=1):
        ii=f if capa else np.where(cap==0)[0]; j=ii[np.argmin((uv[ii,0]-x)**2+(uv[ii,1]-y)**2)]; return Vector(v[j]),Vector(nor[j])
    if tipo=='mezclilla':
        pts=[(.020,.022+i*(H-.135)/5,1) for i in range(6)]+[(sx*.143,H-.222,1) for sx in(1,-1)]+[(sx*(.232+math.cos(math.radians(-62))*.572-.03),H-.035+math.sin(math.radians(-62))*.572-.018,0) for sx in(1,-1)]
        for x,y,cp in pts:
            P,Nn=en(x,y,cp); torno([(0,.0005),(.0084,.0005),(.0088,.0016),(.0080,.0030),(.0066,.0030),(.0058,.0022),(.0020,.0026),(0,.0030)],met,tuple(P+Nn*.0022),28,g,1,Nn.to_track_quat('Z','Y').to_euler())
    return g
def _img_(p): im=bpy.data.images.load(p,check_existing=True); im.colorspace_settings.name='Non-Color'; return im
