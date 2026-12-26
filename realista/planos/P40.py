from violin import *
from bloquef import _op
# «La madera del violin, la tension de las cuerdas, la vibracion del aire»: un solo viaje lento de la efe al puente y a la cuerda que vibra.
AJUSTES=dict(muestras=24,paso=3)
TOCA_LA,TOCA_RE=150,186     # cuadros en que cada cuerda empieza a vibrar («la vibracion del aire»)
SONIDOS=[(TOCA_LA,'stringpluck',.14),(TOCA_RE,'stringpluck',.08)]
def degradar(o,fuerza=1.0,ex=1.6):
    """Ventana con caida suave hacia los bordes: su reflejo en el barniz se funde en vez de recortarse en blanco."""
    o.data.use_nodes=True; N=o.data.node_tree; e=next(q for q in N.nodes if q.type=='EMISSION'); g=N.nodes.new('ShaderNodeNewGeometry'); x=N.nodes.new('ShaderNodeSeparateXYZ'); N.links.new(g.outputs['Parametric'],x.inputs[0])
    f=lambda s: _op(N,'POWER',_op(N,'MAXIMUM',_op(N,'SINE',_op(N,'MULTIPLY',s,math.pi)),0),ex); N.links.new(_op(N,'MULTIPLY',_op(N,'MULTIPLY',f(x.outputs[0]),f(x.outputs[1])),2.6*fuerza),e.inputs[1]); return o
def hilo(alfa=1,paso=.00019,color=(.62,.60,.56)):
    """Cuerda entorchada; alfa<1 para las copias que forman el huso de la vibracion."""
    M=mat('Cuerda',color,.24,1); N=M.node_tree; b=N.nodes['Principled BSDF']; K=N.links.new; tc=N.nodes.new('ShaderNodeTexCoord').outputs['Object']; sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(tc,sx.inputs[0])
    w=N.nodes.new('ShaderNodeMath'); w.operation='SINE'; m=N.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY_ADD'; m.inputs[1].default_value=6.283/paso; K(sx.outputs[1],m.inputs[0]); m2=N.nodes.new('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=0; K(sx.outputs[0],m2.inputs[0]); K(m2.outputs[0],m.inputs[2]); K(m.outputs[0],w.inputs[0])
    bu=N.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.3; bu.inputs['Distance'].default_value=.00005; K(w.outputs[0],bu.inputs['Height']); K(bu.outputs[0],b.inputs['Normal']); b.inputs['Alpha'].default_value=alfa; return M
