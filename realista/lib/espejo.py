"""El espejo de P25 y P27: misma habitacion, mismo encuadre, otra luz. La lampara vive detras de la camara: solo existe en el reflejo."""
from nucleo import *
ESC=1.5; ZE=.955+.411*ESC          # el espejo se apoya en la consola
class Red:
    """Atajos para escribir nodos como formulas."""
    def __init__(s,arbol): s.N=arbol
    def nodo(s,tipo,**kw):
        n=s.N.nodes.new(tipo)
        for k,v in kw.items(): setattr(n,k,v)
        return n
    def une(s,a,b): s.N.links.new(a,b)
    def m(s,op,*xs,sat=False):
        n=s.N.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=sat
        for i,x in enumerate(xs):
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: s.N.links.new(x,n.inputs[i])
        return n.outputs[0]
    def rango(s,x,a,b,c=0,d=1,suave=True):
        n=s.N.nodes.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP' if suave else 'LINEAR'
        for i,v in enumerate((x,a,b,c,d)):
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: s.N.links.new(v,n.inputs[i])
        return n.outputs[0]
    def valor(s,claves=None,v=0):
        n=s.N.nodes.new('ShaderNodeValue'); n.outputs[0].default_value=v
        if claves: anima(n.outputs[0],'default_value',claves)
        return n.outputs[0]
    def ruido(s,vec,escala,detalle=2,w=None):
        n=s.N.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=escala; n.inputs['Detail'].default_value=detalle; s.N.links.new(vec,n.inputs['Vector'])
        if w is not None: n.noise_dimensions='4D'; n.inputs['W'].default_value=w
        return n.outputs[0]
