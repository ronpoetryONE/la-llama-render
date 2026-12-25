from bloquef import *
from bloquef import _ruido,_rango,_color
import numpy as np
# «Pero si levanto la vista...»: de las raices al sol. Sequoias; una sola luz, el sol, que entra por la copa y se hace haz en la niebla.
AJUSTES=dict(muestras=16,paso=6)
SOL_DIR=Vector((.16,.62,.98)).normalized()     # hacia el sol: delante y arriba
def suelo_z(x,y): return .55*noise.noise(Vector((x*.09,y*.09,3)))+.16*noise.noise(Vector((x*.45,y*.45,7)))+.03*noise.noise(Vector((x*1.9,y*1.9,1)))+.010*max(0,abs(x)-3)**1.4
def tronco(x,y,r,alto,m,sem,fino=False):
    rnd=random.Random(sem); na=128 if fino else 64; nz=150 if fino else 80; nl=rnd.randint(6,9); fa=[rnd.random()*6.28 for _ in range(4)]; inc=(rnd.uniform(-.012,.012),rnd.uniform(-.012,.012)); z0=suelo_z(x,y); rep=max(2,round(2*math.pi*r/1.5))
    V=[];C=[];U=[]
    for j in range(nz+1):
        t=j/nz; z=-.5+(alto+.5)*t**2.2; h=max(0,z)
        for i in range(na):
            a=2*math.pi*i/na; lob=.5+.5*math.sin(nl*a+fa[0]+.6*math.sin(2*a+fa[1])); lob=lob**1.6
            R=r*(1-.62*(h/alto)**.9)*(1+.35*math.exp(-h/2.6))+r*.75*math.exp(-h/(.55*r+.12))*(.35+lob)+r*.07*lob*math.exp(-h/7)
            R+=r*(.05*noise.noise(Vector((math.cos(a)*2.2,math.sin(a)*2.2,z*.12+sem)))+.035*abs(noise.noise(Vector((math.cos(a)*9,math.sin(a)*9,z*.35+sem)))))
            V.append((x+inc[0]*h+R*math.cos(a),y+inc[1]*h+R*math.sin(a),z0+z)); U.append((i/na*rep,z/1.5))
    for j in range(nz):
        for i in range(na): C.append((j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i))
    o=malla('Tronco',V,C,m,True); uv=o.data.uv_layers.new(name='UV'); L=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',L); Ua=np.array(U)[L]
    k=np.arange(len(L)).reshape(-1,4); im=(k//4%na)==na-1; q=Ua.reshape(-1,4,2); ii=np.arange(len(q))%na==na-1; q[ii,1,0]=rep; q[ii,2,0]=rep; uv.data.foreach_set('uv',q.reshape(-1)); return o,inc
def raiz(p0,ang,largo,r,m,sem):
    rnd=random.Random(sem); cv=bpy.data.curves.new('Raiz','CURVE'); cv.dimensions='3D'; cv.bevel_depth=1; cv.bevel_resolution=5; cv.use_fill_caps=True; sp=cv.splines.new('POLY'); N=46; sp.points.add(N); x,y=p0
    for i in range(N+1):
        t=i/N; ang+=rnd.uniform(-.16,.16); x+=math.cos(ang)*largo/N; y+=math.sin(ang)*largo/N; R=r*(1-t)**.8*(1+.25*noise.noise(Vector((t*9,sem,0))))+.006
        sp.points[i].co=(x,y,suelo_z(x,y)+R*(.55-.9*t)+.05*noise.noise(Vector((t*5,sem,4))),1); sp.points[i].radius=R
    o=bpy.data.objects.new('Raiz',cv); bpy.context.scene.collection.objects.link(o); cv.materials.append(m)
    for s_ in cv.splines: s_.use_smooth=True
    return o
def instancia(src,loc,rot,esc):
    o=bpy.data.objects.new('i',src.data); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=(esc,)*3; return o
def limpio(nombre,res='1k',girar=True):
    """Mallas de un modelo centradas en su base, listas para instanciar."""
    P=modelo(nombre,res); out=[]
    bpy.context.view_layer.update()
    for x in mallas(P):
        me=x.data.copy(); me.transform(x.matrix_world); c=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); z=c[:,2].min(); b=c[c[:,2]<z+.15*(c[:,2].max()-z)].mean(0); me.transform(Matrix.Translation((-b[0],-b[1],-z))); o=bpy.data.objects.new(nombre,me); out.append(o)
    for x in [P]+hijos(P): bpy.data.objects.remove(x)
    return out
