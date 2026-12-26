from nucleo import *
import arena as A, numpy as np
AJUSTES=dict(muestras=28,paso=4)
SONIDOS=[]     # la arena entro hace anos: solo el viento del ambiente
AX,FY,HT=3.1,6.4,3.55      # semiancho, fondo y alto del salon (la puerta esta en y=0)
VY=[(1.55,2.55),(3.75,4.75)]; VZ=(.95,2.95)      # ventanas del muro izquierdo
def montes():
    """Montoncitos contra cada mueble y socavon del lado del viento: nada queda posado encima de la arena."""
    return [(-1.35,4.45,.55,.24),(1.62,3.55,.62,.22),(.15,5.3,.7,.20),(2.2,5.5,.6,.25)]
def duna(x,y):
    """Entro por las ventanas (izquierda) y se fue amontonando contra el fondo derecho; sale por la puerta en lengua baja."""
    a=1.45*1/(1+np.exp(-(y*.95+x*.62-3.9)*1.15)); b=.62*np.exp(-((x+2.9)/1.05)**2)*np.exp(-((y-2.1)/1.1)**2)+.75*np.exp(-((x+2.9)/1.2)**2)*np.exp(-((y-4.3)/1.1)**2)
    z=a+b+.05+.11*A.perlin(x*.62+1,y*.55,3)+.035*A.perlin(x*1.6,y*1.6,8)+.20*np.exp(-((y-.1)/.9)**2)*np.exp(-((x-.35)/.9)**2)
    for px,py,r,h in montes(): d=np.hypot(x-px,(y-py)); z=z+h*np.exp(-(d/r)**2)*.55
    z=z*np.clip((y+2.6)/2.2,0,1)**.8-.02
    return z+A.rizos(x,y,.085,.0085,.55,6)*np.clip(z*4,0,1)
def alt(x,y): return float(duna(np.array([float(x)]),np.array([float(y)]))[0])
def moldura(p,q,perfil,m):
    """Barre un perfil [(fuera,alto)] a lo largo de p->q; 'fuera' va hacia la izquierda del avance."""
    p,q=Vector(p),Vector(q); d=(q-p).normalized(); nn=Vector((-d.y,d.x,0)); V=[];C=[]; k=len(perfil)
    for e in(p,q): V+=[tuple(e+nn*a+Vector((0,0,b))) for a,b in perfil]
    for i in range(k-1): C.append((i,i+1,k+i+1,k+i))
    o=malla('Moldura',V,C,m,True); o.data.set_sharp_from_angle(angle=.5); return o
