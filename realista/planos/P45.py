from nucleo import *
from bloqueg import *
from cielo_g import via_lactea
AJUSTES=dict(muestras=26,paso=4)
SONIDOS=[]          # el agua ya suena en el ambiente; el bote no golpea nada
FOG=float(os.environ.get('FOG',.75))
CIELO=(math.radians(-2*180*(.60-.5)),56,math.radians(35),6.5)     # azimut y altura del trozo de cielo que se refleja, su giro y su fuerza (el agua refleja poco)
def construir(s,n):
    # Cenital: el bote da vueltas junto a la luz del centro. Nosotros vemos la luz; desde el agua, el muro la tapa.
    rnd=random.Random(5); ALT=2.0
    # --- muros: anillos de sillares, cada uno con su giro y su altura
    piedra=pbr('mossy_rock','2k',.42,1.3,tinte=(.92,.90,.86)); V=[];C=[]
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
    def ruina(a,r): return noise.noise(Vector((math.cos(a)*r*.17+3.1,math.sin(a)*r*.17,r*.7)))      # donde el tiempo ha vencido al muro
    CAIDOS=[]
    def anillo(r_,esp_,huecos,alt=ALT,firme=False):
        a=0
        while a<2*math.pi-1e-3:
            r=r_+(.0 if firme else .16*noise.noise(Vector((math.cos(a)*2.1,math.sin(a)*2.1,r_)))); esp=esp_*rnd.uniform(.90,1.13); q=-1 if firme else ruina(a,r_)
            d=rnd.choice((.7,1.0,1.3,1.9))*rnd.uniform(.85,1.2)/r; e=min(a+d,2*math.pi)
            if 2*math.pi-e<.4/r: e=2*math.pi
            c=(a+e)/2; libre=any(abs((c-h+math.pi)%(2*math.pi)-math.pi)<w/2/r for h,w in huecos)
            if not libre:
                g=.022/r
                if q>.40 or (q>.18 and rnd.random()<.45):          # muro vencido: queda bajo y sus piedras estan en el agua
                    h=rnd.uniform(.25,1.1) if q>.40 else alt-rnd.uniform(.3,.55); sillar(r-esp/2+.05,r+esp/2-.05,a+g,e-g,-1.2,h,rnd.gauss(0,.06),rnd.gauss(0,.10)); CAIDOS.append((r,c,2 if q>.40 else 1)); a=e; continue
                sillar(r-esp/2+.05,r+esp/2-.05,a+g*.6,e-g*.6,-1.2,alt-.30,0,0); sillar(r-esp/2-.035,r+esp/2+.035,a+g*.5,e-g*.5,alt-.29,alt,rnd.gauss(0,.022),rnd.gauss(0,.02))
            a=e
    def radial(a,r0,r1,esp=.8,alt=ALT):
        r=r0+.02
        while r<r1-.05:
            e=min(r+rnd.uniform(.9,1.5),r1); w=esp/2/((r+e)/2)
            sillar(r+.01,e-.012,a-w,a+w,-1.2,alt-.30,0,0); sillar(r+.008,e-.01,a-w*1.08,a+w*1.08,alt-.29,alt,rnd.gauss(0,.022),0); r=e
    PASO=4.3; r0=3.4; RB=r0+PASO*1.5; DESPEJA=1.15       # RB: canal por donde va el bote
    anillo(r0,.85,[(2.25,1.0)],ALT+.25,True)          # el muro del centro: su unica puerta mira hacia otro lado
    anillo(r0+PASO,.85,[(5.35,2.6)]); anillo(r0+PASO*2,.85,[(1.15,2.6),(3.9,2.4)]); anillo(r0+PASO*3,.85,[(2.9,2.6),(.2,2.6)]); anillo(r0+PASO*4,.85,[(4.55,2.8)]); 
    for a,k in((3.0,0),(6.0,2),(2.2,2),(4.6,3),(1.7,3),(.65,3)): radial(a,r0+PASO*k+.43,r0+PASO*(k+1)-.43)
    for r,c,k in CAIDOS:                       # sillares caidos al pie
        for _ in range(k+rnd.randrange(2)):
            l=rnd.choice((-1,1)); rr=r+l*rnd.uniform(.65,1.45); q=c+rnd.gauss(0,.5)/r
            if abs(rr-RB)<1.15: continue
            b=len(V); R3=(Matrix.Rotation(rnd.random()*6.3,4,'Z')@Matrix.Rotation(rnd.gauss(0,.35),4,'X')@Matrix.Rotation(rnd.gauss(0,.35),4,'Y')).to_3x3(); hx,hy,hz=rnd.uniform(.25,.62),rnd.uniform(.22,.42),rnd.uniform(.18,.32); o0=Vector((rr*math.cos(q),rr*math.sin(q),rnd.uniform(-.12,.16)))
            V.extend([tuple(o0+R3@Vector((sx_*hx+rnd.gauss(0,.04),sy_*hy+rnd.gauss(0,.04),sz_*hz))) for sx_ in(-1,1) for sy_ in(-1,1) for sz_ in(-1,1)]); C.extend([(b+i for i in f) for f in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))])
    C=[tuple(f) for f in C]; M=malla('Muros',V,C,piedra); b=M.modifiers.new('B','BEVEL'); b.width=.075; b.segments=3
    # la barca corre por el segundo canal: es un anillo cerrado, sin salida
    N,K,mt,mz,ruido=nodos(piedra); bs=N.nodes['Principled BSDF']; g=N.nodes.new('ShaderNodeNewGeometry'); sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(g.outputs['Position'],sx.inputs[0])
    viejo=bs.inputs['Base Color'].links[0].from_socket; hum=mt('SUBTRACT',1,mt('DIVIDE',sx.outputs[2],.55),sat=True); mus=mt('MULTIPLY',mt('SUBTRACT',ruido(g.outputs['Position'],.33,4,.6),.43),6,sat=True)
    m2=mt('MULTIPLY',mt('SUBTRACT',ruido(g.outputs['Position'],5.5,4,.6),.36),5,sat=True); x=mz(viejo,(.034,.062,.016),mt('MULTIPLY',mt('MULTIPLY',mus,m2),.88)); x=mz(x,(.008,.010,.012),mt('MULTIPLY',hum,.8)); q=N.nodes.new('ShaderNodeVectorMath'); q.operation='SCALE'; K(x,q.inputs[0]); K(mt('ADD',.42,mt('MULTIPLY',mt('POWER',g.outputs['Random Per Island'],1.4),.85)),q.inputs['Scale']); K(q.outputs[0],bs.inputs['Base Color'])      # cada piedra envejecio a su manera
    # matas que crecen en las juntas, en lo derruido y al pie: rompen el dibujo perfecto
    rv=random.Random(12); src=[]
    for nm,es in(('shrub_03',1.0),('shrub_02',1.0),('fern_02',1.0)):
        q=modelo(nm,'1k'); bpy.context.view_layer.update()
        for o in mallas(q):
            if 'LOD' in o.name and 'LOD0' not in o.name: continue
            src.append((o.data,max(o.dimensions)))
        for m_ in {m for o in mallas(q) for m in o.data.materials if m and m.use_nodes}:      # verdes de noche, no de mediodia
            b_=next((x for x in m_.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
            if b_ and b_.inputs['Base Color'].is_linked: v_=m_.node_tree.nodes.new('ShaderNodeVectorMath'); v_.operation='MULTIPLY'; v_.inputs[1].default_value=(.20,.34,.26); m_.node_tree.links.new(b_.inputs['Base Color'].links[0].from_socket,v_.inputs[0]); m_.node_tree.links.new(v_.outputs[0],b_.inputs['Base Color'])
        for o in list(q.children_recursive)+[q]: bpy.data.objects.remove(o)
    for i in range(900):
        k=rv.choice((1,2,2,3,3,4,4,4)); r=r0+PASO*k+rv.choice((-1,1))*rv.uniform(.1,.62); a=rv.random()*6.283; z=ALT-.05
        if ruina(a,r0+PASO*k)<.02 and rv.random()<.72: continue
        ok,pt,_,_=M.ray_cast(Vector((r*math.cos(a),r*math.sin(a),9)),Vector((0,0,-1)))
        if not ok or pt.z<-.05: continue
        d,tam=src[rv.randrange(len(src))]; e=rv.uniform(.6,2.1)/max(tam,.05); o=bpy.data.objects.new('Mata',d); s.collection.objects.link(o); o.location=pt-Vector((0,0,.05)); o.scale=(e,e,e*rv.uniform(.6,1)); o.rotation_euler=(rv.gauss(0,.2),rv.gauss(0,.2),rv.random()*6.3)
    # --- agua y bote
    P,F,fl,l=bote((RB,0,0),rumbo=math.pi/2,largo=4.4,energia=2600,mece=0,semilla=3)
    # agua inmovil: refleja el cielo entero. El dibujo de piedra flota sobre las estrellas, y el que rema no las mira
    A=bpy.data.materials.new('Espejo'); A.use_nodes=True; N,K,mt,mz,ruido=nodos(A); b=N.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.0015,.004,.006,1); b.inputs['Roughness'].default_value=.0; b.inputs['IOR'].default_value=1.333; b.inputs['Specular IOR Level'].default_value=1.0
    g=N.nodes.new('ShaderNodeNewGeometry').outputs['Position']; tn=N.nodes.new('ShaderNodeTexNoise'); tn.noise_dimensions='4D'; tn.inputs['Scale'].default_value=.55; tn.inputs['Detail'].default_value=2; K(g,tn.inputs['Vector'])
    for f in(1,n): tn.inputs['W'].default_value=f/24*.30; tn.inputs['W'].keyframe_insert('default_value',frame=f)
    tb=N.nodes.new('ShaderNodeTexCoord'); tb.object=P; ln=N.nodes.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; K(tb.outputs['Object'],ln.inputs[0]); d=ln.outputs['Value']; fa=N.nodes.new('ShaderNodeValue')
    for f in(1,n): fa.outputs[0].default_value=-f/24*4.2; fa.outputs[0].keyframe_insert('default_value',frame=f)
    so=N.nodes.new('ShaderNodeSeparateXYZ'); K(tb.outputs['Object'],so.inputs[0]); sg=N.nodes.new('ShaderNodeSeparateXYZ'); K(g,sg.inputs[0]); rr=mt('SQRT',mt('ADD',mt('MULTIPLY',sg.outputs[0],sg.outputs[0]),mt('MULTIPLY',sg.outputs[1],sg.outputs[1])))
    canal=mt('MULTIPLY',mt('SUBTRACT',1.75,mt('ABSOLUTE',mt('SUBTRACT',rr,RB))),6,sat=True); tras=mt('ADD',.30,mt('MULTIPLY',mt('MULTIPLY',so.outputs[0],-.30),.8,sat=True))     # los muros las encierran; detras del bote son mas vivas
    on=mt('MULTIPLY',mt('SINE',mt('ADD',mt('ADD',mt('MULTIPLY',d,6.2),mt('MULTIPLY',ruido(g,.9,2),9)),fa.outputs[0])),mt('MULTIPLY',mt('MULTIPLY',mt('EXPONENT',mt('MULTIPLY',d,-.36)),20),mt('MULTIPLY',canal,tras)))       # ondas que salen del bote
    bu=N.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=.0006; K(mt('ADD',tn.outputs[0],on),bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal']); plano(400,(0,0,0),A)
    for ac in(N.animation_data.action,):
        for fc in ac.layers[0].strips[0].channelbags[0].fcurves:
            for p_ in fc.keyframe_points: p_.interpolation='LINEAR'
    br=luz('POINT',(0,0,0),700,tam=.10,color=LLAMA); br.parent=F; br.location=(0,0,.35); br.visible_camera=False      # destellos de la lampara en el agua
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
    ag=mat('Fuente',(0,0,0),1,emision=(1.0,.50,.15),fuerza=16); fu=torno([(1e-6,.06),(.10,.05),(.19,.02),(.21,.0)],ag,48); fu.visible_glossy=True
    lc=luz('POINT',(0,0,.8),2100,tam=.35,color=(1.0,.50,.17)); parpadeo(lc,2100,.05,.12,5); lc.data.shadow_soft_size=.3
    # niebla baja: el anillo por donde da vueltas el bote guarda mas, y ahi se ve hasta donde alcanza su luz
    nb=niebla((54,54,3.8),(0,0,1.5),FOG*.034,.25,(.80,.90,1.0),variacion=.9,altura=3.3); mn=nb.active_material; N,K,mt,mz,ruido=nodos(mn); vs=next(x for x in N.nodes if x.type=='VOLUME_SCATTER'); de=vs.inputs['Density'].links[0].from_socket
    tn=next(x for x in N.nodes if x.type=='TEX_NOISE'); tn.inputs['Scale'].default_value=.10; tn.inputs['Detail'].default_value=4; tn.inputs['Distortion'].default_value=.8; tn.noise_dimensions='4D'
    for f in(1,n): tn.inputs['W'].default_value=f*.0012; tn.inputs['W'].keyframe_insert('default_value',frame=f)
    g=N.nodes.new('ShaderNodeNewGeometry'); sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(g.outputs['Position'],sx.inputs[0]); r=mt('SQRT',mt('ADD',mt('MULTIPLY',sx.outputs[0],sx.outputs[0]),mt('MULTIPLY',sx.outputs[1],sx.outputs[1]))); q=mt('DIVIDE',mt('SUBTRACT',r,RB),1.25)
    bor=mt('SUBTRACT',1,mt('DIVIDE',mt('SUBTRACT',r,19),7,sat=True)); K(mt('MULTIPLY',mt('MULTIPLY',de,bor),mt('ADD',.75,mt('MULTIPLY',mt('EXPONENT',mt('MULTIPLY',mt('MULTIPLY',q,q),-1)),1.1))),vs.inputs['Density'])
    # noche: luna fria y rasante; en el agua, la Via Lactea del cenit
    q=(Matrix.Rotation(CIELO[0],3,'Z')@Matrix.Rotation(math.radians(90-CIELO[1]),3,'Y')@Matrix.Rotation(CIELO[2],3,'Z')).to_euler()
    via_lactea(CIELO[3],tuple(q),luz_=.16,sat=.6,suelo=.02,contraste=1.04); luz('SUN',(-20,14,15),9.0,(0,0,0),.02,LUNA)
    s.cycles.volume_max_steps=26; s.cycles.adaptive_threshold=.035
    c=camara((0,0,44),(0,.01,0),42); c.data.sensor_width=36
    # baja despacio y gira apenas: comprender es ver el dibujo entero
    for f in range(1,n+1):
        t=(f-1)/(n-1); q=.35*t+.65*suave(t); h=mezcla(118,64,q); c.location=(1.2*(1-q),.4*(1-q),h); c.rotation_mode='XYZ'; c.rotation_euler=(0,0,.10-.24*q); c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_euler',frame=f)
