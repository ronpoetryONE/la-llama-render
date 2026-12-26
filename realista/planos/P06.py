from nucleo import *
from efectos_a import *
from efectos_a import _N
AJUSTES=dict(muestras=24,paso=4)
SONIDOS=[]   # quieta, sin apoyo y sin ruido: solo el aire de la nave
def arco(R0,R1,y0,y1,z,m,pasos=40,bis=.06):
    """Costilla de medio punto (dovelas) entre y0 e y1."""
    V=[];C=[]
    for i in range(pasos+1):
        a=math.pi*i/pasos; c,s_=math.cos(a),math.sin(a); V+=[(R0*c,y0,z+R0*s_),(R1*c,y0,z+R1*s_),(R1*c,y1,z+R1*s_),(R0*c,y1,z+R0*s_)]
    for i in range(pasos):
        b=i*4
        for j in range(4): C.append((b+j,b+4+j,b+4+(j+1)%4,b+(j+1)%4))
    o=malla('Arco',V,C,m); b=o.modifiers.new('B','BEVEL'); b.width=bis; b.segments=2; b.limit_method='ANGLE'; return o
def construir(s,n):
    # Una nave de piedra inmensa. Al fondo, sin apoyo, una esfera perfecta de luz: las costillas del templo son anillos que ella dibuja.
    s.cycles.adaptive_threshold=.06; halo(.42,.72,1.15); cielo(None,.010,color=(.30,.50,1.0)); s.cycles.sample_clamp_indirect=4
    pie=pbr('large_sandstone_blocks','2k',.105,1.3,tinte=(.72,.74,.80)); mur=pbr('seaworn_stone_tiles','2k',.085,1.4,tinte=(.62,.64,.70)); [setattr(q.inputs['Location'],'default_value',(.37,.21,.13)) for M_ in(pie,mur) for q in M_.node_tree.nodes if q.type=='MAPPING']; W=9.0; H=17.0; paso=9.0; N=9; ys=48.0
    for i in range(N):
        y=2+i*paso
        for l in(-1,1):
            x=l*(W+1.5); caja((3.0,2.6,H),(x,y,H/2),pie,.10); caja((3.7,3.3,1.5),(x,y,.75),pie,.09); caja((3.4,3.0,.5),(x,y,1.75),pie,.12); caja((3.6,3.2,.55),(x,y,H-.2),pie,.09); caja((4.0,3.6,.45),(x,y,H+.28),pie,.08)
            caja((.9,1.5,H-2),(l*(W-.35),y,H/2+1),pie,.12)   # contrapilastra
        arco(W-.4,W+2.6,y-1.3,y+1.3,H+.4,pie); arco(W-.85,W-.35,y-.65,y+.65,H+.4,pie)
        for l in(-1,1):   # arcos bajos hacia las naves laterales
            pass
    # boveda y muros laterales
    V=[];C=[];m=48;L=(N+1)*paso
    for i in range(m+1): a=math.pi*i/m; V+=[((W+1.6)*math.cos(a),-8,H+.4+(W+1.6)*math.sin(a)),((W+1.6)*math.cos(a),L,H+.4+(W+1.6)*math.sin(a))]
    for i in range(m): C.append((2*i,2*i+1,2*i+3,2*i+2))
    malla('Boveda',V,C,mur,True)
    for l in(-1,1): w=plano(L+20,(l*(W+7),L/2-6,14),mur,1,40); w.rotation_euler=(math.pi/2,0,math.pi/2)
    w=plano(60,(0,L-6,20),pie,1,50); w.rotation_euler=(math.pi/2,0,0)
    # suelo de losas con una pelicula de agua: el mundo repite la esfera, ella no necesita apoyo
    F=pbr('stone_tiles_02','2k',.16,.7,tinte=(.55,.60,.70)); k=_N(F.node_tree); b=F.node_tree.nodes['Principled BSDF']; g=k.n('ShaderNodeNewGeometry').outputs['Position']; h=k.mr(k.ruido(k.mapa(g,(.10,.055,.1)).outputs[0],1,4),.40,.56); xy=k.n('ShaderNodeSeparateXYZ'); k.pon(xy.inputs[0],g); bo_=k.m('MULTIPLY',k.m('SUBTRACT',k.ruido(k.mapa(g,(.35,.22,.1)).outputs[0],1,5),.5),5.); eje=k.m('MULTIPLY',k.mr(k.m('ADD',k.m('ABSOLUTE',xy.outputs[0]),bo_),3.2,4.0,1,0),k.mr(k.m('ADD',xy.outputs[1],bo_),20,26,1,0)); h=k.m('MAXIMUM',h,eje)   # el agua se junta en el eje: ahi se repite la esfera
    rl=b.inputs['Roughness'].links[0].from_socket; k.pon(b.inputs['Roughness'],k.m('ADD',k.m('MULTIPLY',rl,k.m('SUBTRACT',1.,h)),k.m('MULTIPLY',h,.03))); nl=b.inputs['Normal'].links[0].from_node; k.pon(nl.inputs[0],k.m('SUBTRACT',.85,k.m('MULTIPLY',h,.82)))
    ba=b.inputs['Base Color'].links[0].from_socket; k.pon(b.inputs['Base Color'],k.mix(h,ba,k.mix(1.,ba,(.30,.33,.38),'MULTIPLY'))); plano(120,(0,40,0),F)
    for i in range(6): caja((13-i*.9,1.1*(6-i)*2,.34),(0,ys,.17+i*.34),pie,.05)   # gradas vacias bajo la esfera
    R=3.4; C0=(0,ys,8.3)
    M,q,out=vacio('Ser'); lw=q.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; f=q.m('SUBTRACT',1.,lw.outputs['Facing'],sat=True); e=q.n('ShaderNodeEmission'); q.pon(e.inputs[0],q.mix(q.m('POWER',f,1.1),(1.,.20,.012),(1.,.50,.105))); ve=q.ruido(q.mapa(q.n('ShaderNodeTexCoord').outputs['Object'],(.42,.42,.62)).outputs[0],1,5,w=q.tiempo(.06),rug=.55); q.pon(e.inputs[1],q.m('MULTIPLY',q.mr(ve,.34,.66,.72,1.18),q.m('ADD',.10,q.m('MULTIPLY',q.m('POWER',f,2.1),1.45)))); gl=q.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.03; fr=q.n('ShaderNodeFresnel'); fr.inputs[0].default_value=1.9; ms=q.n('ShaderNodeMixShader'); q.pon(ms.inputs[0],fr.outputs[0]); q.pon(ms.inputs[1],e.outputs[0]); q.pon(ms.inputs[2],gl.outputs[0]); q.pon(out.inputs[0],ms.outputs[0])   # el borde se apaga hacia el ambar y espeja las columnas: es un cuerpo, no un disco
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=R,location=C0); e=bpy.context.object; e.data.materials.append(M); e.data.shade_smooth(); e.visible_diffuse=False; e.visible_shadow=False
    l=luz('POINT',C0,30000,tam=R,color=(1,.625,.27)); l.visible_glossy=False; l.visible_camera=False
    # aire: la esfera enciende la bruma en capas (1/distancia)
    for y,al in((ys+3,1.0),(ys-9,.42),(ys-20,.22),(ys-30,.12)):
        M,q,out=vacio('Aire'); g=q.n('ShaderNodeNewGeometry').outputs['Position']; sx=q.n('ShaderNodeSeparateXYZ'); q.pon(sx.inputs[0],g); dx=sx.outputs[0]; dz=q.m('SUBTRACT',sx.outputs[2],C0[2]); r=q.m('SQRT',q.m('ADD',q.m('MULTIPLY',dx,dx),q.m('MULTIPLY',dz,dz)))
        nn=q.ruido(q.mapa(g,(.11,1,.16)).outputs[0],1,5,w=q.tiempo(.05)); f=q.m('MULTIPLY',q.m('DIVIDE',al*.34,q.m('ADD',r,1.6)),q.m('EXPONENT',q.m('MULTIPLY',r,-.075))); f=q.m('MULTIPLY',f,q.mr(nn,.25,.75,.45,1.5)); em=q.n('ShaderNodeEmission'); em.inputs[0].default_value=(1,.545,.18,1); q.pon(em.inputs[1],f); tr=q.n('ShaderNodeBsdfTransparent'); ad=q.n('ShaderNodeAddShader'); q.pon(ad.inputs[0],em.outputs[0]); q.pon(ad.inputs[1],tr.outputs[0]); q.pon(out.inputs[0],ad.outputs[0])
        o=plano(18,(0,y,14),M,1,28); o.rotation_euler=(math.pi/2,0,0); o.visible_shadow=False; o.visible_diffuse=False
    # resto de noche azul por la entrada, detras de camara
    luz('AREA',(0,-7,16),2600,(0,22,4),14,(.32,.52,1.0))
    polvo(420,(0,18,6),(13,24,9),.0045,(.10,-.05,.12),(1,.8,.5))
    # esfera arriba y su reflejo abajo, en simetria: entre las dos, nada que la sostenga
    c=camara((0,-3,1.55),(0,ys,4),20,foco=None); recorrido(c,[(1,(0,-3.6,1.50),(0,ys,4.1)),(n,(0,.6,1.62),(0,ys,4.2))])
