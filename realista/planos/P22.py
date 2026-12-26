"""ADN. Una doble helice de materia blanda, no de tubos: superficie molecular fundida, translucida, con la luz naciendo en las bases."""
from bloque_c import *
from nucleo import *
AJUSTES=dict(muestras=16)
A=.001   # 1 angstrom = 1 mm
def helice(nbp,sem=0,fino=.00045):
    rnd=random.Random(sem); g=np.random.default_rng(sem); h=3.32; paso=math.radians(34.3); men=math.radians(148); L=nbp*h
    def eje(t): z=(t-.5)*L; return Vector((3.2*math.sin(t*5.1+sem)+1.4*math.sin(t*12+1),2.6*math.cos(t*4.3+sem*2),z))
    def pos(i,r,a,dz=0): t=i/nbp; w=i*paso+a; return (eje(t)+Vector((r*math.cos(w),r*math.sin(w),dz)))*A
    esf=[]   # columna: un cordon continuo que engorda en cada fosfato, con el azucar que lo une a su base
    for lado,a0,sg in((0,0,1),(1,men,-1)):
        for q in range(nbp*7):
            i=q/7; u=.5+.5*math.cos(2*math.pi*i); v=noise.noise(Vector((i*.9,lado*7,sem))); esf.append((pos(i,9.2+.7*u+.5*v,a0,.4*sg*math.sin(2*math.pi*i)),(1.55+.62*u+.25*noise.noise(Vector((i*2.3,lado*5,sem))))*A))
        for i in range(nbp):
            for k in range(3): esf.append((pos(i,8.4-k*.95,a0+.05*sg*k),(1.45-.16*k+rnd.uniform(-.08,.08))*A))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); b=bpy.context.object; bv=np.array([v.co[:] for v in b.data.vertices]); bf=np.array([p.vertices[:] for p in b.data.polygons]); bpy.data.objects.remove(b)
    V=np.concatenate([bv*r+np.array(c) for c,r in esf]); F=np.concatenate([bf+k*len(bv) for k in range(len(esf))]); co=malla('Columna',V.tolist(),F.tolist())
    
    # bases: dos laminas enfrentadas por peldano, giradas como helices de avion, unidas al azucar
    V=[];F=[]; az=[]
    for i in range(nbp):
        pur=rnd.random()<.5; gir=rnd.uniform(-.13,.13)
        for lado,a0 in((0,0),(1,men)):
            lar=(7.3 if (pur^bool(lado)) else 5.9); P0=pos(i,6.6,a0+(.2 if lado==0 else -.2)); t=i/nbp; ce=eje(t)*A; mid=(pos(i,6.6,.2)+pos(i,6.6,men-.2))/2; d=(mid-P0).normalized(); z=Vector((0,0,1)); w=z.cross(d).normalized(); z=(z+w*(gir if lado else -gir)).normalized(); w=z.cross(d).normalized(); b=len(V); nu,nv=9,14; c=.5+.5*rnd.random()
            for iu in range(nu+1):
                u=iu/nu; an=(1.35+1.75*math.sin(math.pi*min(1,.12+u*.86))**.6)*(1+.10*math.sin(u*9+i)); an=an if 0<iu<nu else an*.80
                for iv in range(nv): q=2*math.pi*iv/nv; V.append(tuple(P0+d*(u*lar*A)+w*(math.copysign(abs(math.cos(q))**.7,math.cos(q))*an*A)+z*(math.sin(q)*.66*A))); az.append(c)
            for iu in range(nu):
                for iv in range(nv): F.append((b+iu*nv+iv,b+iu*nv+(iv+1)%nv,b+(iu+1)*nv+(iv+1)%nv,b+(iu+1)*nv+iv))
            F+=[tuple(b+nv-1-k for k in range(nv)),tuple(b+nu*nv+k for k in range(nv))]
    ba=malla('Bases',V,F,None,True); m=ba.modifiers.new('S','SUBSURF'); m.levels=m.render_levels=1
    # todo se funde en una sola piel: nada queda atravesado ni suelto
    dg=bpy.context.evaluated_depsgraph_get(); mb=bpy.data.meshes.new_from_object(ba.evaluated_get(dg)); nv=len(co.data.vertices); v0=np.empty(nv*3); co.data.vertices.foreach_get('co',v0); v1=np.empty(len(mb.vertices)*3); mb.vertices.foreach_get('co',v1)
    C0=[tuple(p.vertices) for p in co.data.polygons]; C1=[tuple(nv+k for k in p.vertices) for p in mb.polygons]; un=malla('ADN',np.concatenate([v0,v1]).reshape(-1,3).tolist(),C0+C1)
    for o in(co,ba): bpy.data.objects.remove(o)
    m=un.modifiers.new('Funde','REMESH'); m.mode='VOXEL'; m.voxel_size=fino; m.use_smooth_shade=True; m=un.modifiers.new('Alisa','SMOOTH'); m.factor=.5; m.iterations=7
    return un
