from nucleo import *
from efectos_a import *
from efectos_a import _N, _esf
AJUSTES=dict(muestras=22,paso=2)
SALTO=20   # cuadro en que ceden las hebras de la cuerda («no depender de nada»)
SONIDOS=[(SALTO,'scratch',.11),(SALTO+5,'card',.06)]   # dos hebras saltan
SALTAN={4:SALTO,9:SALTO,1:SALTO+5}   # hebra: cuadro
def cuerda(z0,z1,zr,x=0,y=0,radio=.0125,sem=1):
    """Cuerda de canamo de tres cordones hechos de hebras. En zr dos cordones estan rotos y abiertos; uno solo aguanta."""
    P=bpy.data.objects.new('Cuerda',None); bpy.context.scene.collection.objects.link(P); R=random.Random(sem)
    M=mat('Canamo',(.36,.25,.13),.85); k=_N(M.node_tree); b=M.node_tree.nodes['Principled BSDF']; oi=k.n('ShaderNodeObjectInfo'); k.pon(b.inputs['Base Color'],k.mix(k.ruido(k.n('ShaderNodeTexCoord').outputs['Object'],240,3),(.22,.145,.07),(.52,.38,.21)))
    def cv(ps,g,ra=None,otra=None,f0=0):
        c=bpy.data.curves.new('H','CURVE'); c.dimensions='3D'; c.bevel_depth=g; c.bevel_resolution=2; c.materials.append(M); sp=c.splines.new('POLY'); sp.points.add(len(ps)-1)
        for i,(a,q) in enumerate(zip(sp.points,ps)): a.co=(*q,1); a.radius=ra(i/(len(ps)-1)) if ra else 1
        o=bpy.data.objects.new('H',c); bpy.context.scene.collection.objects.link(o); o.parent=P
        if otra:   # hebra que salta: de tensa a rizada en dos cuadros, con un temblor que se amortigua
            o.shape_key_add(name='Tensa'); K=o.shape_key_add(name='Salta')
            for a,q in zip(K.data,otra): a.co=q
            K.slider_max=2
            for f in range(1,bpy.context.scene.frame_end+1): u=f-f0; K.value=0 if u<0 else min(1,(u+1)/2) if u<1 else 1+.30*math.exp(-u/7)*math.sin(u*1.05); K.keyframe_insert('value',frame=f)
    def eje(z,co,rr): a=z*2*math.pi/.075+co*2*math.pi/3; return Vector((rr*math.cos(a),rr*math.sin(a),z)),a
    def hebra(z,co,h,adel=1):
        c,a=eje(z,co,radio*.54*adel); q=-z*2*math.pi/.030+h*2*math.pi/11; w=radio*.42; r=w*(1 if h<8 else .4); return c+Vector((r*math.cos(q),r*math.sin(q),0))
    dz=.0022
    for co in range(3):
        for h in range(11):
            if co==0 or z1-z0<.05:
                # el cordon que aguanta: se adelgaza y varias hebras ya saltaron
                rota=h in(1,4,6,9,3); tramos=[(z0,z1)] if not rota else [(z0,zr-R.uniform(-.01,.035)),(zr+R.uniform(-.01,.035),z1)]
            else: tramos=[(z0,zr-R.uniform(.018,.050)),(zr+R.uniform(.018,.050),z1)]
            for (a,b_) in tramos:
                m=max(2,int((b_-a)/dz)); ps=[]
                for i in range(m+1):
                    z=a+(b_-a)*i/m; cer=math.exp(-((z-zr)/.05)**2); p=hebra(z,co,h,1-.75*cer if co==0 else 1+.5*cer); ps.append(p)
                corte=[]
                if b_<z1: corte=(ps,1)
                if a>z0: corte=(ps[::-1],-1)
                if corte:   # punta suelta: se abre y se riza
                    ps,sg=corte; salta=co==0 and h in SALTAN; z_=b_ if sg>0 else a; mitad=abs((zr+sg*.004)-z_)+.002; tensa=[hebra(z_+sg*mitad*i/25,co,h,1-.75*math.exp(-((z_+sg*mitad*i/25-zr)/.05)**2)) for i in range(1,26)]; m0=len(ps); d=Vector((R.gauss(0,1),R.gauss(0,1),0)).normalized(); L=R.uniform(.030,.085); ang=R.uniform(.35,1.5); cu=R.uniform(-9,9); q=ps[-1]; ej=Vector((-d.y,d.x,0))
                    for i in range(1,26):
                        t=i/25; an=ang*min(1,t*2.2)+cu*t*t*.35; v=Vector((0,0,sg))*math.cos(an)+d*math.sin(an)+ej*.35*math.sin(cu*t); v.z-=.55*t*t; q=q+v.normalized()*L/25; ps.append(q)
                    if salta: cv(ps[:m0]+tensa,.00125,None,ps,SALTAN[h]); continue
                    cv(ps,.00125,lambda t:1 if t<.9 else 1-.6*(t-.9)/.1)
                    for _ in range(3):   # fibras finas de la punta
                        q=ps[-R.randint(4,24)]; e=Vector((R.gauss(0,1),R.gauss(0,1),sg*.6)).normalized(); f=[]
                        for i in range(12): f.append(q+e*(i/11*R.uniform(.012,.035))+Vector((0,0,-.010*(i/11)**2))+noise.noise_vector(q*40+Vector((i*.25,0,0)))*.004*i/11)
                        cv(f,.00022)
                else: cv(ps,.00125)
    for _ in range(420):   # pelusa
        z=R.uniform(z0,z1); p,a=eje(z,R.randint(0,2),radio*.9); e=(Vector((p.x,p.y,0)).normalized()+Vector((R.gauss(0,.6),R.gauss(0,.6),R.gauss(0,.8)))).normalized(); L=R.uniform(.004,.013); cv([p+e*L*i/5+noise.noise_vector(p*60+Vector((i*.4,0,0)))*.002*i/5 for i in range(6)],.00010)
    P.location=(x,y,0); return P
