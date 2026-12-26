from nucleo import *
from bloqueg import *
import taller as TL
AJUSTES=dict(muestras=22,paso=4)
SONIDOS=[]          # nadie se mueve: el silencio de la sala es la accion
def libro_abierto(mp,mt_,semilla):
    """Libro abierto con lomo hundido y hojas que se curvan; el papel lleva renglones grises, no palabras."""
    r=random.Random(semilla); g=vacio(); W,H=.125,.185; ap=r.uniform(.35,.65)
    for lado in(1,-1):
        gr=.017*(ap if lado>0 else 1-ap)*2
        for capa in range(3):
            V=[];C=[];U=[]; m=16
            for i in range(m+1):
                t=i/m; x=t*W*(1-.012*capa); z=.006+gr*(1-.24*capa)*(math.sin(min(1,t*3.2)*math.pi/2)**.8)*(1-.30*t*t)+.0012*noise.noise(Vector((t*3,semilla,capa)))
                V+=[(lado*x,-H/2,z),(lado*x,H/2,z)]; U+=[(t,0),(t,1)]
            for i in range(m): a=i*2; C.append((a,a+2,a+3,a+1) if lado>0 else (a,a+1,a+3,a+2))
            o=malla('Hoja',V,C,mp,True); l=o.data.uv_layers.new(name='UV')
            for q in o.data.loops: l.data[q.index].uv=U[q.vertex_index]
            o.parent=g
        # canto del bloque de hojas y tapa
        V=[];C=[]; m=16
        for i in range(m+1): t=i/m; z=.006+gr*(math.sin(min(1,t*3.2)*math.pi/2)**.8)*(1-.30*t*t); V+=[(lado*t*W,-H/2,.0035),(lado*t*W,-H/2,z),(lado*t*W,H/2,.0035),(lado*t*W,H/2,z)]
        for i in range(m): a=i*4; C+=[(a,a+4,a+5,a+1),(a+2,a+3,a+7,a+6)]
        C.append((m*4,m*4+2,m*4+3,m*4+1)); o=malla('Canto',V,C,mt_[1],True); o.parent=g
        o=caja((W+.004,H+.008,.0028),(lado*(W/2+.002),0,.0016),mt_[0],.0008); o.parent=g
    return g
def une(g,nombre):
    """Aplica y junta la jerarquia en UNA malla reutilizable (las copias comparten datos: barato)."""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); V=[];C=[];S=[];ms=[];uv=[]; inv=g.matrix_world.inverted()
    for o in mallas(g):
        e=o.evaluated_get(dg); me=e.to_mesh(); b=len(V); mw=inv@o.matrix_world; V+=[tuple(mw@v.co) for v in me.vertices]; ul=me.uv_layers.active
        for p in me.polygons:
            C.append([b+i for i in p.vertices]); mm=me.materials[p.material_index] if me.materials else None
            if mm not in ms: ms.append(mm)
            S.append((ms.index(mm),p.use_smooth)); uv+=[tuple(ul.data[i].uv) if ul else (0,0) for i in p.loop_indices]
        e.to_mesh_clear()
    ob=malla(nombre,V,C); [ob.data.materials.append(bpy.data.materials.get(m.name) if m else None) for m in ms]
    for p,(k,sm) in zip(ob.data.polygons,S): p.material_index=k; p.use_smooth=sm
    l=ob.data.uv_layers.new(name='UV')
    for d,q in zip(l.data,uv): d.uv=q
    for o in list(g.children_recursive)+[g]: bpy.data.objects.remove(o)
    try: ob.data.set_sharp_from_angle(angle=math.radians(40))
    except Exception: pass
    return ob