def ruina(nombre,escala,tinte,sucio=(.30,.24,.18),desc=.5,color2=(.50,.46,.40)):
    """Pared pintada que se cae: el tinte vive en islas; por donde salto se ve el revoque. Mugre de arena abajo."""
    M=pbr(nombre,'2k',escala,1.1,tinte=tinte); N=M.node_tree; b=N.nodes['Principled BSDF']; K=N.links.new; s=b.inputs['Base Color'].links[0].from_socket; g=N.nodes.new('ShaderNodeNewGeometry')
    t=N.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.15; t.inputs['Detail'].default_value=9; t.inputs['Roughness'].default_value=.66; K(g.outputs['Position'],t.inputs['Vector']); r=N.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=desc; r.inputs[2].default_value=desc+.018; K(t.outputs[0],r.inputs[0])
    m=N.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; K(r.outputs[0],m.inputs[0]); K(s,m.inputs[6]); m.inputs[7].default_value=(*color2,1)
    sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(g.outputs['Position'],sx.inputs[0]); a=N.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=-1.5; K(t.outputs[0],a.inputs[0]); K(sx.outputs[2],a.inputs[2]); q=N.nodes.new('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; q.inputs[1].default_value=-.5; q.inputs[2].default_value=1.4; q.inputs[3].default_value=.75; q.inputs[4].default_value=.06; K(a.outputs[0],q.inputs[0])
    z=N.nodes.new('ShaderNodeMix'); z.data_type='RGBA'; K(q.outputs[0],z.inputs[0]); K(m.outputs[2],z.inputs[6]); z.inputs[7].default_value=(*sucio,1); K(z.outputs[2],b.inputs['Base Color'])
    nn=b.inputs['Normal'].links[0].from_socket; u=N.nodes.new('ShaderNodeBump'); u.inputs['Distance'].default_value=.006; u.invert=True; K(r.outputs[0],u.inputs['Height']); K(nn,u.inputs['Normal']); K(u.outputs[0],b.inputs['Normal']); return M
def empolva(o,cant=.55,color=(.42,.34,.25)):
    """Polvo de anos: se posa en todo lo que mira hacia arriba."""
    for x in mallas(o):
        for k,sl in enumerate(x.material_slots):
            if not sl.material or not sl.material.use_nodes: continue
            M=sl.material.copy(); sl.material=M; N=M.node_tree; b=next((q for q in N.nodes if q.type=='BSDF_PRINCIPLED'),None)
            if not b: continue
            K=N.links.new; g=N.nodes.new('ShaderNodeNewGeometry'); s=N.nodes.new('ShaderNodeSeparateXYZ'); K(g.outputs['Normal'],s.inputs[0]); t=N.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=7; t.inputs['Detail'].default_value=6; K(g.outputs['Position'],t.inputs['Vector']); a=N.nodes.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.9; K(t.outputs[0],a.inputs[0]); K(s.outputs[2],a.inputs[2]); r=N.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.45; r.inputs[2].default_value=1.45; r.inputs[3].default_value=.12*cant; r.inputs[4].default_value=min(1,1.5*cant); K(a.outputs[0],r.inputs[0])
            for ent,val in(('Base Color',(*color,1)),('Roughness',.95),('Metallic',0)):
                e=b.inputs[ent]; m=N.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; K(r.outputs[0],m.inputs[0])
                if e.links: K(e.links[0].from_socket,m.inputs[6])
                else: v=e.default_value; m.inputs[6].default_value=tuple(v) if ent=='Base Color' else (v,v,v,1)
                m.inputs[7].default_value=val if ent=='Base Color' else (val,val,val,1); K(m.outputs[2],e)
    return o
def haz(cuad,dirl,largo,fuerza,color):
    """Rayo de sol por un vidrio: prisma exacto con emision en volumen, sin ruido, con polvo que se mueve."""
    M=bpy.data.materials.get('Haz')
    if not M:
        M=bpy.data.materials.new('Haz'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); K=N.links.new; g=N.nodes.new('ShaderNodeNewGeometry'); mp=N.nodes.new('ShaderNodeMapping'); K(g.outputs['Position'],mp.inputs[0]); F=bpy.context.scene.frame_end
        for f in(1,F): mp.inputs['Location'].default_value=(f*.0016,f*.0009,-f*.0012); mp.inputs['Location'].keyframe_insert('default_value',frame=f)
        t=N.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.5; t.inputs['Detail'].default_value=4; K(mp.outputs[0],t.inputs['Vector']); r=N.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.3; r.inputs[2].default_value=.72; r.inputs[3].default_value=.35*fuerza; r.inputs[4].default_value=1.7*fuerza; K(t.outputs[0],r.inputs[0]); sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(g.outputs['Position'],sx.inputs[0]); q=N.nodes.new('ShaderNodeMapRange'); q.inputs[1].default_value=-AX; q.inputs[2].default_value=AX; q.inputs[3].default_value=1.25; q.inputs[4].default_value=.30; K(sx.outputs[0],q.inputs[0]); m=N.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY'; K(r.outputs[0],m.inputs[0]); K(q.outputs[0],m.inputs[1])
        e=N.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*color,1); K(m.outputs[0],e.inputs[1]); K(e.outputs[0],N.nodes['Material Output'].inputs['Volume'])
    V=[tuple(p) for p in cuad]+[tuple(Vector(p)+dirl*largo) for p in cuad]; o=malla('Haz',V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],M); o.visible_shadow=o.visible_diffuse=o.visible_glossy=False; return o
