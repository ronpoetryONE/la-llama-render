"""El lago de «La llama» (rima central: P02 de noche, P16 apagado, P17 al clarear).
Todo es barato y sin ruido: cielo por codigo, cerros con perspectiva aerea, abetos en silueta y niebla en cartas que la llama ilumina."""
from nucleo import *
from halo import halo
HZ=(.022,.046,.092); CEN=(.0028,.0072,.021); BRUMA=(.021,.044,.086); ORO=(1.0,.50,.17)
class _N:
    """Atajo para escribir nodos."""
    def __init__(s,arbol): s.N=arbol
    def n(s,t,**k):
        x=s.N.nodes.new(t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def pon(s,ent,v):
        if v is None: return
        if hasattr(v,'is_output'): s.N.links.new(v,ent)
        else: ent.default_value=v
    def m(s,op,a,b=None,c=None,sat=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=sat)
        for e,v in zip(x.inputs,(a,b,c)): s.pon(e,v)
        return x.outputs[0]
    def mr(s,v,a,b,c=0,d=1,tipo='SMOOTHSTEP'):
        x=s.n('ShaderNodeMapRange',interpolation_type=tipo)
        for e,w in zip(x.inputs,(v,a,b,c,d)): s.pon(e,w)
        return x.outputs[0]
    def mix(s,f,a,b,modo='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=modo); s.pon(x.inputs[0],f)
        for e,v in((x.inputs[6],a),(x.inputs[7],b)): s.pon(e,(*v,1) if isinstance(v,tuple) and len(v)==3 else v)
        return x.outputs[2]
    def ruido(s,vec,esc,det=3,w=None,rug=.5):
        x=s.n('ShaderNodeTexNoise'); 
        if w is not None: x.noise_dimensions='4D'; s.pon(x.inputs['W'],w)
        s.pon(x.inputs['Vector'],vec); x.inputs['Scale'].default_value=esc; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=rug; return x.outputs[0]
    def mapa(s,vec,esc=(1,1,1),loc=(0,0,0)):
        x=s.n('ShaderNodeMapping'); s.pon(x.inputs[0],vec); x.inputs['Scale'].default_value=esc; x.inputs['Location'].default_value=loc; return x
    def valor(s,claves):
        x=s.n('ShaderNodeValue'); o=x.outputs[0]
        if isinstance(claves,(int,float)): o.default_value=claves; return o
        for f in range(1,bpy.context.scene.frame_end+1):
            k=0
            while k<len(claves)-2 and f>claves[k+1][0]: k+=1
            a,b=claves[k],claves[min(k+1,len(claves)-1)]; o.default_value=mezcla(a[1],b[1],suave((f-a[0])/max(1,b[0]-a[0]))); o.keyframe_insert('default_value',frame=f)
        return o
    def tiempo(s,vel):
        """Tiempo lineal en segundos * vel."""
        x=s.n('ShaderNodeValue'); o=x.outputs[0]; F=bpy.context.scene.frame_end
        for f in range(1,F+1): o.default_value=f/24*vel; o.keyframe_insert('default_value',frame=f)
        return o
def vacio(nombre): 
    M=bpy.data.materials.new(nombre); M.use_nodes=True; M.cycles.emission_sampling='NONE'; M.node_tree.nodes.remove(M.node_tree.nodes['Principled BSDF']); return M,_N(M.node_tree),M.node_tree.nodes['Material Output']

def cielo_noche(fuerza=1.0,alba=0.0,estrellas=1.0,az=0.02):
    """Cielo por codigo. alba: 0..1 (numero o claves) enciende una linea de oro en el horizonte, en el acimut az (rad desde +Y)."""
    w=bpy.context.scene.world; k=_N(w.node_tree); bg=w.node_tree.nodes['Background']
    tc=k.n('ShaderNodeTexCoord').outputs['Generated']; sx=k.n('ShaderNodeSeparateXYZ'); k.pon(sx.inputs[0],tc); z=k.m('ABSOLUTE',sx.outputs[2]); x=sx.outputs[0]
    c=k.mix(k.mr(z,0,.42),HZ,CEN); c=k.mix(k.m('MULTIPLY',k.m('EXPONENT',k.m('MULTIPLY',z,-16.)),.55),c,(.048,.085,.140))
    v=k.mapa(tc,(1.5,1.5,13)).outputs[0]; nb=k.mr(k.ruido(v,1.7,6,rug=.58),.44,.74); nb=k.m('MULTIPLY',nb,k.mr(z,.02,.16)); c=k.mix(k.m('MULTIPLY',nb,.55),c,(.020,.040,.078))
    a=k.valor(alba) if not isinstance(alba,(int,float)) or alba else None
    if a is not None:
        dx=k.m('SUBTRACT',x,az); g=k.m('EXPONENT',k.m('MULTIPLY',k.m('MULTIPLY',dx,dx),-5.)); nb2=k.mr(nb,0,1,1,.45)
        for col,alt,f in(((.42,.20,.17),-9.,.30),((1.,.42,.11),-26.,1.35),((1.,.60,.22),-75.,2.6)):
            e=k.m('MULTIPLY',k.m('MULTIPLY',k.m('MULTIPLY',k.m('EXPONENT',k.m('MULTIPLY',z,alt)),g),k.m('MULTIPLY',a,f)),nb2); q=k.n('ShaderNodeVectorMath',operation='SCALE'); q.inputs[0].default_value=col; k.pon(q.inputs['Scale'],e); c=k.mix(1.,c,q.outputs[0],'ADD')
    if estrellas:
        vo=k.n('ShaderNodeTexVoronoi'); k.pon(vo.inputs['Vector'],tc); vo.inputs['Scale'].default_value=62; se=k.n('ShaderNodeSeparateColor'); k.pon(se.inputs[0],vo.outputs['Color'])
        e=k.m('MULTIPLY',k.mr(vo.outputs['Distance'],.022,.058,1,0),k.m('POWER',se.outputs[0],7.)); e=k.m('MULTIPLY',k.m('MULTIPLY',e,k.mr(z,.10,.30)),k.m('SUBTRACT',1.,nb)); e=k.m('MULTIPLY',e,1.6*estrellas); c=k.mix(1.,c,k.mix(e,(0,0,0),(.8,.9,1.)),'ADD')
    k.pon(bg.inputs[0],c); bg.inputs[1].default_value=fuerza; return a

def _capa(nombre,verts,caras,osc,base,h,a=None,calido=.0):
    M,k,out=vacio(nombre); p=k.n('ShaderNodeNewGeometry').outputs['Position']; sx=k.n('ShaderNodeSeparateXYZ'); k.pon(sx.inputs[0],p)
    n=k.ruido(k.mapa(p,(.02,.02,.05)).outputs[0],1,4); alt=k.m('ADD',sx.outputs[2],k.m('MULTIPLY',k.m('SUBTRACT',n,.5),h*.9)); c=k.mix(k.mr(alt,0,h),base,osc)
    if a is not None and calido: 
        g=k.m('MULTIPLY',k.mr(alt,0,h*1.3,1,.25),k.m('MULTIPLY',k.valor(a),calido)); c=k.mix(1.,c,k.mix(g,(0,0,0),(.9,.42,.16)),'ADD')
    e=k.n('ShaderNodeEmission'); k.pon(e.inputs[0],c); k.pon(out.inputs[0],e.outputs[0]); o=malla(nombre,verts,caras,M); o.visible_shadow=False; o.visible_diffuse=False; return o
def cerros(alba=None):
    """Tres cordilleras con aire entre ellas y una orilla de abetos."""
    def cresta(y,x0,x1,h,sem,esc,m=700,forma=None):
        V=[];C=[]
        for i in range(m+1):
            t=i/m; x=x0+(x1-x0)*t; b=0; amp=1; fr=1/esc
            for o in range(8): b+=amp*(1-abs(noise.noise(Vector((x*fr+sem*3.7,sem*9.1,o*3.3))))*2); amp*=.46; fr*=2.13
            z=h*max(0,(b*.55)+.05)*(forma(x) if forma else 1); V+=[(x,y,-2),(x,y,z)]
        for i in range(m): C.append((2*i,2*i+2,2*i+3,2*i+1))
        return V,C
    g=lambda c,s:(lambda x:.30+.95*math.exp(-((x-c)/s)**2))
    g2=lambda c,s:(lambda x:.22+1.05*math.exp(-((x-c)/s)**2)+.55*math.exp(-((x+430)/170)**2))
    _capa('Lejos',*cresta(1500,-1300,1300,250,2.3,420,forma=g2(230,300)),(.0085,.0200,.045),(.024,.051,.102),130,alba,.05)
    _capa('Medio',*cresta(800,-760,760,88,5.1,260,forma=g(-330,240)),(.0060,.0145,.033),(.021,.045,.090),60,alba,.035)
    # orilla de abetos: siluetas dentadas
    R=random.Random(11); V=[];C=[]
    def abeto(x,y,z,h):
        b=len(V); an=h*R.uniform(.15,.21); m=R.randint(9,14); iz=[];de=[]
        for i in range(m):
            t=i/m; r=an*(1-t)**.85*R.uniform(.8,1.15)+.03; z0=z+h*(.10+.90*t); iz+=[(x-r,y,z0-h*.022),(x-r*.36,y,z0+h*.030)]; de+=[(x+r*R.uniform(.85,1.1),y,z0-h*.022),(x+r*.36,y,z0+h*.030)]
        V.extend(iz); V.extend(de); V.append((x,y,z+h*1.03)); V.append((x,y,z-1)); q=len(iz)
        for i in range(q-1): C.append((b+i,b+q+i,b+q+i+1,b+i+1))
        C.append((b+q-1,b+2*q-1,b+2*q)); C.append((b,b+2*q+1,b+q))
    for lado in(-1,1):
        for i in range(210):
            t=R.random()**1.25; x=lado*(150*(1-t)+ (12 if lado<0 else 46)*t)*1.0+R.uniform(-4,4); y=205+R.uniform(-14,14)+t*42; abeto(x,y,-.3+R.uniform(0,2.2)*(1-t),R.uniform(7,15)*(1.08-.62*t))
    _capa('Abetos',V,C,(.0032,.0080,.019),(.0165,.036,.073),13,alba,.02)
    V,C=cresta(235,-190,190,4.6,8.7,40,300,lambda x:min(1,abs(x+18)/70)); _capa('Orilla',V,C,(.0034,.0085,.020),(.0155,.034,.069),7,alba,.03)

def carta_niebla(y,ancho,alto,alfa,sem,llama_obj=None,calor=0,radio=1.2,color=BRUMA,vel=.12,x=0,rizo=1.0,k0=(.40,.68),brillo=None,pie=0):
    """Sabana vertical de niebla que deriva. Si pasa por la lampara, la llama la tine (dispersion ~1/distancia)."""
    M,k,out=vacio('Bruma'); g=k.n('ShaderNodeNewGeometry').outputs['Position']; sx=k.n('ShaderNodeSeparateXYZ'); k.pon(sx.inputs[0],g); s=max(1.,y/12.)
    t=k.tiempo(vel); co=k.n('ShaderNodeCombineXYZ'); k.pon(co.inputs[0],k.m('ADD',sx.outputs[0],t)); co.inputs[1].default_value=sem*13.7; k.pon(co.inputs[2],sx.outputs[2])
    n=k.ruido(k.mapa(co.outputs[0],(.42/s*rizo,1,1.25/s*rizo)).outputs[0],1,5,w=k.tiempo(.045),rug=.56); d=k.mr(n,*k0)
    z=k.m('DIVIDE',sx.outputs[2],alto); d=k.m('MULTIPLY',d,k.m('POWER',k.m('SUBTRACT',1.,z,sat=True),1.7)); d=k.m('MULTIPLY',d,k.mr(sx.outputs[2],-.02,pie or alto*.10,0 if pie else .35,1))
    tr=k.n('ShaderNodeBsdfTransparent'); e=k.n('ShaderNodeEmission'); k.pon(e.inputs[0],(*color,1)); ms=k.n('ShaderNodeMixShader'); k.pon(ms.inputs[0],k.m('MULTIPLY',d,alfa)); k.pon(ms.inputs[1],tr.outputs[0]); k.pon(ms.inputs[2],e.outputs[0]); sal=ms.outputs[0]
    if calor:
        tc=k.n('ShaderNodeTexCoord',object=llama_obj); l=k.n('ShaderNodeVectorMath',operation='LENGTH'); k.pon(l.inputs[0],tc.outputs['Object']); r=l.outputs['Value']
        f=k.m('MULTIPLY',k.m('DIVIDE',calor,k.m('ADD',r,.07)),k.m('EXPONENT',k.m('MULTIPLY',r,-1/radio))); f=k.m('MULTIPLY',f,k.m('ADD',.35,k.m('MULTIPLY',d,1.5)))
        if brillo is not None: f=k.m('MULTIPLY',f,k.valor(brillo))
        w=k.n('ShaderNodeEmission'); w.inputs[0].default_value=(1.,.37,.055,1); k.pon(w.inputs[1],f); ad=k.n('ShaderNodeAddShader'); k.pon(ad.inputs[0],sal); k.pon(ad.inputs[1],w.outputs[0]); sal=ad.outputs[0]
    k.pon(out.inputs[0],sal); o=malla('Bruma',[(x-ancho/2,y,0),(x+ancho/2,y,0),(x+ancho/2,y,alto),(x-ancho/2,y,alto)],[(0,1,2,3)],M); o.visible_shadow=False; o.visible_diffuse=False; return o
def juncos(centro,n=26,radio=.3,alto=(.5,1.1),sem=1,m=None):
    """Mata de juncos finos para el primer termino, con espigas."""
    R=random.Random(sem); m=m or mat('Junco',(.018,.020,.014),.8); pad=bpy.data.objects.new('Juncos',None); bpy.context.scene.collection.objects.link(pad)
    for i in range(n):
        cv=bpy.data.curves.new('J','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.0032; cv.bevel_resolution=1; cv.materials.append(m); sp=cv.splines.new('POLY'); sp.points.add(11); h=R.uniform(*alto); a=R.uniform(0,6.28); r=radio*R.random()**.6; cu=R.uniform(.05,.34)*h; b=a+R.uniform(-1,1)
        for j,p in enumerate(sp.points):
            t=j/11; p.co=(r*math.cos(a)+cu*t**2.3*math.cos(b),r*math.sin(a)+cu*t**2.3*math.sin(b),-.05+h*t-cu*.35*t**4,1); p.radius=(1-t)**.6+.08
            if i%4==0 and .76<t<.93: p.radius=2.6
        o=bpy.data.objects.new('J',cv); bpy.context.scene.collection.objects.link(o); o.parent=pad
    pad.location=centro; F=bpy.context.scene.frame_end
    for f in range(1,F+1,3): pad.rotation_euler=(.014*math.sin(f*.03+sem),.02*math.sin(f*.024+sem*2),0); pad.keyframe_insert('rotation_euler',frame=f)
    return pad
def l_en(l,f):
    c=l.data.animation_data.action.layers[0].strips[0].channelbags[0].fcurves[0]; return c.evaluate(f)
def escena(s,n,energia=60,encendida=None,viento=None,alba=0.0,estrellas=1.0,onda=.010,rumbo=-.62,pos=(0,9,0),mece=1.0,calor=1.0,niebla_f=1.0,ondas_bote=True,semilla=0,fuerza=1.0,vel=.3):
    """Arma el lago entero. Devuelve (bote, farol, llama, luz)."""
    cielo_noche(fuerza,alba,estrellas); s.cycles.adaptive_threshold=.05; s.cycles.adaptive_min_samples=12; al=alba if not isinstance(alba,(int,float)) or alba else None
    P,F,fl,l=bote(pos,rumbo=rumbo,energia=energia,encendida=encendida,viento=viento,mece=mece,semilla=semilla); cerros(al)
    agua(5000,onda=onda,escala=.7,vel=vel,estela=P if ondas_bote else None)
    # relleno motivado: la misma llama, abierta hacia la borda visible y el interior (el farol real la tapa con su armazon)
    if calor:
        lado=-1 if math.cos(rumbo)>0 else 1
        for q,e,r in(((1.95,lado*.95,.62),1.0,.30),((1.02,0,.74),.30,.10)):
            a=luz('POINT',(0,0,0),1,tam=r,color=(1,.40,.11)); a.parent=P; a.location=q; a.visible_glossy=False; a.visible_camera=False
            for f in range(1,n+1): a.data.energy=l_en(l,f)*e*calor; a.data.keyframe_insert('energy',frame=f)
    # reflejo de la llama: un punto solo visible en el agua, para que la columna de luz se rompa en las ondas
    if calor:
        M,k,out=vacio('Reflejo'); e=k.n('ShaderNodeEmission'); e.inputs[0].default_value=(1,.36,.08,1); k.pon(e.inputs[1],k.m('MULTIPLY',26.*calor,k.valor(encendida or 1.0))); k.pon(out.inputs[0],e.outputs[0]); bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.030); r=bpy.context.object; r.data.materials.append(M); r.parent=fl; r.location=(0,0,.014); r.scale=(.6,.6,1.3)
        for a in('camera','diffuse','transmission','volume_scatter','shadow'): setattr(r,'visible_'+a,False)
        M,k,out=vacio('Nucleo'); e=k.n('ShaderNodeEmission'); e.inputs[0].default_value=(1,.40,.085,1); k.pon(e.inputs[1],k.m('MULTIPLY',36.*calor,k.valor(encendida or 1.0))); k.pon(out.inputs[0],e.outputs[0]); bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.0062); r=bpy.context.object; r.data.materials.append(M); r.parent=fl; r.location=(0,0,.0135); r.scale=(.75,.75,1.9)
        for a in('diffuse','glossy','volume_scatter','shadow'): setattr(r,'visible_'+a,False)
        halo(.45,.5,.9)
    s.cycles.transparent_max_bounces=32; s.cycles.max_bounces=8
    x=P.matrix_world.translation.x
    R=random.Random(5)
    for y,h,a in((150,17,.62),(105,11,.50),(70,7.5,.42),(46,5.2,.38),(31,3.4,.36),(21.5,2.4,.34),(16,1.7,.32),(12.6,1.25,.30)): carta_niebla(y,y*2.6+20,h,a*niebla_f,y*.37,vel=.10+R.random()*.10)
    lx=pos[0]+1.715*math.cos(rumbo); ly=pos[1]+1.715*math.sin(rumbo)
    carta_niebla(ly+.10,9,1.75,.16*niebla_f,3.3,fl,.150*calor,.42,vel=.09,x=lx,rizo=1.5,brillo=encendida); carta_niebla(ly+.8,9,1.5,.16*niebla_f,7.9,fl,.075*calor,.6,vel=.12,x=lx,rizo=1.3,brillo=encendida); carta_niebla(ly-.6,9,.75,.13*niebla_f,1.9,fl,.025*calor,.8,vel=.14,x=lx,rizo=1.8,brillo=encendida)
    return P,F,fl,l
