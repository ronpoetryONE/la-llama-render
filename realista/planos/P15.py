from nucleo import *
from nucleo import _bajar, _img
AJUSTES=dict(muestras=14,paso=1)     # la chispa corre: interpolada se parte en dos, asi que se dibuja cada cuadro (casi todo es emision, pocas muestras bastan)
SONIDOS=[]     # en el vacio nada suena
# Mapas publicos: NASA GIBS (Blue Marble, luces nocturnas VIIRS) y nubes reales de Solar System Scope (CC BY 4.0, sobre datos de la NASA), recortadas en lib/datos/nubes_tierra.jpg.
_G='https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.1.1&SRS=EPSG:4326&FORMAT=image/jpeg&WIDTH=8192&HEIGHT=4096&BBOX=-180,-90,180,90&LAYERS='
MAPAS=dict(dia=_G+'BlueMarble_ShadedRelief_Bathymetry',noche=_G+'VIIRS_CityLights_2012')
R=6.371   # 1 unidad = 1000 km
def grafo(M):
    N=M.node_tree
    def mt(op,x,y=None,z=None,sat=False):
        m=N.nodes.new('ShaderNodeMath'); m.operation=op; m.use_clamp=sat
        for j,v in enumerate((x,y,z)):
            if v is None: continue
            if isinstance(v,(int,float)): m.inputs[j].default_value=v
            else: N.links.new(v,m.inputs[j])
        return m.outputs[0]
    def rango(x,a,b,c,d,modo='SMOOTHSTEP'):
        r=N.nodes.new('ShaderNodeMapRange'); r.interpolation_type=modo
        for j,v in enumerate((a,b,c,d)): r.inputs[j+1].default_value=v
        N.links.new(x,r.inputs[0]); return r.outputs[0]
    return N,mt,rango
