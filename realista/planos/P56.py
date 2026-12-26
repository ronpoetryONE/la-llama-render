from nucleo import *
from carta import *
from efectos_a import flor,lupa,nunca_cero
from halo import halo
from lago import _N
import numpy as np
AJUSTES=dict(muestras=56,paso=3)
SONIDOS=[(1,'v2_amb_viento_olivos',.05,'largo')]
MIRA=116         # «la letra de un amigo»: el foco deja la flor y encuentra la letra
SOLD=Vector((-.62,1.0,.52)).normalized()
def rocio(raices,n,sem,rmin,rmax,m,lim=None):
    """Gotas de rocio: casquetes de agua pegados a la superficie, mas gordas hacia los bordes de los petalos."""
    R=random.Random(sem); dg=bpy.context.evaluated_depsgraph_get(); P=[]
    for o in raices:
        e=o.evaluated_get(dg); me=e.to_mesh(); W=e.matrix_world; N3=W.to_3x3().inverted().transposed()
        for v in me.vertices: P.append((W@v.co,(N3@v.normal).normalized()))
        e.to_mesh_clear()
    P=[p for p in P if p[1].y<.35 and p[1].z>-.25 and (lim is None or lim(p[0]))]; bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,radius=1); b=bpy.context.object; b.data.shade_smooth(); b.data.materials.append(m); puestos=[]; k=0
    while len(puestos)<n and k<n*40:
        k+=1; p,q=R.choice(P); r=rmin+(rmax-rmin)*R.random()**2.6
        if any((p-a).length<(r+c)*1.15 for a,c in puestos): continue
        puestos.append((p,r)); o=bpy.data.objects.new('Gota',b.data); bpy.context.scene.collection.objects.link(o); o.location=p+q*r*.42; o.rotation_mode='QUATERNION'; o.rotation_quaternion=q.to_track_quat('Z','Y'); o.scale=(r,r,r*.80); o.visible_shadow=False
    b.hide_render=True; return puestos
def agua_gota():
    """Gota chica sobre un petalo: deja ver lo que tiene debajo, destella donde mira al sol y junta la luz en el borde opuesto, como una lente."""
    M=bpy.data.materials.new('Rocio'); M.use_nodes=True; k=_N(M.node_tree); M.node_tree.nodes.remove(M.node_tree.nodes['Principled BSDF']); g=k.n('ShaderNodeNewGeometry')
    d=k.n('ShaderNodeVectorMath',operation='DOT_PRODUCT'); k.pon(d.inputs[0],g.outputs['Normal']); d.inputs[1].default_value=tuple(SOLD); d=d.outputs['Value']; lw=k.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.25
    borde=k.m('POWER',lw.outputs['Facing'],2.5); som=k.mr(d,-.1,.8,1.,.70); t=k.n('ShaderNodeBsdfTransparent'); k.pon(t.inputs[0],k.mix(k.m('MULTIPLY',borde,.45),k.mix(som,(0,0,0),(1.,.99,.96)),(.45,.38,.32)))
    e=k.n('ShaderNodeEmission'); e.inputs[0].default_value=(1.,.86,.62,1); k.pon(e.inputs[1],k.m('MULTIPLY',k.m('MULTIPLY',k.mr(k.m('MULTIPLY',d,-1.),.05,.85),k.m('SUBTRACT',1.,g.outputs['Backfacing'])),.42)); a=k.n('ShaderNodeAddShader'); k.pon(a.inputs[0],t.outputs[0]); k.pon(a.inputs[1],e.outputs[0])
    gl=k.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02; fr=k.n('ShaderNodeFresnel'); fr.inputs[0].default_value=1.33; ms=k.n('ShaderNodeMixShader'); k.pon(ms.inputs[0],k.m('MULTIPLY',k.m('MULTIPLY',fr.outputs[0],1.8),k.m('SUBTRACT',1.,g.outputs['Backfacing']),sat=True)); k.pon(ms.inputs[1],a.outputs[0]); k.pon(ms.inputs[2],gl.outputs[0]); k.pon(M.node_tree.nodes['Material Output'].inputs[0],ms.outputs[0]); return M