def construir(s,n):
    # Kolmanskop: un salon que se creyo eterno. La arena entro sin ruido y se sento en el sillon.
    pared=ruina('blue_plaster_weathered',.42,(.55,.78,.86),desc=.555); alto=ruina('blue_plaster_weathered',.42,(1.0,.95,.84),desc=.60); blanco=ruina('white_plaster_rough_01',.6,(.80,.78,.74),desc=.60,color2=(.30,.24,.19)); piso=pbr('dark_wooden_planks','2k',.6)
    mad=ruina('white_plaster_rough_01',1.6,(.74,.75,.74),desc=.60,color2=(.13,.085,.055)); oscuro=ruina('blue_plaster_weathered',.42,(.34,.42,.50),desc=.62)
    ar=A.mat_arena((.58,.45,.31),1.6)
    # Muros con grosor. Izquierdo con dos ventanas; frente con la puerta por la que entra la camara; fondo con otra puerta entreabierta a la luz.
    def muro(x0,x1,y0,y1,z0,z1,m): return caja((x1-x0,y1-y0,z1-z0),((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),m,.004)
    ys=[0]+[v for a in VY for v in a]+[FY]
    for i in range(0,len(ys),2): muro(-AX-.38,-AX,ys[i],ys[i+1],-.3,HT,pared)
    for a,b in VY: muro(-AX-.38,-AX,a,b,-.3,VZ[0],pared); muro(-AX-.38,-AX,a,b,VZ[1],HT,pared)
    muro(AX,AX+.3,0,FY,-.3,HT,pared)
    PX=(-.62,.62); PZ=2.55; FX=(.75,1.75)
    muro(-AX-.3,PX[0],-.24,0,-.3,HT,oscuro); muro(PX[1],AX+.3,-.24,0,-.3,HT,oscuro); muro(PX[0],PX[1],-.24,0,PZ,HT,oscuro)
    muro(-AX-.3,FX[0],FY,FY+.24,-.3,HT,pared); muro(FX[1],AX+.3,FY,FY+.24,-.3,HT,pared); muro(FX[0],FX[1],FY,FY+.24,2.75,HT,pared)
    muro(-AX-.4,AX+.4,-.3,FY+.3,HT,HT+.15,blanco); muro(-AX,AX,-4.5,FY,-.25,-.02,piso)
    # Pasillo desde el que miramos, casi negro.
    muro(-1.75,-1.45,-5,-.24,-.3,HT,oscuro); muro(1.45,1.75,-5,-.24,-.3,HT,oscuro); muro(-1.8,1.8,-5,-.2,3.0,3.2,oscuro)
    # Cuarto del fondo: apenas una claridad.
    muro(FX[0]-1.5,FX[1]+1.5,FY+2.6,FY+2.8,-.3,HT,alto); muro(FX[0]-1.7,FX[0]-1.5,FY+.24,FY+2.8,-.3,HT,alto); muro(FX[1]+1.5,FX[1]+1.7,FY+.24,FY+2.8,-.3,HT,alto); muro(FX[0]-1.7,FX[1]+1.7,FY+.24,FY+2.8,HT,HT+.2,alto); L=luz('AREA',(FX[0]-.9,FY+1.5,2.3),14,(FX[1],FY+2.4,1.2),.8,(.86,.93,1.0))
    # Zocalos, cornisas, friso y marcos con perfil torneado.
    corn=[(0,-.22),(.02,-.22),(.03,-.19),(.03,-.15),(.07,-.12),(.11,-.06),(.12,-.03),(.15,-.03),(.15,0)]; zoc=[(.028,0),(.028,.20),(.022,.225),(.012,.24),(0,.245)]; fri=[(0,0),(.02,.01),(.028,.03),(.018,.05),(0,.055)]
    for p,q in(((-AX,FY,0),(-AX,0,0)),((AX,0,0),(AX,FY,0)),((AX,FY,0),(-AX,FY,0))):
        moldura((p[0],p[1],HT),(q[0],q[1],HT),corn,blanco)
        if p[0]!=-AX or q[0]!=-AX: moldura((p[0],p[1],0),(q[0],q[1],0),zoc,mad)
    moldura((AX,0,2.72),(AX,FY,2.72),fri,mad); moldura((AX,FY,2.95),(-AX,FY,2.95),fri,mad)
    def marco(e0,e1,z0,z1,eje,fijo,cara,m,an=.13,gr=.05):
        for a,b,c,d in((e0-an,e0,z0,z1+an),(e1,e1+an,z0,z1+an),(e0,e1,z1,z1+an)):
            if eje=='x': caja((b-a,gr,d-c),((a+b)/2,fijo+cara*gr/2,(c+d)/2),m,.012); caja((max(.02,b-a-.05),gr+.03,max(.02,d-c-.05)),((a+b)/2,fijo+cara*gr/2,(c+d)/2),m,.014)
            else: caja((gr,b-a,d-c),(fijo+cara*gr/2,(a+b)/2,(c+d)/2),m,.012); caja((gr+.03,max(.02,b-a-.05),max(.02,d-c-.05)),(fijo+cara*gr/2,(a+b)/2,(c+d)/2),m,.014)
    marco(*PX,-.1,PZ,'x',-.24,-1,mad); marco(*FX,-.1,2.75,'x',FY,-1,mad)
    for x in PX: caja((.03,.26,PZ),(x,-.12,PZ/2),mad,.006)
    caja((PX[1]-PX[0],.26,.03),(0,-.12,PZ),mad,.006)
    # Hoja de la puerta, vencida, atascada en la arena.
    h=bpy.data.objects.new('Hoja',None); s.collection.objects.link(h); h.location=(PX[0]+.03,.02,-.02); h.rotation_euler=(.012,.02,math.radians(97))
    for t,l in(((1.18,.045,2.5),(.59,0,1.25)),((.86,.058,.72),(.59,0,.48)),((.86,.058,1.2),(.59,0,1.62)),((.78,.070,.62),(.59,0,.48)),((.78,.070,1.1),(.59,0,1.62))): o=caja(t,l,mad,.008); o.parent=h
    # Ventanas: bastidor, cruceros, algun vidrio roto; el sol entra raso y dibuja cada panel.
    ds=Vector((.80,.30,-.40)).normalized(); vid=mat('Vidrio',(.9,.95,.95),.12,trans=1,ior=1.02)
    for k,(a,b) in enumerate(VY):
        marco(a,b,VZ[0],VZ[1],'y',-AX,1,mad,.11,.04); caja((.26,b-a+.30,.045),(-AX+.03,(a+b)/2,VZ[0]-.02),mad,.012)
        xf=-AX-.16; cy=[a+.05,(a+b)/2-.018,(a+b)/2+.018,b-.05]; cz=[VZ[0]+.05,1.58,1.612,2.22,2.252,VZ[1]-.05]
        for y0,y1 in((a,cy[0]),(cy[1],cy[2]),(cy[3],b)): caja((.05,y1-y0,VZ[1]-VZ[0]),(xf,(y0+y1)/2,sum(VZ)/2),mad,.006)
        for z0,z1 in((VZ[0],cz[0]),(cz[1],cz[2]),(cz[3],cz[4]),(cz[5],VZ[1])): caja((.045,b-a,z1-z0),(xf,(a+b)/2,(z0+z1)/2),mad,.006)
        for i in range(2):
            for j in range(3):
                y0,y1,z0,z1=cy[2*i],cy[2*i+1],cz[2*j],cz[2*j+1]; haz([(xf,y0,z0),(xf,y1,z0),(xf,y1,z1),(xf,y0,z1)],ds,8.5,.085,(1.0,.88,.70))
    # Fuera: resplandor frio del desierto antes de que caliente.
    cielo(None,1,color=(.20,.27,.36)); luz('SUN',tuple(-ds*30),19,(0,0,0),.012,(1.0,.87,.70))
    for a,b in VY: o=luz('AREA',(-AX-.45,(a+b)/2,1.95),80,(0,(a+b)/2,1.2),b-a,(.76,.88,1.0),tam_y=2); o.visible_camera=False
    # El sol rebota en la arena y alcanza el marco de la puerta: el borde del cuadro se adivina, no es un telon negro.
    for q in(luz('AREA',(-.1,.9,.55),5,(.0,-.6,1.2),.9,(1,.80,.58)),luz('AREA',(.3,-2.6,2.3),7,(0,-.2,1.2),1.0,(.70,.84,1.0))): q.visible_camera=q.visible_glossy=False
    s.view_settings.exposure=.35
    # La duna.
    A.terreno(duna,-AX,AX,-.0,FY,760,860,ar,'Duna'); A.terreno(duna,-1.45,1.45,-4.6,.0,380,520,ar,'Lengua'); A.terreno(lambda X,Y:duna(X,Y*0+FY)-.10*(Y-FY)+.03*A.perlin(X*2,Y*2,4),-.6,3.2,FY,FY+2.6,200,160,ar,'Fondo')
    # Lo que se creyo eterno, vencido y medio enterrado.
    def pon(nm,x,y,hunde,rot,res='2k',polvoso=.55,esc=1.0): p=modelo(nm,res,(x,y,alt(x,y)-hunde),rot,esc); empolva(p,polvoso); return p
    rl=modelo('vintage_grandfather_clock_01','2k',(-1.35,4.75,alt(-1.35,4.75)-.62),(math.radians(-5),math.radians(8),math.radians(14)))
    for x in hijos(rl):
        if x.type=='MESH' and x.name.startswith('wdg'): x.hide_render=True
    empolva(rl,.45)
    pon('ArmChair_01',1.55,3.35,.50,(math.radians(6),math.radians(-4),math.radians(-38)),polvoso=.75)
    c=modelo('Chandelier_03','2k',(-.25,3.5,HT-.02),(math.radians(2.0),math.radians(-1.5),.4),1.45); empolva(c,.5)
    for f in range(1,n+1,3): c.rotation_euler=(math.radians(2)+.010*math.sin(f*.05),math.radians(-1.5)+.012*math.sin(f*.043+1),.4); c.keyframe_insert('rotation_euler',frame=f)
    pon('fancy_picture_frame_02',.12,4.95,.17,(math.radians(-17),math.radians(11),math.radians(-9)),polvoso=.4,esc=1.5)
    q=modelo('fancy_picture_frame_01','2k',(AX-.03,2.35,1.95),(0,math.radians(0),math.radians(-90)),1.7); q.rotation_euler=(math.radians(-3),math.radians(7),math.radians(-90)); empolva(q,.35)
    co=modelo('brass_goblets','2k'); gg=mallas(co)
    for o,(x,y,hu,r) in zip(gg,((-.48,1.28,.055,(math.radians(14),math.radians(-9),.4)),(.36,1.62,.02,(math.radians(82),math.radians(12),2.2)),(-.14,1.92,.10,(math.radians(-16),math.radians(20),1)))):
        cc=sum((Vector(b) for b in o.bound_box),Vector())/8; o.data.transform(Matrix.Translation(-Vector((cc.x,cc.y,0)))); o.parent=None; o.location=(x,y,alt(x,y)-hu+(.045 if r[0]>1 else 0)); o.rotation_euler=r; o.name='Copa'
        class _: pass
    e=bpy.data.objects.new('Copas',None); s.collection.objects.link(e); [setattr(o,'parent',e) for o in gg]; empolva(e,.35)
    ca=pon('brass_candleholders',.62,2.75,.13,(math.radians(9),math.radians(13),1.0),polvoso=.4)
    for x in mallas(ca):   # solo el grande: los otros quedaban cortados por el borde
        if x.name.startswith(('brass_candleholder_01','brass_candleholder_02')): x.hide_render=True
    # Polvo en el aire e hilo de arena que todavia cae del alfeizar.
    polvo(1500,(-.4,2.8,1.5),(4.8,4.6,2.6),.0011,(.03,.012,-.012),(1,.92,.8))
    rg=np.random.default_rng(2); m=9000; yy=rg.normal(2.12,.035,m); P0=np.c_[-AX+.155+rg.normal(0,.004,m),yy,VZ[0]+.012+rg.random(m)*.01]; g=A.Granos(P0,rg.uniform(-60,n,m),A.mat_grano((.85,.72,.55),.4),(.0004,.0011),(.04,0,-1.5),.05,(.2,1),duna,3,vida=40,caida=2); A.al_cuadro(g.cuadro)
    s.cycles.max_bounces=4; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=2; s.cycles.transmission_bounces=4; s.cycles.adaptive_threshold=.05; s.cycles.volume_step_rate=9; s.cycles.volume_max_steps=28
    cam=camara((.0,-2.7,1.45),(.05,4,1.15),24,foco=(0,3.1,1.1),f=4)
    recorrido(cam,[(1,(.10,-1.42,1.38),(-.03,4,1.36)),(n,(.0,.62,1.42),(-.16,4,1.34))],.004)
