from bodegon import *
from bloquef import _ruido,_rango,_op,_color
import busto as B
# «Dejo de ser un monton de partes... empiezo a entenderme como una obra con un Autor»: rima de P10. Lo que se abrio, vuelve; las grietas no se borran, se llenan de oro.
AJUSTES=dict(muestras=24,paso=3)
CIERRA=66; ORO=80; LLENO=186     # cuadro en que cierra el pecho; en que nace el oro en el pie; en que llega a la coronilla («ese Autor», 187)
SONIDOS=[(CIERRA,'v2_marmol_roce',.10),(ORO,'shimmer',.08,'largo')]
def oro_vivo(G,padre,or_):
    """Una sola red de oro que corre: cada punto de la grieta sabe en que cuadro lo alcanza el metal, siguiendo las juntas desde el pie. Una malla, sin tramos sueltos."""
    import heapq
    J=B.juntas(radio=.001,material=or_,padre=padre,**G); L=[[Vector(p.co[:3]) for p in o.data.splines[0].points] for o in J]
    for o in J: bpy.data.objects.remove(o)
    cl=lambda p:tuple(round(q,4) for q in p); lar=lambda l:sum((b-a).length for a,b in zip(l,l[1:])); gr={}
    for i,l in enumerate(L):
        a,b=cl(l[0]),cl(l[-1]); d=lar(l); gr.setdefault(a,[]).append((b,d)); gr.setdefault(b,[]).append((a,d))
    T={}
    while len(T)<len(gr):   # Dijkstra por cada red (hay islas): nace en su punto mas bajo, con la hora que le toca por altura
        r=min((q for q in gr if q not in T),key=lambda q:q[2]); base=0 if not T else max(0,min(T.values()))+(r[2]-.17)*1.6; h=[(max(0,base),r)]
        while h:
            t,q=heapq.heappop(h)
            if q in T: continue
            T[q]=t
            for w,d in gr[q]:
                if w not in T: heapq.heappush(h,(t+d,w))
    tope=max(T.values()); V=[];C=[];A=[]; m=8
    for l in L:
        ta,tb=T[cl(l[0])],T[cl(l[-1])]
        if tb<ta: l=l[::-1]; ta,tb=tb,ta
        d=lar(l)
        if d<.009 and min(len(gr[cl(l[0])]),len(gr[cl(l[-1])]))<2: continue     # astillas que no unen nada
        P=[l[0]]+[(l[i-1]+l[i]*2+l[i+1])/4 for i in range(1,len(l)-1)]+[l[-1]]; s_=0; b0=len(V)
        for i,p in enumerate(P):
            if i: s_+=(P[i]-P[i-1]).length
            tg=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=tg.cross(Vector((.3,.2,.93))).normalized(); w=tg.cross(u); R=.0017*(1+.55*noise.noise(p*55)+.35*noise.noise(p*170)); R*=1+.55*math.exp(-min(s_,d-s_)/.003)     # mas grueso donde el metal se junta
            V+= [tuple(p+(u*math.cos(k*math.pi*2/m)+w*math.sin(k*math.pi*2/m))*R) for k in range(m)]; A+= [min(ta+s_,tb+(d-s_))/tope]*m
        for i in range(len(P)-1): C+= [(b0+i*m+k,b0+i*m+(k+1)%m,b0+(i+1)*m+(k+1)%m,b0+(i+1)*m+k) for k in range(m)]
    o=malla('Oro',V,C,or_,True); o.parent=padre; at=o.data.attributes.new('llega','FLOAT','POINT'); at.data.foreach_set('value',np.array(A,'f'))
    N=or_.node_tree; b=N.nodes['Principled BSDF']; q=N.nodes.new('ShaderNodeAttribute'); q.attribute_name='llega'; fr=N.nodes.new('ShaderNodeValue')
    for f in range(1,bpy.context.scene.frame_end+1): u=(f-ORO)/(LLENO-ORO); fr.outputs[0].default_value=-1 if u<0 else u*(1.12-.12*min(1,u)) if u<=1 else u; fr.outputs[0].keyframe_insert('default_value',frame=f)
    e=_op(N,'SUBTRACT',fr.outputs[0],q.outputs['Fac']); N.links.new(_op(N,'GREATER_THAN',e,0),b.inputs['Alpha'])
    b.inputs['Emission Color'].default_value=(1,.50,.13,1); N.links.new(_op(N,'ADD',.16,_op(N,'MULTIPLY',_op(N,'EXPONENT',_op(N,'MULTIPLY',_op(N,'MAXIMUM',e,0),-14)),5.0)),b.inputs['Emission Strength'])     # la punta que avanza va al rojo vivo y se enfria
    return o