def construir(s,n):
    # Un solo travelling: lo que depende (piedra que pende de una cuerda rota), lo que cambia (hielo), lo que se divide (granada). Columnas oscuras cierran y abren cada idea.
    s.cycles.transmission_bounces=9; s.cycles.max_bounces=10; s.cycles.adaptive_threshold=.05; halo(.22,.5,1.2); cielo(None,.02,color=(.35,.55,1.0))
    D=1.08; FR=(.62,.78,1.0)
    suelo=pbr('stone_tiles_02','2k',.55,1,tinte=(.30,.34,.42),rug=.45); plano(16,(D,2,0),suelo)
    pared=pbr('large_sandstone_blocks','2k',.36,1,tinte=(.42,.47,.58)); w=plano(16,(D,4.6,3),pared,1,8); w.rotation_euler=(math.pi/2,0,0)
    pil=pbr('stone_block_wall','2k',.55,1.0,tinte=(.75,.82,1.0))
    for i in range(-3,6): caja((.40,.50,7),(D+1.62*(i-1.5),3.7,3.5),pil,.03)
    zoc=pbr('dark_rock_02','2k',.9,.5,tinte=(.9,.98,1.15))
    zoc=pbr('granite_tile_04','2k',.35,1,tinte=(.36,.40,.48))
    for i in(1,2): caja((.46,.46,1.0),(D*i,.02,.5),zoc,.012).rotation_euler=(0,0,.10*(-1)**i); caja((.54,.54,.06),(D*i,.02,.90),zoc,.010).rotation_euler=(0,0,.10*(-1)**i)
    Z=1.0
    # 1. la piedra
    G=bpy.data.objects.new('Pendulo',None); s.collection.objects.link(G); G.location=(0,0,3.4); p=modelo('namaqualand_boulder_04','2k',(0,0,0),(.25,.35,.8),.145); r=solo_lod(p,0); bpy.context.view_layer.update(); bb=[r.matrix_world@Vector(c) for c in r.bound_box]; ce=sum(bb,Vector())/8; p.location=Vector((0,0,1.07))-ce; bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); C0=Vector((0,0,1.07)); MW=r.matrix_world.copy(); IM=MW.inverted()
    nudo=1.02+.03
    top=max((MW@v.co).z for v in r.data.vertices if (MW@v.co).xy.length<.05)
    hem=mat('CanamoLazo',(.33,.23,.12),.88); kk=_N(hem.node_tree); bb_=hem.node_tree.nodes['Principled BSDF']; uv=kk.n('ShaderNodeTexCoord').outputs['UV']; wv=kk.n('ShaderNodeTexWave'); wv.bands_direction='DIAGONAL'; wv.inputs['Scale'].default_value=1; mm=kk.mapa(uv,(38,1.885,1)); kk.pon(wv.inputs[0],mm.outputs[0]); wv.inputs['Distortion'].default_value=.6; bu=kk.n('ShaderNodeBump'); bu.inputs['Distance'].default_value=.004; kk.pon(bu.inputs['Height'],wv.outputs[1]); kk.pon(bb_.inputs['Normal'],bu.outputs[0]); kk.pon(bb_.inputs['Base Color'],kk.mix(wv.outputs[1],(.13,.085,.04),(.50,.36,.20)))
    for a in(.35,1.5,2.6):
        d=Vector((math.cos(a),math.sin(a),0)); ps=[]
        for i in range(97):
            t=2*math.pi*i/96; di=(d*math.sin(t)+Vector((0,0,1))*math.cos(t)); o_=IM@(C0+di*1.0); q=IM@C0; ok,co,no,_=r.ray_cast(o_,(q-o_).normalized())
            pw=MW@co if ok else C0+di*.16; ps.append(pw+di*.0075)
        for _ in range(3): ps=[ps[0]]+[(ps[i-1]+ps[i]*2+ps[i+1])/4 for i in range(1,96)]+[ps[-1]]
        ps=[p_ if (p_-C0).normalized().z<.93 else p_.lerp(Vector((0,0,top+.055)),suave(((p_-C0).normalized().z-.93)/.07)) for p_ in ps]
        c=bpy.data.curves.new('Lazo','CURVE'); c.dimensions='3D'; c.bevel_depth=.0085; c.bevel_resolution=5; c.materials.append(hem); sp=c.splines.new('POLY'); sp.points.add(96)
        for x_,y_ in zip(sp.points,ps): x_.co=(*y_,1)
        o=bpy.data.objects.new('Lazo',c); s.collection.objects.link(o); o.parent=G; o.matrix_parent_inverse=Matrix.Translation((0,0,-3.4))
    for i in range(5):
        bpy.ops.mesh.primitive_torus_add(major_radius=.0165,minor_radius=.0085,major_segments=40,minor_segments=12,location=(0,0,top+.034+i*.0145),rotation=(.12*math.sin(i*2),.14*math.cos(i*3),i)); o=bpy.context.object; o.data.materials.append(hem); o.data.shade_smooth(); o.parent=G; o.matrix_parent_inverse=Matrix.Translation((0,0,-3.4))
    zr=top+.155; cu=cuerda(top+.05,3.4,zr) if False else cuerda(top+.05,1.75,zr); 
    for o in(cu,p): o.parent=G; o.matrix_parent_inverse=Matrix.Translation((0,0,-3.4))
    for f in range(1,n+1): 
        u=max(0,f-SALTO); q=math.exp(-u/16)*math.sin(u*.62) if u else 0; ba=.016*(1-math.exp(-u/2.2)*math.cos(u*.9)) if u else 0   # la piedra cede con las hebras
        G.rotation_euler=(.006*math.sin(f*.05)+.010*q,.010*math.sin(f*.055+.5)-.016*q,.20*math.sin(f*.022-.3)+.10*(1-math.exp(-u/14))); G.location.z=3.4-ba; G.keyframe_insert('rotation_euler',frame=f); G.keyframe_insert('location',frame=f)
    # 2. el hielo
    bpy.ops.mesh.primitive_cube_add(size=1); h=bpy.context.object; sb=h.modifiers.new('S','SUBSURF'); sb.subdivision_type='SIMPLE'; sb.levels=6; bpy.ops.object.modifier_apply(modifier='S'); h.location=(D,.0,Z); h.rotation_euler=(0,0,.5); me=h.data; h.shape_key_add(name='Basis'); k2=h.shape_key_add(name='Derrite')
    for i,v in enumerate(me.vertices):
        c=v.co.copy(); q=c*2; sph=q.normalized()*max(abs(q.x),abs(q.y),abs(q.z)); q=q.lerp(sph,.40)
        for K,(sx,sz,am) in enumerate(((.205,.235,1.),(.176,.150,1.9))):
            t=(q.z+1)/2; w=1+.10*(1-t)**3-.10*t; e=Vector((q.x*sx/2*w,q.y*sx*.80/2*w,t*sz)); nn=noise.noise(Vector((c.x*4,c.y*4,c.z*1.7)))*.011*am+noise.noise(Vector((c.x*11,c.y*11,c.z*2.2)))*.0045*am+noise.noise(c*22)*.0012; di=Vector((q.x,q.y,q.z*.4)).normalized(); e+=di*nn*(1 if t>.03 else .3)
            e.z-=t*(.020*q.x+.013*q.y); e.x+=.022*t*t
            if t>.97: e.z+=noise.noise(Vector((c.x*6,c.y*6,2)))*.008-.010*(1-abs(q.x))*(1-abs(q.y))
            (k2 if K else me.shape_keys.key_blocks[0]).data[i].co=e
    me.shade_smooth(); anima(k2,'value',[(30,0),(96,1)])
    enc=bpy.data.objects.new('Dentro',None); s.collection.objects.link(enc); enc.parent=h
    hi=mat('Hielo',(.93,.97,1),.02,trans=1,ior=1.31); k=_N(hi.node_tree); b=hi.node_tree.nodes['Principled BSDF']; tc=k.n('ShaderNodeTexCoord').outputs['Object']; r1=k.ruido(k.mapa(tc,(22,22,5)).outputs[0],1,5,w=k.tiempo(.25)); r2=k.ruido(tc,90,3); k.pon(b.inputs['Roughness'],k.mr(k.ruido(tc,14,4),.5,.72,.015,.20)); bu=k.n('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.004; k.pon(bu.inputs['Height'],k.m('ADD',r1,k.m('MULTIPLY',r2,.12))); k.pon(b.inputs['Normal'],bu.outputs[0]); poner(h,hi); h.visible_shadow=False
    k2_v=lambda f:suave((f-30)/66)
    R=random.Random(9); gr=mat('Grieta',(.85,.93,1),.25,trans=.0); kg=_N(gr.node_tree); bg=gr.node_tree.nodes['Principled BSDF']; kg.pon(bg.inputs['Alpha'],kg.m('MULTIPLY',kg.mr(kg.ruido(kg.n('ShaderNodeTexCoord').outputs['Object'],46,6,rug=.66),.47,.62),.92))
    for i in range(15):   # grietas internas
        V=[];C=[];m=16; sz=R.uniform(.03,.065)
        for a in range(m+1):
            for c in range(m+1): u,v=(a/m*2-1),(c/m*2-1); rr=math.hypot(u,v); f=1/max(1,rr*1.02); u*=f;v*=f; V.append((u*sz,v*sz,.012*noise.noise(Vector((u*1.5+i*3,v*1.5,i)))))
        for a in range(m):
            for c in range(m): q=a*(m+1)+c; C.append((q,q+1,q+m+2,q+m+1))
        o=malla('Grieta',V,C,gr,True); o.parent=enc; o.location=(R.uniform(-.035,.035),R.uniform(-.025,.025),R.uniform(.06,.16)); o.rotation_euler=(R.uniform(0,3),R.uniform(0,3),R.uniform(0,3)); o.visible_shadow=False
    bub=mat('Burbuja',(1,1,1),0,trans=1,ior=1/1.31); V=[];C=[]
    for i in range(420):
        a=R.uniform(0,6.283); q=abs(R.gauss(0,.026)); z=.03+.17*R.random()**.8; e=.0003+.0011*R.random()**5; b0=len(V); x,y=q*math.cos(a),q*math.sin(a)*.8; V+=[(x-e,y-e,z),(x+e,y-e,z),(x+e,y+e,z),(x-e,y+e,z)]; C.append((b0,b0+1,b0+2,b0+3))
    bo=malla('Burbujas',V,C); e=bpy.data.objects.new('b',_esf(2).copy()); s.collection.objects.link(e); e.data.materials.clear(); e.data.materials.append(bub); e.scale=(.5,.5,.9); e.parent=bo; bo.instance_type='FACES'; bo.use_instance_faces_scale=True; bo.show_instancer_for_render=False; bo.parent=enc
    for f in range(1,n+1): q=k2_v(f); enc.scale=(1-.18*q,1-.18*q,1-.40*q); enc.keyframe_insert('scale',frame=f)
    ag=mat('Charco',(.96,.98,1),0,trans=1,ior=1.333); V=[(0,0,.0026)];C=[];m=96;an=8   # agua de deshielo con borde redondo
    for j in range(1,an+1):
        for i in range(m): a=2*math.pi*i/m; q=(.155+.045*noise.noise(Vector((math.cos(a)*1.4,math.sin(a)*1.4,3)))+.018*noise.noise(Vector((math.cos(a)*4,math.sin(a)*4,6))))*(j/an)**.7; V.append((q*math.cos(a),q*math.sin(a),.0026*math.sqrt(max(0,1-(j/an)**7))))
    for i in range(m): C.append((0,1+i,1+(i+1)%m))
    for j in range(an-1):
        for i in range(m): C.append((1+j*m+i,1+(j+1)*m+i,1+(j+1)*m+(i+1)%m,1+j*m+(i+1)%m))
    o=malla('Charco',V,C,ag,True); o.location=(D,0,Z+.0004); o.visible_shadow=False
    for f in range(1,n+1): q=.82+.40*k2_v(f); o.scale=(q,q,1); o.keyframe_insert('scale',frame=f)
    V=[];C=[]
    for i in range(70): # gotas sueltas
        a=R.uniform(0,6.283); q=R.uniform(.15,.24); e=.0015+.006*R.random()**2; b0=len(V); x,y=q*math.cos(a),q*math.sin(a); V+=[(x-e,y-e,0),(x+e,y-e,0),(x+e,y+e,0),(x-e,y+e,0)]; C.append((b0,b0+1,b0+2,b0+3))
    bo=malla('Gotas',V,C); e=bpy.data.objects.new('g',_esf(3).copy()); s.collection.objects.link(e); e.data.materials.clear(); e.data.materials.append(ag); e.scale=(.5,.5,.22); e.parent=bo; bo.instance_type='FACES'; bo.use_instance_faces_scale=True; bo.show_instancer_for_render=False; bo.location=(D,0,Z)
    # 3. la granada
    x=2*D; g=granada_abierta(.046); g.scale=(1.55,)*3; g.location=(x-.045,-.05,Z+.067); g.rotation_euler=(math.radians(66),0,.14); g2=granada_abierta(.044,9); g2.scale=(1.5,)*3; g2.location=(x+.105,-.085,Z+.064); g2.rotation_euler=(math.radians(10),math.radians(8),1.1)
    modelo('food_pomegranate_01','2k',(x+.075,.085,Z-.002),(.05,.12,.7),1.35)
    granos_sueltos([(x+.055,-.10,Z),(x+.085,-.125,Z),(x+.02,-.155,Z),(x+.115,-.09,Z),(x-.12,-.15,Z),(x+.14,-.13,Z),(x+.07,-.16,Z),(x-.03,-.165,Z)],5,1.5)
    # luz: tres haces de una misma claraboya
    for i,(z,e) in enumerate(((1.05,95),(1.12,120),(1.10,95))):
        x=D*i; luz('SPOT',(x-.55,1.25,3.9),e*20,(x,0,z),.10,FR,angulo=math.radians(20),mezcla=.55); luz('AREA',(x+.62,.75,1.42),17,(x,0,z+.02),.35,(.42,.62,1.0)); haz((x-.72,1.62,4.8),(x+.03,-.08,.75),.16,.40,(.50,.68,1.0),1.25,.65,exp=2.8); luz('AREA',(x-.35,-1.3,1.75),9,(x,0,z),.6,(.55,.72,1.0))
    for i in range(3): luz('SPOT',(D*i+.5,1.6,4.6),120,(D*i+.10,4.6,1.35),.3,(.40,.60,1.0),angulo=math.radians(46),mezcla=1)   # la piedra del fondo recibe el mismo haz: separa cada figura
    luz('SPOT',(D,-.5,5.8),420,(D,4.6,2.0),.6,(.36,.55,1.0),angulo=1.6,mezcla=1)
    polvo(500,(D,.2,1.35),(5,1.2,1.2),.0006,(.01,.0,-.02),(.7,.82,1.0))
    cl=[]
    for f in range(1,n+1):
        u=(f-16)/38 if f<92 else 2+4.5/38*(1-math.exp(-(f-92)/4.5)); xx=D*(u-.72*math.sin(2*math.pi*u)/(2*math.pi)); xx=max(xx,-.20-.10*(1-f/16)) if f<16 else xx; cl.append((f,(xx-.03,mezcla(-1.95,-1.02,suave((f-62)/46)),mezcla(1.24,1.20,suave((f-62)/46))),(xx,0,mezcla(1.165,1.075,suave((f-62)/46)))))
    c=camara(cl[0][1],cl[0][2],50,foco=(cl[0][2][0],-.03,1.13),f=2.4); recorrido(c,cl,0,foco=False)
    for f,l,_ in cl: c.data.dof.focus_distance=abs(l[1])-mezcla(.04,.09,suave((f-62)/46)); c.data.dof.keyframe_insert('focus_distance',frame=f)