def construir(s,n):
    s.cycles.transmission_bounces=5; s.cycles.max_bounces=6; s.cycles.diffuse_bounces=1; s.cycles.glossy_bounces=2; s.cycles.adaptive_threshold=.05; s.cycles.sample_clamp_indirect=3
    # piel unica: transparente y fria por fuera, brasa hacia el eje (la luz nace en la informacion)
    def piel(k):
        M,a=material('Piel'); p=a.obj('Object'); x,y,z=a.xyz(p); t=z/(A*3.32*N[k])+.5; sm=SEM[k]
        ex=(a.m('SINE',t*5.1+sm)*3.2+a.m('SINE',t*12+1)*1.4)*A; ey=a.m('COSINE',t*4.3+sm*2)*2.6*A; rad=a.vm('LENGTH',a.vec(x-ex,y-ey,0),sal=1)/A
        r1=a.ruido(p,460,5,.6); r2=a.ruido(p,120,4,.6); fr=E(a,a.nodo('ShaderNodeLayerWeight',{0:.35}).outputs['Facing']); nuc=a.rango(rad,.5,8.6,1,0); cor=a.rango(rad+(r2-.5)*3,3.2,9.0,1,0)
        a.pon(Base_Color=a.mix(cor,(1,.90,.82),(1,.46,.15)),Roughness=a.rango(r1,.3,.7,.07,.27),IOR=1.24,Transmission_Weight=a.mix(cor,(.90,)*3,(.55,)*3),Subsurface_Weight=1.0,Subsurface_Radius=(1.0,.40,.16),Subsurface_Scale=.003,Coat_Weight=.4,Coat_Roughness=.06,Normal=a.bump(r1+r2*1.5,.00030,.55),
            Emission_Color=a.mix(nuc,(1,.17,.03),(1,.36,.085)),Emission_Strength=(a.m('POWER',nuc,1.6)*(r2*1.5+.15)*1.05+a.m('POWER',1-fr,2)*.018)*(1 if k==0 else .22)); return M
    N=(76,44); SEM=(1,5); c1=helice(76,1); c2=helice(44,5,.0008); poner(c1,piel(0)); poner(c2,piel(1))
    def grupo(o,loc,rot,v,f0):
        e=bpy.data.objects.new('Eje',None); s.collection.objects.link(e); e.location=loc; e.rotation_euler=rot; g=bpy.data.objects.new('Giro',None); s.collection.objects.link(g); g.parent=e
        for x in o: x.parent=g
        for f in range(1,n+1): g.rotation_euler=(0,0,f0+v*f); g.location=(0,0,-.00005*f); g.keyframe_insert('rotation_euler',frame=f); g.keyframe_insert('location',frame=f)
    grupo((c1,),(.004,0,0),(math.radians(4),math.radians(70),math.radians(34)),.0062,.4); grupo((c2,),(.03,.26,-.045),(math.radians(10),math.radians(62),math.radians(-38)),-.005,2)
    # medio liquido: fondo profundo con una claridad tenue detras, para que el borde encienda
    G,a=material('Fondo'); p=a.obj('Object'); x,y,_=a.xyz(p); d=a.vm('LENGTH',a.vec((x-.03)*.62,y+.01,0),sal=1); nu=a.ruido(p,7,4,.6); em=a.nodo('ShaderNodeEmission',{0:a.rampa(d+(nu-.5)*.12,((0,(.012,.022,.034)),(.16,(.0045,.010,.018)),(.34,(.0008,.0016,.0035)))),1:1.0}); a.sale(em)
    o=plano(1.6,(0,.5,0),G); o.rotation_euler=(math.radians(90),0,0); o.visible_diffuse=False
    luz('AREA',(-.06,.13,.12),1.5,(0,0,0),.05,(.55,.74,1.0)); luz('AREA',(.12,.10,-.07),.5,(0,0,0),.05,(.40,.62,1.0)); luz('AREA',(-.10,-.12,.12),.04,(0,0,0),.10,(1,.78,.55)); cielo('photo_studio_loft_hall',.05,color=(.6,.75,1),visible=False)
    polvo(700,(0,.05,0),(.34,.30,.16),.00016,(.0016,.0008,.0022),(1,.72,.45),.5,5); polvo(60,(0,-.075,0),(.14,.05,.08),.00042,(.0012,.0006,.0016),(1,.62,.32),.5,8)
    c=camara((0,-.19,.012),(0,0,0),85,foco=(0,-.009,0),f=5.0); recorrido(c,[(1,(.014,-.205,.020),(.006,0,.001)),(n,(-.006,-.168,.008),(-.002,0,0))],.0006)
