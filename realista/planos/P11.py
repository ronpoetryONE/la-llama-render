from nucleo import *
import numpy as np
AJUSTES=dict(muestras=24,paso=4)
SONIDOS=[]     # nadie golpea nada: la nave respira en el ambiente
ALTO=62; ANCHO=17; PASO=15; LUZY=112
def curva(pts,r,m,ciclica=False,res=3):
    cv=bpy.data.curves.new('Moldura','CURVE'); cv.dimensions='3D'; cv.bevel_depth=r; cv.bevel_resolution=res; cv.materials.append(m); sp=cv.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=ciclica
    for a,p in zip(sp.points,pts): a.co=(*p,1)
    sp.use_smooth=True; o=bpy.data.objects.new('Moldura',cv); bpy.context.scene.collection.objects.link(o); return o
def pilar(m):
    """Pilar fasciculado de 62 m: nucleo, ocho baquetones, zocalo escalonado, anillos y capitel. Malla unica para instanciar."""
    perfil=[(3.7,-4),(3.7,1.5),(3.55,1.75),(3.35,1.8),(3.35,2.6),(3.1,2.75),(3.0,3.2),(2.75,3.4),(2.62,3.9),(2.1,4.2)]; V=[];C=[]
    def revol(pf,cx,cy,seg):
        b=len(V)
        for r,z in pf:
            for i in range(seg): a=2*math.pi*i/seg; V.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
        for k in range(len(pf)-1):
            for i in range(seg): j=(i+1)%seg; C.append((b+k*seg+i,b+k*seg+j,b+(k+1)*seg+j,b+(k+1)*seg+i))
    revol(perfil,0,0,8); revol([(1.95,3.5),(1.95,ALTO)],0,0,24)
    for i in range(8):
        a=math.pi/4*i+math.pi/8; r=.62 if i%2 else .46; cx,cy=2.0*math.cos(a),2.0*math.sin(a); pf=[(r*1.5,3.6),(r*1.5,4.3),(r*1.2,4.6),(r,4.9)]
        for z in(17,30): pf+=[(r,z-.5),(r*1.32,z-.25),(r*1.32,z+.25),(r,z+.5)]
        pf+=[(r,40),(r*1.3,40.3),(r*1.1,40.8),(r*1.9,42.6),(r*2.1,43.4),(r*.9,43.6),(r*.9,ALTO)]; revol(pf,cx,cy,14)
    o=malla('Pilar',V,C,m,True); o.data.set_sharp_from_angle(angle=.7); return o
def ojiva(x0,x1,z0,flecha,n=28):
    """Arco apuntado entre x0 y x1 que arranca en z0."""
    L=abs(x1-x0); R=(L*L/4+flecha**2)/L; pts=[]
    for lado in(0,1):
        cx=x0+R if lado==0 else x1-R; a1=math.asin(min(1,flecha/R)); s=[(cx-R*math.cos(a1*t/n),z0+R*math.sin(a1*t/n)) for t in range(n+1)] if lado==0 else [(cx+R*math.cos(a1*t/n),z0+R*math.sin(a1*t/n)) for t in range(n,-1,-1)]; pts+=s
    return pts