def esfera(r,m,seg=256):
    V=[];C=[];uv=[]
    for j in range(seg//2+1):
        for i in range(seg+1):
            la=math.pi*(j/(seg//2)-.5); lo=2*math.pi*(i/seg)-math.pi; V.append((r*math.cos(la)*math.cos(lo),r*math.cos(la)*math.sin(lo),r*math.sin(la)))
    for j in range(seg//2):
        for i in range(seg): a=j*(seg+1)+i; C.append((a,a+1,a+seg+2,a+seg+1)); uv+=[(i/seg,j/(seg//2)),((i+1)/seg,j/(seg//2)),((i+1)/seg,(j+1)/(seg//2)),(i/seg,(j+1)/(seg//2))]
    o=malla('Esfera',V,C,m,True); l=o.data.uv_layers.new(name='UV')
    for k,u in enumerate(uv): l.data[k].uv=u
    return o
def llano(la,lo,r=1.0): la,lo=math.radians(la),math.radians(lo); return Vector((math.cos(la)*math.cos(lo),math.cos(la)*math.sin(lo),math.sin(la)))*r
def construir(s,n):
    # Una chispa da la vuelta al mundo y se pierde tras el borde de la noche.
    f={k:_bajar(u,f'{REC}/tierra/{k}.jpg') for k,u in MAPAS.items()}; f['nubes']=os.path.join(RAIZ,'lib','datos','nubes_tierra.jpg')
    sol=llano(19,-73)                                # el amanecer entra por el Atlantico; Europa y Africa quedan de noche
    M=bpy.data.materials.new('Tierra'); M.use_nodes=True; N,mt,rango=grafo(M); K=N.links.new; b=N.nodes['Principled BSDF']; uv=N.nodes.new('ShaderNodeTexCoord').outputs['UV']
    def tex(k,datos=False,des=(0,0,0),esc=(1,1,1)):
        t=N.nodes.new('ShaderNodeTexImage'); t.image=_img(f[k],datos); t.interpolation='Cubic'; mp=N.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=des; mp.inputs['Scale'].default_value=esc; K(uv,mp.inputs[0]); K(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    g=N.nodes.new('ShaderNodeNewGeometry'); nr=g.outputs['Normal']; dt=N.nodes.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; K(nr,dt.inputs[0]); dt.inputs[1].default_value=sol; cs=dt.outputs['Value']
    dia=tex('dia'); sc=N.nodes.new('ShaderNodeSeparateColor'); K(dia,sc.inputs[0]); mar=rango(mt('SUBTRACT',sc.outputs[2],mt('MULTIPLY',mt('ADD',sc.outputs[0],sc.outputs[1]),.62)),.0,.035,0,1)
    h=N.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=1.05; h.inputs['Value'].default_value=1.0; K(dia,h.inputs['Color']); hondo=N.nodes.new('ShaderNodeMix'); hondo.data_type='RGBA'; K(mt('MULTIPLY',mar,.72),hondo.inputs[0]); K(h.outputs[0],hondo.inputs[6]); hondo.inputs[7].default_value=(.004,.014,.035,1)
    nub=tex('nubes',True,(-0.63136,-0.68487,0),(1.89454,1.89542,1)); som=tex('nubes',True,(-0.63376,-0.68407,0),(1.89454,1.89542,1)); cob=rango(nub,.06,.66,0,1,'LINEAR'); cob=mt('POWER',cob,1.1)
    a=N.nodes.new('ShaderNodeMix'); a.data_type='RGBA'; a.blend_type='MULTIPLY'; K(mt('MULTIPLY',rango(som,.1,.9,0,1),.55),a.inputs[0]); K(hondo.outputs[2],a.inputs[6]); a.inputs[7].default_value=(.1,.12,.18,1)
    c=N.nodes.new('ShaderNodeMix'); c.data_type='RGBA'; K(cob,c.inputs[0]); K(a.outputs[2],c.inputs[6]); c.inputs[7].default_value=(.86,.88,.90,1); K(c.outputs[2],b.inputs['Base Color'])
    K(mt('SUBTRACT',.92,mt('MULTIPLY',mt('MULTIPLY',mar,mt('SUBTRACT',1,cob)),.60)),b.inputs['Roughness']); K(mt('MULTIPLY',mt('MULTIPLY',mar,mt('SUBTRACT',1,cob)),.5),b.inputs['Specular IOR Level'])
    bu=N.nodes.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=.020; bu.inputs['Strength'].default_value=.06; K(nub,bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal'])
    # Ciudades: solo lo calido del mapa (se quita el azul de fondo), tapadas en parte por las nubes, encendidas donde no hay sol.
    lu=tex('noche'); sl=N.nodes.new('ShaderNodeSeparateColor'); K(lu,sl.inputs[0]); ci=mt('MAXIMUM',mt('SUBTRACT',sl.outputs[0],mt('ADD',mt('MULTIPLY',sl.outputs[2],.55),.012)),0); ci=mt('POWER',mt('MULTIPLY',ci,1.35),2.4); osc=rango(cs,-.12,.10,1,0); ci=mt('MULTIPLY',mt('MULTIPLY',ci,osc),mt('SUBTRACT',1,mt('MULTIPLY',cob,.8)))
    ce=N.nodes.new('ShaderNodeValToRGB'); ce.color_ramp.elements[0].color=(1,.42,.12,1); ce.color_ramp.elements[1].color=(1,.80,.52,1); ce.color_ramp.elements[1].position=.9; K(ci,ce.inputs[0]); K(ce.outputs[0],b.inputs['Emission Color']); K(mt('MULTIPLY',ci,2.6),b.inputs['Emission Strength'])
    # Claro de luna: la noche se adivina.
    E=N.nodes.new('ShaderNodeEmission'); K(c.outputs[2],E.inputs[0]); lm=N.nodes.new('ShaderNodeMix'); lm.data_type='RGBA'; lm.blend_type='MULTIPLY'; lm.inputs[0].default_value=1; K(c.outputs[2],lm.inputs[6]); lm.inputs[7].default_value=(.35,.55,1,1); K(lm.outputs[2],E.inputs[0]); E.inputs[1].default_value=.032
    A=N.nodes.new('ShaderNodeAddShader'); K(b.outputs[0],A.inputs[0]); K(E.outputs[0],A.inputs[1]); K(A.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    esfera(R,M,320)
    # Atmosfera: espesor optico calculado por la distancia minima del rayo al centro; azul de dia, cobre en el terminador.
    M2=bpy.data.materials.new('Aire'); M2.use_nodes=True; N,mt,rango=grafo(M2); K=N.links.new; N.nodes.remove(N.nodes['Principled BSDF']); H=.105; g=N.nodes.new('ShaderNodeNewGeometry')
    def vec(op,x,y): v=N.nodes.new('ShaderNodeVectorMath'); v.operation=op; K(x,v.inputs[0]); (setattr(v.inputs[1],'default_value',y) if not hasattr(y,'node') else K(y,v.inputs[1])); return v
    P=g.outputs['Position']; I=g.outputs['Incoming']; pi=vec('DOT_PRODUCT',P,I).outputs['Value']; r2=vec('DOT_PRODUCT',P,P).outputs['Value']; dm=mt('SQRT',mt('MAXIMUM',mt('SUBTRACT',r2,mt('MULTIPLY',pi,pi)),0)); alt=mt('SUBTRACT',dm,R)          # altura minima del rayo (fuera del disco es >0)
    fuera=mt('EXPONENT',mt('DIVIDE',mt('MULTIPLY',mt('MAXIMUM',alt,0),-1),.016)); den=mt('MINIMUM',mt('DIVIDE',.0052,mt('MAXIMUM',mt('SQRT',mt('MAXIMUM',mt('SUBTRACT',1,mt('MULTIPLY',mt('DIVIDE',dm,R),mt('DIVIDE',dm,R))),0)),.012)),1); es=mt('GREATER_THAN',alt,0); esp=mt('ADD',mt('MULTIPLY',es,fuera),mt('MULTIPLY',mt('SUBTRACT',1,es),den))
    # Punto mas bajo del rayo (o el de entrada) contra el sol.
    pr=N.nodes.new('ShaderNodeVectorMath'); pr.operation='SCALE'; K(I,pr.inputs[0]); K(mt('MULTIPLY',pi,mt('MULTIPLY',es,1)),pr.inputs['Scale']); q=vec('SUBTRACT',P,pr.outputs[0]); q=vec('NORMALIZE',q.outputs[0],(0,0,0)); cs=vec('DOT_PRODUCT',q.outputs[0],tuple(sol)).outputs['Value']
    luzd=rango(cs,-.13,.22,0,1); cr=N.nodes.new('ShaderNodeValToRGB'); K(rango(cs,-.14,.34,0,1,'LINEAR'),cr.inputs[0]); e=cr.color_ramp.elements; e[0].color=(.10,.30,.75,1); e[1].color=(.16,.40,1.0,1)
    for p,co in((.24,(.95,.26,.07,1)),(.40,(1.0,.55,.26,1)),(.58,(.42,.60,1.0,1))): x=e.new(p); x.color=co
    em=N.nodes.new('ShaderNodeEmission'); K(cr.outputs[0],em.inputs[0]); K(mt('MULTIPLY',mt('MULTIPLY',esp,mt('ADD',luzd,.022)),3.4),em.inputs[1]); T=N.nodes.new('ShaderNodeBsdfTransparent'); tr=mt('SUBTRACT',1,mt('MULTIPLY',esp,.55),sat=True); cc=N.nodes.new('ShaderNodeCombineColor'); [K(tr,cc.inputs[j]) for j in range(3)]; K(cc.outputs[0],T.inputs[0]); A=N.nodes.new('ShaderNodeAddShader'); K(em.outputs[0],A.inputs[0]); K(T.outputs[0],A.inputs[1])
    back=N.nodes.new('ShaderNodeMixShader'); T2=N.nodes.new('ShaderNodeBsdfTransparent'); K(g.outputs['Backfacing'],back.inputs[0]); K(A.outputs[0],back.inputs[1]); K(T2.outputs[0],back.inputs[2]); K(back.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    o=esfera(R+H,M2,320); o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
    L=luz('SUN',tuple(sol*50),8.5,(0,0,0),.0093,(1,.965,.92))
    # Estrellas de verdad dispersas, tenues, de tamanos y tonos distintos.
    r=random.Random(12); ms=[mat('Estrella',(0,0,0),1,emision=c,fuerza=fu) for c,fu in(((.75,.85,1),26),((1,.9,.75),16),((.85,.92,1),6))]; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); base=bpy.context.object.data; bpy.data.objects.remove(bpy.context.object)
    for k,m in enumerate(ms):
        me=base.copy(); me.materials.append(m)
        for i in range((60,140,1700)[k]): v=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()*900; o=bpy.data.objects.new('E',me); s.collection.objects.link(o); o.location=v; o.scale=(r.uniform(.16,.34)*(1.15-.2*k),)*3
    # Camara sobre el Nilo al anochecer: a la izquierda el dia que termina, a la derecha la noche encendida.
    c=camara(tuple(llano(8,30,R+3.6)),tuple(llano(30,60,R*.93)),30)
    recorrido(c,[(1,tuple(llano(9,25,R+4.1)),tuple(llano(35,46,R*.97))),(n,tuple(llano(10,33,R+3.8)),tuple(llano(36,55,R*.97)))],0)
    # La luz: chispa de llama en orbita baja, con estela que se enfria.
    ch=mat('Chispa',LLAMA,1,emision=(1,.50,.18),fuerza=420); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.0085); o=bpy.context.object; o.data.materials.append(ch); o.visible_diffuse=False
    hora=lambda q:.183+.00536*q     # entra con «dar la vuelta» (20) y toca el borde de la noche con «volviendo» y «a una especie» (81 a 104)
    def orb(t): return llano(mezcla(13,40,max(-1,t)),mezcla(-2,104,t),R+.16)
    for q in range(1,n+1): o.location=orb(hora(q)); o.keyframe_insert('location',frame=q)
    for largo,ra,fu in((.010,.0036,50),(.024,.0022,10),(.045,.0012,3),(.075,.0007,1.2)):
        cv=bpy.data.curves.new('Estela','CURVE'); cv.dimensions='3D'; cv.bevel_depth=ra; cv.bevel_resolution=2; cv.use_fill_caps=True; cv.materials.append(mat('Estela',(0,0,0),1,emision=(1,.36,.09),fuerza=fu)); sp=cv.splines.new('POLY'); sp.points.add(600)
        for i,u in enumerate(sp.points): u.co=(*orb(-.4+1.65*i/600),1)
        cv.bevel_factor_mapping_start=cv.bevel_factor_mapping_end='RESOLUTION'; e=bpy.data.objects.new('Estela',cv); s.collection.objects.link(e); e.visible_diffuse=False
        for q in range(1,n+1):
            u=(hora(q)+.4)/1.65; cv.bevel_factor_end=min(1,u); cv.bevel_factor_start=max(0,u-largo/1.65); cv.keyframe_insert('bevel_factor_end',frame=q); cv.keyframe_insert('bevel_factor_start',frame=q)
    import halo; halo.halo(.35,.4,1.2)