def construir(s,n):
    # Hammershoi: una sala llena de lectores que no estan. Detras del vidrio hay una luz; las sillas le dan la espalda y nadie se volvio a mirar.
    s.cycles.diffuse_bounces=3
    A,Hs,F=13.0,7.2,9.0                      # ancho, alto, y del vidrio
    # --- vidrio esmerilado con luz detras: el centro respira
    M=bpy.data.materials.new('Esmerilado'); M.use_nodes=True; N,K,mt,mz,ruido=nodos(M); N.nodes.remove(N.nodes['Principled BSDF']); g=N.nodes.new('ShaderNodeNewGeometry').outputs['Position']; sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(g,sx.inputs[0])
    cx,cz=N.nodes.new('ShaderNodeValue'),N.nodes.new('ShaderNodeValue')
    for f in range(1,n+1,4): cx.outputs[0].default_value=.35*math.sin(f*.011); cz.outputs[0].default_value=2.55+.12*math.sin(f*.017+1); cx.outputs[0].keyframe_insert('default_value',frame=f); cz.outputs[0].keyframe_insert('default_value',frame=f)
    dx=mt('SUBTRACT',sx.outputs[0],cx.outputs[0]); dz=mt('SUBTRACT',sx.outputs[2],cz.outputs[0]); r=mt('SQRT',mt('ADD',mt('MULTIPLY',dx,dx),mt('MULTIPLY',mt('MULTIPLY',dz,dz),1.15)))
    ne=ruido(g,.55,3,.5); gl=ruido(g,38,2); pi=mt('FLOOR',mt('DIVIDE',mt('ADD',sx.outputs[0],50),1.3),0); pj=mt('FLOOR',mt('DIVIDE',mt('ADD',sx.outputs[2],50),1.2),0); wn=N.nodes.new('ShaderNodeTexWhiteNoise'); cb=N.nodes.new('ShaderNodeCombineXYZ'); K(pi,cb.inputs[0]); K(pj,cb.inputs[1]); K(cb.outputs[0],wn.inputs[0])
    halo=mt('ADD',mt('MULTIPLY',mt('EXPONENT',mt('MULTIPLY',mt('POWER',r,2),-.62)),6.2),mt('ADD',mt('MULTIPLY',mt('EXPONENT',mt('MULTIPLY',r,-.55)),3.0),.06))
    rm=N.nodes.new('ShaderNodeMapping'); K(g,rm.inputs[0]); rm.inputs['Scale'].default_value=(1,1,.62); rm.inputs['Rotation'].default_value=(0,.5,0)
    for f in range(1,n+1,4): rm.inputs['Location'].default_value=(.10*math.sin(f*.021)+.04*math.sin(f*.047),0,.05*math.sin(f*.030+1)); rm.inputs['Location'].keyframe_insert('default_value',frame=f)
    hoj=mt('MULTIPLY',mt('SUBTRACT',ruido(rm.outputs[0],1.15,6,.66),.43),7,sat=True); lej=mt('DIVIDE',mt('ADD',mt('ABSOLUTE',sx.outputs[0]),mt('MULTIPLY',sx.outputs[2],.55)),4.6,sat=True)      # ramas de jardin: apenas sombra junto a la luz, mas densas hacia las esquinas
    halo=mt('MULTIPLY',halo,mt('SUBTRACT',1,mt('MULTIPLY',mt('SUBTRACT',1,hoj),mt('ADD',.08,mt('MULTIPLY',lej,.52)))))
    fz=mt('MULTIPLY',mt('MULTIPLY',halo,mt('ADD',.72,mt('MULTIPLY',ne,.55))),mt('MULTIPLY',mt('ADD',.86,mt('MULTIPLY',wn.outputs[0],.20)),mt('ADD',.90,mt('MULTIPLY',gl,.20))))
    co=N.nodes.new('ShaderNodeValToRGB'); K(mt('DIVIDE',r,6.5),co.inputs[0]); e=co.color_ramp.elements; e[0].color=(1.0,.68,.34,1); e[1].color=(.12,.26,.26,1); x=e.new(.22); x.color=(.95,.64,.34,1); x=e.new(.5); x.color=(.42,.55,.46,1)
    em=N.nodes.new('ShaderNodeEmission'); K(co.outputs[0],em.inputs[0]); K(fz,em.inputs[1]); gy=N.nodes.new('ShaderNodeBsdfGlossy'); gy.inputs[0].default_value=(.04,.045,.045,1); gy.inputs['Roughness'].default_value=.35; ad=N.nodes.new('ShaderNodeAddShader'); K(em.outputs[0],ad.inputs[0]); K(gy.outputs[0],ad.inputs[1]); K(ad.outputs[0],N.nodes['Material Output'].inputs[0])
    v=plano(A,(0,F+.05,Hs/2),M,1,Hs); v.rotation_euler=(math.radians(90),0,0)
    hi=metal('HierroVentana',(.045,.045,.047),(.07,.045,.03),rug=.45,edad=.6,escala=6)
    for i in range(11): x=-6.5+i*1.3; o=caja((.055 if i%5 else .11,.09,Hs),(x,F,Hs/2),hi,.006)
    for j in range(7): z=j*1.2; o=caja((A,.075,.05 if j%3 else .10),(0,F-.004,z),hi,.006)
    # --- sala: muros en penumbra con pilastras, piso de piedra pulida
    pared=pbr('grey_plaster_02','2k',.35,1.0,tinte=(.42,.46,.42)); piso=pbr('herringbone_parquet','2k',.62,.8,tinte=(.44,.40,.36),rug=.60)
    N,K,mt,mz,ruido=nodos(piso); g=N.nodes.new('ShaderNodeNewGeometry').outputs['Position']; K(mt('ADD',.12,mt('MULTIPLY',ruido(g,.9,6,.62),.32)),N.nodes['Principled BSDF'].inputs['Roughness'])      # cera gastada por los pasos, sin cortes de textura
    plano(30,(0,-3,0),piso,1)
    for l in(-1,1):
        caja((.3,26,9),(l*(A/2+.15),-4,4.5),pared,.01)
        for k in range(5): caja((.38,.55,9),(l*(A/2-.10),7.4-k*2.9,4.5),pared,.02)
        caja((.10,26,.22),(l*(A/2-.04),-4,.11),pared,.02)
    caja((A+1,26,.3),(0,-4,Hs+.15),pared,.02)
    # --- silla, libro, gafas (una vez) y sus copias
    nog=pbr('dark_wood','1k',1.4,1.0,tinte=(.55,.42,.33),rug=.8); p=modelo('painted_wooden_chair_01','1k'); poner(p,nog); silla=une(p,'Silla'); bb=[max(v.co[i] for v in silla.data.vertices)-min(v.co[i] for v in silla.data.vertices) for i in range(3)]; print('silla',bb,[min(v.co[i] for v in silla.data.vertices) for i in range(3)])
    # altura del asiento: se mide con un rayo en el centro de la malla
    bpy.context.view_layer.update(); ok,pt,_,_=silla.ray_cast(Vector((0,-.03,.75)),Vector((0,0,-1))); zs=pt.z if ok else .45; print('asiento',zs)
    p2=modelo('painted_wooden_chair_02','1k',esc=.76); [bpy.data.objects.remove(o) for o in list(mallas(p2)) if o.name.startswith('old')]; poner(p2,pbr('dark_wood','1k',1.1,1.0,tinte=(.72,.50,.36),rug=.9)); g2=vacio(); p2.parent=g2; silla2=une(g2,'Silla2'); bpy.context.view_layer.update(); ok,pt,_,_=silla2.ray_cast(Vector((0,-.03,.75)),Vector((0,0,-1))); zs2=pt.z if ok else .45; print('silla2',ok,zs2,[(min(v.co[i] for v in silla2.data.vertices),max(v.co[i] for v in silla2.data.vertices)) for i in range(3)])
    pap=bpy.data.materials.new('PaginaLibro'); pap.use_nodes=True; N,K,mt,mz,ruido=nodos(pap); b=N.nodes['Principled BSDF']; uv=N.nodes.new('ShaderNodeTexCoord').outputs['UV']; sx=N.nodes.new('ShaderNodeSeparateXYZ'); K(uv,sx.inputs[0])
    ren=mt('MULTIPLY',mt('LESS_THAN',mt('FRACT',mt('MULTIPLY',sx.outputs[1],30)),.42),mt('GREATER_THAN',ruido(uv,1,1,.5,(38,30,1)),.40)); mg=mt('MULTIPLY',mt('MULTIPLY',mt('GREATER_THAN',sx.outputs[0],.14),mt('LESS_THAN',sx.outputs[0],.87)),mt('MULTIPLY',mt('GREATER_THAN',sx.outputs[1],.10),mt('LESS_THAN',sx.outputs[1],.90)))
    K(mz((.74,.67,.54),(.16,.14,.12),mt('MULTIPLY',mt('MULTIPLY',ren,mg),.75)),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.75; b.inputs['Subsurface Weight'].default_value=0
    tl=N.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(.80,.62,.40,1); mx=N.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.30; K(b.outputs[0],mx.inputs[1]); K(tl.outputs[0],mx.inputs[2]); K(mx.outputs[0],N.nodes['Material Output'].inputs[0])
    tapas=[pbr('leather_red_02','1k',6,1,tinte=t) for t in((.45,.30,.25),(.20,.30,.24),(.22,.20,.18))]; canto=mat('Canto',(.55,.47,.35),.85)
    libros=[une(libro_abierto(pap,(tapas[k%3],canto),k),'Libro') for k in range(5)]
    q=modelo('round_spectacles','1k'); 
    for o in mallas(q):
        for m in o.data.materials:
            if m and 'glass' in (m.name+o.name).lower() or m and 'lens' in (m.name+o.name).lower(): print('lente',o.name,m.name)
    gaf=une(q,'Gafas'); print('gafas',[(min(v.co[i] for v in gaf.data.vertices),max(v.co[i] for v in gaf.data.vertices)) for i in range(3)],[m.name for m in gaf.data.materials])
    col=s.collection.objects; rnd=random.Random(21)
    VACIAS={(0,-4),(1,2),(1,-3),(3,4),(4,-2),(5,-5)}; LEVANTADA=(4,-1); rt=random.Random(8); otra=vacio((0,0,0))
    for j in range(7):
        y=6.1-j*1.42; cur=rnd.gauss(0,.05)
        for i in range(-5,6):
            if i==0: continue                 # pasillo central: por ahi va la mirada
            x=(abs(i)*.98-.12)*(1 if i>0 else -1); px,py,pr=x+rnd.gauss(0,.055),y+cur+.05*math.sin(i*.9+j)+rnd.gauss(0,.05),rnd.gauss(0,.10)
            if (j,i) in VACIAS: continue       # huecos: la fila no es una plantilla
            if (j,i)==(2,3): pr=.55; px+=.12   # una silla movida, como si alguien acabara de irse
            if (j,i)==LEVANTADA: pr=-.42; px-=.10
            dos=rt.random()<.36 and j<6; z_=zs2 if dos else zs
            if (j,i)==(5,-1):                  # la chaqueta de alguien, en su respaldo
                TL.chaqueta('cuero',(px,py,0),pr+math.pi,madera=nog)
            else: o=bpy.data.objects.new('Silla',(silla2 if dos else silla).data); col.link(o); o.location=(px,py,0); o.rotation_euler=(0,0,pr+math.pi)
            w=vacio((px,py,0),(0,0,pr)); q=rt.random()
            l=bpy.data.objects.new('Libro',libros[rnd.randrange(5)].data); col.link(l); l.parent=w; l.location=(rnd.gauss(0,.02),.02+rnd.gauss(0,.025),z_+.001); l.rotation_euler=(0,0,rnd.gauss(0,.22))
            if q<.80 or j==6: h=bpy.data.objects.new('Gafas',gaf.data); col.link(h); h.parent=w; h.location=(rnd.choice((-1,1))*.055,-.075+rnd.gauss(0,.015),z_+.046); h.rotation_euler=(-.13,0,rnd.gauss(0,.35))
    # un libro que cayo abierto en el pasillo y nadie recogio
    l=bpy.data.objects.new('Libro',libros[2].data); col.link(l); l.location=(-.52,-.28,.001); l.rotation_euler=(0,0,.75)
    for o in [silla,silla2,gaf]+libros: o.hide_render=True; o.location.z=-20
    polvo(500,(0,3.0,2.4),(8,9,3.8),.0032,(.10,-.05,.05),(1,.9,.7),0,semilla=5)
    niebla((A+.1,16,8),(0,1,3.0),.0062,.72,(.90,.96,1.0))
    s.cycles.volume_max_steps=16; s.cycles.adaptive_threshold=.04
    luz('AREA',(0,-7,6.0),44,(0,0,.5),5,FRIO)
    y0=6.1-6*1.42                             # primera fila, la que se lee
    luz('AREA',(0,6.4,5.6),520,(0,y0-.3,.4),3.2,(1.0,.76,.50))   # el resplandor del vidrio, que pasa sobre los respaldos y cae en las paginas
    c=camara((.38,y0-2.2,1.12),(.05,8.5,.4),30,foco=(.86,y0-.05,.50),f=2.0)
    recorrido(c,[(1,(.18,y0-3.25,1.42),(.02,8.5,.22)),(n,(.30,y0-2.75,1.38),(.09,8.5,-.12))],.004)