def construir(s,n):
    s.cycles.transparent_max_bounces=40; T=Tapa(.4); T.malla(abeto(),arce((.30,.135,.042),(.16,.060,.018)))
    # aros y fondo (por la efe se intuye el interior)
    a=arce((.50,.17,.045),(.24,.06,.015),1); L=[]; L=[(x*MM,y*MM) for x,y in encoger(T.sil,2.8)]
    k=len(L); malla('Aros',[(x,y,-.032) for x,y in L]+[(x,y,-.0006) for x,y in L],[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],a,True); plano(.30,(0,.178,-.032),arce((.40,.24,.11),(.25,.12,.05)),1,.40)
    b=puente(T,arce((.66,.41,.18),(.42,.22,.085))); zp=T.z(15,PUENTE); eb=ebano()
    # diapason de ebano (termina en y=253) y cordal
    def losa(nombre,y0,y1,w0,w1,z0,z1,g,R=42,k=40):
        V=[];C=[];m=20
        for i in range(k+1):
            t=i/k; y=y0+(y1-y0)*t; w=w0+(w1-w0)*t; z=z0+(z1-z0)*t; e=.0 if 0<i<k else .5
            for j in range(m+1): u=j/m*2-1; x=u*(w/2-e); V.append((x*MM,y*MM,(z-(R-math.sqrt(R*R-x*x))-e-(.6 if abs(u)==1 else 0))*MM))
            for j in range(m+1): u=1-j/m*2; x=u*(w/2-e-.4); V.append((x*MM,y*MM,(z-g+(e))*MM))
        q=2*(m+1)
        for i in range(k):
            for j in range(q): C.append((i*q+j,i*q+(j+1)%q,(i+1)*q+(j+1)%q,(i+1)*q+j))
        C+=[tuple(range(q))[::-1],tuple(k*q+j for j in range(q))]; o=malla(nombre,V,C,eb,True); o.data.set_sharp_from_angle(angle=math.radians(40)); return o
    alt=lambda y:zp+ARRIBA-(y-PUENTE)*.066   # altura de las cuerdas sobre el eje
    losa('Diapason',253,430,42.5,32,alt(253)-6.0,alt(430)-2.2,7.5); losa('Cordal',22,141,20,43,zp+7,zp+21.5,6.5)
    radio=(.41,.36,.29,.15); mats=[hilo(1,p) for p in(.00022,.00019,.00017)]+[mat('Mi',(.70,.69,.66),.16,1)]
    for i,x in enumerate(CX):
        z=zp+ztop(x)+radio[i]; cuerda((x*.92,139,zp+21.5-(42-math.sqrt(42*42-x*x))-.6),(x,PUENTE,z),radio[i],mats[i]); fin=(x*.62,440,z-(440-PUENTE)*.066)
        if i not in(1,2): cuerda((x,PUENTE,z),fin,radio[i],mats[i],n=120); continue
        # la cuerda que vibra: 15 copias translucidas repartidas en el tiempo de una oscilacion = huso real de la cuerda
        m=mats[i].copy(); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=1; NC=15; amp0={1:3.8,2:3.0}[i]; t0={1:TOCA_LA,2:TOCA_RE}[i]
        def alfa(o_,f,v): o_.default_value=v; o_.keyframe_insert('default_value',frame=f)
        A=m.node_tree.nodes['Principled BSDF'].inputs['Alpha']; quieta=[]
        for c in range(NC):
            de=math.cos(math.pi*(c+.5)/NC); o=cuerda((x,PUENTE,z),fin,radio[i],m,n=120); me=o.data; me_=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); me_.shade_smooth(); o=bpy.data.objects.new('Vibra',me_); s.collection.objects.link(o); o.shape_key_add(name='Basis'); k2=o.shape_key_add(name='V')
            for v0,v1 in zip(me_.vertices,k2.data): t=(v0.co.y/MM-PUENTE)/328; v1.co=v0.co+Vector((.90,0,.44))*MM*de*math.sin(3*math.pi*t)
            k2.slider_max=10; k2.slider_min=0; quieta.append(k2)
        for f in range(1,n+1):
            u=(f-t0)/24; am=0 if u<0 else amp0*min(1,u/.10)*math.exp(-max(0,u-.10)*.16)*1.0; 
            for k2 in quieta: k2.value=am; k2.keyframe_insert('value',frame=f)
            sep=min(1,am/.55); alfa(A,f,1-(1-.115)*sep**.6)
    # resina en el aire: nace con la vibracion
    for sem,(cx,cy,cz),tm,k,r in((3,(.004,.232,.052),(.060,.080,.036),420,.00011),(8,(.0,.245,.075),(.11,.13,.06),260,.00016)):
        o=polvo(k,(cx,cy,cz),tm,r,(.0030,.0022,.0042),(1,.82,.55),0,sem); mt=o.children[0].data.materials[0]; e=mt.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; mt.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=1
        o.children[0].data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(1,.92,.78,1)
        h=o.children[0]
        for f,v in((1,.2),(TOCA_LA-2,.2),(TOCA_LA+14,1.35),(n,1.0)): h.scale=(r*v,)*3; h.keyframe_insert('scale',frame=f)
    # fondo: taller oscuro verde botella con dos lamparas lejanas en bokeh
    plano(6,(0,2.6,0),mat('Fondo',(.010,.030,.022),.9),1).rotation_euler=(math.radians(90),0,0)
    for x,y,z,r,f in((-.86,1.7,-.36,.030,2.6),(-.38,2.0,-.50,.024,2.0),(-1.25,1.9,-.52,.020,1.6),(.10,2.2,-.44,.018,1.4),(-.62,2.3,-.62,.014,1.8),(-1.75,1.75,-.36,.034,2.6),(-2.15,1.55,-.52,.022,1.6),(-1.30,2.05,-.20,.018,1.5),(-2.3,1.9,-.30,.026,1.8)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=(x,y,z)); o=bpy.context.object; o.data.materials.append(mat('Bombilla',(0,0,0),1,emision=(1,.42,.12),fuerza=f)); o.visible_diffuse=o.visible_glossy=False
    # llave: ventana baja del taller, detras y a la izquierda, ancha y degradada; filo frio al otro lado
    degradar(luz('AREA',(-.46,.62,.36),4.6,(.01,.19,.0),.62,(1,.66,.36),tam_y=.34)); degradar(luz('AREA',(.50,.42,.30),1.1,(0,.20,.02),.40,(.50,.74,.80))); luz('AREA',(.16,-.30,.36),.25,(0,.19,.01),.4,(1,.80,.6))
    luz('SPOT',(-.30,.46,.075),1.3,(0,.224,.047),.012,(1,.80,.55),angulo=math.radians(16),mezcla=.8)     # rasante: enciende las cuerdas y la resina
    c=camara((.135,.085,.075),(.036,.196,.006),60,foco=(.036,.194,.0145),f=9)
    # un solo viaje: la efe (la madera), el puente (la tension), y las cuerdas de costado (la vibracion)
    K_=[(1,(.128,.098,.062),(.0360,.194,.010),58),(92,(.120,.090,.078),(.026,.196,.018),58),(140,(.112,.130,.094),(.004,.203,.040),58),(196,(.102,.214,.108),(-.001,.2235,.0455),60),(n,(.088,.226,.100),(-.002,.2255,.0465),62)]
    fs=[k[0] for k in K_]; X=np.array([list(k[1])+list(k[2])+[k[3]] for k in K_],float); xs=np.arange(-60,n+61); ex=lambda q,i=None: (lambda i: X[i]+(X[i+1]-X[i])*(q-fs[i])/(fs[i+1]-fs[i]))(max(0,min(len(fs)-2,int(np.searchsorted(fs,q))-1))); Y=np.array([ex(min(n+6,max(-6,q))) for q in xs]); w=np.exp(-.5*(np.arange(-50,51)/15)**2); w/=w.sum(); an=None
    for f in range(1,n+1):
        z=(Y[f+60-50:f+60+51]*w[:,None]).sum(0); l,m=Vector(z[:3]),Vector(z[3:6]); q=(m-l).to_track_quat('-Z','Y')
        if an is not None: q.make_compatible(an)
        an=q.copy(); c.location=l; c.rotation_quaternion=q; c.data.lens=z[6]; c.data.dof.focus_distance=(m-l).length; c.data.dof.aperture_fstop=mezcla(8,11,suave((f-120)/80))
        for r_ in('location','rotation_quaternion'): c.keyframe_insert(r_,frame=f)
        c.data.keyframe_insert('lens',frame=f); c.data.dof.keyframe_insert('focus_distance',frame=f); c.data.dof.keyframe_insert('aperture_fstop',frame=f)
