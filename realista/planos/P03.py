from nucleo import *
from lago import *
from halo import halo
AJUSTES=dict(muestras=36,paso=2)
SONIDOS=[]   # rocio quieto: aqui solo respira el ambiente
def construir(s,n):
    # La red de Indra: cada gota de rocio guarda, invertido, el lago entero y la misma llama pequena.
    cielo_noche(2.4,0,1.0,); cerros(); agua(5000,loc=(0,0,-.9),onda=.010,escala=.7)
    halo(.25,.5,1.2)
    s.cycles.transmission_bounces=10; s.cycles.max_bounces=12; s.cycles.adaptive_threshold=.03; s.cycles.blur_glossy=0; s.cycles.sample_clamp_indirect=0
    R=random.Random(21); NR=26; NV=44
    ang=[2*math.pi*(i+R.uniform(-.26,.26))/NR for i in range(NR)]
    def hondo(p): return .010*math.sin(p.x*17+1)+.008*math.sin(p.z*21)+.05*(p.x*p.x+p.z*p.z)   # la red no es plana: el aire la abomba
    def P(i,k):
        r=.0125+k*.00335+.0011*noise.noise(Vector((k*.7,i%NR*1.9,4)))+.00335*(i%NR)/NR; a=ang[i%NR]; r*=1+.085*noise.noise(Vector((math.cos(a)*1.3,math.sin(a)*1.3,7.7)))+.0009*k*noise.noise(Vector((math.cos(a)*2.4,math.sin(a)*2.4,k*.11))); q=Vector((r*math.cos(a),0,r*math.sin(a)*1.08)); q.y=hondo(q); return q
    hilo=mat('Hilo',(.55,.66,.80),.25,trans=.55,ior=1.4); G=mat('Rocio',(.985,.995,1),0,trans=1,ior=1.333)
    cv=bpy.data.curves.new('Hilos','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.000019; cv.bevel_resolution=1; cv.materials.append(hilo)
    def linea(ps,g=1):
        sp=cv.splines.new('POLY'); sp.points.add(len(ps)-1)
        for a,b in zip(sp.points,ps): a.co=(*b,1); a.radius=g
    gotas=[]
    for i in range(NR):
        A=Vector((.004*math.cos(ang[i]),0,.004*math.sin(ang[i]))); L=[A]+[P(i,k) for k in range(0,NV,2)]; f=P(i,NV-1)*2.1; f.y=hondo(P(i,NV-1))*1.6; L.append(f); linea(L,1.7)
        for a,b in zip(L,L[1:]):
            for _ in range(R.randint(0,3) if (b-a).length<.05 else 26): t=R.random(); gotas.append((a.lerp(b,t),R.uniform(.00012,.00030)))
    for j in range(5): linea([Vector((.004*math.cos(a)*(j/5+.3),0,.004*math.sin(a)*(j/5+.3))) for a in [2*math.pi*u/18 for u in range(19)]],1.2)
    for k in range(NV-1):
        for i in range(NR):
            if R.random()<.012: continue   # algun hilo roto
            a,b=P(i,k),P(i+1,k); 
            if i==NR-1: b=P(0,k+1)
            d=(b-a).length; fl=d*R.uniform(.045,.10); m=14; L=[]
            for u in range(m+1): t=u/m; q=a.lerp(b,t); q.z-=fl*4*t*(1-t); q.y=hondo(q); L.append(q)
            linea(L); x=R.uniform(.0004,.0012)
            while x<d-.0004:
                t=x/d; q=a.lerp(b,t); q.z-=fl*4*t*(1-t); q.y=hondo(q); g=min(.00092,.00033*math.exp(R.gauss(0,.42))*(1+.55*math.sin(math.pi*t))); q.z-=g*.32; gotas.append((q,g)); x+=g*R.uniform(2.15,4.4)
    heroe=P(3,15).lerp(P(4,15),.5); heroe.z-=.0016; heroe.y=hondo(heroe); gotas=[(q,g) for q,g in gotas if (q-heroe).length>.0023+g]; gotas.append((heroe,.00185))
    # cada gota es una cara cuyo tamano da la escala de la esfera
    V=[];C=[]
    for q,g in gotas: 
        b=len(V); h=g/2; V+=[(q.x-h,q.y-h,q.z),(q.x+h,q.y-h,q.z),(q.x+h,q.y+h,q.z),(q.x-h,q.y+h,q.z)]; C.append((b,b+1,b+2,b+3))
    ob=bpy.data.objects.new('Hilos',cv); s.collection.objects.link(ob); red=malla('Gotas',V,C); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=1); e=bpy.context.object; e.data.materials.append(G); e.data.shade_smooth(); e.scale=(1,1,1.07)
    e.parent=red; red.instance_type='FACES'; red.use_instance_faces_scale=True; red.show_instancer_for_render=False; ob.visible_shadow=False
    pad=bpy.data.objects.new('Red',None); s.collection.objects.link(pad); ob.parent=pad; red.parent=pad
    for f in range(1,n+1,2): pad.rotation_euler=(.012*math.sin(f*.045),.004*math.sin(f*.031+1),.014*math.sin(f*.037+2)); pad.keyframe_insert('rotation_euler',frame=f)
    # la llama detras, a un metro: fuera de foco en el cuadro, nitida dentro de cada gota
    M,k,o=vacio('LlamaDensa'); em=k.n('ShaderNodeEmission'); em.inputs[0].default_value=(1,.35,.055,1); lp=k.n('ShaderNodeLightPath'); k.pon(em.inputs[1],k.mr(lp.outputs['Transmission Depth'],0,1,5,150,'LINEAR')); k.pon(o.inputs[0],em.outputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.0062); b=bpy.context.object; b.data.materials.append(M); b.scale=(.8,.8,1.9); b.location=(.06,1.05,-.05+.101); b.visible_shadow=False
    # lo que ve la camara fuera de foco no es un disco: es la llama con su resplandor, que se apaga hacia afuera
    M,k,o=vacio('Resplandor'); tc=k.n('ShaderNodeTexCoord').outputs['Object']; sx=k.n('ShaderNodeSeparateXYZ'); k.pon(sx.inputs[0],tc); sg=k.valor([(1,.034),(26,.033),(105,.0135),(n,.0125)]); X=k.m('DIVIDE',sx.outputs[0],k.m('MULTIPLY',sg,.62)); Z=k.m('DIVIDE',k.m('SUBTRACT',sx.outputs[2],k.m('MULTIPLY',sg,.35)),sg); r2=k.m('ADD',k.m('MULTIPLY',X,X),k.m('MULTIPLY',Z,Z))
    g1=k.m('EXPONENT',k.m('MULTIPLY',r2,-.5)); g2=k.m('EXPONENT',k.m('MULTIPLY',k.m('SQRT',k.m('ADD',r2,.02)),-.62)); te=k.valor([(1+3*q,1+.16*noise.noise(Vector((q*.55,2,2)))) for q in range(n//3+1)])
    e=k.n('ShaderNodeEmission'); k.pon(e.inputs[0],k.mix(g1,(1.,.20,.035),(1.,.50,.13))); k.pon(e.inputs[1],k.m('MULTIPLY',te,k.m('ADD',k.m('MULTIPLY',g1,k.valor([(1,.95),(30,.95),(105,2.1),(n,2.1)])),k.m('MULTIPLY',g2,.10)))); tr=k.n('ShaderNodeBsdfTransparent'); ad=k.n('ShaderNodeAddShader'); k.pon(ad.inputs[0],e.outputs[0]); k.pon(ad.inputs[1],tr.outputs[0]); k.pon(o.inputs[0],ad.outputs[0])
    w=plano(.9,(.06,1.045,.051),M); w.data.transform(Matrix.Rotation(math.pi/2,4,'X')); w.visible_shadow=w.visible_diffuse=w.visible_glossy=w.visible_transmission=False
    H=carta_niebla(1.12,2.6,2.0,.10,2.2,b,.020,.5,x=.06); H.location.z=-.9
    luz('AREA',(-.35,.45,.42),3.4,(0,0,0),.4,(.55,.74,1.0)); luz('AREA',(.5,.3,-.1),.35,(0,0,0),.25,(1,.5,.2))
    a=heroe+Vector((.004,-.052,-.002)); m0=heroe+Vector((-.0042,0,.0006)); c=camara(a,m0,90,foco=tuple(heroe),f=13)
    recorrido(c,[(1,tuple(a),tuple(m0)),(26,tuple(a+Vector((.0002,-.003,0))),tuple(m0)),(n,(.062,-.40,-.022),(.031,.004,-.004))],.0002,foco=False)
    for f in range(1,n+1):
        s.frame_set(f); d=(c.location-(heroe if f<30 else heroe.lerp(Vector((.0,.006,0)),suave((f-30)/70)))).length; c.data.dof.focus_distance=d; c.data.dof.keyframe_insert('focus_distance',frame=f); c.data.dof.aperture_fstop=mezcla(13,5,suave((f-20)/(n-30))); c.data.dof.keyframe_insert('aperture_fstop',frame=f)