def material_vaho(M,n,despeje=None,goteras=(),minimo=.86,centro=(0,-.06),tono=(.46,.50,.53)):
    """Vaho sobre el espejo escaneado. despeje: [(cuadro,radio en m)] abre un claro desde 'centro' (x,z en m respecto al centro del espejo). goteras: [(x,z0,z1,c0,c1,ancho)]: gota que baja y deja su surco."""
    N=M.node_tree; R=Red(N); P=N.nodes['Principled BSDF']; out=next(x for x in N.nodes if x.type=='OUTPUT_MATERIAL')
    tc=R.nodo('ShaderNodeTexCoord'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(tc.outputs['Object'],sx.inputs[0]); x=R.m('MULTIPLY',sx.outputs[0],ESC); z=R.m('MULTIPLY',sx.outputs[2],ESC); v=tc.outputs['Object']
    nub=R.ruido(v,5,4); fino=R.ruido(v,42,3); vaho=R.rango(R.m('ADD',R.m('MULTIPLY',nub,.8),R.m('MULTIPLY',fino,.2)),.25,.62,minimo,1)
    # el borde conserva siempre un hilo sin empanar, como en los espejos de verdad (arco de medio punto: radio .36, centro a z=.20, base a z=-.575)
    zar=R.m('MAXIMUM',R.m('SUBTRACT',z,.20),0); dbor=R.m('SUBTRACT',.362,R.m('SQRT',R.m('ADD',R.m('MULTIPLY',x,x),R.m('MULTIPLY',zar,zar)))); dbor=R.m('MINIMUM',dbor,R.m('ADD',z,.578)); dbor=R.m('SUBTRACT',dbor,R.m('MULTIPLY',R.rango(R.ruido(v,9,4),.35,.70),.030)); vaho=R.m('MULTIPLY',vaho,R.rango(dbor,-.004,.016,.25,1))
    if despeje:
        r=R.m('SQRT',R.m('ADD',R.m('POWER',R.m('MULTIPLY',R.m('SUBTRACT',x,centro[0]),1.35),2),R.m('POWER',R.m('SUBTRACT',z,centro[1]),2))); r=R.m('ADD',r,R.m('MULTIPLY',R.m('SUBTRACT',R.ruido(v,7,3),.5),.26)); r=R.m('ADD',r,R.m('MULTIPLY',R.m('SUBTRACT',R.ruido(v,60,2),.5),.035))
        q=R.valor(despeje); queda=R.rango(R.m('SUBTRACT',r,q),-.07,.08); vaho=R.m('MULTIPLY',vaho,queda)
    surco=None; cab=None
    for k,(gx,z0,z1,c0,c1,an) in enumerate(goteras):
        p=[]
        for f in range(int(c0),int(c1)+1,4): 
            t=(f-c0)/max(1,c1-c0); t2=t+.045*math.sin(t*19+k)+.02*math.sin(t*43+k*2) if 0<t<1 else t; p.append((f,mezcla(z0,z1,max(0,min(1,t2)))))
        val=N.nodes.new('ShaderNodeValue')
        for f,vz in [(1,z0 if c0>0 else p[0][1])]+p+[(n+1,z1)]: val.outputs[0].default_value=vz; val.outputs[0].keyframe_insert('default_value',frame=f)
        zc=val.outputs[0]; ond=R.m('ADD',R.m('MULTIPLY',R.m('SINE',R.m('ADD',R.m('MULTIPLY',z,31),k*2.1)),.0035),R.m('MULTIPLY',R.m('SINE',R.m('ADD',R.m('MULTIPLY',z,83),k*1.3)),.0014))
        dx=R.m('ABSOLUTE',R.m('SUBTRACT',R.m('SUBTRACT',x,gx),ond)); an2=R.m('MULTIPLY',R.rango(R.ruido(v,30,1),.3,.7,.55,1.15),an)
        lado=R.rango(dx,R.m('MULTIPLY',an2,.6),an2,1,0); vert=R.m('MULTIPLY',R.m('GREATER_THAN',z,zc),R.rango(z,z0-.03,z0,1,0)); s=R.m('MULTIPLY',lado,vert)
        dz=R.m('SUBTRACT',z,zc); d=R.m('SQRT',R.m('ADD',R.m('MULTIPLY',dx,dx),R.m('MULTIPLY',R.m('MULTIPLY',dz,dz),.45))); h=R.rango(d,0,an*1.15,1,0)
        surco=s if surco is None else R.m('MAXIMUM',surco,s); cab=h if cab is None else R.m('MAXIMUM',cab,h)
    # gotas quietas, de varios tamanos
    alt=None
    for e,um,hh in((26,.17,1.0),(70,.20,.55)):
        vo=R.nodo('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=e; R.une(v,vo.inputs['Vector']); g=R.m('MULTIPLY',R.rango(vo.outputs['Distance'],um*.35,um,1,0),R.m('GREATER_THAN',R.nodo_sep(vo.outputs['Color']),.72 if e<50 else .55)); g=R.m('MULTIPLY',g,hh); alt=g if alt is None else R.m('MAXIMUM',alt,g)
    gotas=R.m('MULTIPLY',alt,R.m('GREATER_THAN',vaho,.35))
    if surco is not None: vaho=R.m('MULTIPLY',vaho,R.m('SUBTRACT',1,surco)); gotas=R.m('MAXIMUM',R.m('MULTIPLY',gotas,R.m('SUBTRACT',1,surco)),cab)
    vaho=R.m('MULTIPLY',vaho,R.m('SUBTRACT',1,R.m('MULTIPLY',gotas,.85)))
    bu=R.nodo('ShaderNodeBump'); bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=.0022; R.une(gotas,bu.inputs['Height'])
    # capa: reflejo muy difuso + un velo lechoso que recoge la luz del cuarto
    gl=R.nodo('ShaderNodeBsdfGlossy'); gl.inputs['Color'].default_value=(.80,.84,.86,1); gl.inputs['Roughness'].default_value=.40; di=R.nodo('ShaderNodeBsdfDiffuse'); di.inputs['Color'].default_value=(*tono,1)
    mx=R.nodo('ShaderNodeMixShader')
    # el vaho no es parejo: nubes de aliento, velos que escurrieron y grano de microgotas
    cv=R.nodo('ShaderNodeCombineXYZ'); R.une(R.m('MULTIPLY',x,16),cv.inputs[0]); R.une(R.m('MULTIPLY',z,1.6),cv.inputs[2]); velo=R.rango(R.ruido(cv.outputs[0],1,3),.35,.68); nube=R.rango(R.ruido(v,3.4,5),.34,.66); grano=R.rango(R.ruido(v,260,2),.36,.64); R.une(R.m('MULTIPLY',R.m('ADD',.12,R.m('ADD',R.m('MULTIPLY',nube,.30),R.m('MULTIPLY',velo,.16))),R.m('ADD',.62,R.m('MULTIPLY',grano,.62))),mx.inputs[0])
    gc=R.nodo('ShaderNodeCombineColor'); lz=R.m('MULTIPLY',R.m('ADD',.70,R.m('MULTIPLY',nube,.30)),R.m('ADD',.78,R.m('MULTIPLY',grano,.30)))
    for i,cc in enumerate((.86,.86,.86)): R.une(R.m('MULTIPLY',lz,cc),gc.inputs[i])
    R.une(gc.outputs[0],gl.inputs['Color']); R.une(gl.outputs[0],mx.inputs[1]); R.une(di.outputs[0],mx.inputs[2])
    lim=R.nodo('ShaderNodeBsdfGlossy'); lim.inputs['Color'].default_value=(.90,.91,.89,1); lim.inputs['Roughness'].default_value=0; R.une(bu.outputs[0],lim.inputs['Normal'])
    f=R.nodo('ShaderNodeMixShader'); R.une(vaho,f.inputs[0]); R.une(lim.outputs[0],f.inputs[1]); R.une(mx.outputs[0],f.inputs[2]); R.une(f.outputs[0],out.inputs['Surface']); return M
def _sep(s,c):
    q=s.N.nodes.new('ShaderNodeSeparateColor'); s.N.links.new(c,q.inputs[0]); return q.outputs[0]
Red.nodo_sep=_sep
def oculta_en_claro(L):
    """La luz L se ve en el vaho (reflejo rugoso) pero no en el espejo limpio."""
    d=L.data; d.use_nodes=True; N=d.node_tree; e=next(x for x in N.nodes if x.type=='EMISSION'); lp=N.nodes.new('ShaderNodeLightPath'); m=N.nodes.new('ShaderNodeMath'); m.operation='SUBTRACT'; m.inputs[0].default_value=1; N.links.new(lp.outputs['Is Singular Ray'],m.inputs[1]); N.links.new(m.outputs[0],e.inputs['Strength'])
def solo_reflejo(o):
    for x in [o]+list(o.children_recursive): x.visible_camera=False
def hojas(centro,normal,n,cant=60,tam=(1.6,1.6),semilla=2,hoja=.05,mece=.03):
    """Follaje fuera de cuadro cuya sombra respira sobre la escena (gobo)."""
    rnd=random.Random(semilla); q=Vector(normal).to_track_quat('Z','Y'); V=[];C=[]; m=mat('Hoja',(.05,.09,.03),.6)
    ramas=[(Vector(((rnd.random()-.5)*tam[0],(rnd.random()-.5)*tam[1],0)),rnd.random()*6.28) for _ in range(max(1,cant//9))]
    for i in range(cant):
        b,a=ramas[i%len(ramas)]; t=(i//len(ramas))*.075; c=b+Vector((math.cos(a),math.sin(a),0))*t; g=a+(1 if i%2 else -1)*(.7+rnd.random()*.4); L=hoja*(.7+.6*rnd.random()); W=L*.36; d=Vector((math.cos(g),math.sin(g),(rnd.random()-.5)*.7)); w=Vector((-math.sin(g),math.cos(g),(rnd.random()-.5)*.5)); k=len(V)
        for u,h in((0,0),(.25,.8),(.5,1),(.78,.6),(1,0)): V+=[c+d*L*u+w*W*h,c+d*L*u-w*W*h]
        for u in range(4): C.append((k+2*u,k+2*u+1,k+2*u+3,k+2*u+2))
    o=malla('Hojas',[tuple(v) for v in V],C,m); o.location=centro; o.rotation_mode='QUATERNION'; o.visible_camera=False
    for f in range(1,n+1,2):
        a=noise.noise(Vector((f*.018,semilla,0)))*mece*4+math.sin(f*.05)*mece*.4; o.rotation_quaternion=q@Euler((a*.4,a*.6,a)).to_quaternion(); o.location=Vector(centro)+noise.noise_vector(Vector((f*.012,semilla,7)))*mece; o.keyframe_insert('rotation_quaternion',frame=f); o.keyframe_insert('location',frame=f)
    return o
def ventana(x,y0,y1,z0,z1,m,hojas_v=2,trav=3,gr=.05):
    """Marco de ventana en un muro x=const."""
    for y in(y0,y1): caja((.10,gr*1.4,z1-z0+gr),(x,y,(z0+z1)/2),m,.006)
    for z in(z0,z1): caja((.10,y1-y0,gr*1.4),(x,(y0+y1)/2,z),m,.006)
    for k in range(1,hojas_v): caja((.05,gr,z1-z0),(x,y0+(y1-y0)*k/hojas_v,(z0+z1)/2),m,.005)
    for k in range(1,trav): caja((.04,y1-y0,gr*.55),(x,(y0+y1)/2,z0+(z1-z0)*k/trav),m,.004)
def afuera(frio):
    """Lo que se adivina tras la ventana del fondo: cielo, arboleda y bruma, sin foco."""
    M=mat('Afuera',(0,0,0),1); N=M.node_tree; R=Red(N); b=N.nodes['Principled BSDF']; g=R.nodo('ShaderNodeNewGeometry'); sx=R.nodo('ShaderNodeSeparateXYZ'); R.une(g.outputs['Position'],sx.inputs[0]); z=R.m('ADD',sx.outputs[2],R.m('MULTIPLY',R.m('SUBTRACT',R.ruido(g.outputs['Position'],2.6,4),.5),1.5)); cr=R.nodo('ShaderNodeValToRGB'); R.une(R.rango(z,.5,2.7,0,1,False),cr.inputs[0]); e=cr.color_ramp.elements
    cs=[(0,(.05,.09,.16)),(.40,(.07,.13,.24)),(.62,(.13,.25,.52)),(1,(.20,.36,.72))] if frio else [(0,(.16,.14,.05)),(.38,(.36,.27,.09)),(.60,(1.0,.66,.28)),(1,(1.5,1.12,.66))]
    e[0].color=(*cs[0][1],1); e[1].color=(*cs[-1][1],1)
    for p,c in cs[1:-1]: q=e.new(p); q.color=(*c,1)
    R.une(cr.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1; return M
def cuarto(n,frio=True,hojas_v=2):
    """La habitacion. El muro del espejo es y=0; la ventana, en el muro izquierdo; al fondo (solo en el reflejo) otra ventana, un sillon y la lampara."""
    muro=pbr('clay_plaster','2k',.55,1.0,tinte=(.95,1.22,1.5) if frio else (.86,.80,.70)); mad=pbr('dark_wood','2k',.9,.6,tinte=(.55,.5,.46)); blanco=mat('Marco',(.55,.54,.50),.45)
    piso=pbr('herringbone_parquet','2k',.55,.8,tinte=(.75,.68,.6)); W=2.6; D=5.4; H=3.1
    plano(2*W,(0,-D/2,0),piso,1,D)
    caja((2*W+.4,.2,H),(0,.10,H/2),muro,0); caja((.2,D,H),(W+.1,-D/2,H/2),muro,0); te=caja((2*W,D,.1),(0,-D/2,H+.05),mat('Techo',(.5,.49,.46),.9),0)
    y0,y1,z0,z1=-2.5,-.85,.75,2.6       # hueco de la ventana lateral
    for t,l in(((.2,D+y0,H),(-W-.1,-(D-y0)/2-0,H/2)),((.2,-y1,H),(-W-.1,y1/2,H/2)),((.2,y1-y0,z0),(-W-.1,(y0+y1)/2,z0/2)),((.2,y1-y0,H-z1),(-W-.1,(y0+y1)/2,(H+z1)/2))): caja(t,l,muro,0)
    ventana(-W-.08,y0,y1,z0,z1,blanco,hojas_v)
    # fondo: puerta ventana a la izquierda del reflejo, boiserie baja
    a0,a1,b0,b1=-1.20,-.46,.55,2.62
    for t,l in(((W+a0,.2,H),((-W+a0)/2,-D-.1,H/2)),((W-a1,.2,H),((W+a1)/2,-D-.1,H/2)),((a1-a0,.2,b0),((a0+a1)/2,-D-.1,b0/2)),((a1-a0,.2,H-b1),((a0+a1)/2,-D-.1,(H+b1)/2))): caja(t,l,muro,0)
    for x in(a0,a1): caja((.07,.12,b1-b0+.07),(x,-D+.0,(b0+b1)/2),blanco,.006)
    for z in(b0,b1): caja((a1-a0,.12,.07),((a0+a1)/2,-D,z),blanco,.006)
    caja((.045,.05,b1-b0),((a0+a1)/2,-D,(b0+b1)/2),blanco,.005)
    for k in(1,2,3): caja((a1-a0,.04,.03),((a0+a1)/2,-D,b0+(b1-b0)*k/4),blanco,.004)
    for x0,x1 in((a1+.05,W),(-W,a0-.05)): caja((x1-x0,.03,.10),((x0+x1)/2,-D+.015,.92),blanco,.008); caja((x1-x0,.025,.14),((x0+x1)/2,-D+.012,.07),blanco,.006)
    cie=afuera(frio); q=plano(3,(-.5,-D-.8,1.4),cie); q.rotation_euler=(math.radians(-90),0,0)
    # consola y espejo
    modelo('ClassicConsole_01','2k',(0,-.34,0)); e=modelo('ornate_mirror_01','2k',(0,-.045,ZE),(math.radians(-1.2),0,0),ESC); o=mallas(e)[0]; vid=o.data.materials[0].copy(); vid.name='Espejo'; o.data.materials.append(vid)
    for f in o.data.polygons:
        if f.normal.y<-.95 and abs(f.center.y+.0074)<.0006: f.material_index=1
    # lampara sobre libros: solo se ve en el espejo
    t=modelo('side_table_tall_01','2k',(0,-.80,0),(0,0,.4),1.33); solo_reflejo(t); zl=1.012; li=modelo('book_encyclopedia_set_01','2k'); solo_reflejo(li)
    for i,o in enumerate(sorted(mallas(li),key=lambda o:('_book' not in o.name[-8:],o.name))):   # el archivo trae una esfera de prueba: fuera
        if i>4: bpy.data.objects.remove(o); continue
        mw=o.matrix_world.copy() if o.parent is None else o.parent.matrix_world@o.matrix_parent_inverse@o.matrix_basis; o.data.transform(mw); w=[v.co.x for v in o.data.vertices]; x0,x1=min(w),max(w); o.parent=None; o.data.transform(Matrix.Translation((-x0,.02,-.118))); o.data.transform(Matrix.Rotation(-math.pi/2,4,'Y')); 
        z0=min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0,0,-z0))); o.matrix_world=Matrix.Translation((.004*(i%2),-.80,zl))@Matrix.Rotation(1.57+(.10,-.16,.05,.22,-.06)[i],4,'Z'); zl+=x1-x0+.0005
    F=lampara((0,-.80,zl),1.45,.55 if frio else 5.0,.5,semilla=3,brillo=1.5 if frio else 4.0); solo_reflejo(F[0]); F[2].visible_camera=False
    s=modelo('GreenChair_01','2k',(.50,-4.3,0),(0,0,math.radians(150)),1.0); solo_reflejo(s)
    if not frio:   # la habitacion que el vaho escondia: cuadro, planta y una mancha de sol en el muro
        k=modelo('fancy_picture_frame_01','2k',(.42,-D+.03,1.72),(0,0,math.pi),1.25); solo_reflejo(k); pl=modelo('potted_plant_01','2k',(-.05,-4.75,0),(0,0,.6),1.0); solo_reflejo(pl)
        so=luz('SPOT',(-2.3,-2.2,2.6),260,(.35,-D,1.35),.02,(1,.70,.38),angulo=math.radians(34),mezcla=1); so.visible_glossy=False
    L=luz('AREA',(1.6,-3.0,2.7),14 if frio else 42,(.2,-5.4,1.2),1.0,(.45,.62,1) if frio else (1,.72,.42)); L.visible_glossy=False
    return vid,F
def resplandor(F,claves,tam=.075):
    """La mancha de la llama dentro del vaho (luz que solo existe en reflejos rugosos)."""
    L=luz('POINT',(0,-.80,1.302),claves[0][1],tam=tam,color=(1,.23,.03)); L.visible_camera=False; L.visible_diffuse=False; L.data.use_shadow=False; anima(L.data,'energy',claves); oculta_en_claro(L); return L
def mesa_objetos(claro):
    """Sobre la consola: candelero apagado y jarron con ramas secas."""
    c=modelo('brass_candleholders','2k'); 
    for o in mallas(c):
        if '02' not in o.name: bpy.data.objects.remove(o); continue
        for i,m in enumerate(o.data.materials):
            if 'flame' in m.name: o.data.materials[i]=mat('Nada',(0,0,0),1); N=o.data.materials[i].node_tree; tr=N.nodes.new('ShaderNodeBsdfTransparent'); N.links.new(tr.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    c.location=(.66,-.20,.949); c.rotation_euler=(0,0,.5)
    j=modelo('ceramic_vase_01','2k',(-.62,-.17,.949),(0,0,.8),.72); r=modelo('dry_branches_medium_01','2k')
    for o in mallas(r):
        if not o.name.startswith('dry_branches_medium_01_a'): bpy.data.objects.remove(o)
        else: o.data.transform(Matrix.Translation((.385,.50,-.1)))
    r.location=(-.62,-.17,1.16); r.rotation_euler=(math.radians(78),0,math.radians(20)); r.scale=(.62,)*3
CAM=dict(a=(0,-3.25,1.50),am=(0,0,1.488),b=(0,-2.82,1.50),bm=(0,0,1.497))