def velo(y,fuerza,alto,semilla,ancho=150,color=(.30,.50,1.0)):
    """Lamina de bruma entre pilares: emision tenue, mas densa a ras del agua. Sin ruido de volumen."""
    M=bpy.data.materials.new('Velo'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); K=N.links.new; g=N.nodes.new('ShaderNodeNewGeometry'); sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(g.outputs['Position'],sx.inputs[0])
    r=N.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'; r.inputs[1].default_value=0; r.inputs[2].default_value=alto; r.inputs[3].default_value=1; r.inputs[4].default_value=.05; K(sx.outputs[2],r.inputs[0])
    c=N.nodes.new('ShaderNodeMath'); c.operation='ABSOLUTE'; K(sx.outputs[0],c.inputs[0]); q=N.nodes.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHERSTEP'; q.inputs[1].default_value=2; q.inputs[2].default_value=34; q.inputs[3].default_value=1; q.inputs[4].default_value=.10; K(c.outputs[0],q.inputs[0])
    t=N.nodes.new('ShaderNodeTexNoise'); t.noise_dimensions='4D'; t.inputs['Scale'].default_value=.045; t.inputs['Detail'].default_value=3; K(g.outputs['Position'],t.inputs['Vector']); F=bpy.context.scene.frame_end
    for f in(1,F): t.inputs['W'].default_value=semilla*3+f*.0022; t.inputs['W'].keyframe_insert('default_value',frame=f)
    p=N.nodes.new('ShaderNodeMapRange'); p.inputs[1].default_value=.30; p.inputs[2].default_value=.72; p.inputs[3].default_value=.25; p.inputs[4].default_value=1.5; K(t.outputs[0],p.inputs[0])
    a=r.outputs[0]
    for b in(q.outputs[0],p.outputs[0]): m=N.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY'; K(a,m.inputs[0]); K(b,m.inputs[1]); a=m.outputs[0]
    m=N.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY'; m.inputs[1].default_value=fuerza; K(a,m.inputs[0]); e=N.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*color,1); K(m.outputs[0],e.inputs[1]); T=N.nodes.new('ShaderNodeBsdfTransparent'); A=N.nodes.new('ShaderNodeAddShader'); K(e.outputs[0],A.inputs[0]); K(T.outputs[0],A.inputs[1]); K(A.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    o=malla('Velo',[(-ancho/2,y,0),(ancho/2,y,0),(ancho/2,y,ALTO+15),(-ancho/2,y,ALTO+15)],[(0,1,2,3)],M); o.visible_shadow=o.visible_diffuse=False; return o
def _aire(nombre,color,salida):
    """Lamina que solo suma luz (aire iluminado): sin volumen, sin ruido y casi gratis. salida(N,mt,x,z) da la fuerza en coordenadas de objeto."""
    M=bpy.data.materials.new(nombre); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); K=N.links.new
    def mt(op,x,y=None,sat=False):
        m=N.nodes.new('ShaderNodeMath'); m.operation=op; m.use_clamp=sat
        for j,v in enumerate((x,y)):
            if v is None: continue
            if isinstance(v,(int,float)): m.inputs[j].default_value=v
            else: K(v,m.inputs[j])
        return m.outputs[0]
    tc=N.nodes.new('ShaderNodeTexCoord'); sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(tc.outputs['Object'],sx.inputs[0])
    e=N.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*color,1); K(salida(N,mt,sx.outputs[0],sx.outputs[2],tc.outputs['Object']),e.inputs[1]); T=N.nodes.new('ShaderNodeBsdfTransparent'); A=N.nodes.new('ShaderNodeAddShader'); K(e.outputs[0],A.inputs[0]); K(T.outputs[0],A.inputs[1]); K(A.outputs[0],N.nodes['Material Output'].inputs['Surface']); return M
def lamina(m,ancho,alto,loc):
    o=malla('Aire',[(-ancho/2,0,0),(ancho/2,0,0),(ancho/2,0,alto),(-ancho/2,0,alto)],[(0,1,2,3)],m); o.location=loc; o.visible_shadow=o.visible_diffuse=False; return o
def haces(semilla,pesos,H=96):
    """Dibuja con numpy la luz que entra por un oculo roto: varios rayos que se abren desde lo alto, nunca una barra recta."""
    r=np.random.default_rng(semilla); nx,nz=384,512; x=np.linspace(-1,1,nx)[None]*30; z=np.linspace(0,1,nz)[:,None]*H; b=np.zeros((nz,nx)); u=1-z/H
    for k,q in enumerate(pesos):
        c=r.uniform(-2.0,2.0)*(.5+k*.12); ang=(c*.021+r.normal(0,.007)); w=(1.0+r.random()*1.2)*(1+2.0*u*(.7+.6*r.random())); b+=q*np.exp(-np.abs((x-c-ang*(H-z))/w)**2.3)*(.75+.25*np.cos(r.uniform(0,6)+z*r.uniform(.05,.12)))/(1+.8*u)
    b+=.16*np.exp(-np.abs(x)/(3.2+6.5*u))+.09*np.exp(-np.abs(x)/13)*np.exp(-z/16)          # el aire de alrededor y la bruma donde la luz toca el agua
    b*=np.clip((30-np.abs(x))/9,0,1)**1.5; im=bpy.data.images.new(f'Haces{semilla}',nx,nz,float_buffer=True,is_data=True); im.pixels.foreach_set(np.repeat(b[...,None],4,2).astype(np.float32).ravel()); im.pack(); return im