def construir(s,n):
    s.cycles.adaptive_threshold=.08; s.cycles.transparent_max_bounces=7; s.cycles.max_bounces=4; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=1; s.cycles.transmission_bounces=2
    rnd=random.Random(11); cor=pbr('japanese_cedar_bark','2k',1.0,2.2,tinte=(1.0,.84,.66),caja=False); tie=pbr('forest_ground_04','2k',.45,1.2,tinte=(.34,.36,.22)); rz=pbr('japanese_cedar_bark','2k',1.2,1.4,tinte=(.50,.46,.34))
    # suelo
    q=170; V=[];C=[]
    for j in range(q+1):
        for i in range(q+1):
            u=(i/q-.5)*2; v=j/q; x=60*u*abs(u)**.8; y=-6+72*v**1.7; V.append((x,y,suelo_z(x,y)))
    for j in range(q):
        for i in range(q): a=j*(q+1)+i; C.append((a,a+1,a+q+2,a+q+1))
    N=tie.node_tree; b=N.nodes['Principled BSDF']; sal=b.inputs['Base Color'].links[0].from_socket; g=N.nodes.new('ShaderNodeNewGeometry'); r=_ruido(N,g.outputs['Position'],1.3,5,.65)
    N.links.new(_color(N,sal,(.030,.052,.010),_rango(N,r,.42,.60,0,.85)),b.inputs['Base Color']); malla('Suelo',V,C,tie,True)
    T=[(-3.5,5.4,.62,50),(4.1,7.2,.74,56),(-6.6,9.6,.70,52),(-1.7,13.5,.80,58),(8.6,11.0,.70,54),(-4.6,16.5,.85,60),(.9,21,.9,60),(9.2,4.6,.6,52),(-5.9,.8,.6,50),(10.8,15.5,.8,58),(8.4,20.5,.8,58),(12.5,9.0,.7,54),(7.0,14.2,.6,55),(14.5,13,.8,56),(10.5,24,.8,58),(16,18.5,.8,58)]
    haz=lambda x,y,m: 11<y<40 and abs(x-y*SOL_DIR.x/SOL_DIR.y)<m   # claro por donde entra el sol hasta la camara
    ram=limpio('fir_sapling'); hel=limpio('fern_02'); tr=limpio('shrub_sorrel_01')
    def copa(x,y,r,h,inc,z0,destino,nb=64,desde=.34):
        for i in range(nb):   # ramas de conifera caidas, mas largas abajo
            t=(i+rnd.random())/nb; z=h*(desde+(.98-desde)*t); a=i*2.4+rnd.random(); e=(1-t)**.7*4.2+1.0
            o=instancia(ram[rnd.randrange(len(ram))],(x+inc[0]*z+math.cos(a)*r*.35,y+inc[1]*z+math.sin(a)*r*.35,z0+z),(0,math.radians(92+rnd.uniform(-14,20)),a),e*rnd.uniform(.75,1.2))
            if destino: s.collection.objects.unlink(o); destino.objects.link(o)
    for k,(x,y,r,h) in enumerate(T):
        o,inc=tronco(x,y,r,h,cor,k+1,k<4); copa(x,y,r,h,inc,suelo_z(x,y),None)
        for i in range(8 if k<5 else 0): a=rnd.random()*6.28; raiz((x+math.cos(a)*r*1.05,y+math.sin(a)*r*1.05),a,rnd.uniform(1.2,3.2),rnd.uniform(.05,.12),rz,k*31+i)
    # el resto del bosque: cuatro arboles completos instanciados
    TI=[]
    for k in range(4):
        cl=bpy.data.collections.new(f'Arbol{k}'); z=suelo_z(k*200,900); o,inc=tronco(k*200,900,.75,52+k*3,cor,50+k); s.collection.objects.unlink(o); cl.objects.link(o); copa(k*200,900,.75,52+k*3,inc,z,cl,56,.30); cl.instance_offset=(k*200,900,z); TI.append(cl)
    puestos=[t[:2] for t in T]; claro=lambda x,y: (abs(x-.25-.10*y)<1.0+.02*y and y<60) or haz(x,y,2.4)
    for i in range(1500):
        if len(puestos)>150: break
        y=13+95*rnd.random()**1.3; x=rnd.uniform(-1,1)*(12+y*.62)
        if claro(x,y) or any((x-p[0])**2+(y-p[1])**2<(2.6+.02*y)**2 for p in puestos): continue
        puestos.append((x,y)); e=bpy.data.objects.new('Arbol',None); e.instance_type='COLLECTION'; e.instance_collection=TI[rnd.randrange(4)]; s.collection.objects.link(e); e.location=(x,y,suelo_z(x,y)); e.rotation_euler=(0,0,rnd.random()*6.28); q=rnd.uniform(.7,1.25); e.scale=(q,q,rnd.uniform(.9,1.1))
    libre=lambda x,y: all((x-t[0])**2+(y-t[1])**2>(t[2]*1.45)**2 for t in T)
    for i in range(520):
        y=.9+34*rnd.random()**1.8; x=rnd.uniform(-1,1)*(2.2+y*.75)
        if not libre(x,y) or (abs(x-.25)<.35+.02*y and y<9): continue
        instancia(hel[rnd.randrange(len(hel))],(x,y,suelo_z(x,y)-.02),(rnd.uniform(-.15,.15),rnd.uniform(-.15,.15),rnd.random()*6.28),rnd.uniform(.8,1.9))
    for i in range(420):
        y=.5+7*rnd.random()**1.5; x=rnd.uniform(-1,1)*(1.2+y*.7)
        if libre(x,y): instancia(tr[rnd.randrange(len(tr))],(x,y,suelo_z(x,y)-.005),(0,0,rnd.random()*6.28),rnd.uniform(.8,1.7))
    # helecho en primer termino, fuera de foco
    for x,y,e,g in((-.62,.95,1.0,.4),(.95,1.15,1.1,2.2)): instancia(hel[0],(x,y,suelo_z(x,y)-.03),(0,0,g),e)
    # luz: un sol. La niebla es homogenea (barata). El disco solar se ve entre las copas; los claros de la copa dejan pasar haces paralelos.
    bg=cielo(None,1.0,color=(.30,.86,.58)); W=s.world.node_tree; lp=W.nodes.new('ShaderNodeLightPath'); mx=W.nodes.new('ShaderNodeMix'); mx.data_type='FLOAT'; mx.inputs[2].default_value=.72; mx.inputs[3].default_value=.22; W.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); W.links.new(mx.outputs[0],bg.inputs[1])
    luz('SUN',(0,0,50),15,tuple(Vector((0,0,50))-SOL_DIR),math.radians(1.0),(1,.70,.38))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=4.2,location=SOL_DIR*300); d=bpy.context.object; ms=mat('Sol',(0,0,0),1,emision=(1,.80,.50),fuerza=160); NS=ms.node_tree; lw=NS.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; mm=NS.nodes.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=220; pw=NS.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=3.2; sb=NS.nodes.new('ShaderNodeMath'); sb.operation='SUBTRACT'; sb.inputs[0].default_value=1; NS.links.new(lw.outputs['Facing'],sb.inputs[1]); NS.links.new(sb.outputs[0],pw.inputs[0]); NS.links.new(pw.outputs[0],mm.inputs[0]); NS.links.new(mm.outputs[0],NS.nodes['Principled BSDF'].inputs['Emission Strength']); d.data.materials.append(ms); d.visible_diffuse=d.visible_glossy=d.visible_shadow=d.visible_volume_scatter=False
    for i,(x,y,w,e) in enumerate(((.9,5.2,.85,1.0),(-1.0,8.0,1.0,1.1),(3.6,10.2,1.2,1.3),(-3.6,11.5,1.0,1.2),(.6,19,1.6,2.2),(-6,18,1.4,1.8),(8.5,17,1.5,1.8),(2.6,29,2.2,3.2),(-3.4,33,2.4,3.4))):
        p=Vector((x,y,suelo_z(x,y))); q=p+SOL_DIR*26; o=luz('SPOT',q,52000*e,p,.12,(1,.70,.38),angulo=2*math.atan(w/26),mezcla=.35); o.visible_camera=False
    luz('AREA',(5,-7,8),1500,(0,8,2),4,(.62,1,.76)).visible_volume_scatter=False
    N=niebla((150,150,80),(0,44,36),.0056,.62,(.92,1,.90)); v=next(q for q in N.active_material.node_tree.nodes if q.type=='VOLUME_SCATTER'); anima(v.inputs['Density'],'default_value',[(1,.0058),(90,.0054),(185,.0036),(n,.0035)])
    g0=suelo_z(0,0); c=camara((0,-.6,g0+.42),(.2,8,g0+1.0),24,foco=(0,6,1),f=4)
    recorrido(c,[(1,(.05,-.75,g0+.38),(.25,7.2,g0+1.25)),(40,(.10,-.45,g0+.45),(.28,7.4,g0+2.1)),(172,(.22,.35,g0+.95),(1.05,5.4,g0+7.6)),(n,(.24,.45,g0+1.0),(1.08,5.4,g0+7.9))],.01,foco=False)
