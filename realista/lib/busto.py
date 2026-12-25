"""El busto de marmol de «La llama» (P07, P10, P38, P42): entero, en cascaras huecas y con juntas de oro.
Mide 51 cm de alto (pie incluido), 27 de ancho; la base se apoya en z=0 y el frente mira a -Y.

  entero(loc,rot,esc)                    -> objeto MESH liso y listo para dibujar.
  fragmentos(n,semilla,grosor,...)       -> (padre, [piezas]): cascaras huecas de roca partida (Voronoi con grietas irregulares).
        Cada pieza tiene el origen en su centro, y guarda pz['casa'] (posicion armada) y pz['afuera'] (direccion de salida, unitaria).
        Con todas en su 'casa' el busto se ve entero y solo se notan las grietas.
  explotar(piezas,f,cuanto,giro)         -> coloca las piezas en el cuadro f con separacion (metros) y giro (radianes). Pone claves.
  juntas(n,semilla,radio,material)       -> curvas que siguen EXACTAMENTE las grietas de fragmentos() con la misma n y semilla (kintsugi).
        Se dibujan de a poco animando curva.data.bevel_factor_end de 0 a 1 (hay una curva por grieta).
  marmol(), roca(), oro()                -> materiales: piel pulida, interior partido, oro de las juntas.
Todo es determinista."""
from nucleo import *
import bmesh, numpy as np
ALTO=.515

def _nodo_ruido(N,escala,detalle=6,rug=.6):
    t=N.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=escala; t.inputs['Detail'].default_value=detalle; t.inputs['Roughness'].default_value=rug
    c=N.nodes.new('ShaderNodeTexCoord'); N.links.new(c.outputs['Object'],t.inputs['Vector']); return t
def marmol():
    """Marmol escaneado, con translucidez real a escala del busto."""
    M=bpy.data.materials.get('marble_bust_01')
    if M is None: p=modelo('marble_bust_01','2k'); M=mallas(p)[0].data.materials[0]; [bpy.data.objects.remove(o) for o in mallas(p)+[p]]
    b=M.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value=.12; b.inputs['Coat Roughness'].default_value=.28; b.inputs['Subsurface Radius'].default_value=(.75,.68,.60); M.use_fake_user=True; return M