def columna(y,semilla,pesos,fuerza,color,H=96):
    """Una capa del haz: el dibujo de los rayos por un polvo en hebras que cae despacio. Dos o tres capas dan espesor."""
    im=haces(semilla,pesos,H); F=bpy.context.scene.frame_end
    def sal(N,mt,x,z,ob):
        K=N.links.new; c=N.nodes.new('ShaderNodeCombineXYZ'); K(mt('ADD',mt('DIVIDE',x,60),.5),c.inputs[0]); K(mt('DIVIDE',z,H),c.inputs[1]); t=N.nodes.new('ShaderNodeTexImage'); t.image=im; t.extension='CLIP'; t.interpolation='Cubic'; K(c.outputs[0],t.inputs[0]); v=t.outputs[0]
        for esc,vel,a,b_,lo,hi in(((.34,1,.040),.012,.30,.72,.45,1.45),((1.5,1,.22),.045,.35,.75,.72,1.30)):     # hebras largas, y polvo menudo que baja
            mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=esc; K(ob,mp.inputs[0])
            for f in(1,F): mp.inputs['Location'].default_value=(semilla*3.1+f*.0008,semilla*1.7+f*.0015,f*vel*.24); mp.inputs['Location'].keyframe_insert('default_value',frame=f)
            for fc in N.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                for p in fc.keyframe_points: p.interpolation='LINEAR'
            q=N.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=1; q.inputs['Detail'].default_value=3; K(mp.outputs[0],q.inputs['Vector']); r=N.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=a; r.inputs[2].default_value=b_; r.inputs[3].default_value=lo; r.inputs[4].default_value=hi; K(q.outputs[0],r.inputs[0]); v=mt('MULTIPLY',v,r.outputs[0])
        return mt('MULTIPLY',v,fuerza)
    return lamina(_aire('Haz',color,sal),60,H,(0,y,0))
