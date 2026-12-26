from nucleo import *
from bloqueg import *
AJUSTES=dict(muestras=20,paso=4)
def construir(s,n):
    # Cenital: el bote da vueltas junto a la luz del centro. Nosotros vemos la luz; desde el agua, el muro la tapa.
    rnd=random.Random(5); ALT=2.0
    # --- muros: anillos de sillares, cada uno con su giro y su altura
    piedra=pbr('rock_wall_08' if False else 'mossy_rock','2k',.55,1.0,tinte=(.85,.92,.98)); V=[];C=[]
    def sillar(r0,r1,a0,a1,z0,z1,jz,inc):
        """bloque curvo con cantos rotos: 8 esquinas movidas al azar (el bisel lo pone el modificador)"""
        b=len(V); m=2
        for i in range(m+1):
            a=a0+(a1-a0)*i/m
            for r in(r0,r1):
                for z in(z0,z1+jz): rr=r+rnd.gauss(0,.018); q=a+rnd.gauss(0,.012)/max(r,1); V.append((rr*math.cos(q),rr*math.sin(q),z+(rnd.gauss(0,.014)+inc*(r-r0)) if z>z0 else z))
        for i in range(m):
            x=b+i*4; y=x+4; C.extend([(x+1,x+3,y+3,y+1),(x,x+1,y+1,y),(x+3,x+2,y+2,y+3),(x+2,x,y,y+2)])
        x=b; C.append((x,x+2,x+3,x+1)); x=b+m*4; C.append((x,x+1,x+3,x+2))
    def anillo(r,esp,huecos,alt=ALT):
        a=0
        while a<2*math.pi-1e-3:
            d=rnd.uniform(.85,1.7)/r; e=min(a+d,2*math.pi)
            if 2*math.pi-e<.4/r: e=2*math.pi
            c=(a+e)/2; libre=any(abs((c-h+math.pi)%(2*math.pi)-math.pi)<w/2/r for h,w in huecos)
            if not libre:
                g=.022/r; sillar(r-esp/2+.05,r+esp/2-.05,a+g*.6,e-g*.6,-1.2,alt-.30,0,0); sillar(r-esp/2-.035,r+esp/2+.035,a+g*.5,e-g*.5,alt-.29,alt,rnd.gauss(0,.022),rnd.gauss(0,.02))
            a=e
    def radial(a,r0,r1,esp=.8,alt=ALT):
        r=r0+.02
        while r<r1-.05:
            e=min(r+rnd.uniform(.9,1.5),r1); w=esp/2/((r+e)/2)
            sillar(r+.01,e-.012,a-w,a+w,-1.2,alt-.30,0,0); sillar(r+.008,e-.01,a-w*1.08,a+w*1.08,alt-.29,alt,rnd.gauss(0,.022),0); r=e
    PASO=4.3; r0=3.4; RB=r0+PASO*1.5       # RB: canal por donde va el bote
    anillo(r0,.85,[(2.25,1.0)],ALT+.25)          # el muro del centro: su unica puerta mira hacia otro lado
    anillo(r0+PASO,.85,[(5.35,2.6)]); anillo(r0+PASO*2,.85,[(1.15,2.6),(3.9,2.4)]); anillo(r0+PASO*3,.85,[(2.9,2.6),(.2,2.6)]); anillo(r0+PASO*4,.85,[(4.55,2.8)]); 
    for a,k in((3.0,0),(6.0,2),(2.2,2),(4.6,3),(1.7,3),(.65,3)): radial(a,r0+PASO*k+.43,r0+PASO*(k+1)-.43)
    M=malla('Muros',V,C,piedra); b=M.modifiers.new('B','BEVEL'); b.width=.035; b.segments=2
    # la barca corre por el segundo canal: es un anillo cerrado, sin salida
    N,K,mt,mz,ruido=nodos(piedra); bs=N.nodes['Principled BSDF']; g=N.nodes.new('ShaderNodeNewGeometry'); sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(g.outputs['Position'],sx.inputs[0])
    viejo=bs.inputs['Base Color'].links[0].from_socket; hum=mt('SUBTRACT',1,mt('DIVIDE',sx.outputs[2],.55),sat=True); mus=mt('MULTIPLY',mt('SUBTRACT',ruido(g.outputs['Position'],.9,5,.6),.50),5,sat=True)
    x=mz(viejo,(.030,.055,.022),mt('MULTIPLY',mus,.55)); x=mz(x,(.008,.010,.012),mt('MULTIPLY',hum,.8)); K(x,bs.inputs['Base Color'])
    # --- agua y bote
    P,F,fl,l=bote((RB,0,0),rumbo=math.pi/2,largo=4.4,energia=1500,mece=0,semilla=3)
    agua(120,(0,0,0),(.004,.009,.012),onda=.055,escala=.9,vel=.35,rug=.02,estela=P)
    br=luz('POINT',(0,0,0),260,tam=.10,color=LLAMA); br.parent=F; br.location=(0,0,.35); br.visible_camera=False      # destellos de la lampara en el agua
    A0,A1=-1.05,2.45
    for f in range(1,n+1):
        t=(f-1)/(n-1); a=A0+(A1-A0)*t; P.location=(RB*math.cos(a),RB*math.sin(a),.012*math.sin(f*.05)); P.rotation_euler=(.018*math.sin(f*.06),.010*math.sin(f*.045),a+math.pi/2+.05+.03*math.sin(f*.03)); P.keyframe_insert('location',frame=f); P.keyframe_insert('rotation_euler',frame=f)
    # estela: dos lineas de espuma que se abren tras el bote, y el rastro tenue de las vueltas anteriores
    E=bpy.data.materials.new('Estela'); E.use_nodes=True; N,K,mt,mz,ruido=nodos(E); g=N.nodes.new('ShaderNodeNewGeometry'); sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(g.outputs['Position'],sx.inputs[0]); va=N.nodes.new('ShaderNodeValue')
    for f in range(1,n+1): va.outputs[0].default_value=A0+(A1-A0)*(f-1)/(n-1)+20*math.pi+.5*4.4/RB*.8; va.outputs[0].keyframe_insert('default_value',frame=f)
    r=mt('SQRT',mt('ADD',mt('MULTIPLY',sx.outputs[0],sx.outputs[0]),mt('MULTIPLY',sx.outputs[1],sx.outputs[1]))); an=mt('ARCTAN2',sx.outputs[1],sx.outputs[0]); de=mt('FLOORED_MODULO',mt('SUBTRACT',va.outputs[0],an),2*math.pi)
    ru=ruido(g.outputs['Position'],1.6,4,.6); w=mt('ADD',mt('MULTIPLY',mt('SUBTRACT',1,mt('EXPONENT',mt('MULTIPLY',de,-3.4))),1.45),mt('MULTIPLY',mt('SUBTRACT',ru,.5),.5)); q=mt('DIVIDE',mt('SUBTRACT',mt('ABSOLUTE',mt('SUBTRACT',r,RB)),w),mt('ADD',.07,mt('MULTIPLY',de,.13)))
    li=mt('MULTIPLY',mt('EXPONENT',mt('MULTIPLY',mt('MULTIPLY',q,q),-1)),mt('ADD',mt('EXPONENT',mt('MULTIPLY',de,-1.5)),.10)); al=mt('MULTIPLY',li,mt('MULTIPLY',mt('SUBTRACT',ruido(g.outputs['Position'],4.5,4,.65),.36),2.4,sat=True),sat=True)
    b=N.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.62,.72,.80,1); b.inputs['Roughness'].default_value=.9; K(mt('MULTIPLY',al,.85),b.inputs['Alpha'])
    V2=[(rr*math.cos(k*math.pi/64),rr*math.sin(k*math.pi/64),.006) for k in range(128) for rr in(RB-1.72,RB+1.72)]; malla('Estela',V2,[(2*k,2*k+1,(2*k+3)%256,(2*k+2)%256) for k in range(128)],E)
    # --- la luz del centro: brota del agua, dora por dentro el muro y el aire
    ag=mat('Fuente',(0,0,0),1,emision=(1.0,.60,.24),fuerza=26); fu=torno([(1e-6,.03),(.34,.03),(.42,.0)],ag,48); fu.visible_glossy=True
    lc=luz('POINT',(0,0,.8),1700,tam=.35,color=(1.0,.62,.28)); parpadeo(lc,1700,.05,.12,5); lc.data.shadow_soft_size=.3
    # niebla baja: el paso repetido del bote la ha abierto en un anillo limpio (ha dado muchas vueltas)
    nb=niebla((170,84,3.8),(0,0,1.5),.034,.25,(.80,.90,1.0),variacion=.9,altura=3.3); mn=nb.active_material; N,K,mt,mz,ruido=nodos(mn); vs=next(x for x in N.nodes if x.type=='VOLUME_SCATTER'); de=vs.inputs['Density'].links[0].from_socket
    tn=next(x for x in N.nodes if x.type=='TEX_NOISE'); tn.inputs['Scale'].default_value=.10; tn.inputs['Detail'].default_value=4; tn.inputs['Distortion'].default_value=.8; tn.noise_dimensions='4D'
    for f in(1,n): tn.inputs['W'].default_value=f*.0012; tn.inputs['W'].keyframe_insert('default_value',frame=f)
    g=N.nodes.new('ShaderNodeNewGeometry'); sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(g.outputs['Position'],sx.inputs[0]); r=mt('SQRT',mt('ADD',mt('MULTIPLY',sx.outputs[0],sx.outputs[0]),mt('MULTIPLY',sx.outputs[1],sx.outputs[1]))); q=mt('DIVIDE',mt('SUBTRACT',r,RB),1.25)
    K(mt('MULTIPLY',de,mt('SUBTRACT',1,mt('MULTIPLY',mt('EXPONENT',mt('MULTIPLY',mt('MULTIPLY',q,q),-1)),.55))),vs.inputs['Density'])
    # noche: luna fria y rasante, casi nada
    cielo(None,.13,color=(.22,.42,1.0)); luz('SUN',(-20,14,27),4.2,(0,0,0),.03,LUNA)
    s.cycles.volume_max_steps=40; s.cycles.adaptive_threshold=.035
    c=camara((0,0,44),(0,.01,0),42); c.data.sensor_width=36
    # baja despacio y gira apenas: comprender es ver el dibujo entero
    for f in range(1,n+1):
        t=(f-1)/(n-1); q=.35*t+.65*suave(t); h=mezcla(118,64,q); c.location=(1.2*(1-q),.4*(1-q),h); c.rotation_mode='XYZ'; c.rotation_euler=(0,0,.10-.24*q); c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_euler',frame=f)