def roca(color=(.50,.485,.46),relieve=1.0):
    """Marmol recien partido: grano de azucar, mate, con vetas grises."""
    M=bpy.data.materials.new('MarmolPartido'); M.use_nodes=True; N=M.node_tree; b=N.nodes['Principled BSDF']; K=N.links.new
    g=_nodo_ruido(N,38,8,.7); r=N.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=(*[c*.55 for c in color],1); r.color_ramp.elements[1].position=.62; r.color_ramp.elements[1].color=(*color,1); K(g.outputs[0],r.inputs[0]); K(r.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.82; b.inputs['Subsurface Weight'].default_value=.15; b.inputs['Subsurface Scale'].default_value=.004; b.inputs['Subsurface Radius'].default_value=(.8,.75,.7)
    a=_nodo_ruido(N,95,5,.75); c=_nodo_ruido(N,900,2,.6); m=N.nodes.new('ShaderNodeMath'); m.operation='MULTIPLY_ADD'; m.inputs[1].default_value=.22; K(c.outputs[0],m.inputs[0]); K(a.outputs[0],m.inputs[2])
    u=N.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.9*relieve; u.inputs['Distance'].default_value=.004; K(m.outputs[0],u.inputs['Height']); K(u.outputs[0],b.inputs['Normal']); return M
def oro():
    M=mat('Oro',(1.0,.66,.25),.22,1); N=M.node_tree; b=N.nodes['Principled BSDF']; g=_nodo_ruido(N,120,4); r=N.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value=.12; r.inputs[4].default_value=.42; N.links.new(g.outputs[0],r.inputs[0]); N.links.new(r.outputs[0],b.inputs['Roughness'])
    u=N.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.35; u.inputs['Distance'].default_value=.0012; N.links.new(g.outputs[0],u.inputs['Height']); N.links.new(u.outputs[0],b.inputs['Normal']); return M

def _base():
    """Malla original en metros con la base en z=0."""
    p=modelo('marble_bust_01','2k'); o=mallas(p)[0]; me=o.data.copy(); z=min(v.co.z for v in me.vertices); me.transform(Matrix.Translation((0,0,-z))); marmol()
    bpy.data.objects.remove(o); bpy.data.objects.remove(p); return me
def _fina(cortes=1):
    """bmesh subdividido con la forma redondeada (el escaneo trae 9 mil caras)."""
    me=_base(); o=bpy.data.objects.new('tmp',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('S','SUBSURF'); m.subdivision_type='CATMULL_CLARK'; m.levels=cortes; m.render_levels=cortes
    dg=bpy.context.evaluated_depsgraph_get(); b=bmesh.new(); b.from_mesh(bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)); bpy.data.objects.remove(o); return b
def _poner(o,loc,rot,esc): o.location=loc; o.rotation_euler=rot; o.scale=(esc,)*3; return o
def entero(loc=(0,0,0),rot=(0,0,0),esc=1.0,cortes=1):
    b=_fina(cortes); me=bpy.data.meshes.new('Busto'); b.to_mesh(me); b.free(); me.materials.clear(); me.materials.append(marmol()); me.shade_smooth()
    o=bpy.data.objects.new('Busto',me); bpy.context.scene.collection.objects.link(o); return _poner(o,loc,rot,esc)

def _semillas(n,semilla):
    """Centros de las celdas: mas y mas chicas en la cabeza, grandes en el pecho y el pie."""
    r=random.Random(semilla); P=[]; tope=0
    while len(P)<n and tope<20000:
        tope+=1; z=ALTO*(.06+.90*r.random()**.75); q=Vector((r.uniform(-.10,.11),r.uniform(-.13,.12),z)); d=.085 if z>.26 else .125
        if all((q-p).length>d*(1-tope/26000) for p in P): P.append(q)
    return P
def _tuerce(p,k):
    """Campo que ondula los planos de corte: grieta de piedra, no de cuchillo."""
    return noise.noise_vector(p*9+Vector((k,0,0)))*.030+noise.noise_vector(p*34+Vector((k,5,0)))*.0075+noise.noise_vector(p*110+Vector((k,9,0)))*.0022
def _cortar(n,semilla):
    """Lista de (bmesh abierto de la piel) por celda."""
    S=_semillas(n,semilla); b=_fina(1); lay=b.verts.layers.float_vector.new('real')
    for v in b.verts: v[lay]=v.co.copy(); v.co+=_tuerce(v.co,semilla*3.7)
    piezas=[]
    for i,p in enumerate(S):
        c=b.copy(); lc=c.verts.layers.float_vector['real']
        for j,q in enumerate(S):
            if i==j or not c.verts: continue
            m=(p+q)/2; bmesh.ops.bisect_plane(c,geom=c.verts[:]+c.edges[:]+c.faces[:],dist=1e-7,plane_co=m,plane_no=(q-p).normalized(),clear_outer=True)
        if len(c.faces)<20: c.free(); continue
        for v in c.verts: v.co=v[lc].copy()
        c.normal_update(); piezas.append(c)
    b.free(); return piezas
def fragmentos(n=22,semilla=4,grosor=.017,material=None,interior=None,borde=None,loc=(0,0,0),rot=(0,0,0),esc=1.0):
    """borde: material del canto partido (usar oro() para el kintsugi); interior: cara de adentro."""
    P=bpy.data.objects.new('BustoPartido',None); bpy.context.scene.collection.objects.link(P); material=material or marmol(); interior=interior or roca((.20,.19,.18)); borde=borde or roca(); res=[]; centro=Vector((0,0,.30))
    for k,c in enumerate(_cortar(n,semilla)):
        # Islas sueltas de menos de 60 caras no son un fragmento: se descartan con su pieza mayor.
        me=bpy.data.meshes.new(f'Pieza{k}'); g=Vector((0,0,0)); A=0
        for f in c.faces: a=f.calc_area(); g+=f.calc_center_median()*a; A+=a
        g/=A; nm=Vector((0,0,0))
        for f in c.faces: nm+=f.normal*f.calc_area()
        bmesh.ops.translate(c,verts=c.verts,vec=-g); c.to_mesh(me); c.free(); me.materials.clear()
        for m in(material,interior,borde): me.materials.append(m)
        me.shade_smooth(); o=bpy.data.objects.new(f'Pieza{k}',me); bpy.context.scene.collection.objects.link(o); o.parent=P; o.location=g
        s=o.modifiers.new('Cascara','SOLIDIFY'); s.thickness=grosor; s.offset=-1; s.use_even_offset=False; s.use_rim=True; s.material_offset=1; s.material_offset_rim=2; es=o.modifiers.new('Filo','EDGE_SPLIT'); es.split_angle=.75
        af=((g-centro)*Vector((1,1,.75))); af=(af.normalized()*.7+(nm.normalized() if nm.length>1e-6 else Vector((0,0,1)))*.3).normalized()
        o['casa']=tuple(g); o['afuera']=tuple(af); o['area']=A; res.append(o)
    _poner(P,loc,rot,esc); return P,res
def explotar(piezas,f,cuanto,giro=0.0,semilla=1,clave=True):
    """cuanto: numero (metros) o funcion(pieza,indice)->metros. giro: radianes maximos."""
    for i,o in enumerate(piezas):
        d=cuanto(o,i) if callable(cuanto) else cuanto; r=random.Random(semilla*991+i); gi=giro(o,i) if callable(giro) else giro
        o.location=Vector(o['casa'])+Vector(o['afuera'])*d; ej=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized(); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Matrix.Rotation(gi*r.uniform(.5,1),3,ej).to_quaternion()
        if clave: o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
def juntas(n=22,semilla=4,radio=.0011,material=None,padre=None):
    """Una curva por tramo de grieta, sobre la piel. Devuelve la lista (bevel_factor_end la dibuja)."""
    vistas={}; cs=[]; material=material or oro()
    for c in _cortar(n,semilla):
        for e in c.edges:
            if e.is_boundary:
                a,b=[tuple(round(x,5) for x in v.co) for v in e.verts]
                if a!=b: vistas[tuple(sorted((a,b)))]=1
        c.free()
    vec={}
    for a,b in vistas: vec.setdefault(a,set()).add(b); vec.setdefault(b,set()).add(a)
    usadas=set(); inicio=[p for p in vec if len(vec[p])!=2]+list(vec)
    for p in inicio:
        for q in sorted(vec[p]):
            if tuple(sorted((p,q))) in usadas: continue
            L=[p]; a,b=p,q
            while True:
                usadas.add(tuple(sorted((a,b)))); L.append(b)
                if len(vec[b])!=2: break
                sg=[x for x in vec[b] if x!=a and tuple(sorted((b,x))) not in usadas]
                if not sg: break
                a,b=b,sg[0]
            if len(L)<4: continue
            cv=bpy.data.curves.new('Junta','CURVE'); cv.dimensions='3D'; cv.bevel_depth=radio; cv.bevel_resolution=2; cv.materials.append(material); sp=cv.splines.new('POLY'); sp.points.add(len(L)-1)
            for i,(u,v) in enumerate(zip(sp.points,L)): u.co=(*v,1); u.radius=.7+.7*noise.noise(Vector(v)*60)+.35
            o=bpy.data.objects.new('Junta',cv); bpy.context.scene.collection.objects.link(o); o.parent=padre; cs.append(o)
    return cs
