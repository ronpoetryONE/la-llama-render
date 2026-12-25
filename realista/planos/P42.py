from bodegon import *
from bloquef import _ruido,_rango,_op,_color
import busto as B
# «Dejo de ser un monton de partes... empiezo a entenderme como una obra con un Autor»: rima de P10. Lo que se abrio, vuelve; las grietas no se borran, se llenan de oro.
AJUSTES=dict(muestras=26,paso=3)
def construir(s,n):
    G=dict(n=24,semilla=4); rot=(0,0,.62); or_=B.oro(); P,z=B.fragmentos(grosor=.013,rot=rot,borde=or_,**G); r=random.Random(5); ex=[r.uniform(.75,1.35) for _ in z]
    for k in(4,15): z[k].data.materials[2]=B.roca(); z[k].modifiers['Cascara'].thickness=.0022   # el corte pasa por la nariz: canto fino y sin oro, para que nada asome
    z[8].modifiers['Cascara'].thickness=.004; z[22].modifiers['Cascara'].thickness=z[21].modifiers['Cascara'].thickness=.004
    for f in range(1,n+1):
        def d(o,i):
            h=o['casa'][2]; ll=66+h*92; t=max(0,min(1,(f-1)/(ll-1))); a=1-suave(t)*1.0; return .060*a*ex[i]*(0 if h<.09 else 1)
        def g(o,i): return d(o,i)*6.0
        B.explotar(z,f,d,g)
    J=B.juntas(radio=.0015,material=or_,padre=P,**G)
    largo=lambda o:sum((o.data.splines[0].points[i+1].co-o.data.splines[0].points[i].co).length for i in range(len(o.data.splines[0].points)-1))
    for o in [q for q in J if largo(q)<.011]: J.remove(o); bpy.data.objects.remove(o)
    for o in J:   # el oro sube desde el pie hasta la frente
        h=sum(p.co.z for p in o.data.splines[0].points)/len(o.data.splines[0].points); a=78+h*150; b=a+34; cv=o.data; cv.bevel_factor_mapping_end='SPLINE'
        for f,v in((1,0),(int(a),0),(int(b),1)): cv.bevel_factor_end=v; cv.keyframe_insert('bevel_factor_end',frame=f); o.hide_render=False
        for f,v in((1,True),(int(a)-1,True),(int(a),False)): o.hide_render=v; o.keyframe_insert('hide_render',frame=f)
    # el oro brilla un instante, recien vertido
    e=or_.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value=(1,.52,.14,1); anima(e.inputs['Emission Strength'],'default_value',[(1,0),(84,0),(140,.55),(n,.12)])
    mesa=pbr('wood_table_worn','2k',1.3,1.4,tinte=(.42,.38,.34),rug=.9); plano(3.4,(0,.4,0),mesa,1,2.0)
    pared=pbr('grey_plaster_03','2k',.6,1.0,tinte=(.12,.18,.15)); w=plano(6,(0,2.3,1),pared,1); w.rotation_euler=(math.pi/2,0,0)
    ma=B.roca((.60,.585,.56)); migas(ma,(-.02,-.10,0),120,4,.20)
    # haz de taller, calido, alto y atras a la izquierda: crece cuando aparece el Autor
    K1=luz('AREA',(-1.05,.55,1.15),30,(0,0,.33),.30,(1,.80,.58)); anima(K1.data,'energy',[(1,40),(120,44),(190,52),(n,52)])
    H=luz('SPOT',(-.75,1.55,1.75),160,(.02,0,.30),.05,(1,.68,.36),angulo=math.radians(24),mezcla=.6); anima(H.data,'energy',[(1,60),(120,110),(190,330),(n,330)])
    luz('AREA',(.62,.50,.62),6,(0,0,.34),.28,(.42,.80,.68)).visible_volume_scatter=False; luz('AREA',(-.9,-1.6,.7),1.6,(0,0,.3),.8,(1,.86,.70))
    B0=luz('SPOT',(-1.6,-.2,1.9),0,(.95,2.3,.55),.35,(1,.66,.34),angulo=math.radians(26),mezcla=1.0); anima(B0.data,'energy',[(1,0),(118,4),(196,420),(n,420)])
    A=luz('SPOT',(1.15,-.75,1.25),0,(.0,-.03,.34),.06,(1,.70,.40),angulo=math.radians(26),mezcla=.7); anima(A.data,'energy',[(1,0),(112,3),(188,205),(n,215)])   # la luz del Autor llega de donde mira el rostro
    niebla((4,3.4,2.2),(0,.4,1.1),.016,.45,(1,.95,.86)); polvo(150,(.12,.0,.38),(.9,.6,.6),.0006,(.015,.0,.035),(1,.62,.22),2.0)
    c=camara((0,-2.3,.34),(.17,0,.285),62,foco=(0,-.10,.35),f=2.8); recorrido(c,[(1,(-.04,-2.34,.34),(.17,0,.300)),(n,(.03,-1.55,.385),(.112,0,.338))],.002)