def rayo(a,b,r0,r1,claves):
    """Haz visible en el polvo: cono que solo suma luz, sin volumen ni ruido. claves=[(cuadro,fuerza)]"""
    M=bpy.data.materials.new('Rayo'); M.use_nodes=True; N=M.node_tree; N.nodes.remove(N.nodes['Principled BSDF']); K=N.links.new; g=N.nodes.new('ShaderNodeNewGeometry'); d=N.nodes.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; K(g.outputs['Incoming'],d.inputs[0]); K(g.outputs['Normal'],d.inputs[1])
    q=N.nodes.new('ShaderNodeAttribute'); q.attribute_name='largo'; v=q.outputs['Fac']; f=N.nodes.new('ShaderNodeValue'); anima(f.outputs[0],'default_value',claves); tc=N.nodes.new('ShaderNodeNewGeometry').outputs['Position']
    t=_op(N,'POWER',_op(N,'MAXIMUM',d.outputs['Value'],0),2.6)
    for x in(_rango(N,v,0,.30,.15,1),_rango(N,v,.55,1,1,0),_op(N,'SUBTRACT',1,g.outputs['Backfacing']),_rango(N,_ruido(N,tc,3.2,4,.6),.3,.7,.55,1.2),f.outputs[0]): t=_op(N,'MULTIPLY',t,x)
    e=N.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.66,.34,1); K(t,e.inputs[1]); s_=N.nodes.new('ShaderNodeAddShader'); K(N.nodes.new('ShaderNodeBsdfTransparent').outputs[0],s_.inputs[0]); K(e.outputs[0],s_.inputs[1]); K(s_.outputs[0],N.nodes['Material Output'].inputs['Surface'])
    a,b=Vector(a),Vector(b); R=(b-a).to_track_quat('Z','Y').to_matrix(); m=48; k=14; V=[tuple(a+(b-a)*(j/k)+R@Vector((math.cos(2*math.pi*i/m),math.sin(2*math.pi*i/m),0))*(r0+(r1-r0)*j/k)) for j in range(k+1) for i in range(m)]
    o=malla('Rayo',V,[(j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i) for j in range(k) for i in range(m)],M,True); at=o.data.attributes.new('largo','FLOAT','POINT'); at.data.foreach_set('value',np.array([j/k for j in range(k+1) for _ in range(m)],'f'))
    for q in('shadow','diffuse','glossy','transmission'): setattr(o,'visible_'+q,False)
def construir(s,n):
    G=dict(n=24,semilla=4); rot=(0,0,.62); or_=B.oro(); P,z=B.fragmentos(grosor=.013,rot=rot,**G); r=random.Random(5); ex=[r.uniform(.75,1.35) for _ in z]
    for k in(4,15): z[k].modifiers['Cascara'].thickness=.0022   # el corte pasa por la nariz: canto fino, para que nada asome
    z[8].modifiers['Cascara'].thickness=.004; z[22].modifiers['Cascara'].thickness=z[21].modifiers['Cascara'].thickness=.004
    for f in range(1,n+1):
        def d(o,i):
            h=o['casa'][2]; ll=CIERRA+h*70; t=max(0,min(1,(f-1)/(ll-1))); a=1-suave(t)*1.0; return .060*a*ex[i]*(0 if h<.09 else 1)
        def g(o,i): return d(o,i)*6.0
        B.explotar(z,f,d,g)
    oro_vivo(G,P,or_)
    mesa=pbr('wood_table_worn','2k',1.3,1.4,tinte=(.42,.38,.34),rug=.9); plano(3.4,(0,.4,0),mesa,1,2.0)
    pared=pbr('grey_plaster_03','2k',.6,1.0,tinte=(.12,.18,.15)); w=plano(6,(0,2.3,1),pared,1); w.rotation_euler=(math.pi/2,0,0)
    ma=B.roca((.60,.585,.56)); migas(ma,(-.02,-.10,0),120,4,.20)
    # haz de taller, calido, alto y atras a la izquierda: crece cuando aparece el Autor
    K1=luz('AREA',(-1.05,.55,1.15),30,(0,0,.33),.30,(1,.80,.58)); anima(K1.data,'energy',[(1,48),(120,50),(190,52),(n,52)])
    H=luz('SPOT',(-.75,1.55,1.75),160,(.02,0,.30),.05,(1,.68,.36),angulo=math.radians(24),mezcla=.6); anima(H.data,'energy',[(1,60),(120,110),(190,330),(n,330)])
    luz('AREA',(.62,.50,.62),6,(0,0,.34),.28,(.42,.80,.68)).visible_volume_scatter=False; luz('AREA',(-.9,-1.6,.7),1.6,(0,0,.3),.8,(1,.86,.70))
    B0=luz('SPOT',(-1.6,-.2,1.9),0,(.95,2.3,.55),.35,(1,.66,.34),angulo=math.radians(26),mezcla=1.0); anima(B0.data,'energy',[(1,0),(118,4),(196,420),(n,420)])
    A=luz('SPOT',(1.15,-.75,1.25),0,(.0,-.03,.34),.06,(1,.70,.40),angulo=math.radians(26),mezcla=.7); anima(A.data,'energy',[(1,16),(96,22),(186,175),(n,185)])   # la luz del Autor llega de donde mira el rostro
    rayo((1.30,.62,1.30),(.02,.05,.36),.05,.17,[(1,0),(112,.004),(190,.075),(n,.085)])
    niebla((4,3.4,2.2),(0,.4,1.1),.016,.45,(1,.95,.86)); polvo(110,(.12,.0,.38),(.9,.6,.6),.00045,(.015,.0,.035),(1,.62,.22),1.6); polvo(40,(.10,-.25,.36),(.7,.5,.5),.0009,(.02,.0,.045),(1,.62,.22),1.0,9)
    c=camara((0,-2.3,.34),(.17,0,.285),62,foco=(0,-.10,.35),f=2.8); recorrido(c,[(1,(-.04,-2.34,.34),(.17,0,.300)),(n,(.03,-1.72,.385),(.125,0,.338))],.002)