def construir(s,n):
    # Simetria total. Una llama de tres centimetros ante una luz que cae desde donde no se ve.
    piedra=pbr('sandstone_blocks_08','2k',.13,1.3,tinte=(.62,.66,.74),rug=1.0)
    P=pilar(piedra); P.location=(ANCHO,0,0); filas=15
    for k in range(filas):
        for l in(-1,1):
            for j in(0,1):
                o=P if (k,l,j)==(0,1,0) else bpy.data.objects.new('Pilar',P.data)
                if o is not P: s.collection.objects.link(o)
                o.location=(l*(ANCHO+j*19),k*PASO-6,0); o.rotation_euler=(0,0,(k*2+j)*math.pi/2)
        y=k*PASO-6
        a=ojiva(-ANCHO+1.6,ANCHO-1.6,42.5,27); curva([(x,y,z) for x,z in a],.75,piedra); curva([(x,y-.9,z-.3) for x,z in a],.35,piedra); curva([(x,y+.9,z-.3) for x,z in a],.35,piedra)
        for l in(-1,1):
            b=ojiva(y+1.9,y+PASO-1.9,30,11); curva([(l*ANCHO,u,z) for u,z in b],.55,piedra)
            # Muro sobre la arqueria: sigue el arco, con un hueco oscuro detras.
            V=[];C=[]
            for q,(u,z) in enumerate(b): V+=[(l*(ANCHO+.2),u,z),(l*(ANCHO+.2),u,ALTO)]
            for q in range(len(b)-1): C.append((2*q,2*q+2,2*q+3,2*q+1))
            malla('Muro',V,C,piedra)
            d=ojiva(-ANCHO+1.6,ANCHO-1.6,42.5,27); curva([(x*l,y+PASO*(i/(len(d)-1)),z) for i,(x,z) in enumerate(d)],.42,piedra)   # nervios diagonales
    # Boveda
    V=[];C=[]; a=ojiva(-ANCHO+1.2,ANCHO-1.2,43,28); 
    for x,z in a: V+=[(x,-20,z+.4),(x,filas*PASO,z+.4)]
    for q in range(len(a)-1): C.append((2*q,2*q+1,2*q+3,2*q+2))
    malla('Boveda',V,C,piedra,True)
    # El bote deriva hacia la luz sin acercarse nunca.
    B,F,fl,l=bote((0,30,0),rumbo=.95,energia=260,mece=.8)
    for f in(1,n): B.location=(-8.2+.9*(f/n),33.0+1.4*(f/n),0); B.keyframe_insert('location',frame=f)
    agua(700,onda=.020,escala=.55,vel=.35,color=(.003,.006,.010),estela=B)
    c1=(.74,.86,1.0)
    columna(LUZY-5,1,(.30,.22,.20),.55,(.70,.84,1.0)); columna(LUZY,2,(.55,.40,.30,.22),.80,(.80,.90,1.0)); columna(LUZY+6,3,(.30,.25,.20),.50,(.45,.68,1.0))
    # Luz real del haz: baja por el oculo, y una columna luminosa que dibuja el canto de cada pilar.
    luz('SPOT',(0,LUZY,69),90000,(0,LUZY,0),1.5,c1,angulo=.17,mezcla=.8)
    for ang in(0,math.pi*2/3,-math.pi*2/3):
        o=luz('AREA',(0,LUZY,30),9000,(math.sin(ang)*40,LUZY-math.cos(ang)*40,30),4,(.55,.74,1.0),tam_y=58); o.visible_camera=False; o.visible_glossy=False; o.data.shape='RECTANGLE'
    # Claridad fria que baja de los ventanales altos (fuera de cuadro): separa los pilares del negro sin aplanarlos.
    for k in range(7):
        for l in(-1,1): o=luz('AREA',(l*(ANCHO-6),k*PASO*2-8,52),2600 if l<0 else 1500,(l*(ANCHO+5),k*PASO*2+4,8),9,(.36,.56,1.0),tam_y=3); o.visible_camera=False; o.visible_glossy=False
    cielo(None,1,color=(.0010,.0018,.0036))
    for k,(y,fu) in enumerate(((172,.040),(142,.040),(112,.034),(97,.026),(82,.018),(67,.013),(52,.009),(37,.005))): velo(y,fu,26,k)
    polvo(420,(0,LUZY-9,26),(15,3,52),.055,(.05,.02,-.45),c1,2.2,4)     # motas que bajan por la luz
    # La llama, vista de lejos, se lee por su halo: brasa y aire tibio alrededor del farol.
    e=mat('Brasa',LLAMA,1,emision=(1,.36,.08),fuerza=95); bpy.ops.mesh.primitive_uv_sphere_add(radius=.032,segments=16,ring_count=10); o=bpy.context.object; o.scale=(1,1,1.9); o.data.materials.append(e); o.parent=F; o.location=(0,0,LLAMA_Z+.012); o.visible_shadow=False; o.visible_diffuse=False
    def tibio(N,mt,x,z,ob): d=mt('SQRT',mt('ADD',mt('MULTIPLY',x,x),mt('MULTIPLY',mt('SUBTRACT',z,2.4),mt('SUBTRACT',z,2.4)))); return mt('MULTIPLY',mt('POWER',mt('SUBTRACT',1,mt('DIVIDE',d,2.4),True),4),.42)
    o=lamina(_aire('Tibio',(1,.36,.09),tibio),4.8,4.8,(0,0,0)); o.rotation_mode='XYZ'; o.parent=F; o.location=(0,0,LLAMA_Z-2.4); q=o.constraints.new('LIMIT_ROTATION'); q.use_limit_x=q.use_limit_y=q.use_limit_z=True; q.owner_space='WORLD'
    cam=camara((0,-3,2.1),(0,60,13),24,foco=(0,40,1),f=2.8)
    recorrido(cam,[(1,(.0,-4,1.6),(0,60,12.6)),(n,(0,3,2.6),(0,66,12.2))],.01)
    s.cycles.adaptive_threshold=.05; s.cycles.max_bounces=4; s.cycles.diffuse_bounces=1; s.cycles.glossy_bounces=2; s.cycles.transparent_max_bounces=20
    import halo; halo.halo(.30,.6,1.0)
