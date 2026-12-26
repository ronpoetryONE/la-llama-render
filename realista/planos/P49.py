from nucleo import *
from bloqueg import *
AJUSTES=dict(muestras=16,paso=3)
ABRE=(2,45,81,141)          # cuadros en que las laminas arrancan, cambian de sentido y se cierran
SONIDOS=[(ABRE[0],'v2_mecanismo',.10,'largo'),(ABRE[3],'v2_perilla_baja',.09,'largo')]
def construir(s,n):
    # Un ojo de metal: se abre y se cierra, busca, y en su vidrio solo pasan formas grises.
    s.cycles.glossy_bounces=3; s.cycles.diffuse_bounces=2; s.cycles.transmission_bounces=2; s.cycles.transparent_max_bounces=6; s.cycles.adaptive_threshold=.04
    E=vacio()                                  # el objetivo mira a -Y (hacia la camara); su eje local es Z
    E.rotation_euler=(math.radians(90),0,0)
    negro=metal('Anodizado',(.13,.13,.14),(.10,.075,.05),rug=.40,edad=.35,escala=140,cepillo=(1,1,1))
    lat=metal('LatonGastado',(.72,.47,.20),(.10,.055,.03),rug=.24,edad=.62,escala=110)
    acero=metal('AceroLamina',(.36,.41,.52),(.16,.15,.19),rug=.17,edad=.0,escala=260,cepillo=(1,7,1),relieve=.0000022)
    # cuerpo: aro exterior de laton gastado, roscas interiores, tubo negro hacia el iris (r en metros)
    torno(redondea([(.0290,-.020),(.0290,.0105),(.0300,.0120),(.0330,.0120),(.0338,.0112),(.0338,.0060),(.0352,.0050),(.0352,-.004),(.0400,-.006),(.0400,-.03)],.0005),lat,200,padre=E)
    r=[(.0166,-.0004)]                          # roscas antirreflejo
    for i in range(9): z=.0006+i*.00095; b=.0168+(.0286-.0168)*((i/9)**.85); r+=[(b,z),(b+.00095,z+.00016),(b+.0011,z+.00080)]
    r+=[(.0287,.0092),(.0292,.0098)]; torno(r,negro,200,padre=E)
    for k in range(3):                          # tornillos del anillo
        a=k*2*math.pi/3+.5; t=torno(redondea([(0,.0002),(.0009,.0002),(.0011,0),(.0011,-.001)],.0001),acero,32,padre=E); t.location=(.0317*math.cos(a),.0317*math.sin(a),.01205); rn=caja((.0019,.00024,.0002),(0,0,.0002),mat('Ranura',(.004,)*3,.8),0); rn.parent=t; t.rotation_euler=(0,0,a*3)
    # iris: 14 laminas curvas que giran sobre su pivote, cada una montada sobre la siguiente
    NL=14; RP=.0205; ancho=.0098; V=[];C=[]; m=72; arc=math.radians(176); RA=RP*.985
    for i in range(m+1):                        # lamina en arco: del pivote (angulo 0) avanza por la corona
        t=i/m; a=arc*t-.10; w=ancho*(1-.10*t)*math.sqrt(max(0,min(1,1-(1-min(1,(t*.98+.004)*9))**2)))*math.sqrt(max(0,min(1,1-(1-min(1,(1.002-t)*9))**2)))
        for q in(0,.25,.5,.75,1): rr=RA+ancho*.18-w*q*1.0; V.append((rr*math.cos(a)-RP,rr*math.sin(a),0))
    for i in range(m):
        for q in range(4): x=i*5+q; C.append((x,x+1,x+6,x+5))
    L=[]
    for k in range(NL):
        a=k*2*math.pi/NL; g=vacio((0,0,0),(0,0,a),E); p=vacio((RP,0,-.0016),(0,0,0),g); o=malla('Lamina',V,C,acero,False); so=o.modifiers.new('S','SOLIDIFY'); so.thickness=.00011; so.offset=0; be=o.modifiers.new('B','BEVEL'); be.width=.00004; be.segments=2; o.parent=p
        o.rotation_mode='XYZ'; L.append(o)
    # apertura como una pupila: respira, se dilata buscando y se cierra casi del todo
    CL=[(ABRE[0]-1,.62),(ABRE[1]-1,.18),(ABRE[2]-1,.80),(112,.42),(ABRE[3]-1,.62),(n,.06)]
    for f in range(1,n+1):
        k=0
        while k<len(CL)-2 and f>CL[k+1][0]: k+=1
        u=mezcla(CL[k][1],CL[k+1][1],suave((f-CL[k][0])/(CL[k+1][0]-CL[k][0])))+.012*noise.noise(Vector((f*.08,1,2)))
        for o in L: o.rotation_euler=(math.radians(-3.0),math.radians(2.2),math.radians(33*(1-u)-1)); o.keyframe_insert('rotation_euler',frame=f)
    # fondo del pozo: vidrio trasero y una luz gris palida que no dice nada
    fo=mat('Fondo',(.02,.025,.03),.2); d=torno([(0,-.016),(.0287,-.016)],fo,64,padre=E)
    M=bpy.data.materials.new('LuzGris'); M.use_nodes=True; N,K,mt,mz,ruido=nodos(M); tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']; b=N.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.01,.01,.01,1)
    t=N.nodes.new('ShaderNodeTexNoise'); t.noise_dimensions='4D'; t.inputs['Scale'].default_value=95; t.inputs['Detail'].default_value=1; K(tc,t.inputs['Vector'])
    for f in(1,n): t.inputs['W'].default_value=f*.006; t.inputs['W'].keyframe_insert('default_value',frame=f)
    b.inputs['Emission Color'].default_value=(.50,.62,.72,1); K(mt('MULTIPLY',mt('POWER',mt('MULTIPLY',mt('SUBTRACT',t.outputs[0],.38),3.2,sat=True),1.6),.30),b.inputs['Emission Strength']); poner(d,M)
    # vidrio frontal: menisco con capa azul violeta
    V2=bpy.data.materials.new('VidrioCapa'); V2.use_nodes=True; N,K,mt,mz,ruido=nodos(V2); N.nodes.remove(N.nodes['Principled BSDF']); lw=N.nodes.new('ShaderNodeFresnel'); lw.inputs[0].default_value=1.7; gl=N.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.004; gl.inputs[0].default_value=(.55,.66,1,1); tr=N.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.95,.92,1); mx=N.nodes.new('ShaderNodeMixShader')
    tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']; K(mt('MULTIPLY',lw.outputs[0],.42,sat=True),mx.inputs[0]); K(tr.outputs[0],mx.inputs[1]); K(gl.outputs[0],mx.inputs[2]); K(mx.outputs[0],N.nodes['Material Output'].inputs[0])
    R=.040; ra=.0287; pf=[(max(1e-7,ra*i/48),.0092+math.sqrt(R*R-(ra*i/48)**2)-math.sqrt(R*R-ra*ra)) for i in range(49)]; v=torno(pf,V2,200,'Frontal',padre=E); v.visible_shadow=False
    polvo(260,(0,-.0165,0),(.05,.004,.05),.000045,(0,0,0),(.8,.85,.9),0,semilla=8)
    # formas grises sin sentido: ventanas veladas que derivan; son la unica luz y se reflejan en el vidrio y el acero
    TJ=[((-.26,-.27,.20),.19,.28,30,(1.0,.80,.58),.45),((.21,-.36,-.07),.14,.30,14,(.60,.74,1.0),.45),((.05,-.40,-.22),.26,.12,6,(.66,.74,.86),.75),((.15,-.42,.22),.13,.10,7,(.72,.78,.86),.8),((-.34,-.12,-.16),.12,.26,3.5,(.62,.72,.90),.7),((-.05,-.55,-.02),.34,.20,.9,(.80,.78,.74),.85)]
    NEG=mat('Travesano',(.004,)*3,1)
    for i,(q,w,h,fu,co,bo) in enumerate(TJ):
        o=tarjeta(q,(0,0,0),w,h,fu,co,bo,i+2,.5)
        if i<2:                                 # ventanas con sus travesanos: formas que el ojo ve y no entiende
            for t_,l_ in(((.07,1.2,.001),(.04,0,.012)),((1.2,.055,.001),(0,.17,.012)),((1.2,.055,.001),(0,-.19,.012))): b_=caja(t_,l_,NEG,0); b_.parent=o; b_.visible_camera=False
        for f in range(1,n+1,3): z=Vector(q)+Vector((.045*math.sin(f*.016+i),0,.040*math.cos(f*.013+i*2))); o.location=z; o.rotation_euler=(-z).to_track_quat('Z','Y').to_euler(); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
    tarjeta((.0,-.22,.30),(0,0,0),.36,.10,9,(1.0,.84,.66),.8,9,.4)   # rasante: dibuja roscas y cantos
    c=camara((.012,-.165,.012),(0,-.004,0),100,foco=(0,-.0,0),f=5.6)
    recorrido(c,[(1,(.024,-.195,.016),(.004,-.004,.0)),(n,(.006,-.140,.005),(.0,-.004,.0))],.0002)