def construir(s,n):
    # La carta de la lupa, ahora al sol y sin lupa: junto a ella una flor con rocio. El foco pasa de lo creado a la letra de quien lo hizo.
    s.cycles.transmission_bounces=8; s.cycles.max_bounces=9; s.cycles.transparent_max_bounces=16; s.cycles.adaptive_threshold=.03
    ROT=.10; h=carta((0,0,0),rot=ROT,abre=1.25,esquina=.010,trasluz=.22,tono=(.84,.75,.60)); h.location.z=.0002-min(v.co.z for v in h.data.vertices)
    W=lambda x,y,z=0: Matrix.Rotation(ROT,3,'Z')@Vector((x/1000-ANCHO/2,ALTO/2-y/1000,z))
    mm=pbr('dark_wood','2k',1.6,1.0,tinte=(.62,.42,.29),rug=1.15); mm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.16; plano(3,(0,0,0),mm)
    # flor cortada, apoyada en el borde de la hoja
    fp=W(3,172); F=flor(.031,semilla=5); F.location=(fp.x-.019,fp.y-.007,.0235); F.rotation_euler=(math.radians(50),math.radians(-6),.42)
    cv=bpy.data.curves.new('Tallo','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.0013; cv.bevel_resolution=4; cv.materials.append(mat('Tallo',(.13,.20,.06),.5,sss=.3,sesc=.002)); sp=cv.splines.new('BEZIER'); sp.bezier_points.add(2)
    q=F.location
    for b,c in zip(sp.bezier_points,((q.x,q.y+.002,q.z),(q.x-.016,q.y+.034,.007),(q.x-.055,q.y+.085,.0016))): b.co=c; b.handle_left_type=b.handle_right_type='AUTO'
    s.collection.objects.link(bpy.data.objects.new('Tallo',cv))
    M=next(x for x in F.children if x.name.startswith('Petalo')).data.materials[0]; k=_N(M.node_tree); b=M.node_tree.nodes['Principled BSDF']; bc=k.mix(.52,b.inputs['Base Color'].links[0].from_socket,(.90,.86,.80)); k.pon(b.inputs['Base Color'],bc); tr=k.n('ShaderNodeBsdfTranslucent'); k.pon(tr.inputs[0],k.mix(1.,bc,(1.10,.98,.80),'MULTIPLY')); ms=k.n('ShaderNodeMixShader'); ms.inputs[0].default_value=.58; k.pon(ms.inputs[1],b.outputs[0]); k.pon(ms.inputs[2],tr.outputs[0]); k.pon(M.node_tree.nodes['Material Output'].inputs[0],ms.outputs[0])   # a contraluz el petalo se enciende
    # dos petalos caidos
    pe=[x for x in F.children if x.name.startswith('Petalo')]
    for (x,y,rz,rx) in((26,199,1.9,.05),(-22,196,.4,-.04)):
        o=pe[2].copy(); s.collection.objects.link(o); o.parent=None; p=W(x,y); o.matrix_world=Matrix.Identity(4); o.rotation_euler=(rx,.25,rz); o.location=(p.x,p.y,.0045); o.scale=(.8,.8,.55); pe.append(o)
    ag=agua_gota(); bpy.context.view_layer.update(); rocio(pe,460,3,.00034,.00175,ag)
    # unas gotas cayeron en la madera
    R=random.Random(9); bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=(0,0,-1)); bg_=bpy.context.object; bg_.data.shade_smooth(); bg_.data.materials.append(ag)
    for _ in range(16): 
        p=W(R.uniform(-34,-6),R.uniform(150,214)); r=R.uniform(.0006,.0022); o=bpy.data.objects.new('G',bg_.data); s.collection.objects.link(o); o.location=(p.x,p.y,.0001); o.scale=(r,r*R.uniform(.85,1),r*.55); o.visible_shadow=False
    # la lupa descansa atras: ya no hace falta
    L=lupa(radio=.031,curva=.088); L.rotation_euler=(math.radians(-90),0,math.radians(-58)); L.location=(.098,.128,.0068)
    # sol de la manana, bajo y desde atras, colado entre hojas que se mueven
    S=luz('SUN',tuple(SOLD),10.5,(0,0,0),.012,(1.,.68,.38)); cielo('pretoria_gardens',.30,giro=1.2,color=(1.,.86,.70),visible=True)
    luz('AREA',(-.9,1.1,.8),1.6,(0,0,0),.6,(1.,.78,.52)); luz('AREA',(.45,-.85,.7),2.8,(-.05,-.08,0),.7,(1.,.90,.78))
    ej=SOLD.to_track_quat('Z','Y'); hm=mat('HojaSombra',(.02,.03,.01),.8); V=[];C=[]; m=12
    for i in range(m+1): t=i/m; w=.32*math.sin(math.pi*t**.85)**.9*(1-t*.25); V+=[(t,-w,.10*w),(t,0,0),(t,w,.10*w)]
    for i in range(m): a=3*i; C+=[(a,a+3,a+4,a+1),(a+1,a+4,a+5,a+2)]
    hj=malla('HojaS',V,C,hm); hj.hide_render=True; hs=[]; Q=random.Random(21); libre=[W(18,176),W(80,176),W(118,180),W(60,164)]
    while len(hs)<120:
        u,v,d=Q.uniform(-.42,.42),Q.uniform(-.30,.34),Q.uniform(.75,1.5); c=ej@Vector((u,v,d)); g=c-SOLD*(c.z/SOLD.z)      # donde cae su sombra sobre la mesa
        if min((g-p).length for p in libre)<.052: continue
        if Q.random()<.18: continue
        o=bpy.data.objects.new('H',hj.data); s.collection.objects.link(o); e=Q.uniform(.045,.085); o.scale=(e,)*3; o.rotation_mode='QUATERNION'; o.visible_camera=o.visible_glossy=o.visible_transmission=o.visible_diffuse=False; hs.append((o,c,Q.uniform(0,6.283),Q.uniform(0,6.28),Q.uniform(-.7,.7)))
    def hojas(f):
        t=f/24
        for o,c,a,fa,inc in hs: o.location=c+Vector((.010*math.sin(t*.9+fa*.3),.0,.007*math.sin(t*1.2+fa*.3))); o.rotation_quaternion=ej@Euler((inc+.10*math.sin(t*1.7+fa),.12*math.sin(t*1.3+fa*2),a+.08*math.sin(t*1.1+fa))).to_quaternion()
    bpy.app.handlers.frame_change_pre.append(lambda sc,dg=None:hojas(sc.frame_current)); hojas(1)
    polvo(170,(0,.02,.10),(.40,.30,.18),.00030,(.006,.0,.003),(1,.85,.6))
    halo(.20,.5,1.0); s.view_settings.exposure=-.28; s.view_settings.look='AgX - High Contrast'
    c=camara((0,-.36,.19),(0,-.05,0),62,foco=.3,f=4.2); D=c.data.dof; fl=Vector((F.location.x+.004,F.location.y-.018,.034)); le=W(97,181,.002)
    def pos(f):
        t=(f-1)/(n-1); t=.4*t+.6*suave(t); return Vector(mezcla((-.050,-.385,.168),(-.008,-.352,.190),t)),Vector(mezcla((-.040,-.070,.017),(-.018,-.062,.006),t))
    recorrido(c,[(f,tuple(pos(f)[0]),tuple(pos(f)[1])) for f in range(1,n+1)],.0,foco=False)
    for f in range(1,n+1):
        l,mi=pos(f); d=(mi-l).normalized(); D.focus_distance=mezcla((fl-l).dot(d),(le-l).dot(d),suave((f-(MIRA-34))/52)); D.keyframe_insert('focus_distance',frame=f)
